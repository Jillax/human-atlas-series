#!/usr/bin/env python3
"""Compile external_batch5_96_prizes.json from fetched laureate tables.

Counting rule, same as batch 4: two nationalities on one person split equally.
A joint award to two named people gives each person a full count.
Awards already conferred by 2026-11-28 are included. The 2027 Stockholm
announcements are not.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent / "external_batch5_96_prizes.json"
FETCHED = "2026-11-28"


def counts_of(people: list[dict]) -> dict[str, float]:
    acc: Counter[str] = Counter()
    for person in people:
        ccs = person["cc"]
        share = 1.0 / len(ccs)
        for cc in ccs:
            acc[cc] += share
    return {cc: round(v, 3) for cc, v in sorted(acc.items())}


def record(key_meta: dict, people: list[dict]) -> dict:
    counts = counts_of(people)
    return {
        **key_meta,
        "fetched_at": FETCHED,
        "total_laureates": len(people),
        "laureates": people,
        "counts": counts,
        "counts_sum": round(sum(counts.values()), 3),
    }


def P(year: int, name: str, cc: list[str]) -> dict:
    return {"year": year, "name": name, "cc": cc}


def main() -> None:
    schock = record(
        {
            "source": "Wikipedia, Rolf Schock Prizes, Logic and Philosophy table, citing the Royal Swedish Academy of Sciences",
            "source_url": "https://en.wikipedia.org/wiki/Rolf_Schock_Prizes",
            "window": "1993-2026",
            "note": "Logic and Philosophy only. Mathematics, visual arts and music are excluded. 2020 Prawitz and Martin-Löf are two Swedish laureates. 2024 Kamp is Germany/Netherlands and Heim is the United States. 2008 Nagel is Yugoslavia/United States. 2026 van Fraassen was awarded in January 2026.",
        },
        [
            P(1993, "Willard V. Quine", ["US"]),
            P(1995, "Michael Dummett", ["GB"]),
            P(1997, "Dana S. Scott", ["US"]),
            P(1999, "John Rawls", ["US"]),
            P(2001, "Saul A. Kripke", ["US"]),
            P(2003, "Solomon Feferman", ["US"]),
            P(2005, "Jaakko Hintikka", ["FI"]),
            P(2008, "Thomas Nagel", ["YU", "US"]),
            P(2011, "Hilary Putnam", ["US"]),
            P(2014, "Derek Parfit", ["GB"]),
            P(2017, "Ruth Millikan", ["US"]),
            P(2018, "Saharon Shelah", ["IL"]),
            P(2020, "Dag Prawitz", ["SE"]),
            P(2020, "Per Martin-Löf", ["SE"]),
            P(2022, "David Kaplan", ["US"]),
            P(2024, "Hans Kamp", ["DE", "NL"]),
            P(2024, "Irene Heim", ["US"]),
            P(2026, "Bas van Fraassen", ["NL", "US"]),
        ],
    )

    acl = record(
        {
            "source": "ACL Admin Wiki recipient list, cross-checked with Computational Linguistics lifetime-achievement talks",
            "source_url": "https://www.aclweb.org/adminwiki/index.php/ACL_Lifetime_Achievement_Award_Recipients",
            "window": "2002-2026",
            "note": "One laureate a year. Country is the nationality used in the award biography. 2026 Fernando Pereira is Portuguese/American and is split. Li Sheng (李生) is counted as CN.",
        },
        [
            P(2002, "Aravind Joshi", ["US"]),
            P(2003, "Makoto Nagao", ["JP"]),
            P(2004, "Karen Spärck Jones", ["GB"]),
            P(2005, "Martin Kay", ["GB"]),
            P(2006, "Eva Hajičová", ["CZ"]),
            P(2007, "Lauri Karttunen", ["FI"]),
            P(2008, "Yorick Wilks", ["GB"]),
            P(2009, "Fred Jelinek", ["US"]),
            P(2010, "William A. Woods", ["US"]),
            P(2011, "Eugene Charniak", ["US"]),
            P(2012, "Charles J. Fillmore", ["US"]),
            P(2013, "Jerry R. Hobbs", ["US"]),
            P(2014, "Robert L. Mercer", ["US"]),
            P(2015, "Sheng Li", ["CN"]),
            P(2016, "Joan Bresnan", ["US"]),
            P(2017, "Barbara Grosz", ["US"]),
            P(2018, "Mark Steedman", ["GB"]),
            P(2019, "Ronald M. Kaplan", ["US"]),
            P(2020, "Bonnie Webber", ["US"]),
            P(2021, "Jun'ichi Tsujii", ["JP"]),
            P(2022, "Martha Evens", ["US"]),
            P(2023, "Martha Palmer", ["US"]),
            P(2024, "Ralph Grishman", ["US"]),
            P(2025, "Kathleen McKeown", ["US"]),
            P(2026, "Fernando Pereira", ["PT", "US"]),
        ],
    )

    hasselblad_people = [
        P(1980, "Lennart Nilsson", ["SE"]),
        P(1981, "Ansel Adams", ["US"]),
        P(1982, "Henri Cartier-Bresson", ["FR"]),
        P(1984, "Manuel Álvarez Bravo", ["MX"]),
        P(1985, "Irving Penn", ["US"]),
        P(1986, "Ernst Haas", ["AT", "US"]),
        P(1987, "Hiroshi Hamaya", ["JP"]),
        P(1988, "Édouard Boubat", ["FR"]),
        P(1989, "Sebastião Salgado", ["BR"]),
        P(1990, "William Klein", ["US"]),
        P(1991, "Richard Avedon", ["US"]),
        P(1992, "Josef Koudelka", ["CZ"]),
        P(1993, "Sune Jonsson", ["SE"]),
        P(1994, "Susan Meiselas", ["US"]),
        P(1995, "Robert Häusser", ["DE"]),
        P(1996, "Robert Frank", ["CH", "US"]),
        P(1997, "Christer Strömholm", ["SE"]),
        P(1998, "William Eggleston", ["US"]),
        P(1999, "Cindy Sherman", ["US"]),
        P(2000, "Boris Mikhailov", ["UA"]),
        P(2001, "Hiroshi Sugimoto", ["JP"]),
        P(2002, "Jeff Wall", ["CA"]),
        P(2003, "Malick Sidibé", ["ML"]),
        P(2004, "Bernd Becher", ["DE"]),
        P(2004, "Hilla Becher", ["DE"]),
        P(2005, "Lee Friedlander", ["US"]),
        P(2006, "David Goldblatt", ["ZA"]),
        P(2007, "Nan Goldin", ["US"]),
        P(2008, "Graciela Iturbide", ["MX"]),
        P(2009, "Robert Adams", ["US"]),
        P(2010, "Sophie Calle", ["FR"]),
        P(2011, "Walid Raad", ["LB"]),
        P(2012, "Paul Graham", ["GB"]),
        P(2013, "Joan Fontcuberta", ["ES"]),
        P(2014, "Miyako Ishiuchi", ["JP"]),
        P(2015, "Wolfgang Tillmans", ["DE"]),
        P(2016, "Stan Douglas", ["CA"]),
        P(2017, "Rineke Dijkstra", ["NL"]),
        P(2018, "Oscar Muñoz", ["CO"]),
        P(2019, "Daidō Moriyama", ["JP"]),
        P(2020, "Alfredo Jaar", ["CL"]),
        P(2022, "Dayanita Singh", ["IN"]),
        P(2023, "Carrie Mae Weems", ["US"]),
        P(2024, "Ingrid Pollard", ["GB"]),
        P(2025, "Sophie Ristelhueber", ["FR"]),
        P(2026, "Zanele Muholi", ["ZA"]),
    ]
    hasselblad = record(
        {
            "source": "Wikipedia, Hasselblad Award winners. Nationality is the laureate's primary national affiliation; dual careers are split.",
            "source_url": "https://en.wikipedia.org/wiki/Hasselblad_Award",
            "window": "1980-2026",
            "note": "The 2004 award to Bernd and Hilla Becher counts as two German laureates. No award was given in 1983, 2021. Wikipedia lists names and years; it does not print a nationality column.",
        },
        hasselblad_people,
    )

    theatre_people = [
        P(2008, "Peter Brook", ["GB", "FR"]),
        P(2009, "Ariane Mnouchkine", ["FR"]),
        P(2010, "Jon Fosse", ["NO"]),
        P(2012, "Heiner Goebbels", ["DE"]),
        P(2014, "Peter Handke", ["AT"]),
        P(2016, "Forced Entertainment", ["GB"]),
        P(2018, "Christoph Marthaler", ["CH"]),
        P(2020, "Taylor Mac", ["US"]),
        P(2022, "Back to Back Theatre", ["AU"]),
        P(2024, "Lola Arias", ["AR"]),
        P(2026, "Jaha Koo", ["KR"]),
        P(2006, "Ferruccio Soleri", ["IT"]),
        P(2007, "Ariane Mnouchkine", ["FR"]),
        P(2008, "Roger Assaf", ["LB"]),
        P(2009, "Irene Papas", ["GR"]),
        P(2011, "Thomas Ostermeier", ["DE"]),
        P(2012, "Luca Ronconi", ["IT"]),
        P(2013, "Romeo Castellucci", ["IT"]),
        P(2014, "Jan Lauwers", ["BE"]),
        P(2015, "Christoph Marthaler", ["CH"]),
        P(2016, "Declan Donnellan", ["GB"]),
        P(2017, "Katrin Brack", ["DE"]),
        P(2018, "Antonio Rezza", ["IT"]),
        P(2018, "Flavia Mastrella", ["IT"]),
        P(2019, "Jens Hillje", ["DE"]),
        P(2020, "Franco Visioli", ["IT"]),
        P(2021, "Krzysztof Warlikowski", ["PL"]),
        P(2022, "Christiane Jatahy", ["BR"]),
        P(2023, "Armando Punzo", ["IT"]),
        P(2024, "Back to Back Theatre", ["AU"]),
        P(2025, "Elizabeth LeCompte", ["US"]),
    ]
    theatre = record(
        {
            "source": "Wikipedia, International Ibsen Award; La Biennale di Venezia, Golden Lion for Lifetime Achievement in Theatre (Silver Lion excluded)",
            "source_url": "https://en.wikipedia.org/wiki/International_Ibsen_Award",
            "source_url_venice": "https://www.labiennale.org/en/news/2025-lion-awards-theatre",
            "window": "2006-2026",
            "note": "The two series are concatenated. 2018 Venice counts Rezza and Mastrella as two Italian laureates. Company awards use the company's home country.",
        },
        theatre_people,
    )

    criminology_people = [
        P(2006, "John Braithwaite", ["AU"]),
        P(2006, "Friedrich Lösel", ["DE"]),
        P(2007, "Alfred Blumstein", ["US"]),
        P(2007, "Terrie E. Moffitt", ["US"]),
        P(2008, "David Olds", ["US"]),
        P(2008, "Jonathan Shepherd", ["GB"]),
        P(2009, "John Hagan", ["US"]),
        P(2009, "Eugenio Raúl Zaffaroni", ["AR"]),
        P(2010, "David Weisburd", ["IL", "US"]),
        P(2011, "John H. Laub", ["US"]),
        P(2011, "Robert J. Sampson", ["US"]),
        P(2012, "Jan van Dijk", ["NL"]),
        P(2013, "David P. Farrington", ["GB"]),
        P(2014, "Daniel S. Nagin", ["US"]),
        P(2014, "Joan Petersilia", ["US"]),
        P(2015, "Ronald V. Clarke", ["GB", "US"]),
        P(2015, "Patricia Mayhew", ["GB"]),
        P(2016, "Travis Hirschi", ["US"]),
        P(2016, "Cathy Spatz Widom", ["US"]),
        P(2016, "Per-Olof H. Wikström", ["SE", "GB"]),
        P(2017, "Richard E. Tremblay", ["CA", "FR", "IE"]),
        P(2018, "Herman Goldstein", ["US"]),
        P(2019, "Ruth Dreifuss", ["CH"]),
        P(2019, "Peter Reuter", ["US"]),
        P(2020, "Philip J. Cook", ["US"]),
        P(2020, "Franklin Zimring", ["US"]),
        P(2021, "Elijah Anderson", ["US"]),
        P(2022, "Peggy Giordano", ["US"]),
        P(2022, "Francis T. Cullen", ["US"]),
        P(2023, "Beatriz Magaloni", ["MX", "US"]),
        P(2024, "Gary LaFree", ["US"]),
        P(2024, "Tom R. Tyler", ["US"]),
        P(2025, "Frances Crook", ["GB"]),
        P(2025, "Bryan Stevenson", ["US"]),
        P(2026, "Mark W. Lipsey", ["US"]),
        P(2026, "Charis Kubrin", ["US"]),
    ]
    criminology = record(
        {
            "source": "Wikipedia, Stockholm Prize in Criminology, prize-winners section, citing Stockholm University",
            "source_url": "https://en.wikipedia.org/wiki/Stockholm_Prize_in_Criminology",
            "window": "2006-2026",
            "note": "2027 Anthony Braga and David M. Kennedy are listed on the page as future recipients and are excluded. Shared prizes count each named person in full. Triple nationality on Tremblay is split in thirds.",
        },
        criminology_people,
    )

    yidan_people = [
        P(2017, "Carol S. Dweck", ["US"]),
        P(2017, "Vicky Colbert", ["CO"]),
        P(2018, "Anant Agarwal", ["US"]),
        P(2018, "Larry Hedges", ["US"]),
        P(2019, "Usha Goswami", ["GB"]),
        P(2019, "Fazle Hasan Abed", ["BD"]),
        P(2020, "Carl Wieman", ["US"]),
        P(2020, "Lucy Lake", ["GB"]),
        P(2020, "Angeline Murimirwa", ["ZW"]),
        P(2021, "Eric A. Hanushek", ["US"]),
        P(2021, "Rukmini Banerji", ["IN"]),
        P(2022, "Linda Darling-Hammond", ["US"]),
        P(2022, "Yongxin Zhu", ["CN"]),
        P(2023, "Michelene Chi", ["US"]),
        P(2023, "Shai Reshef", ["IL"]),
        P(2024, "Wolfgang Lutz", ["AT"]),
        P(2024, "Mark Jordans", ["NL"]),
        P(2024, "Luke Stannard", ["GB"]),
        P(2025, "Uri Wilensky", ["US"]),
        P(2025, "Mamadou Amadou Ly", ["SN"]),
    ]
    yidan = record(
        {
            "source": "Wikipedia, Yidan Prize, Education Research and Education Development tables",
            "source_url": "https://en.wikipedia.org/wiki/Yidan_Prize",
            "window": "2017-2025",
            "note": "Each year's two prizes are both counted. 2020 development counts Lucy Lake and Angeline Murimirwa separately. 2024 development also names Marwa Zahr; the Wikipedia table does not print her nationality, so she is omitted rather than assigned a guessed country. Agarwal is counted at the US institution cited in the award (MIT/edX).",
        },
        yidan_people,
    )

    price_people = [
        P(1984, "Eugene Garfield", ["US"]),
        P(1985, "Michael J. Moravcsik", ["US"]),
        P(1986, "Tibor Braun", ["HU"]),
        P(1987, "Vasily V. Nalimov", ["SU"]),
        P(1987, "Henry Small", ["US"]),
        P(1988, "Francis Narin", ["US"]),
        P(1989, "Bertram C. Brookes", ["GB"]),
        P(1989, "Jan Vlachý", ["CZ"]),
        P(1993, "András Schubert", ["HU"]),
        P(1995, "Anthony F. J. van Raan", ["NL"]),
        P(1995, "Robert K. Merton", ["US"]),
        P(1997, "John Irvine", ["GB"]),
        P(1997, "Ben Martin", ["GB"]),
        P(1997, "Belver C. Griffith", ["US"]),
        P(1999, "Wolfgang Glänzel", ["DE", "HU"]),
        P(1999, "Henk F. Moed", ["NL"]),
        P(2001, "Ronald Rousseau", ["BE"]),
        P(2001, "Leo Egghe", ["BE"]),
        P(2003, "Loet Leydesdorff", ["NL"]),
        P(2005, "Peter Ingwersen", ["DK"]),
        P(2005, "Howard D. White", ["US"]),
        P(2007, "Katherine W. McCain", ["US"]),
        P(2009, "Péter Vinkler", ["HU"]),
        P(2009, "Michel Zitt", ["FR"]),
        P(2011, "Olle Persson", ["SE"]),
        P(2013, "Blaise Cronin", ["US"]),
        P(2015, "Mike Thelwall", ["GB"]),
        P(2017, "Judit Bar-Ilan", ["IL"]),
        P(2019, "Lutz Bornmann", ["DE"]),
        P(2021, "Ludo Waltman", ["NL"]),
        P(2023, "Kevin W. Boyack", ["US"]),
        P(2023, "Richard Klavans", ["US"]),
        P(2025, "Gunnar Sivertsen", ["NO"]),
    ]
    price = record(
        {
            "source": "ISSI, Derek de Solla Price Memorial Medal, which prints country next to recent laureates; early years agree with the Wikipedia medal table",
            "source_url": "https://www.issi-society.org/awards/derek-de-solla-price-memorial-medal/",
            "window": "1984-2025",
            "note": "Nalimov is the Soviet Union. Vlachý is entered as CZ. Glänzel is Germany/Hungary. Joint medals give each named person a full count. The medal is biennial after 1989, with a gap before 1993.",
        },
        price_people,
    )

    pct_2024 = {
        "CN": 70160, "US": 54087, "JP": 48397, "KR": 23851, "DE": 16721,
        "FR": 8125, "GB": 5861, "CH": 5324, "IN": 4552, "NL": 4310,
        "SE": 3762, "IT": 3099, "CA": 2388, "FI": 2004, "TR": 1985,
        "SG": 1771, "IL": 1715, "AU": 1572, "DK": 1539, "AT": 1532,
    }
    madrid_2024 = {
        "US": 11270, "DE": 6449, "CN": 5828, "FR": 4211, "GB": 3736,
        "CH": 3486, "JP": 3028, "IT": 2898, "KR": 2346, "AU": 2011,
        "TR": 1622, "ES": 1616, "RU": 1474, "NL": 1409, "SG": 981,
        "CA": 910, "AT": 834, "SE": 764, "BE": 658, "DK": 553,
        "PL": 534, "IN": 449,
    }

    ft_rows = [
        (1, "University of Pennsylvania: Wharton", "US"),
        (2, "Columbia Business School", "US"),
        (2, "University of Chicago: Booth", "US"),
        (4, "INSEAD", "FR"),
        (5, "Harvard Business School", "US"),
        (6, "University of Texas at Dallas: Jindal", "US"),
        (7, "Cornell University: Johnson", "US"),
        (8, "London Business School", "GB"),
        (9, "University of Washington: Foster", "US"),
        (10, "University of Texas at Austin: McCombs", "US"),
        (11, "Duke University: Fuqua", "US"),
        (12, "University of Toronto: Rotman", "CA"),
        (13, "UCLA Anderson", "US"),
        (14, "MIT: Sloan", "US"),
        (15, "University of Florida: Warrington", "US"),
        (16, "Washington University: Olin", "US"),
        (17, "UC Berkeley: Haas", "US"),
        (18, "HKU Business School", "HK"),
        (19, "New York University: Stern", "US"),
        (20, "University of Michigan: Ross", "US"),
        (21, "University of Southern California: Marshall", "US"),
        (22, "Dartmouth College: Tuck", "US"),
        (23, "Rotterdam School of Management, Erasmus University", "NL"),
        (24, "Imperial College Business School", "GB"),
        (25, "Northwestern University: Kellogg", "US"),
        (25, "HKUST Business School", "HK"),
        (27, "University of Oxford: Saïd", "GB"),
        (28, "National University of Singapore Business School", "SG"),
        (29, "IESE Business School", "ES"),
        (30, "Yale School of Management", "US"),
        (30, "Texas A&M University: Mays", "US"),
        (32, "University of North Carolina: Kenan-Flagler", "US"),
        (32, "CUHK Business School", "HK"),
        (34, "Arizona State University: WP Carey", "US"),
        (35, "Warwick Business School", "GB"),
        (36, "SDA Bocconi", "IT"),
        (37, "Emory University: Goizueta", "US"),
        (38, "ESMT Berlin", "DE"),
        (39, "University of Notre Dame: Mendoza", "US"),
        (40, "HEC Paris", "FR"),
        (41, "Georgetown University: McDonough", "US"),
        (42, "CEIBS", "CN"),
        (43, "Rice University: Jones", "US"),
        (43, "University of Georgia: Terry", "US"),
        (45, "University of California at Irvine: Merage", "US"),
        (45, "Boston University: Questrom", "US"),
        (45, "McGill University: Desautels", "CA"),
        (48, "Copenhagen Business School", "DK"),
        (49, "IMD", "CH"),
        (49, "Carnegie Mellon: Tepper", "US"),
        (49, "Miami Herbert Business School", "US"),
    ]
    ft_counts: Counter[str] = Counter()
    for _rank, _name, cc in ft_rows:
        ft_counts[cc] += 1

    nobel_orgs = [
        P(1963, "International Committee of the Red Cross", ["CH"]),
        P(1963, "League of Red Cross Societies", ["CH"]),
        P(1977, "Amnesty International", ["GB"]),
        P(1985, "International Physicians for the Prevention of Nuclear War", ["US"]),
        P(1995, "Pugwash Conferences on Science and World Affairs", ["CA"]),
        P(1995, "Joseph Rotblat", ["GB"]),
        P(1999, "Médecins Sans Frontières", ["FR"]),
        P(2005, "International Atomic Energy Agency", ["AT"]),
        P(2007, "Intergovernmental Panel on Climate Change", ["CH"]),
        P(2012, "European Union", ["BE"]),
        P(2013, "Organisation for the Prohibition of Chemical Weapons", ["NL"]),
        P(2015, "Tunisian National Dialogue Quartet", ["TN"]),
        P(2017, "International Campaign to Abolish Nuclear Weapons", ["AU"]),
        P(2022, "Memorial", ["RU"]),
        P(2022, "Center for Civil Liberties", ["UA"]),
        P(2024, "Nihon Hidankyo", ["JP"]),
    ]
    institutes = [
        {"name": "Stockholm International Peace Research Institute", "cc": "SE"},
        {"name": "Peace Research Institute Oslo", "cc": "NO"},
        {"name": "United States Institute of Peace", "cc": "US"},
        {"name": "Peace Research Institute Frankfurt", "cc": "DE"},
        {"name": "Berghof Foundation", "cc": "DE"},
        {"name": "swisspeace", "cc": "CH"},
        {"name": "Toda Peace Institute", "cc": "JP"},
        {"name": "African Centre for the Constructive Resolution of Disputes", "cc": "ZA"},
        {"name": "Institute for Economics and Peace", "cc": "AU"},
        {"name": "Department of Peace Studies, University of Bradford", "cc": "GB"},
    ]
    institute_counts: Counter[str] = Counter()
    for row in institutes:
        institute_counts[row["cc"]] += 1

    payload = {
        "_meta": {
            "batch": "5/5",
            "fetched_at": FETCHED,
            "rule": "Verified laureate or official-statistic tables only. Two or three nationalities on one person are split equally. A joint award to named people gives each person a full count. UN-system peace prizes are excluded so a headquarters city is not treated as a national research school.",
        },
        "rolf_schock_logic_philosophy": schock,
        "acl_lifetime_achievement": acl,
        "hasselblad_photography_award": hasselblad,
        "ibsen_and_venice_theatre": theatre,
        "stockholm_criminology_prize": criminology,
        "yidan_education_prize": yidan,
        "price_medal_scientometrics": price,
        "wipo_ip_filings_pct_trademark": {
            "source": "WIPO PCT Yearly Review 2025, applications by origin 2024; WIPO press annex 5, Madrid applications by origin 2024",
            "source_url": "https://www.wipo.int/edocs/pubdocs/en/wipo-pub-901-2025-en-patent-cooperation-treaty-yearly-review-2025.pdf",
            "source_url_madrid": "https://www.wipo.int/export/sites/www/pressroom/en/documents/pr-services2025-annexes.pdf",
            "fetched_at": FETCHED,
            "window": "2024",
            "pct_applications_by_origin": pct_2024,
            "madrid_applications_by_origin": madrid_2024,
            "counts": pct_2024,
            "note": "counts is the PCT series, kept for the same shape as earlier batches. The canon pool blends sqrt-smoothed PCT (70%) with sqrt-smoothed Madrid trademark filings (30%). Copyright has no country table in this WIPO annex and is not estimated. Hague design filings remain in batch 1 and are not repeated here.",
        },
        "sipri_peace_research_nobel": {
            "source": "Nobel Peace Prize organization and research-linked laureates, 1950-2025; standing peace-research institutes",
            "source_url": "https://www.nobelprize.org/prizes/lists/all-nobel-peace-prizes/",
            "fetched_at": FETCHED,
            "window": "1950-2025",
            "laureates": nobel_orgs,
            "nobel_organization_counts": counts_of(nobel_orgs),
            "institutes": institutes,
            "institute_seats": dict(institute_counts),
            "note": "UN organs (UNHCR, UNICEF, ILO, peacekeeping, the UN itself, WFP) are excluded so New York, Geneva or Rome is not scored as a national school. Heads of government are excluded. Rotblat is kept because the prize cites Pugwash as a scientific network. Institute seats are one each.",
        },
        "ft_global_mba_research_top50": {
            "source": "Financial Times Global MBA Ranking 2025, faculty research rank, as tabulated by Poets&Quants from the FT research column and confirmed for the top three by the FT news story and UT Austin",
            "source_url": "https://poetsandquants.com/2025/04/14/the-top-100-business-schools-in-2025-ranked-by-research/4/",
            "source_url_ft": "https://www.ft.com/content/90728804-2f4d-4ad4-826e-71c58561fc71",
            "fetched_at": FETCHED,
            "window": "2025",
            "ranking": [{"rank": r, "school": n, "cc": cc} for r, n, cc in ft_rows],
            "counts": dict(ft_counts),
            "total_seats": len(ft_rows),
            "note": "One seat per school whose FT research rank is 50 or better. The next published research rank after the three-way tie at 49 is 52, so there is no school at exactly 50. Hong Kong schools stay HK. INSEAD is FR, the country printed in that research table.",
        },
    }

    for key, block in payload.items():
        if key.startswith("_"):
            continue
        if "counts_sum" in block and abs(block["counts_sum"] - block["total_laureates"]) > 0.01:
            raise SystemExit(f"{key} counts {block['counts_sum']} != laureates {block['total_laureates']}")
    if payload["ft_global_mba_research_top50"]["total_seats"] < 50:
        raise SystemExit("FT research seats below 50")
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT.name}")
    for key, block in payload.items():
        if key.startswith("_"):
            continue
        n = block.get("total_laureates") or block.get("total_seats") or len(block.get("counts") or {})
        print(f"  {key}: {n}")


if __name__ == "__main__":
    main()
