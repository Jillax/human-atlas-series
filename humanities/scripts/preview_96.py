#!/usr/bin/env python3
"""Render preview frames and check the 99-page 96-field deck for overflow."""

from __future__ import annotations

import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parent.parent / "web"
OUT = Path(__file__).resolve().parent.parent / "output" / "preview_96"
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = {
    0: "slide_00.png",
    3: "slide_03.png",
    36: "slide_36.png",
    49: "slide_49.png",
    87: "slide_87.png",
    97: "slide_97.png",
    98: "slide_98.png",
}

OVERFLOW_JS = """() => {
  const stage = document.getElementById('stage');
  const sb = stage.getBoundingClientRect();
  const bad = [];
  const stageOy = stage.scrollHeight - stage.clientHeight;
  const stageOx = stage.scrollWidth - stage.clientWidth;
  if (stageOy > 2 || stageOx > 2) {
    bad.push({ cls: 'STAGE', oy: stageOy, ox: stageOx });
  }
  for (const el of stage.querySelectorAll('*')) {
    if (el.closest && el.closest('svg')) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    const overL = sb.left - r.left;
    const overT = sb.top - r.top;
    const overR = r.right - sb.right;
    const overB = r.bottom - sb.bottom;
    if (overL > 2 || overT > 2 || overR > 2 || overB > 2) {
      const cls = typeof el.className === 'string' ? el.className : el.tagName;
      bad.push({
        cls: String(cls).slice(0, 90),
        overL: Math.round(overL), overT: Math.round(overT),
        overR: Math.round(overR), overB: Math.round(overB)
      });
    }
  }
  return bad.slice(0, 8);
}"""


def main() -> None:
    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(
        *args, directory=str(WEB), **kwargs
    )
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    overflows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for i in range(99):
            page.goto(
                f"http://127.0.0.1:{port}/index.html?export=1&animscale=0.01&slide={i}",
                wait_until="networkidle",
                timeout=60000,
            )
            page.evaluate(
                """() => {
                  for (const a of document.getAnimations()) {
                    try { a.finish(); } catch (e) {}
                  }
                }"""
            )
            report = page.evaluate(OVERFLOW_JS)
            if report:
                overflows.append({"slide": i, "hits": report})
            if i in SHOTS:
                page.locator("#stage").screenshot(path=str(OUT / SHOTS[i]))
            if i % 20 == 0:
                print(f"checked {i}/98", flush=True)
        browser.close()
    httpd.shutdown()

    report_path = OUT / "overflow_report.json"
    report_path.write_text(json.dumps(overflows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"slides_with_overflow={len(overflows)}")
    print(f"shots={sorted(p.name for p in OUT.glob('slide_*.png'))}")
    if overflows:
        for row in overflows[:12]:
            print(row["slide"], row["hits"][0])


if __name__ == "__main__":
    main()
