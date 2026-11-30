#!/usr/bin/env python3
"""
QS World University Rankings by Subject 2025 — Official Top 30 University Seat Distributions.

Reads verified university-level tables from external_batch3_qs_top30.json.
Field-to-subject weights come from catalog_96.py (the 60 legacy mappings plus the
four subjects added for the 96-field increment: classics_ancient_history, marketing,
development_studies, library_information_management).

Each ranked university at its official rank r (including ties) receives:
    w(r) = 1.0 / sqrt(r)
Country scores are summed and normalized to 100.0%.
"""

from collections import defaultdict
import json
import math
from pathlib import Path

from catalog_96 import FIELDS_H as FIELDS_96

BATCH3_PATH = Path(__file__).resolve().parent / "external_batch3_qs_top30.json"

_QS_RAW: dict[str, list[dict]] = {}
if BATCH3_PATH.exists():
    _raw_all = json.loads(BATCH3_PATH.read_text(encoding="utf-8"))
    for k, v in _raw_all.items():
        if not k.startswith("_") and isinstance(v, list):
            _QS_RAW[k] = v

# Field weights live in catalog_96 so the 36 new fields and the four new subjects
# stay on the same map as the preserved 60.
FIELD_TO_QS: dict[str, list[tuple[str, float]]] = {
    f["slug"]: [(subj, float(w)) for subj, w in f["qs_subjects"]] for f in FIELDS_96
}


def compute_qs_shares(slug: str) -> dict[str, float]:
    """Compute normalized country shares (%) from verified QS 2025 university-level Top 30 tables."""
    specs = FIELD_TO_QS.get(slug, [("sociology", 1.0)])
    acc = defaultdict(float)
    for subj, w_subj in specs:
        rows = _QS_RAW.get(subj, [])
        if not rows:
            continue
        sub_acc = defaultdict(float)
        for idx, row in enumerate(rows, start=1):
            rank = max(1, int(row.get("rank") or idx))
            cc = str(row.get("cc", "")).upper()
            if cc == "UK":
                cc = "GB"
            if len(cc) == 2:
                sub_acc[cc] += 1.0 / math.sqrt(rank)
        tot = sum(sub_acc.values())
        if tot > 0:
            for cc, val in sub_acc.items():
                acc[cc] += w_subj * (val / tot) * 100.0
    total = sum(acc.values())
    return {cc: (v / total) * 100.0 for cc, v in acc.items()} if total > 0 else {}
