"""Retrieve bibliographic baselines for fields with a documented scope mismatch."""
import json
from pathlib import Path
import time
from fetch_openalex_review import get, CACHE

BASELINES = {
    "cloud-computing": ("1995-2015", '"cloud computing" OR "grid computing" OR "data center" OR "data centre"'),
    "telecom-5g": ("1990-2015", '"wireless communication" OR "mobile communication" OR "cellular network" OR "wireless network"'),
    "semiconductors": ("1980-2015", '"integrated circuit" OR "CMOS circuit" OR "analog CMOS" OR "VLSI circuit" OR "chip design"'),
    "rf-radar": ("1980-2015", '"radar signal processing" OR "phased array radar" OR "microwave circuit" OR "radio frequency circuit" OR "synthetic aperture radar"'),
    "rare-earths": ("1995-2025", '"rare earth" AND (extraction OR separation OR leaching OR flotation OR recovery OR recycling OR metallurgy OR hydrometallurgy)'),
}

def main():
    output = CACHE/"focused_baselines"
    output.mkdir(exist_ok=True)
    for slug,(years,query) in BASELINES.items():
        path = output/(slug+".json")
        if path.exists():
            continue
        filters = f"publication_year:{years},is_retracted:false,type:article,title.search:{query}"
        if slug != "rare-earths":
            filters += ",citation_normalized_percentile.is_in_top_10_percent:true"
        response = get("works",{"filter":filters,"group_by":"authorships.institutions.id","per_page":100})
        result = response.json()
        path.write_text(json.dumps(dict(url=response.url,years=years,query=query,count=result["meta"]["count"],
               groups=result["group_by"]),ensure_ascii=False),"utf8")
        time.sleep(.2)

if __name__=="__main__":
    main()
