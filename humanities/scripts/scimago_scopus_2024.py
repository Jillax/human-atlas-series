#!/usr/bin/env python3
"""
SCImago Journal & Country Rank (Elsevier Scopus 1996-2024) — 20 HSS Subject Categories.
Reads verified official tables from:
    humanities/scripts/external_batch5a_scimago.json

Combines 65% total citations + 35% citable documents to provide an independent commercial
bibliometric track (Scopus) that cross-validates OpenAlex in Pillar 1 (Academic Outputs).
"""

from collections import defaultdict
import json
from pathlib import Path

BATCH5A_PATH = Path(__file__).resolve().parent / "external_batch5a_scimago.json"

_SCIMAGO_RAW: dict[str, list[dict]] = {}
if BATCH5A_PATH.exists():
    _raw_all = json.loads(BATCH5A_PATH.read_text(encoding="utf-8"))
    for k, v in _raw_all.items():
        if not k.startswith("_") and isinstance(v, dict) and isinstance(v.get("top15"), list):
            _SCIMAGO_RAW[k] = v["top15"]

# Map humanities & social science slugs to 1-2 SCImago official subject categories
FIELD_TO_SCIMAGO: dict[str, list[tuple[str, float]]] = {
    "analytic-philosophy": [("philosophy", 1.0)],
    "continental-philosophy": [("philosophy", 1.0)],
    "ethics-bioethics": [("philosophy", 0.75), ("law", 0.25)],
    "political-philosophy": [("philosophy", 0.55), ("political_science_ir", 0.45)],
    "philosophy-of-science": [("philosophy", 0.75), ("history", 0.25)],
    "philosophy-of-mind-ai": [("philosophy", 0.65), ("psychology", 0.35)],
    "east-asian-philosophy": [("philosophy", 0.65), ("religious_studies", 0.35)],
    "modern-archaeology": [("archeology", 1.0)],
    "global-history": [("history", 1.0)],
    "economic-history": [("history", 0.55), ("economics_econometrics", 0.45)],
    "social-microhistory": [("history", 0.75), ("sociology", 0.25)],
    "intellectual-history": [("history", 0.65), ("philosophy", 0.35)],
    "history-of-science-med": [("history", 0.75), ("philosophy", 0.25)],
    "environmental-history": [("history", 0.65), ("urban_studies", 0.35)],
    "cultural-heritage-museology": [("archeology", 0.55), ("visual_performing_arts", 0.45)],
    "microeconomics-game-theory": [("economics_econometrics", 1.0)],
    "macroeconomics": [("economics_econometrics", 1.0)],
    "econometrics-causality": [("economics_econometrics", 1.0)],
    "modern-finance": [("finance", 0.75), ("economics_econometrics", 0.25)],
    "international-trade": [("economics_econometrics", 1.0)],
    "institutional-dev-econ": [("economics_econometrics", 0.75), ("public_administration", 0.25)],
    "behavioral-economics": [("economics_econometrics", 0.70), ("psychology", 0.30)],
    "modern-management": [("strategy_management", 1.0)],
    "comparative-politics": [("political_science_ir", 1.0)],
    "public-policy-governance": [("public_administration", 0.70), ("political_science_ir", 0.30)],
    "international-relations": [("political_science_ir", 1.0)],
    "jurisprudence-rule-of-law": [("law", 1.0)],
    "international-law": [("law", 0.75), ("political_science_ir", 0.25)],
    "law-and-economics": [("law", 0.60), ("economics_econometrics", 0.40)],
    "digital-law-ai-gov": [("law", 0.70), ("communication", 0.30)],
    "social-theory": [("sociology", 0.75), ("philosophy", 0.25)],
    "cultural-anthropology": [("anthropology", 1.0)],
    "social-stratification-demo": [("sociology", 1.0)],
    "economic-network-soc": [("sociology", 0.70), ("economics_econometrics", 0.30)],
    "urban-sociology": [("urban_studies", 0.60), ("sociology", 0.40)],
    "family-gender-sociology": [("sociology", 1.0)],
    "digital-sociology": [("sociology", 0.55), ("communication", 0.45)],
    "cognitive-revolution": [("psychology", 1.0)],
    "neuropsychology-decision": [("psychology", 1.0)],
    "developmental-edu-psych": [("psychology", 1.0)],
    "social-psychology": [("psychology", 1.0)],
    "evolutionary-crosscultural": [("psychology", 0.70), ("anthropology", 0.30)],
    "clinical-psychotherapy": [("psychology", 1.0)],
    "positive-psychology": [("psychology", 1.0)],
    "modern-linguistics": [("linguistics_language", 1.0)],
    "semiotics-narratology": [("linguistics_language", 0.50), ("literature_theory", 0.50)],
    "literary-theory": [("literature_theory", 1.0)],
    "world-literature": [("literature_theory", 1.0)],
    "translation-studies": [("linguistics_language", 0.65), ("literature_theory", 0.35)],
    "media-communication": [("communication", 1.0)],
    "journalism-public-opinion": [("communication", 0.75), ("political_science_ir", 0.25)],
    "digital-humanities": [("linguistics_language", 0.40), ("history", 0.30), ("communication", 0.30)],
    "contemporary-art-history": [("visual_performing_arts", 1.0)],
    "contemporary-architecture": [("architecture", 1.0)],
    "urban-planning-landscape": [("urban_studies", 0.60), ("architecture", 0.40)],
    "industrial-ux-design": [("visual_performing_arts", 0.50), ("architecture", 0.50)],
    "film-theory-cinema": [("visual_performing_arts", 0.60), ("communication", 0.40)],
    "musicology-sound": [("music", 1.0)],
    "comparative-religion-myth": [("religious_studies", 1.0)],
    "cultural-studies-pop": [("communication", 0.50), ("sociology", 0.50)],
    # 72-field standalone pillars
    "postmodern-french-theory": [("philosophy", 0.65), ("literature_theory", 0.35)],
    "marxist-critical-philosophy": [("philosophy", 0.65), ("sociology", 0.35)],
    "eco-philosophy-anthropocene": [("philosophy", 0.65), ("literature_theory", 0.35)],
    "political-economy-inequality": [("economics_econometrics", 0.65), ("political_science_ir", 0.35)],
    "strategic-peace-studies": [("political_science_ir", 1.0)],
    "feminism-gender-theory": [("sociology", 0.65), ("literature_theory", 0.35)],
    "welfare-state-social-policy": [("public_administration", 0.55), ("sociology", 0.45)],
    "postcolonial-global-south": [("literature_theory", 0.55), ("history", 0.45)],
    "psychoanalysis-depth-psych": [("psychology", 0.70), ("philosophy", 0.30)],
    "mythology-folklore-oral": [("literature_theory", 0.55), ("anthropology", 0.45)],
    "photography-documentary": [("visual_performing_arts", 0.65), ("communication", 0.35)],
    "game-studies-interactive-art": [("communication", 0.60), ("visual_performing_arts", 0.40)],
}

