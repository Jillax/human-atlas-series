"""Prepare a compact, version-pinned ROR identity file for historical bylines."""
from hashlib import md5
from io import BytesIO
from zipfile import ZipFile
import json

import requests

from history_university_inputs import OUT, save

URL = "https://zenodo.org/api/records/24378467/files/v2.16-2026-11-19-ror-data.zip/content"
CHECKSUM = "0769f596ca9e8ebf87224a1ad93a7722"


def main():
    path = OUT / "ror_v2.16.json"
    if path.exists():
        return
    result = requests.get(URL,timeout=(15,180))
    result.raise_for_status()
    if md5(result.content).hexdigest() != CHECKSUM:
        raise ValueError("ROR release checksum mismatch")
    with ZipFile(BytesIO(result.content)) as archive:
        source = next(f for f in archive.namelist() if f.endswith(".json"))
        records = json.loads(archive.read(source))
    schools = {}
    for record in records:
        if "education" not in {s.lower() for s in record["types"]}:
            continue
        names = record["names"]
        def label(lang):
            return next((n["value"] for n in names if n["lang"]==lang and "label" in n["types"]), "")
        display = next(n["value"] for n in names if "ror_display" in n["types"])
        countries = {loc["geonames_details"]["country_code"] for loc in record["locations"]}
        if len(countries)!=1:
            continue
        schools[record["id"]] = {"name":label("en") or display,"display":display,"zh":label("zh"),
                "cc":countries.pop(),"acronyms":[n["value"] for n in names if "acronym" in n["types"]],
                "successors":[r["id"] for r in record["relationships"] if r["type"]=="successor"],
                "status":record["status"]}
    save(path,schools)
    print(len(schools),"educational organizations")


if __name__ == "__main__":
    main()
