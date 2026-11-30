#!/usr/bin/env python3
"""
Full 59-slide Playwright visual & overflow QA audit + data sanity table
for 《中国各产业版图分布图谱》 (Intro + 56 Industries + Summary + Outro).
"""
import functools
import http.server
import json
import os
import threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(ROOT, "web")
OUT_DIR = os.path.join(ROOT, "output", "preview_60")
os.makedirs(OUT_DIR, exist_ok=True)


def start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WEB_DIR)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def audit_data_table():
    with open(os.path.join(WEB_DIR, "data", "full_60_data.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"=== DATA SANITY CHECK ({len(data['fields'])} industries) ===")
    for f in data["fields"]:
        k = f["kpis"]
        sc = k["scale_kpi"]
        gl = k["global_kpi"]
        print(f"  {f['index']} {f['name_zh']:<10} | Top1: {k['top_prov_zh']} {k['top_prov_share']:>4.1f}% | CR3: {k['top3_share']:>4.1f}% | {sc['value']}{sc['unit']} | 全球:{gl['value']}{gl['unit']} | {f['pattern_label']}")


def main():
    audit_data_table()
    server, port = start_server()
    base_url = f"http://127.0.0.1:{port}/index.html"
    errors = []
    overflows = []

    # Save representative PNG screenshots across all 8 sectors + intro + summary + outro
    snap_indices = {0, 1, 10, 12, 14, 19, 24, 25, 28, 33, 34, 38, 39, 42, 48, 51, 58, 59, 60, 61, 62}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
            page.on("console", lambda msg: errors.append(f"CONSOLE {msg.type}: {msg.text}") if msg.type == "error" else None)

            page.goto(f"{base_url}?export=1&slide=0&animscale=0.02", wait_until="networkidle")
            page.wait_for_timeout(250)
            total_slides = page.locator("#slide-select option").count()
            print(f"\nDetected {total_slides} slides. Running full overflow audit...")

            for idx in range(total_slides):
                page.goto(f"{base_url}?export=1&slide={idx}&animscale=0.02", wait_until="networkidle")
                page.wait_for_timeout(220)

                ov = page.evaluate("""() => {
                    const issues = [];
                    const sels = ['.field-screen', '.left-col', '.right-col', '.bio-section', '.milestones-box', '.bottom-split', '.pie-section', '.right-bottom-stack', '.beacon-col', '.summary-screen', '.outro-screen'];
                    for (const s of sels) {
                        document.querySelectorAll(s).forEach(el => {
                            if (el.scrollHeight > el.clientHeight + 2) {
                                issues.push(`${s} height overflow: ${el.scrollHeight} > ${el.clientHeight}`);
                            }
                        });
                    }
                    return issues;
                }""")
                if ov:
                    overflows.append((idx, ov))
                    print(f"  [OVERFLOW] Slide {idx:02d}: {ov}")

                if idx in snap_indices:
                    out_png = os.path.join(OUT_DIR, f"slide_{idx:02d}.png")
                    page.screenshot(path=out_png)

            browser.close()
    finally:
        server.shutdown()

    print(f"\n=== FULL {total_slides}-SLIDE QA SUMMARY ===")
    print(f"Total Slides Audited : {total_slides}")
    print(f"JS Console Errors    : {len(errors)}")
    for e in errors[:10]:
        print("  !", e)
    print(f"Container Overflows  : {len(overflows)}")
    for idx, ov in overflows:
        print(f"  ! Slide {idx:02d}: {ov}")


if __name__ == "__main__":
    main()
