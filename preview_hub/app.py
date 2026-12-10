"""Single disposable, access-controlled host for pinned independent preview apps."""
import hmac
import importlib
import json
import os
import re
import secrets
import tempfile
import time
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.middleware.gzip import GZipMiddleware
from starlette.concurrency import run_in_threadpool
from . import blob_state
from .showcase import showcase

ROOT = Path(__file__).resolve().parent
PINS = json.loads((ROOT / "sources.json").read_text())
LOCAL = os.environ.get("GGDS_PREVIEW_LOCAL") == "1"
VERCEL = os.environ.get("VERCEL") == "1"
if VERCEL and os.environ.get("VERCEL_ENV") != "preview":
    raise RuntimeError("This synthetic preview must not run as a production Vercel deployment")
HOST = os.environ.get("VERCEL_URL") if VERCEL else os.environ.get("RENDER_EXTERNAL_HOSTNAME")
ACCESS = os.environ.get("GGDS_PREVIEW_CODE", "").encode()
SIGNING = os.environ.get("GGDS_PREVIEW_SIGNING", "").encode()
STAFF = os.environ.get("GGDS_REVIEWER_PASSWORD", "")
if (len(ACCESS) < 24 or len(SIGNING) < 32 or len(STAFF) < 24 or
        len({ACCESS, SIGNING, STAFF.encode()}) != 3 or not os.environ.get("APP_RATE_SECRET") or (not LOCAL and not HOST)):
    raise RuntimeError("Set distinct preview-only secrets and the hosting provider hostname before start")
if LOCAL and (HOST or VERCEL):
    raise RuntimeError("The local test switch is forbidden on hosted environments")
os.environ["GGDS_PREVIEW_DB_ROOT"] = tempfile.mkdtemp(prefix="ggds-preview-")
COOKIE = "ggds_local" if LOCAL else "__Host-ggds-preview"
TTL = 12 * 3600
apps = {name: importlib.import_module(f"preview_hub.vendor.{name}.app")
        for name in PINS if name != "skill"}
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=500)
def seed():
    origin = f"https://{HOST}" if HOST else "http://127.0.0.1:8000"
    if hasattr(apps["reporter"], "seed_demo"):
        apps["reporter"].seed_demo()
    else:
        with apps["reporter"].db() as c:
            c.execute("INSERT INTO reports(token,category,title,description,location,status,created_at) VALUES(?,?,?,?,?,?,?)",
                      (secrets.token_urlsafe(24), "Road", "Sample pothole beside Civic Lane",
                       "Fictional preview report; do not visit or submit real details.", "Demo District", "verified",
                       "2026-12-01T08:00:00+00:00"))
    importlib.import_module("preview_hub.vendor.reporter.moderation").create_user("preview-reviewer", STAFF, "reviewer")
    if hasattr(apps["scholarships"], "seed_demo"):
        apps["scholarships"].seed_demo()
    else:
        with apps["scholarships"].db() as c:
            c.execute("INSERT INTO opportunities(title,provider,description) VALUES(?,?,?)",
                      ("Practice STEM Bursary", "Fictional Learning Fund", "A fictional bursary for preview testing only."))
    if hasattr(apps["volunteer"], "seed_preview"):
        apps["volunteer"].seed_preview()
    else:
        with apps["volunteer"].db() as c:
            c.execute("INSERT INTO opportunities(organisation,title,location,description) VALUES(?,?,?,?)",
                      ("Fictional Civic Circle", "Practice Reading Club", "Demo District", "A fictional volunteer role. No event will take place."))
    if hasattr(apps["data"], "seed_preview"):
        apps["data"].seed_preview(origin)
    else:
        f = Path(os.environ["GGDS_PREVIEW_DB_ROOT"]) / "fictional-readings.csv"
        f.write_text("district,reading\nDemo North,14\nDemo South,29\nDemo North,17\n")
        apps["data"].import_csv(f, "Fictional district readings", "GGDS Labs synthetic fixtures", origin + "/fixtures/")

