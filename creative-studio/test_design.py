"""Quality checks for the standalone GGDS Community Labs creative design preview.

The design is deliberately separate from the existing six working app previews.
These checks exercise rendering and interactions; they are not a WCAG audit.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
SITE = (HERE / "index.html").as_uri()

def test_design_preview_mobile_and_desktop():
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        try:
            for width in (320, 375, 390, 430, 768, 1280):
                page = browser.new_page(viewport={"width": width, "height": 850}, reduced_motion="reduce")
                page.goto(SITE, wait_until="domcontentloaded")
                page.get_by_role("heading", name="Good public software should feel this considered.").wait_for()
                overflow = page.evaluate("""() => ({
                    scroll: document.documentElement.scrollWidth,
                    viewport: innerWidth,
                    offenders: [...document.querySelectorAll('*')].map(el => ({
                        selector: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().replace(/\s+/g, '.') : ''),
                        right: Math.round(el.getBoundingClientRect().right),
                        left: Math.round(el.getBoundingClientRect().left),
                        width: Math.round(el.getBoundingClientRect().width)
                    })).filter(x => x.right > innerWidth + 2 || x.left < -2).slice(0,15)
                })""")
                assert overflow["scroll"] <= width + 2, (width, overflow)
                assert page.locator("#studio").count() == 1
                assert page.locator(".project-card").count() == 4
                assert page.locator(".project-feature").count() == 1
                assert page.locator(".agent-feature").count() == 1
                assert page.get_by_role("link", name="Explore the live design").is_visible()
                assert page.locator(".spec-panel:visible").count() == 6
                page.get_by_role("button", name="Messages").click()
                assert page.locator(".spec-panel:visible").count() == 1
                page.get_by_role("button", name="Overview").click()
                assert page.locator(".spec-panel:visible").count() == 6
                page.get_by_label("Interactive state").select_option("error")
                assert page.locator("#spec-field").get_attribute("aria-invalid") == "true"
                assert "Error" in page.locator("#field-hint").inner_text()
                page.get_by_label("Content length").select_option("long")
                assert "every community" in page.locator(".type-xxl").inner_text()
                page.get_by_label("Canvas density").select_option("compact")
                assert "state-compact" in page.locator("#canvas-frame").get_attribute("class")
                page.get_by_role("button", name="Preview a real confirmation dialog").click()
                assert page.get_by_role("dialog").is_visible()
                page.keyboard.press("Escape")
                assert not page.get_by_role("dialog").is_visible()
                page.get_by_role("button", name="Reset").click()
                assert page.get_by_label("Interactive state").input_value() == "default"
                assert page.locator(".spec-panel:visible").count() == 6
                page.close()
        finally:
            browser.close()
