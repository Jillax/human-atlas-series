"""Freeze dated OpenAlex institution groups for the historical university ranking."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from threading import local
import time

import requests

ROOT = Path(__file__).resolve().parents[1]
FRONTIER = ROOT / "output/frontier_ranking_72"
OUT = ROOT / "output/university_history"
CUTOFF = "2026-12-02"
PERIODS = [("1950-01-01","1979-12-31"), ("1980-01-01","1999-12-31"),
           ("2000-01-01","2019-12-31"), ("2020-01-01",CUTOFF)]
BASE = "type:article|conference-paper,is_retracted:false,primary_location.source.type:journal|conference"
SPLIT = {
    "hydrogen": [
        ("氢能","primary_topic.id:T10811",'"hydrogen energy" OR "hydrogen production" OR "hydrogen storage" OR "water electrolysis" OR "water splitting"'),
        ("地热能","primary_topic.id:T11225",'"geothermal energy" OR "geothermal reservoir" OR "geothermal power" OR "enhanced geothermal systems"'),
        ("长时储能","primary_topic.id:T11690",'"long duration energy storage" OR "vanadium redox flow battery" OR "pumped hydro storage" OR "compressed air energy storage"')],
    "polar-water": [
        ("极地与冰冻圈","primary_topic.id:T10644",'"polar science" OR "Arctic" OR "Antarctic" OR "cryosphere"'),
        ("水资源工程","primary_topic.id:T10969|T13375",'"water resources" OR "water management"')],
    "livestock-aquaculture": [
        ("畜牧育种","primary_topic.id:T12929",'"animal breeding" OR "livestock breeding" OR "dairy cattle" OR "poultry breeding"'),
        ("水产养殖","primary_topic.id:T10450|T10506",'"aquaculture" OR "fish farming" OR "mariculture"')],
    "packaging-power-semi": [
        ("半导体封装","primary_topic.id:T10460",'"semiconductor packaging" OR "electronic packaging" OR "flip chip" OR "chiplet" OR "wafer level packaging"'),
        ("功率半导体","primary_topic.id:T10361",'"power semiconductor" OR "power MOSFET" OR "power electronic device" OR "insulated gate bipolar transistor" OR "power diode"')],
}
THREAD = local()


def read(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    temp.replace(path)


def api(route, params):
    if not hasattr(THREAD, "session"):
        THREAD.session = requests.Session()
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        params = {**params, "api_key": key}
    for attempt in range(5):
        try:
            result = THREAD.session.get("https://api.openalex.org/" + route, params=params, timeout=(12,45))
        except requests.RequestException:
            if attempt == 4:
                raise RuntimeError("OpenAlex network failure") from None
            time.sleep(2**attempt)
            continue
        if result.ok:
            return result.json()
        if result.status_code == 429 and result.headers.get("X-RateLimit-Remaining") == "0":
            raise RuntimeError("OpenAlex daily allowance exhausted")
        if result.status_code not in (429, 500, 502, 503, 504):
            raise RuntimeError(f"OpenAlex HTTP {result.status_code}: {result.text[:220]}")
        time.sleep(max(2**attempt, int(result.headers.get("Retry-After") or 0)))
    raise RuntimeError("OpenAlex retry limit reached")


def scopes():
    configs = read(FRONTIER / "collection_config.json")
    topics = read(FRONTIER / "topic_broad/collection_config.json")
    out = {}
    for slug, config in configs.items():
        topic = topics[slug]
        if "topics" in topic:
            cluster = "primary_topic.id:" + "|".join(topic["topics"])
        else:
            cluster = "primary_topic." + topic["topic_level"] + ".id:" + topic["topic_value"]
        if slug == "mathematics":
            # Mathematics as a whole includes analysis, probability and applied mathematics.
            cluster = "primary_topic.field.id:26"
        query = config["query"]
        if slug == "aero-engines":
            query = ('"gas turbine" OR "aircraft engine" OR "aero engine" OR "jet engine" OR "turbofan" '
                     'OR "turbojet" OR "aircraft propulsion" OR "turbine blade cooling" OR "aircraft gas turbine"')
        out[slug] = SPLIT.get(slug, [(config["name"],cluster,query)])
    return out


def specifications():
    for slug, branches in scopes().items():
        for branch, (_, topic, query) in enumerate(branches):
            for era, (start, end) in enumerate(PERIODS):
                common = f"from_publication_date:{start},to_publication_date:{end},{BASE},"
                for metric, condition in (("topic",topic), ("impact",topic + ",citation_normalized_percentile.is_in_top_10_percent:true"),
                                          ("title","title.search:" + query)):
                    path = OUT / "groups" / slug / f"{branch}_{era}_{metric}.json"
                    yield path, common + condition


def fetch(path, scope):
    if path.exists() and read(path)["filter"] == scope:
        return
    reply = api("works", {"filter":scope, "group_by":"authorships.institutions.id","per_page":200})
    groups = reply["group_by"]
    if len({g["key"] for g in groups}) != len(groups):
        raise ValueError("Duplicate institution group")
    save(path, {"filter":scope, "fetched":datetime.now(timezone.utc).isoformat(),
                "population":reply["meta"]["count"], "groups":groups})


def main():
    jobs = list(specifications())
    errors = Counter()
    with ThreadPoolExecutor(7) as pool:
        tickets = {pool.submit(fetch, path, scope): path for path, scope in jobs}
        for i, ticket in enumerate(as_completed(tickets),1):
            try:
                ticket.result()
            except Exception as exc:
                errors[str(exc)] += 1
                if sum(errors.values()) < 4:
                    print(tickets[ticket],exc,flush=True)
            if i % 100 == 0:
                print(i,"/",len(jobs),dict(errors),flush=True)
    if errors:
        raise SystemExit(str(errors))
    print("Complete",len(jobs))


if __name__ == "__main__":
    main()