seed()
secure_store = blob_state.Store(os.environ["BLOB_READ_WRITE_TOKEN"]) if VERCEL else None
cores = {slug:importlib.import_module(f"preview_hub.vendor.{slug}.core") for slug in blob_state.WRITABLE}
seeds = {slug:blob_state.snapshot(core.DB_PATH) for slug, core in cores.items()} if secure_store else {}
HEADERS = {
    "Cache-Control": "no-store", "Referrer-Policy": "strict-origin", "X-Content-Type-Options": "nosniff",
    "X-Robots-Tag": "noindex, nofollow, noarchive", "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
}
def page(title, body, status=200, *, full=False):
    section = body if full else f'<section class="section-narrow"><h1>{escape(title)}</h1>{body}</section>'
    return HTMLResponse(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | GGDS Community Labs</title>
<link rel="stylesheet" href="/hub.css"></head><body><a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div><a href="/" class="mark">Community Labs</a><span>Private preview</span></div></header>
<main class="outer" id="main">{section}</main><footer class="site-end"><div class="outer"><span>Independent open source. Not a government service.</span><a href="/quality/">Preview quality notes</a></div></footer></body></html>""", status_code=status, headers=HEADERS)

def sign(value):
    return hmac.digest(SIGNING, value.encode(), "sha256").hex()

def authenticated(request):
    raw = request.cookies.get(COOKIE, "")
    if not re.fullmatch(r"[0-9]{1,12}\.[a-zA-Z0-9_-]{16,30}\.[0-9a-f]{64}", raw):
        return False
    expiry, nonce, signature = raw.split(".")
    return int(expiry) >= time.time() and hmac.compare_digest(sign(f"{expiry}.{nonce}"), signature)

def allowed_origin(request):
    return request.headers.get("origin") == f"{'http' if LOCAL else 'https'}://{request.headers['host']}"

@app.middleware("http")
async def protect(request, call_next):
    if HOST and request.headers.get("host") != HOST:
        return Response(status_code=400, headers=HEADERS)
    public = request.url.path in {"/access/", "/hub.css"}
    if not public and not authenticated(request):
        if request.method in {"GET", "HEAD"}:
            return RedirectResponse("/access/", 303, headers=HEADERS)
        return Response(status_code=403, headers=HEADERS)
    if request.method == "POST" and not allowed_origin(request):
        return page("This form could not be verified", '<p><a href="/">Return to the hub</a> and try again.</p>', 403)
    if HOST:
        request.scope["scheme"] = "https"
    res = await call_next(request)
    for key, value in HEADERS.items():
        res.headers[key] = value
    return res

@app.get("/hub.css")
def css():
    return Response((ROOT / "showcase.ggds.css").read_text() + (ROOT / "showcase.css").read_text(), media_type="text/css")

def access_page(error=""):
    return page("Enter your preview code", (f'<p role="alert">{escape(error)}</p>' if error else '') +
                '<p>Invite-only testing. Use fictional information only.</p>'
                '<form method="post"><label for="code">Preview code</label>'
                '<input class="ggds-input" id="code" name="code" type="password" maxlength="128" autocomplete="current-password" required>'
                '<button class="ggds-button" type="submit">Open the test hub</button></form>', 401 if error else 200)

@app.get("/access/")
def access():
    return access_page()

# The random preview code has 192 bits of entropy. Limit invalid attempts to bound
# work; the shared budget avoids trusting arbitrary client-provided IP headers.
failures = []
@app.post("/access/")
async def login(request: Request):
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        return Response(status_code=415)
    now = time.monotonic()
    failures[:] = [at for at in failures if now - at < 60]
    if len(failures) >= 24:
        return page("Try again in a minute", "<p>The preview received too many sign-in attempts.</p>", 429)
    data = bytearray()
    async for chunk in request.stream():
        if len(chunk) > 512 - len(data):
            return Response(status_code=413)
        data.extend(chunk)
    try:
        fields = parse_qs(data.decode("ascii"), max_num_fields=1, strict_parsing=True, errors="strict")
        guess = fields.get("code", [""])[0].encode()
    except (ValueError, UnicodeError):
        guess = b""
    if not hmac.compare_digest(guess, ACCESS):
        failures.append(now)
        return access_page("That code didn’t match.")
    value = f"{int(time.time()) + TTL}.{secrets.token_urlsafe(16)}"
    res = RedirectResponse("/", status_code=303)
    res.set_cookie(COOKIE, f"{value}.{sign(value)}", max_age=TTL, secure=not LOCAL,
                   httponly=True, samesite="strict", path="/")
    return res

@app.post("/logout/")
def logout():
    response = RedirectResponse("/access/", status_code=303)
    response.delete_cookie(COOKIE, secure=not LOCAL, httponly=True, samesite="strict", path="/")
    for name in ("reporter", "scholarships", "volunteer"):
        response.delete_cookie("ggds_receipt_" + name, path=f"/{name}/track/",
                               secure=not LOCAL, httponly=True, samesite="strict")
    return response

@app.get("/")
def hub():
    return page("GGDS Community Labs", showcase(PINS), full=True)

@app.get("/quality/")
def quality():
    return page("Preview quality notes", """
    <p><a href="/">Back to the project index</a></p>
    <p>Performance and accessibility are enforced in CI, not inferred from how the preview looks.</p>
    <h2>First-load budget</h2><p>100 KiB on lightweight entries; 150 KiB on core interactive routes; no more than 40 KiB initial JavaScript and a three-second first-contentful-paint target on our simulated slow-3G profile.</p>
    <h2>What we test</h2><p>Authenticated preview journeys, protected staff routes, responsive reflow, automated axe checks, transferred bytes and paint timing. Review the run for the pinned build before quoting results.</p>
    <h2>What this does not prove</h2><p>Desktop emulation and automated scans are not a substitute for physical Android and iOS testing, screen readers or a complete accessibility audit. This preview uses synthetic data and temporary storage.</p>
    <p><a href="https://github.com/ggds-community-labs/ggds-component-testing-lab/actions">Read CI evidence</a></p>""")

@app.get("/fixtures/")
def fixture_notes():
    return page("Synthetic district readings", '<p>Fictional records created only for filter and CSV testing. '
                'They are not official statistics.</p><p><a href="/data/">Return to the explorer</a></p>')

@app.get("/skill/")
def skill():
    repo, sha = PINS["skill"]
    src = f"https://github.com/ggds-community-labs/{repo}/tree/{sha}"
    doc = ROOT / "vendor/skill/docs/studio.json"
    if doc.is_file():
        copy = json.loads(doc.read_text())
        sections = copy["sections"]
        allowed = {"docs/quickstart.md", "ggds/SKILL.md", "examples/search/README.md"}
        toc = "".join(f'<li><a href="#guide-{escape(v["id"], quote=True)}">{escape(v["title"])}</a></li>' for v in sections)
        extracts = "".join(f'<section id="guide-{escape(v["id"], quote=True)}"><h2>{escape(v["title"])}</h2>'
            f'<p>{escape(v["body"])}</p>' + (f'<pre><code>{escape(v["code"])}</code></pre>' if v.get("code") else "") + '</section>' for v in sections)
        links = "".join(f'<li><a href="{src}/{v["path"]}">{escape(v["label"])}</a></li>' for v in copy["links"] if v["path"] in allowed)
        return page("GGDS AI Agent Skill", f'<p class="show-kicker">Developer guide · GGDS {escape(copy["version"])}</p>'
            f'<p class="show-lede">{escape(copy["lede"])}</p><p>{escape(copy["status"])}</p><p>{escape(copy["intro"])}</p>'
            f'<nav aria-label="Guide contents"><h2>On this page</h2><ol>{toc}</ol></nav>{extracts}'
            f'<h2>Source and examples</h2><ul><li><a href="{src}">Open the pinned source and README</a></li>{links}</ul>'
            '<p><a href="/">Back to the test hub</a></p>')
    return page("GGDS AI Agent Skill", '<p>Unofficial GGDS implementation guidance for assistants that accept Markdown skills.</p>'
                f'<ol><li><a href="{src}">Open the pinned source and README</a>.</li>'
                '<li>Copy the <code>ggds/</code> folder to your agent’s supported skills folder, or load <code>ggds/SKILL.md</code>.</li>'
                '<li>From the checkout, run <code>node scripts/check-skill.mjs</code> to validate the skill structure.</li></ol>'
                '<p>The package references were checked against GGDS 0.5.0. Validate projects separately with the official '
                '<code>@ggds/check</code> tool.</p><p><a href="/">Back to the test hub</a></p>')

class Prefix:
    """Keep absolute HTML links, redirects and staff cookies inside the mount."""
    def __init__(self, slug, inner):
        self.prefix, self.inner = "/" + slug, inner
        self.receipt = "ggds_receipt_" + slug
        self.name = slug

    async def __call__(self, scope, receive, send):
        if (not secure_store or self.name not in cores or scope["method"] not in ("GET", "HEAD", "POST")
                or scope["path"].startswith(self.prefix + "/static/")):
            return await self.forward(scope, receive, send)
        try:
            scratch, path, etag, initial = await run_in_threadpool(blob_state.request_db, secure_store, self.name, seeds[self.name])
            reset = cores[self.name].DB_OVERRIDE.set(path)
            events = []
            async def collect(event):
                events.append(event)
            target = collect if scope["method"] == "POST" else send
            try:
                await self.forward(scope, receive, target)
                if target is collect:
                    if events and events[0].get("status",500) < 500:
                        data = await run_in_threadpool(blob_state.snapshot, path)
                        if data != initial:
                            await run_in_threadpool(secure_store.write, self.name, data, etag)
                    for event in events:
                        await send(event)
            finally:
                cores[self.name].DB_OVERRIDE.reset(reset)
                scratch.cleanup()
        except blob_state.Conflict:
            await page("Please submit again", '<p>A separate test changed the preview database. Go back and retry.</p>', 409)(scope, receive, send)
        except blob_state.StorageError:
            await page("Preview storage is temporarily unavailable", '<p>Nothing has been confirmed. Try again later.</p>', 503)(scope, receive, send)

    async def forward(self, scope, receive, send):
        slug = self.prefix.encode()
        inner_scope = dict(scope)
        inner_scope.update(path=scope["path"][len(self.prefix):], raw_path=scope.get("raw_path", b"")[len(slug):],
                           root_path="", app_root_path="")
        if inner_scope["path"].startswith("/track/"):
            token = Request(scope).cookies.get(self.receipt, "")
            if inner_scope["path"] != "/track/" or not re.fullmatch(r"[A-Za-z0-9_-]{32}", token):
                await page("Receipt unavailable", '<p>Open a receipt in the browser that created it.</p>', 404)(scope, receive, send)
                return
            inner_scope.update(path="/track/" + token, raw_path=("/track/" + token).encode())
        html_start = None
        async def message(event):
            nonlocal html_start
            if event["type"] == "http.response.start":
                headers = []
                for key, value in event["headers"]:
                    if key == b"location" and value.startswith(b"/") and not value.startswith(b"//"):
                        if re.fullmatch(rb"/track/[A-Za-z0-9_-]{32}", value):
                            token = value.removeprefix(b"/track/").decode()
                            jar = Response()
                            jar.set_cookie(self.receipt, token, max_age=TTL, path=self.prefix + "/track/",
                                           secure=not LOCAL, httponly=True, samesite="strict")
                            headers.extend((k, v) for k, v in jar.raw_headers if k == b"set-cookie")
                            value = b"/track/"
                        value = slug + value
                    if key == b"set-cookie":
                        value = re.sub(rb"(;\s*[Pp]ath=)(/staff)(?=;|$)", rb"\g<1>" + slug + rb"\g<2>", value)
                    headers.append((key, value))
                event["headers"] = headers
                if any(k == b"content-type" and v.startswith(b"text/html") for k, v in headers):
                    html_start = event
                    return
            if event["type"] == "http.response.body" and html_start:
                if event.get("more_body"):
                    raise RuntimeError("Preview HTML must not stream")
                body = re.sub(rb'((?:href|action|src)="/)(?!/)', lambda m: m[0][:-1] + slug + b"/", event.get("body", b""))
                nav = b'<p><a href="/">Back to the test hub</a>'
                if slug == b"/reporter":
                    nav += b' &middot; <a href="/reporter/staff/login">Staff sign-in</a>'
                body = body.replace(b'Keep this link private to check its status.', b'Reopen this receipt on the same browser during the test window.').replace(b'Keep this private link to check your application.', b'Reopen this receipt on the same browser.').replace(b'Keep this link private.', b'Reopen this receipt on the same browser.')
                body = body.replace(b'<main id="main">', b'<main id="main">' + nav + b'</p><p class="hint">Private preview. Use fictional information only.</p>', 1)
                html_start["headers"] = [(k, v) for k, v in html_start["headers"] if k != b"content-length"] + [(b"content-length", str(len(body)).encode())]
                await send(html_start)
                event["body"] = body
            await send(event)
        await self.inner(inner_scope, receive, message)

# Do not disclose FastAPI's built-in redirect with an unvalidated host. Register
# only prefixed roots in the hub and then use the pinned apps directly.
for name, module in apps.items():
    app.mount("/" + name, Prefix(name, module.app))
