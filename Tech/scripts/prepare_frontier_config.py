"""Apply reviewed venue identities to the 72-field collection configuration."""
import json
from pathlib import Path

from fields_catalog_v5 import FIELDS_V5
from fields_catalog_60 import FIELDS_60, V
from discover_frontier_scope import OUT, SCRIPTS

MAIN = {
    "ai-ml":"S4363606243 S4306419644 S4306419637",
    "cv-graphics":"S4210176548 S4363607764 S7407086393 S7407088278",
    "software-systems":"S4306420647 S7407089168 S4306420989",
    "cloud-computing":"S4306420602 S7407088165 S4393918219",
    "industrial-software":"S4210231368 S4306419226 S4210177401",
    "hpc":"S4363608557 S4306419857 S4210174069",
    "cybersecurity":"S4210233669 S4393917527 S4306421123",
    "robotics":"S4210217939 S4393918188 S4306420803",
}

def main():
    specs = json.loads((OUT/"initial_config.json").read_bytes())
    refs = json.loads((SCRIPTS/"resolved_venues.json").read_bytes())
    verified = {r["id"]:r["name"] for r in refs.values() if r and r.get("id")}
    packs = {f["slug"]:f["venue_pack"] for f in FIELDS_60}
    pilots = json.loads((SCRIPTS/"frontier_ranking_pilots.json").read_bytes())
    for f in FIELDS_V5:
        slug = f["slug"]
        cfg = specs[slug]
        if slug in ("aero-engines","high-speed-rail"):
            cfg.pop("search_attribute",None)
            cfg.update(pilots[slug])
            continue
        if slug in MAIN:
            cfg["venues"] = {i:cfg["venues"][i] for i in MAIN[slug].split()}
            continue
        ids = {i for k in f["cache_slugs"] if k in packs for i in V[packs[k]]}
        cfg["venues"].update({i:verified[i] for i in sorted(ids) if i in verified})
        cfg["venues"].update({"S137773608":"Nature","S3880285":"Science"})
        if slug == "nuclear-fusion":
            cfg["venues"].update(pilots[slug]["venues"])
    (OUT/"collection_config.json").write_text(json.dumps(specs,ensure_ascii=False,indent=2),encoding="utf8")

if __name__=="__main__":
    main()
