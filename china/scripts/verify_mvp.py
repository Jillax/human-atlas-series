#!/usr/bin/env python3
"""
Automated Playwright visual & overflow audit for China Industry Atlas MVP.
Starts a local static server, renders all slides at 1920x1080 (?export=1),
checks for JS console errors and container overflows, and saves PNG snapshots.
"""
import functools
import http.server
import os
import threading
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(ROOT, "web")
OUT_DIR = os.path.join(ROOT, "output", "mvp_preview")
os.makedirs(OUT_DIR, exist_ok=True)


def start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WEB_DIR)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def main():
    server, port = start_server()
    base_url = f"http://127.0.0.1:{port}/index.html"
    errors = []
    overflows = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
            page.on("console", lambda msg: errors.append(f"CONSOLE {msg.type}: {msg.text}") if msg.type == "error" else None)

            # Check total slides count on slide 0
            page.goto(f"{base_url}?export=1&slide=0&animscale=0.05", wait_until="networkidle")
            page.wait_for_timeout(400)
            total_slides = page.locator("#slide-select option").count()
            print(f"Detected {total_slides} slides.")

            for idx in range(total_slides):
                page.goto(f"{base_url}?export=1&slide={idx}&animscale=0.05", wait_until="networkidle")
                page.wait_for_timeout(450)

                # Check overflows on key containers
                ov = page.evaluate("""() => {
                    const issues = [];
                    const sels = ['.field-screen', '.left-col', '.right-col', '.bio-section', '.milestones-box', '.bottom-split', '.pie-section', '.right-bottom-stack', '.beacon-col', '.summary-screen', '.outro-screen'];
                    for (const s of sels) {
                        document.querySelectorAll(s).forEach(el => {
                            if (el.scrollHeight > el.clientHeight + 2) {
                                issues.push(`${s} height overflow: scroll=${el.scrollHeight} > client=${el.clientHeight}`);
                            }
                        });
                    }
                    return issues;
                }""")
                if ov:
                    overflows.append((idx, ov))

                out_png = os.path.join(OUT_DIR, f"slide_{idx:02d}.png")
                page.screenshot(path=out_png)
                print(f"  [OK] Slide {idx:02d} -> {os.path.basename(out_png)}" + (f" | OVERFLOW: {ov}" if ov else ""))

            browser.close()
    finally:
        server.shutdown()

    print("\n=== AUDIT SUMMARY ===")
    print(f"JS Errors : {len(errors)}")
    for e in errors:
        print("  !", e)
    print(f"Overflows : {len(overflows)}")
    for idx, ov in overflows:
        print(f"  ! Slide {idx:02d}: {ov}")


if __name__ == "__main__":
    main()
