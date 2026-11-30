from pathlib import Path
import json
import re

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
OUT = ROOT / "output/学术地图153"
FILES = ["data/atlas_fields.json", "vendor/world-cn-standard.json", "data/atlas_iso.json"]

def package():
    bundles = [json.loads((WEB / f).read_text(encoding="utf-8-sig")) for f in FILES]
    rows = bundles[0]
    assert [f["id"] for f in rows] == [f"{i:03}" for i in range(1,154)]
    assert all(f["countries"] and f["examples"] for f in rows)
    html = (WEB / "atlas.html").read_text(encoding="utf-8-sig")
    payload = json.dumps(bundles, ensure_ascii=False).replace("<", r"\u003c")
    html = html.replace('<script src="./vendor', "<script>window.atlasBundle="+payload+";</script><script src=\"./vendor", 1)
    def inline(match):
        code = (WEB / match[1]).read_text(encoding="utf-8-sig")
        return "<script>" + code.replace("</script",r"<\/script") + "</script>"
    out = WEB / "academic-atlas.html"
    out.write_text(re.sub(r'<script src="\./([^"]+)"></script>', inline, html), encoding="utf-8")
    return out, rows

FRAME = """
main{max-width:none;padding:27px 68px 10px}header{font-size:22px}header b{font-size:29px}header span,.foot,.small{font-size:18px}nav,#case,.paging,.works,.notes summary,#source{display:none}.bar{margin:22px 0 12px}.over{font-size:20px}h1{font-size:58px;margin:4px 0 9px}.layout{grid-template-columns:minmax(0,3.25fr) minmax(300px,1fr);gap:28px}.plate{padding:16px 22px}.plate h2,aside h2{font-size:26px}.plate svg{height:475px}.key{font-size:18px}.row{font-size:20px;padding:6px 0}.list{max-height:none;overflow:visible}.row:nth-child(n+11){display:none}.notes{margin-top:8px;padding-top:10px}.notes h2{font-size:21px;margin:0}.notes p{font-size:17px;line-height:1.4}.foot{margin:10px 0}.info{font-size:18px}details{display:none}
"""

if __name__ == "__main__":
    atlas, rows = package()
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge",headless=True)
        page = browser.new_page(viewport={"width":1920,"height":1080},device_scale_factor=1)
        errors = []
        page.on("pageerror",lambda error: errors.append(str(error)))
        page.goto(atlas.as_uri())
        page.wait_for_selector(".country")
        page.add_style_tag(content=FRAME)
        for f in rows:
            page.evaluate("(id)=>location.hash=id", f["id"])
            page.wait_for_function("(name)=>document.querySelector('h1').textContent===name",arg=f["name"])
            assert page.locator(".country").count()>150
            assert page.locator(".list .row").count()==len(f["countries"])
            assert page.locator("#works li").count()==len(f["examples"])
            page.evaluate("""(id)=>{
                document.querySelector('#info').textContent='领域 '+id+'　·　右栏列出命中篇数前十的国家与地区';
            }""", f["id"])
            assert page.locator("main").bounding_box()["height"] <=1080, f["id"]
            page.screenshot(path=str(OUT / (f["id"]+" "+f["name"]+".png")))
        assert not errors, errors
        browser.close()
    print(len(rows),"frames at",OUT)
