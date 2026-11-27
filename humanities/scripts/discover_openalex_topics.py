#!/usr/bin/env python3
"""
Discover clean OpenAlex Topic IDs (filtered to Social Sciences / Arts & Humanities / Psychology / Economics)
for all 60 fields in catalog_60.py.
Saves candidate topics to humanities/scripts/openalex_topics_candidates.json.
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H

API_KEY = os.environ.get("OPENALEX_API_KEY", "AzsOghZekjkTmaqfmZPnTJ").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/2.0 (mailto:research@example.org)"}

# Allowed OpenAlex field IDs for Humanities & Social Sciences (excludes Medicine/Nursing/Engineering noise)
# 12: Arts and Humanities, 14: Business/Management, 20: Economics/Econometrics/Finance,
# 32: Psychology, 33: Social Sciences, 18: Decision Sciences
ALLOWED_FIELD_IDS = {"12", "14", "20", "32", "33", "18"}

# Curated clean search terms per field (2-3 targeted terms each)
QUERY_MAP = {
    "analytic-philosophy": ["analytic philosophy", "epistemology", "philosophy of language"],
    "continental-philosophy": ["phenomenology", "deconstruction", "hermeneutics", "existentialism"],
    "ethics-bioethics": ["bioethics", "moral philosophy", "applied ethics"],
    "political-philosophy": ["political philosophy", "theory of justice", "democratic theory"],
    "philosophy-of-science": ["philosophy of science", "philosophy of technology", "scientific realism"],
    "philosophy-of-mind-ai": ["philosophy of mind", "consciousness philosophy", "artificial intelligence ethics"],
    "east-asian-philosophy": ["confucianism", "chinese philosophy", "buddhist philosophy", "japanese philosophy"],
    "modern-archaeology": ["archaeology", "paleoanthropology", "prehistoric archaeology"],
    "global-history": ["global history", "world history", "colonial history"],
    "economic-history": ["economic history", "industrial revolution", "financial history"],
    "social-microhistory": ["social history", "microhistory", "everyday life history"],
    "intellectual-history": ["intellectual history", "history of ideas", "conceptual history"],
    "history-of-science-med": ["history of science", "history of medicine", "scientific revolution"],
    "environmental-history": ["environmental history", "historical ecology", "climate history"],
    "cultural-heritage-museology": ["cultural heritage", "museology", "museum studies"],
    "microeconomics-game-theory": ["game theory", "microeconomics", "auction theory"],
    "macroeconomics": ["macroeconomics", "monetary policy", "business cycles"],
    "econometrics-causality": ["econometrics", "causal inference", "panel data"],
    "modern-finance": ["asset pricing", "corporate finance", "financial markets"],
    "international-trade": ["international trade", "global value chains", "trade policy"],
    "institutional-dev-econ": ["development economics", "institutional economics", "economic growth"],
    "behavioral-economics": ["behavioral economics", "experimental economics", "prospect theory"],
    "modern-management": ["strategic management", "organizational behavior", "corporate governance"],
    "comparative-politics": ["comparative politics", "democratization", "state formation"],
    "public-policy-governance": ["public policy", "public administration", "governance"],
    "international-relations": ["international relations", "foreign policy", "geopolitics"],
    "jurisprudence-rule-of-law": ["jurisprudence", "legal philosophy", "constitutional law"],
    "international-law": ["international law", "human rights law", "international arbitration"],
    "law-and-economics": ["law and economics", "antitrust law", "competition law"],
    "digital-law-ai-gov": ["data privacy law", "algorithmic governance", "intellectual property digital"],
    "social-theory": ["social theory", "critical theory", "sociological theory"],
    "cultural-anthropology": ["cultural anthropology", "ethnography", "social anthropology"],
    "social-stratification-demo": ["social stratification", "social mobility", "demography"],
    "economic-network-soc": ["economic sociology", "social network analysis", "social capital"],
    "urban-sociology": ["urban sociology", "gentrification", "urbanization"],
    "family-gender-sociology": ["gender studies", "sociology of family", "feminist theory"],
    "digital-sociology": ["digital sociology", "social media society", "platform economy"],
    "cognitive-revolution": ["cognitive psychology", "working memory", "cognitive science"],
    "neuropsychology-decision": ["neuropsychology", "decision making", "cognitive neuroscience"],
    "developmental-edu-psych": ["developmental psychology", "child development", "educational psychology"],
    "social-psychology": ["social psychology", "social cognition", "intergroup relations"],
    "evolutionary-crosscultural": ["evolutionary psychology", "cross-cultural psychology", "cultural psychology"],
    "clinical-psychotherapy": ["psychotherapy", "clinical psychology", "cognitive behavioral therapy"],
    "positive-psychology": ["positive psychology", "subjective well-being", "happiness"],
    "modern-linguistics": ["generative grammar", "syntax linguistics", "phonology", "sociolinguistics"],
    "semiotics-narratology": ["semiotics", "narratology", "discourse analysis"],
    "literary-theory": ["literary theory", "literary criticism", "postcolonial literature"],
    "world-literature": ["comparative literature", "world literature", "modern literature"],
    "translation-studies": ["translation studies", "literary translation", "interpreting studies"],
    "media-communication": ["media studies", "communication theory", "mass media"],
    "journalism-public-opinion": ["journalism", "public opinion", "political communication"],
    "digital-humanities": ["digital humanities", "computational linguistics", "text mining humanities"],
    "contemporary-art-history": ["contemporary art", "art history", "visual culture"],
    "contemporary-architecture": ["modern architecture", "architectural theory", "architectural history"],
    "urban-planning-landscape": ["urban planning", "landscape architecture", "urban design"],
    "industrial-ux-design": ["industrial design", "design thinking", "human-computer interaction"],
    "film-theory-cinema": ["film studies", "cinema history", "film theory"],
    "musicology-sound": ["musicology", "ethnomusicology", "sound studies"],
    "comparative-religion-myth": ["religious studies", "comparative religion", "mythology"],
    "cultural-studies-pop": ["cultural studies", "popular culture", "subculture"],
}


def fetch_topics_for_field(cfg: dict) -> tuple[str, list[dict]]:
    slug = cfg["slug"]
    terms = QUERY_MAP[slug]
    seen = {}
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES

    for q in terms:
        try:
            r = s.get(
                "https://api.openalex.org/topics",
                params={"search": q, "per-page": 6, "api_key": API_KEY},
                timeout=15,
            )
            if r.status_code != 200:
                continue
            for t in r.json().get("results", []):
                tid = t["id"].split("/")[-1]
                fld_id = (t.get("field", {}).get("id") or "").split("/")[-1]
                fld_name = t.get("field", {}).get("display_name", "")
                if fld_id not in ALLOWED_FIELD_IDS and slug not in ("digital-humanities", "industrial-ux-design", "neuropsychology-decision"):
                    continue
                if tid not in seen:
                    seen[tid] = {
                        "id": tid,
                        "name": t["display_name"],
                        "field_id": fld_id,
                        "field_name": fld_name,
                        "works_count": t.get("works_count", 0),
                        "query": q,
                    }
        except Exception:
            pass
        time.sleep(0.05)

    # Sort by works_count descending and keep top 6 candidates
    cands = sorted(seen.values(), key=lambda x: x["works_count"], reverse=True)[:6]
    return slug, cands


def main():
    out = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(fetch_topics_for_field, cfg) for cfg in FIELDS_H]
        for fut in as_completed(futs):
            slug, cands = fut.result()
            out[slug] = cands

    out_path = Path(__file__).resolve().parent / "openalex_topics_candidates.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    empty = [k for k, v in out.items() if not v]
    print(f"Discovered clean topics for {60 - len(empty)}/60 fields | empty={empty}")
    for cfg in FIELDS_H[:10]:
        slug = cfg["slug"]
        top3 = [(c["id"], c["name"], c["works_count"]) for c in out.get(slug, [])[:3]]
        print(f"  {cfg['index']} {slug}: {top3}")


if __name__ == "__main__":
    main()
