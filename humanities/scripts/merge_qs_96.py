#!/usr/bin/env python3
"""Insert the four QS 2025 subjects missing from external_batch3_qs_top30.json.

Tables are the published Top 30 (ties kept) as republished by Qianmu from
QS World University Rankings by Subject 2025, cross-checked against the
TopUniversities subject narratives for Classics (Sapienza, Peking, St Andrews).
Hong Kong and Taiwan stay HK and TW. UK is stored as GB.
"""

import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "external_batch3_qs_top30.json"

NEW = {
    "classics_ancient_history": [
        (1, "Sapienza University of Rome", "IT"),
        (2, "Peking University", "CN"),
        (3, "University of St Andrews", "GB"),
        (4, "University of Oxford", "GB"),
        (5, "University of Cambridge", "GB"),
        (6, "Leiden University", "NL"),
        (7, "Ruprecht-Karls-Universität Heidelberg", "DE"),
        (8, "Scuola Normale Superiore di Pisa", "IT"),
        (9, "Durham University", "GB"),
        (10, "Humboldt-Universität zu Berlin", "DE"),
        (11, "Harvard University", "US"),
        (11, "KU Leuven", "BE"),
        (13, "King's College London", "GB"),
        (14, "Ludwig-Maximilians-Universität München", "DE"),
        (15, "Yale University", "US"),
        (16, "Nanjing University", "CN"),
        (17, "UCL", "GB"),
        (18, "Princeton University", "US"),
        (19, "National Taiwan University (NTU)", "TW"),
        (20, "University of California, Berkeley (UCB)", "US"),
        (21, "Kyoto University", "JP"),
        (22, "Fudan University", "CN"),
        (22, "Université Paris 1 Panthéon-Sorbonne", "FR"),
        (24, "Freie Universität Berlin", "DE"),
        (25, "Alma Mater Studiorum - University of Bologna", "IT"),
        (25, "University of Geneva", "CH"),
        (27, "Université catholique de Louvain (UCLouvain)", "BE"),
        (28, "The University of Edinburgh", "GB"),
        (29, "University of Pisa", "IT"),
        (30, "Beijing Normal University", "CN"),
    ],
    "marketing": [
        (1, "University of Cambridge", "GB"),
        (1, "University of Pennsylvania", "US"),
        (3, "Massachusetts Institute of Technology (MIT)", "US"),
        (4, "Stanford University", "US"),
        (5, "Northwestern University", "US"),
        (6, "National University of Singapore (NUS)", "SG"),
        (7, "Università Commerciale Luigi Bocconi", "IT"),
        (8, "London Business School", "GB"),
        (9, "HEC Paris", "FR"),
        (10, "INSEAD", "FR"),
        (11, "Columbia University", "US"),
        (12, "Erasmus University Rotterdam", "NL"),
        (13, "Nanyang Technological University, Singapore (NTU)", "SG"),
        (14, "University of California, Berkeley (UCB)", "US"),
        (15, "New York University (NYU)", "US"),
        (16, "Yale University", "US"),
        (17, "The University of Hong Kong", "HK"),
        (18, "The London School of Economics and Political Science (LSE)", "GB"),
        (18, "University of St.Gallen (HSG)", "CH"),
        (20, "Duke University", "US"),
        (20, "The University of New South Wales (UNSW Sydney)", "AU"),
        (22, "The Hong Kong Polytechnic University", "HK"),
        (23, "Copenhagen Business School", "DK"),
        (23, "Universitat Ramon Llull", "ES"),
        (25, "Tecnológico de Monterrey", "MX"),
        (26, "Tsinghua University", "CN"),
        (27, "The University of Manchester", "GB"),
        (28, "Korea University", "KR"),
        (29, "The Hong Kong University of Science and Technology", "HK"),
        (30, "University of British Columbia", "CA"),
    ],
    "development_studies": [
        (1, "University of Sussex", "GB"),
        (2, "University of Oxford", "GB"),
        (3, "The London School of Economics and Political Science (LSE)", "GB"),
        (4, "Harvard University", "US"),
        (5, "SOAS University of London", "GB"),
        (6, "University of Cambridge", "GB"),
        (7, "University of California, Berkeley (UCB)", "US"),
        (8, "Stanford University", "US"),
        (8, "Wageningen University & Research", "NL"),
        (10, "The Australian National University", "AU"),
        (11, "The University of Manchester", "GB"),
        (12, "UCL", "GB"),
        (13, "University of California, Los Angeles (UCLA)", "US"),
        (14, "Columbia University", "US"),
        (15, "University of Cape Town", "ZA"),
        (16, "University of East Anglia (UEA)", "GB"),
        (17, "Duke University", "US"),
        (17, "University of Chicago", "US"),
        (19, "Johns Hopkins University", "US"),
        (20, "Princeton University", "US"),
        (21, "The University of Tokyo", "JP"),
        (22, "University of Leeds", "GB"),
        (23, "Cornell University", "US"),
        (24, "Pontificia Universidad Católica de Chile (UC)", "CL"),
        (25, "Université Paris 1 Panthéon-Sorbonne", "FR"),
        (26, "Universidad Nacional Autónoma de México (UNAM)", "MX"),
        (27, "University of British Columbia", "CA"),
        (28, "Erasmus University Rotterdam", "NL"),
        (29, "Fudan University", "CN"),
        (29, "Jawaharlal Nehru University", "IN"),
    ],
    "library_information_management": [
        (1, "The University of Sheffield", "GB"),
        (2, "University of Washington", "US"),
        (3, "Nanyang Technological University, Singapore (NTU)", "SG"),
        (4, "University of North Carolina, Chapel Hill", "US"),
        (5, "University of Texas at Austin", "US"),
        (6, "University of Illinois at Urbana-Champaign", "US"),
        (7, "Indiana University Bloomington", "US"),
        (8, "University of British Columbia", "CA"),
        (9, "University of Maryland, College Park", "US"),
        (10, "University of California, Berkeley (UCB)", "US"),
        (11, "Wuhan University", "CN"),
        (12, "UCL", "GB"),
        (13, "Peking University", "CN"),
        (14, "Syracuse University", "US"),
        (15, "University of Toronto", "CA"),
        (16, "University of Michigan-Ann Arbor", "US"),
        (17, "Rutgers University–New Brunswick", "US"),
        (18, "Loughborough University", "GB"),
        (19, "The University of Hong Kong", "HK"),
        (20, "The University of Manchester", "GB"),
        (21, "The University of Sydney", "AU"),
        (22, "McGill University", "CA"),
        (23, "Fudan University", "CN"),
        (24, "The University of Arizona", "US"),
        (25, "Nanjing University", "CN"),
        (26, "University of Strathclyde", "GB"),
        (27, "Tampere University", "FI"),
        (28, "University of Amsterdam", "NL"),
        (29, "Universiti Malaya (UM)", "MY"),
        (30, "Yonsei University", "KR"),
    ],
}

