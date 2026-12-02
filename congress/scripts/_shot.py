from pathlib import Path

from playwright.sync_api import sync_playwright

web = Path(__file__).resolve().parents[1] / "web" / "deck.html"
out = Path(__file__).resolve().parents[1] / "output" / "preview"
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto(web.as_uri())
    page.wait_for_selector("#stage[data-ready]")
    for index in (32,):
        page.evaluate("(i) => window.renderScene(i)", index)
        page.evaluate("() => window.setProgress(1)")
        box = page.evaluate(
            """() => {
              const card = document.querySelector('.card, .guide, .outro, .title-scene');
              const foot = document.querySelector('.foot');
              const rect = card.getBoundingClientRect();
              const footTop = foot.getBoundingClientRect().top;
              return { bottom: rect.bottom, footTop, overflow: rect.bottom > footTop - 8 };
            }"""
        )
        page.screenshot(path=str(out / f"ui_{index}.png"))
        print(index, box)
    browser.close()
