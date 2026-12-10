# Private synthetic preview hub

A temporary test environment assembled from exact public draft PR heads. It does not modify the source PRs; each application still has its own repository and SQLite file. The hub adds an invite code; Reporter staff require a separate credential and have the reviewer role only. No provider integration, public access, government identity, or notifications. Do not use real data. Free Render sleeps after idle and resets all preview state. On Vercel, the three write-enabled apps use separate, private, bounded SQLite snapshots with conditional writes. A reset or expiry ends the test window. Receipt secrets are scoped HTTP-only cookies, not URL segments in this preview. It is not production hosting.

## Build
```sh
python -m pip install -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
npm run ggds:assets
python preview_hub/build.py
```

Start with one worker using `python -m uvicorn preview_hub.app:app --host 0.0.0.0 --port "$PORT" --no-access-log --no-proxy-headers`. Set separate high-entropy values for `GGDS_PREVIEW_CODE`, `GGDS_PREVIEW_SIGNING`, `GGDS_REVIEWER_PASSWORD` and `APP_RATE_SECRET` in the host's secret environment. The host must provide `RENDER_EXTERNAL_HOSTNAME` and HTTPS. Do not commit or share secrets on GitHub. Set the service to manual deployments on the preview branch only; no production domain. Only for localhost, use `GGDS_PREVIEW_LOCAL=1` and `http://127.0.0.1:8000`.

Run `PREVIEW_URL=<url> python preview_hub/check.py` with the preview and staff values set, plus the dev requirements and Playwright Chromium. This exercises all six entries, 320px mobile, axe checks, throttled visits with a 100 KiB page budget, and actual application journeys. Browser emulation is not equivalent to a real Android device or first request after Render sleeps.

## Vercel fallback

Prepare a minimal source bundle using `python preview_hub/vercel_source.py` after the build. Use the uploaded bundle with the FastAPI preset and a **preview** deployment target, with all four secrets scoped to Preview only, and Vercel Authentication enabled. The runtime refuses to start under Vercel Production. Do not import a repository in a way that automatically creates a Production deployment.

Connect a dedicated **private** Vercel Blob store to Preview only with a sensitive `BLOB_READ_WRITE_TOKEN`. Never use a public store or any production database. Snapshot paths are fixed by app and capped at 512 KiB each. The 14-day initial snapshot lifetime is for this temporary pilot, not a retention policy for production.

## Showcase iteration

Build the hub CSS subset from the pinned GGDS package via `python preview_hub/build.py`. The showcase uses no client JavaScript, fonts, or images. Illustrations label patterns and are not app screenshots. Browser checks open all seven entries at 320, 360, 375, 390, 430, 768, and 1280 CSS pixels and measure cold/warm transfers, first contentful paint, and cumulative layout shift at 320 px, with a 400 ms RTT, 50,000 bytes/s down, 20,000 bytes/s up, and a 4× CPU throttle. Actual Android and iOS testing are separate.

V2 uses the dedicated synthetic blob namespace `ggds-showcase-v2`, leaving the first preview and its data intact. Review, inspect and pin every source change before a preview deploy. The API's default (omit `target`) is Preview. Never supply `target: "preview"` to the connector: it previously produced a production build request that was canceled before it went live. Check for no production alias and Preview scope before sharing.