# Fallback by domain_zh for extended 96-field slugs not explicitly listed above
DOMAIN_FALLBACK_SCIMAGO: dict[str, list[tuple[str, float]]] = {
    "哲学与思想方法": [("philosophy", 1.0)],
    "历史与文明考古": [("history", 0.75), ("archeology", 0.25)],
    "经济学与管理科学": [("economics_econometrics", 0.65), ("strategy_management", 0.35)],
    "政治、法学与全球治理": [("political_science_ir", 0.55), ("law", 0.45)],
    "社会学与人类学": [("sociology", 0.70), ("anthropology", 0.30)],
    "心理学与认知科学": [("psychology", 1.0)],
    "语言、文学与传播学": [("linguistics_language", 0.40), ("literature_theory", 0.30), ("communication", 0.30)],
    "艺术、建筑与文化研究": [("visual_performing_arts", 0.55), ("architecture", 0.45)],
}


def _cat_shares(cat: str) -> dict[str, float]:
    rows = _SCIMAGO_RAW.get(cat, [])
    if not rows:
        return {}
    cit_acc = defaultdict(float)
    doc_acc = defaultdict(float)
    for row in rows:
        cc = str(row.get("cc", "")).upper()
        if cc == "UK":
            cc = "GB"
        if len(cc) != 2:
            continue
        cit_acc[cc] += max(0.0, float(row.get("citations") or 0))
        doc_acc[cc] += max(0.0, float(row.get("citable_docs") or 0))
    cit_tot = sum(cit_acc.values()) or 1.0
    doc_tot = sum(doc_acc.values()) or 1.0
    out = {}
    for cc in set(cit_acc) | set(doc_acc):
        out[cc] = 0.65 * (cit_acc[cc] / cit_tot) * 100.0 + 0.35 * (doc_acc[cc] / doc_tot) * 100.0
    return out


def compute_scimago_shares(slug: str, domain_zh: str = "") -> dict[str, float]:
    """Compute normalized Scopus 1996-2024 country shares (%) from verified SCImago tables."""
    specs = FIELD_TO_SCIMAGO.get(slug) or DOMAIN_FALLBACK_SCIMAGO.get(domain_zh) or [("sociology", 1.0)]
    acc = defaultdict(float)
    for cat, w in specs:
        sub = _cat_shares(cat)
        for cc, val in sub.items():
            acc[cc] += w * val
    tot = sum(acc.values())
    return {cc: (v / tot) * 100.0 for cc, v in acc.items()} if tot > 0 else {}
