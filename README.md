# GGDS Component Testing Lab

Inspect the real installed GGDS component catalogue with lightweight browser specimens.

**Status:** work-in-progress first vertical slice; not ready for live production traffic. Independent open-source project; **not affiliated with or endorsed by the Government of Ghana, GGDS maintainers, or any ministry**. No government coat of arms or official institutional masthead is bundled.

## Design-system policy

Use official GGDS packages rather than a competing component library. Version initially pinned to `@ggds/css@0.5.0`. The project must distinguish its own application bugs from upstream GGDS issues. Do not use or redistribute Nana's private code.

## Performance policy

- Cold first-use lightweight routes target **≤100 KiB** transferred; interactive routes **≤150 KiB**; compressed initial JavaScript **≤40 KiB**. Measure real network loads in PRs.
- Initial routes are HTML-first with no required client JS, and heavy future features must load on demand.
- Real 3G trace, low-end phone testing, accessibility testing, security review and functional verification are release requirements.
- See `docs/performance.md` and `.github/workflows/ci.yml`.

## Roadmap / scope

Current slice does not claim full product maturity. The next tasks include authentication/permissions where appropriate, rate limiting, retention/privacy policy, reliable hosting, testing on real low-end Android phones, and monitoring.

## Run locally

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
# Required to load the genuine GGDS CSS (internet/npm access required):
npm install --ignore-scripts --no-audit --no-fund
npm run ggds:assets
uvicorn app:app --reload --port 8000
```

Open http://127.0.0.1:8000 . For local checks:

```bash
pytest -q
PYTHONPATH=. python tools/perf_budget.py
```

`ggds.min.css` is generated from the official npm package and intentionally not checked in. Without it the HTML still works, but the design system has **not** been visually verified. Real cold-cache network measurements are pending.

Never deploy the current slice as a public live service without authenticating administrators, implementing abuse/rate-limit protection, privacy controls, secure hosting, independent security review, accessibility checks and real device testing.

## Current capability

The app exposes verified examples of the official Button, Field, Card and Table classes. After npm installation it loads the **actual installed** `@ggds/css` component manifest instead of making up a component catalogue.

A full inventory UI, screenshot diffing, axe/Playwright coverage, keyboard workflows and source-to-documentation consistency checks are the next independently executable tasks.

### Official GGDS subsetting

The asset build runs the actual upstream `ggds-css-subset` tool on `app.py` and `core.py`, generating only the GGDS CSS components used. No custom component library is shipped. `static/ggds.min.css` is a generated, ignored file.

## Visual Studio

Start with the server-rendered gallery at `/`. Each visual specimen has a detail
view and inspectable example HTML; entries marked reference-only are present in
the official manifest but do not imply tested support in this gallery. Open
`/studio/` for the client workspace. You can switch between official variants
and synthetic patterns, change text and accent, preview container widths, and
inspect or copy HTML. The accent palette is scoped to the sample and does not
imply affiliation with an agency.

Configurations save only to the current browser after an explicit action. Use
synthetic text: there is no cross-device sync, account store, publishing flow,
or real form submission. The existing private preview host applies its own login
before serving the gallery or Studio; the standalone public-source app is a lab
with no personal accounts. The width selector is a responsive container target,
not an emulation of another browser; narrow hosts cap the width.

Asset provenance: pinned `@ggds/css@0.5.0` and its token dependency are used to
generate the CSS subset. Four unchanged SVGs come from `@ggds/icons@0.5.0`;
two scoped institution accent values come from `@ggds/themes@0.5.0`. Upstream
Apache-2.0 notices for redistributed assets are in `docs/licenses/`.

After installing dev requirements and running `npm ci && npm run ggds:assets`,
run `pytest -q`, then `python -m playwright install chromium` and
`python tools/check_studio.py`. This checks labelling, all layout widths from
320 to 1280, bounded text rendering, sample controls, keyboard dialog, copy,
settings save/restore and measured cold and warm slow-3G. Automated axe smoke
and the computed text sample are not a WCAG compliance audit. Manual low-end
Android, Mobile Safari, screen-reader announcements, zoom and forced colours
remain separate checks.
