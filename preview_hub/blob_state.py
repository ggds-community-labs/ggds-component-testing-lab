"""Private, bounded snapshot store for synthetic SQLite on serverless previews.

Uses the same private-read and conditional-put contract as @vercel/blob 2.9.
Each app has one independent object; no per-user filenames or public URLs.
"""
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_BYTES = 512 * 1024
WRITABLE = frozenset(("reporter", "scholarships", "volunteer"))

class StorageError(Exception):
    pass

class Conflict(StorageError):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class Store:
    def __init__(self, token):
        match = re.fullmatch(r"vercel_blob_rw_([a-zA-Z0-9]+)_[a-zA-Z0-9_-]+", token)
        if not match:
            raise StorageError("Invalid preview Blob token")
        self.store_id = match[1]
        self.headers = {"Authorization": "Bearer " + token}
        self.opener = build_opener(NoRedirect)

    def read(self, slug):
        assert slug in WRITABLE
        url = f"https://{self.store_id.lower()}.private.blob.vercel-storage.com/ggds-showcase-v2/{slug}.sqlite?cache=0"
        try:
            with self.opener.open(Request(url, headers=self.headers), timeout=5) as response:
                data, etag = response.read(MAX_BYTES + 1), response.headers.get("ETag")
        except HTTPError as exc:
            if exc.code == 404:
                return None, None
            raise StorageError("Preview store read failed") from None
        except (OSError, URLError):
            raise StorageError("Preview store read failed") from None
        if not etag or len(data) > MAX_BYTES or not data.startswith(b"SQLite format 3\0"):
            raise StorageError("Unexpected database snapshot")
        return data, etag

    def write(self, slug, data, etag):
        assert slug in WRITABLE
        if len(data) > MAX_BYTES:
            raise StorageError("Preview storage limit reached")
        url = "https://vercel.com/api/blob/?" + urlencode({"pathname":f"ggds-showcase-v2/{slug}.sqlite"})
        headers = self.headers | {
            "x-api-version":"13", "x-vercel-blob-store-id":self.store_id,
            "x-vercel-blob-access":"private", "x-content-type":"application/octet-stream",
            "x-add-random-suffix":"0", "x-allow-overwrite":"1" if etag else "0",
            "x-cache-control-max-age":"60",
        }
        if etag:
            headers["x-if-match"] = etag
        else:
            headers["x-ttl-days"] = "14"
        try:
            with self.opener.open(Request(url, data=data, headers=headers, method="PUT"), timeout=6):
                pass
        except HTTPError as exc:
            # A conditional update or two parallel first writes must not overwrite the winner.
            if exc.code in (409, 412) or (not etag and exc.code == 400):
                raise Conflict("Preview data changed; please retry") from None
            raise StorageError("Preview store write failed") from None
        except (OSError, URLError):
            raise StorageError("Preview store write failed") from None

def snapshot(path):
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        value = Path(path).read_bytes()
    if len(value) > MAX_BYTES:
        raise StorageError("Preview database exceeds its size cap")
    return value

def request_db(store, slug, seed):
    data, etag = store.read(slug)
    scratch = TemporaryDirectory(prefix="ggds-request-")
    path = Path(scratch.name) / "preview.sqlite"
    initial = data if data is not None else seed
    path.write_bytes(initial)
    return scratch, path, etag, initial
