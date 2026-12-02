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
INST_CACHE_PATH = Path(__file__).resolve().parent.parent / "web" / "data" / "cache_60_institutions.json"

_QS_RAW: dict[str, list[dict]] = {}
if BATCH3_PATH.exists():
    _raw_all = json.loads(BATCH3_PATH.read_text(encoding="utf-8"))
    for k, v in _raw_all.items():
        if not k.startswith("_") and isinstance(v, list):
            _QS_RAW[k] = v

_INST_TOP50: dict[str, list[dict]] = {}
if INST_CACHE_PATH.exists():
    _INST_TOP50 = json.loads(INST_CACHE_PATH.read_text(encoding="utf-8"))

# Field weights live in catalog_96 so the 36 new fields and the four new subjects
# stay on the same map as the preserved 60.
FIELD_TO_QS: dict[str, list[tuple[str, float]]] = {
    f["slug"]: [(subj, float(w)) for subj, w in f["qs_subjects"]] for f in FIELDS_96
}
FIELD_TO_QS.update({
    "postmodern-french-theory": [("philosophy", 0.60), ("modern_languages", 0.40)],
    "marxist-critical-philosophy": [("philosophy", 0.65), ("sociology", 0.35)],
    "eco-philosophy-anthropocene": [("philosophy", 0.65), ("english_language_literature", 0.35)],
    "political-economy-inequality": [("economics_econometrics", 0.65), ("politics_international_studies", 0.35)],
    "strategic-peace-studies": [("politics_international_studies", 1.0)],
    "feminism-gender-theory": [("sociology", 0.65), ("english_language_literature", 0.35)],
    "welfare-state-social-policy": [("social_policy_administration", 1.0)],
    "postcolonial-global-south": [("english_language_literature", 0.55), ("history", 0.45)],
    "psychoanalysis-depth-psych": [("psychology", 0.70), ("philosophy", 0.30)],
    "mythology-folklore-oral": [("anthropology", 0.55), ("classics_ancient_history", 0.45)],
    "photography-documentary": [("art_design", 0.65), ("communication_media_studies", 0.35)],
    "game-studies-interactive-art": [("communication_media_studies", 0.55), ("art_design", 0.45)],
})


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


def compute_openalex_inst_shares(slug: str) -> dict[str, float]:
    """Compute normalized country shares (%) from OpenAlex CWTS Core Top-50 institutions (universities + CNRS/Max Planck/etc.)."""
    rows = _INST_TOP50.get(slug, [])
    if not rows:
        return {}
    acc = defaultdict(float)
    for idx, row in enumerate(rows, start=1):
        rank = max(1, int(row.get("rank") or idx))
        cc = str(row.get("cc", "")).upper()
        if cc == "UK":
            cc = "GB"
        if len(cc) == 2:
            acc[cc] += 1.0 / math.sqrt(rank)
    tot = sum(acc.values())
    return {cc: (v / tot) * 100.0 for cc, v in acc.items()} if tot > 0 else {}


NO_QS_BROAD_MISMATCH = {
    "continental-philosophy",
    "postmodern-french-theory",
    "marxist-critical-philosophy",
    "east-asian-philosophy",
    "world-literature",
    "film-theory-cinema",
    "photography-documentary",
    "theatre-dance-performing-arts",
}


def compute_institution_shares(slug: str, hub_shares: dict[str, float] | None = None) -> dict[str, float]:
    """
    100% Pure External Objective Academic Institutions Pillar (Environment — REF Pillar 3):
      - 75% Global Top-50 Universities & Independent Research Institutes (OpenAlex CWTS Core Top-10%, 1/sqrt(r))
      - 25% QS World University Rankings by Subject 2025 Top-30 verified tables (1/sqrt(r))
        (Excluded for non-Anglophone philosophy/literature/arts subfields where broad QS is Anglophone-skewed.)
    Zero subjective hub selection; all institutions attributed strictly to their country of academic production.
    """
    oa_sh = compute_openalex_inst_shares(slug)
    qs_sh = {} if slug in NO_QS_BROAD_MISMATCH else compute_qs_shares(slug)

    parts = []
    if oa_sh:
        parts.append((0.75, oa_sh))
    if qs_sh:
        parts.append((0.25, qs_sh))

    w_sum = sum(w for w, _ in parts) or 1.0
    acc = defaultdict(float)
    for w, sh_map in parts:
        for cc, val in sh_map.items():
            acc[cc] += (w / w_sum) * val
    tot = sum(acc.values())
    return {cc: (v / tot) * 100.0 for cc, v in acc.items()} if tot > 0 else {}
