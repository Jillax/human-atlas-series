"""Check the rendered ranking of every field at the video viewport size."""
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontier_release_data import ROOT, load_release
from rank_frontier_release import OUT
from history_university_inputs import OUT as HISTORY_OUT


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def main():
    web = ROOT / "web"
    dataset = json.loads((web/"data"/"full_60_data.json").read_bytes())["fields"]
    ranking = load_release(dataset)
    screenshots = {1:"数学", 17:"芯片设计", 19:"先进封装", 29:"航空发动机", 38:"高速铁路"}
    output = HISTORY_OUT if any(f.get("periods") for f in ranking.values()) else OUT
    preview = output / "上屏预览"
    preview.mkdir(exist_ok=True)
    handler = functools.partial(QuietHandler, directory=str(web))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        address = f"http://127.0.0.1:{server.server_port}/"
        try:
            all_overflow = []
            region_count = 0
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page(viewport={"width":1920, "height":1080}, device_scale_factor=1)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(address + "?export=1&slide=1&animscale=0.4")
                page.wait_for_selector(".beacon-row")
                for index, field in enumerate(dataset, 1):
                    # Drive the same slide selector as the interactive preview.
                    if index != 1:
                        page.locator("#slide-select").select_option(str(index), force=True)
                    assert page.locator(".beacon-rank-hint").first.inner_text() == field["science_ranking"]["hint"]
                    box = page.locator(".beacon-row").all()[:8]
                    assert len(box) == 8
                    observed = page.locator(".beacon-row").evaluate_all("""rows => rows.slice(0, 8).map(row => {
                      const name = row.querySelector(".beacon-name");
                      const cc = row.querySelector(".beacon-cc");
                      return {rank: row.querySelector(".beacon-idx").textContent.trim(),
                              name: name.textContent.trim(), overflow: name.scrollWidth > name.clientWidth,
                              region: cc?.textContent.trim(), title: cc?.title,
                              flags: cc?.querySelectorAll("img").length};
                    })""")
                    for real, expected in zip(observed, ranking[field["slug"]]["top8"]):
                        assert real["rank"] == str(expected["rank"])
                        label = " ".join((expected["en"], expected["zh"]))
                        assert real["name"] == label, (index, real["name"], label)
                        if expected["country"] == "TW":
                            assert real["title"] == "中国台湾" and real["region"] == "中台" and not real["flags"]
                            region_count += 1
                        if expected["country"] == "HR":
                            assert real["region"] == "克罗地亚" and real["flags"] == 1, real
                        if real["overflow"]:
                            all_overflow.append([index, real["name"]])
                    regional_rows = [(i, row) for i, row in enumerate(ranking[field["slug"]]["top8"])
                                     if row["country"] in ("HK", "MO")]
                    for i, expected in regional_rows:
                        assert observed[i]["region"] == "中", expected
                        flag = page.locator(".beacon-row").nth(i).locator(".beacon-cc img")
                        assert flag.count() == 1 and flag.get_attribute("src").endswith("/cn.svg"), expected
                    if index in screenshots:
                        expected_shares = [f"{item['share']:.1f}%" for item in field["top5"]]
                        if field.get("others", {}).get("share", 0) > 0:
                            expected_shares.append(f'{field["others"]["share"]:.1f}%')
                        page.wait_for_function(
                            """expected => {
                              const legend = [...document.querySelectorAll("#pie-legend .pie-pct")];
                              return legend.length === expected.length && legend.every(
                                (cell, i) => cell.textContent === expected[i]);
                            }""", arg=expected_shares,
                        )
                        page.screenshot(path=str(preview / f"{index:02d}_{screenshots[index]}.png"),
                                        animations="disabled")
                browser.close()
            visual = {"pages":len(dataset),"seats":8*len(dataset),"taiwan_badges":region_count,
                      "javascript_errors":list(dict.fromkeys(errors)),"overflow":all_overflow}
            (output/"高校定榜_网页验收.json").write_text(json.dumps(visual, ensure_ascii=False, indent=2),encoding="utf8")
            assert not errors, errors
            assert not all_overflow, all_overflow
            print(json.dumps(visual,ensure_ascii=False))
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()

