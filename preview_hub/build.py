"""Fetch exact public PR heads; never execute instructions from PR comments."""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor"
SUBSET = ROOT.parent / "node_modules/@ggds/css/subset.mjs"
pins = json.loads((ROOT / "sources.json").read_text())

def build():
    VENDOR.mkdir(exist_ok=True)
    subprocess.run(["node", str(SUBSET), "--scan", "showcase.py", "--scan", "app.py",
                    "--out", "showcase.ggds.css"], cwd=ROOT, check=True)
    for slug, (repo, sha) in pins.items():
        dest = VENDOR / slug
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir()
        subprocess.run(["git", "init", "-q", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "fetch", "-q", "--depth=1",
                        f"https://github.com/ggds-community-labs/{repo}.git", sha], check=True)
        fetched = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "FETCH_HEAD"], text=True).strip()
        if fetched != sha:
            raise RuntimeError(f"Pinned revision mismatch for {slug}")
        subprocess.run(["git", "-C", str(dest), "checkout", "-q", "--detach", "FETCH_HEAD"], check=True)
        shutil.rmtree(dest / ".git")
        if slug == "skill":
            continue
        for source in ("app.py", "core.py", "moderation.py"):
            path = dest / source
            if not path.exists():
                continue
            content = path.read_text().replace("from core import", "from .core import").replace(
                "from moderation import", "from .moderation import")
            if source == "core.py":
                content = "from contextvars import ContextVar\nfrom contextlib import contextmanager\n" + content
                content = content.replace("def db():", "DB_OVERRIDE = ContextVar('preview_database', default=None)\n\n@contextmanager\ndef db():")
                content = content.replace("    DB_PATH.parent.mkdir", "    path = DB_OVERRIDE.get() or DB_PATH\n    path.parent.mkdir")
                content = content.replace("sqlite3.connect(DB_PATH", "sqlite3.connect(path")
                content = content.replace("    return con", "    try:\n        with con:\n            yield con\n    finally:\n        con.close()")
                content = content.replace('os.environ.get("APP_DB", str(ROOT / "data" / "app.sqlite3"))',
                    'Path(os.environ["GGDS_PREVIEW_DB_ROOT"]) / ROOT.name / "app.sqlite3"')
                content = content.replace("        body.extend(chunk)\n        if len(body) > FORM_MAX_BYTES:\n            raise HTTPException(413, \"Form too large\")",
                    "        if len(chunk) > FORM_MAX_BYTES - len(body):\n            raise HTTPException(413, \"Form too large\")\n        body.extend(chunk)")
            if source == "moderation.py":
                content = content.replace('hmac.compare_digest(token, expected)', 'hmac.compare_digest(token.encode(), expected.encode())')
            path.write_text(content)
        (dest / "__init__.py").touch()
        files = [dest / name for name in ("app.py", "core.py", "moderation.py") if (dest / name).exists()]
        files.extend(sorted((dest / "static").glob("studio*.js")))
        subprocess.run(["node", str(SUBSET), *[x for f in files for x in ("--scan", str(f.relative_to(dest)))],
                        "--out", "static/ggds.min.css"], cwd=dest, check=True)
        if slug == "components":
            shutil.copy2(ROOT.parent / "static" / "components.json", dest / "static")

if __name__ == "__main__":
    build()
