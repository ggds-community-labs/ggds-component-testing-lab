"""Private preview URL and six product journey checks at 320px and under simulated 3G."""
import csv
import io
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

URL = os.environ["PREVIEW_URL"].rstrip("/")
CODE = os.environ["GGDS_PREVIEW_CODE"]
PASSWORD = os.environ["GGDS_REVIEWER_PASSWORD"]
AXE = Path("node_modules/axe-core/axe.min.js").resolve()
ROUTES = ["reporter", "scholarships", "data", "volunteer", "components", "skill"]
results = {}
with sync_playwright() as p:
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    browser = p.chromium.launch(**options)
    ctx = browser.new_context(viewport={"width":320,"height":720}, is_mobile=True, has_touch=True,
                             accept_downloads=True, device_scale_factor=2)
    tab = ctx.new_page()
    tab.add_init_script("""
      window.__ggdsCls = 0;
      new PerformanceObserver(list => {
        for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.__ggdsCls += entry.value;
      }).observe({type: 'layout-shift', buffered: true});
    """)
    for path in ["/", "/skill/", "/reporter/staff/login", "/reporter/static/app.css",
                 "/scholarships/apply/1", "/data/data/1/export.csv", "/volunteer/join/1", "/components/specimen/button", "/components/studio/", "/components/static/studio.js"]:
        r = ctx.request.get(URL + path, max_redirects=0)
        assert (r.status, r.headers.get("location")) == (303, "/access/"), path
    tab.goto(URL)
    tab.get_by_label("Preview code").fill(CODE)
    tab.get_by_role("button", name="Open the test hub").click()
    tab.get_by_role("heading", name="GGDS Community Labs").wait_for()
    cookie = next(c for c in ctx.cookies() if c["name"].endswith(("ggds_local","ggds-preview")))
    assert cookie["httpOnly"] and cookie["sameSite"] == "Strict"
    assert cookie["secure"] == URL.startswith("https:")
    cdp = ctx.new_cdp_session(tab)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline":False, "latency":400,
        "downloadThroughput": 50000, "uploadThroughput": 20000, "connectionType":"cellular3g"})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate":4})
    for slug in [""] + ROUTES:
        for cache in ["cold", "warm"]:
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": cache == "cold"})
            response = tab.goto(f"{URL}/{slug+'/' if slug else ''}", wait_until="load")
            assert response.status == 200
            heading = tab.locator("h1").inner_text()
            assert not tab.evaluate("document.documentElement.scrollWidth > innerWidth"), slug
            tab.wait_for_function("performance.getEntriesByName('first-contentful-paint').length > 0")
            metrics = tab.evaluate("""() => {
                const nav=performance.getEntriesByType('navigation')[0], entries=performance.getEntriesByType('resource');
                return {kib:Math.round((nav.transferSize+entries.reduce((n,e)=>n+e.transferSize,0))/102.4)/10,
                        js_kib: entries.filter(e=>e.initiatorType==='script').reduce((n,e)=>n+e.transferSize,0)/1024,
                        fcp_ms:Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime||0),
                        cls:Math.round((window.__ggdsCls||0)*1000)/1000}
            }""")
            assert 0 < metrics["kib"] <= 100 and metrics["js_kib"] <= 40, (slug, metrics)
            assert 0 < metrics["fcp_ms"] <= 3000 and metrics["cls"] <= 0.1, (slug, metrics)
            results.setdefault(slug or "hub", {"h1": heading})[cache] = metrics
        # CDP's Playwright evaluation does not add an HTTP script request or alter the measured entries.
        tab.evaluate(AXE.read_text())
        violations = tab.evaluate("async () => (await axe.run({runOnly:['wcag2a','wcag2aa','wcag21aa']})).violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>[n.target,n.failureSummary])}))")
        assert not violations, (slug, violations)
    cdp.send("Network.emulateNetworkConditions", {"offline":False, "latency":0,
        "downloadThroughput":-1, "uploadThroughput":-1})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate":1})
    responsive = {}
    for width in [320, 360, 375, 390, 430, 768, 1280]:
        tab.set_viewport_size({"width":width,"height":800})
        for route in [""] + ROUTES:
            tab.goto(f"{URL}/{route+'/' if route else ''}")
            assert not tab.evaluate("document.documentElement.scrollWidth > innerWidth"), (width, route)
        responsive[width] = 7
    tab.set_viewport_size({"width":390,"height":844})
    output = os.environ.get("GGDS_SCREENSHOTS")
    if output:
        folder = Path(output)
        folder.mkdir(parents=True, exist_ok=True)
        for width in [390, 1280]:
            tab.set_viewport_size({"width":width,"height":850})
            tab.goto(URL + "/")
            tab.screenshot(path=folder/f"ggds-hub-{width}.png", full_page=True)
        tab.set_viewport_size({"width":390,"height":844})
    print("Responsive route checks:", responsive)
    tab.goto(URL + "/reporter/")
    tab.get_by_label("Issue type", exact=True).select_option("Road")
    tab.get_by_label("Short title").fill("Fictional QA report")
    tab.get_by_label("What happened?").fill("A fictional street fixture shows a sample fault.")
    tab.get_by_label("Location or landmark").fill("Demo North")
    tab.get_by_role("button", name="Send report for review").click()
    tab.get_by_role("heading", name="Report received").wait_for()
    receipt = tab.url
    assert urlsplit(receipt).path == "/reporter/track/"
    assert ctx.request.get(URL + "/reporter/staff/reports").status == 401
    tab.goto(URL + "/reporter/staff/login")
    tab.get_by_label("Username").fill("preview-reviewer")
    tab.get_by_label("Password").fill(PASSWORD)
    tab.get_by_role("button", name="Sign in", exact=True).click()
    tab.get_by_role("heading", name="Review community reports").wait_for()
    assert tab.goto(URL + "/reporter/staff/audit").status == 403
    tab.goto(URL + "/reporter/staff/reports")
    tab.get_by_role("link", name="Fictional QA report", exact=True).first.click()
    tab.get_by_label("Decision", exact=True).select_option("verified")
    tab.get_by_label("Review reason (staff only)").fill("Verified synthetic test fixtures only.")
    tab.get_by_role("button", name="Record decision").click()
    tab.get_by_text("pending to verified", exact=False).wait_for()
    tab.goto(receipt)
    assert "Status: verified" in tab.locator("main").inner_text()
    assert ctx.request.post(URL + "/reporter/report", form={"title":"test"}, headers={"Origin":"https://outside.invalid"}).status == 403
    for app, link, label, description, button, heading in [
        ("scholarships","Apply","Applicant reference name","Why are you applying?","Send application","Application received"),
        ("volunteer","Volunteer","Your reference name","How can you help?","Register interest","Registration received"),
    ]:
        tab.goto(f"{URL}/{app}/")
        if app == "scholarships":
            tab.get_by_role("link", name="Practice STEM Bursary", exact=True).click()
        else:
            tab.get_by_role("link", name="Practice Reading Club", exact=True).click()
        tab.get_by_role("link",name=link,exact=True).click()
        tab.get_by_label(label).fill("Test Alias")
        tab.get_by_label(description).fill("A fictional QA submission. No real details are included.")
        if app == "scholarships":
            tab.get_by_role("button", name="Preview application", exact=True).click()
            tab.get_by_role("heading", name="Review your application").wait_for()
        tab.get_by_role("button",name=button).click()
        tab.get_by_role("heading", name=heading).wait_for()
    tab.goto(URL + "/data/")
    tab.get_by_role("link", name="Fictional district readings").click()
    tab.get_by_label("Search this dataset").fill("Demo North")
    tab.get_by_role("button", name="Search").click()
    assert "2 matching records" in tab.locator("main").inner_text()
    assert not tab.get_by_role("cell", name="Demo South").count()
    with tab.expect_download() as download:
        tab.get_by_role("link",name="Download matching records as CSV").click()
    exported = list(csv.DictReader(io.StringIO(download.value.path().read_text(encoding="utf-8-sig"))))
    assert len(exported) == 2 and all(row["district"] == "Demo North" for row in exported)
    tab.goto(URL + "/data/data/1")
    tab.get_by_role("link", name="Chart record counts").click()
    tab.get_by_text("Chart values", exact=True).wait_for()
    tab.goto(URL + "/components/")
    assert "Official GGDS package not installed" not in tab.locator("main").inner_text()
    tab.get_by_role("link", name="Button", exact=True).click()
    tab.get_by_role("heading", name="Button specimen").wait_for()
    studio_link = tab.get_by_role("link", name="Open Visual Studio", exact=True)
    studio_link.click()
    tab.get_by_role("heading", name="Visual Studio", exact=True).wait_for()
    tab.get_by_label("Sample text").fill("Check this saved sample")
    tab.get_by_role("button", name="Check this saved sample", exact=True).wait_for()
    tab.get_by_label("Canvas target").select_option("tablet")
    assert tab.locator("#preview-canvas").get_attribute("data-viewport") == "tablet"
    tab.get_by_role("button", name="Save on this browser").click()
    tab.reload()
    assert tab.get_by_label("Sample text").input_value() == "Check this saved sample"
    tab.get_by_label("Example").select_option(label="Application form")
    tab.get_by_role("button", name="Check sample form").wait_for()
    tab.get_by_role("button", name="Check sample form").click()
    assert not tab.locator("#award-alias").evaluate("el => el.validity.valid")
    tab.goto(URL + "/skill/")
    src = tab.get_by_role("link", name="Open the pinned source and README").get_attribute("href")
    assert urlsplit(src).netloc == "github.com" and "/ggds-ai-agent-skill/tree/" in src
    # Pinned public source reachability is already verified by build.py.
    tab.goto(URL)
    tab.get_by_role("button", name="Sign out").click()
    tab.get_by_role("heading", name="Enter your preview code").wait_for()
    assert ctx.request.get(URL + "/reporter/", max_redirects=0).status == 303
    print(json.dumps(results, indent=2))
    print("Verified: private access, cookies, six destinations, issue moderation, two receipt flows, CSV, specimen, docs, and sign-out.")