SOURCES = {
    "classics_ancient_history": "http://www.qianmu.org/2025QS古典文学排名",
    "marketing": "http://www.qianmu.org/2025QS市场营销排名",
    "development_studies": "http://www.qianmu.org/2025QS发展研究排名",
    "library_information_management": "http://www.qianmu.org/2025QS图书馆与信息管理排名",
}


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    for key, rows in NEW.items():
        if len(rows) != 30:
            raise SystemExit(f"{key} has {len(rows)} rows, expected 30")
        data[key] = [{"rank": r, "univ": name, "cc": cc} for r, name, cc in rows]
    meta = data.setdefault("_meta", {})
    meta["subjects_filled"] = sum(1 for k, v in data.items() if not k.startswith("_") and isinstance(v, list))
    meta["increment_96"] = {
        "added": list(NEW),
        "fetched_at": "2026-11-28",
        "source": "QS World University Rankings by Subject 2025, Top 30 as republished by Qianmu (迁木网)",
        "sources": SOURCES,
        "note": "Ties keep the shared official rank. INSEAD is entered as FR, the country printed on the marketing table. Classics top 3 matches the TopUniversities 2025 narrative (Sapienza, Peking, St Andrews).",
    }
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"subjects_filled={meta['subjects_filled']} added={list(NEW)}")


if __name__ == "__main__":
    main()
