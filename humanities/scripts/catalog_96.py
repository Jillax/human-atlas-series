#!/usr/bin/env python3
"""
Master Catalog v2.0 for 《人类现代人文社科实力图谱 (1950–2026)》.

Standard-driven taxonomy aligned with:
  - OECD Fields of Science and Technology (FOS 5 & 6)
  - China National Standard GB/T 13745 & MOE Subject Catalog (2022)
  - QS World University Rankings by Subject & OpenAlex HSS Taxonomy

Structure:
  2 Parts (Humanities & the Arts [36] + Social Sciences [60])
  x 13 Standard Disciplines (Domains)
  x 37 Internal Subgroups
  x 96 Core Fields

Preserves ALL 60 legacy slugs from catalog_60.py cleanly (zero cache waste)
and adds 36 new core fields with English titles, internal subgroups, Track A/B
weight profiles, QS mappings, OpenAlex discovery queries, and photo queries.
"""

from __future__ import annotations

PARTS_H = [
    ("humanities", "上篇 · 人文与艺术", "Humanities & the Arts", "OECD FOS 6"),
    ("social_sciences", "下篇 · 社会科学", "Social Sciences", "OECD FOS 5"),
]

# 13 Standard Disciplines: (roman, name_zh, name_en, part_id, std_code, color_hex)
DOMAINS_H_META = [
    ("Ⅰ", "哲学与宗教学", "Philosophy & Religious Studies", "humanities", "OECD 6.3 / GB 720·730", "#F0B94B"),
    ("Ⅱ", "历史学与考古学", "History & Archaeology", "humanities", "OECD 6.1 / GB 770", "#FF8A65"),
    ("Ⅲ", "语言学与文学", "Linguistics & Literature", "humanities", "OECD 6.2 / GB 740·750", "#A67CE0"),
    ("Ⅳ", "艺术学、建筑与设计", "Arts, Architecture & Design", "humanities", "OECD 6.4 / GB 760", "#45D0E6"),
    ("Ⅴ", "经济学", "Economics", "social_sciences", "OECD 5.2a / GB 790", "#4EE0B0"),
    ("Ⅵ", "管理学与现代商学", "Management & Business", "social_sciences", "OECD 5.2b / GB 630", "#E89B4A"),
    ("Ⅶ", "政治学与国际关系", "Political Science & IR", "social_sciences", "OECD 5.6 / GB 810", "#F483AD"),
    ("Ⅷ", "法学与犯罪学", "Law & Criminology", "social_sciences", "OECD 5.5 / GB 820", "#EE6B6E"),
    ("Ⅸ", "社会学与人类学", "Sociology & Anthropology", "social_sciences", "OECD 5.4 / GB 840·850", "#5B9CF6"),
    ("Ⅹ", "人文地理与区域研究", "Human Geography & Area Studies", "social_sciences", "OECD 5.7 / 教育部 1407", "#38BDF8"),
    ("Ⅺ", "心理学与认知科学", "Psychology & Cognitive Science", "social_sciences", "OECD 5.1 / GB 190", "#76CC5C"),
    ("Ⅻ", "教育学", "Education Sciences", "social_sciences", "OECD 5.3 / GB 880", "#A3CC52"),
    ("ⅩⅢ", "新闻传播、媒介与信息科学", "Media, Communication & Information", "social_sciences", "OECD 5.8 / GB 860·870", "#C87AE0"),
]

# Backward-compatible (domain_zh, color) tuple list & map
DOMAINS_H = [(d[1], d[5]) for d in DOMAINS_H_META]
DOMAIN_COLOR_MAP = {d[1]: d[5] for d in DOMAINS_H_META}
DOMAIN_META_MAP = {
    d[1]: {
        "roman": d[0],
        "name_zh": d[1],
        "name_en": d[2],
        "part_id": d[3],
        "std_code": d[4],
        "color": d[5],
    }
    for d in DOMAINS_H_META
}

# Exact set of 60 legacy slugs from catalog_60.py (all preserved verbatim)
LEGACY_60_SLUGS = {
    "analytic-philosophy", "continental-philosophy", "ethics-bioethics", "political-philosophy",
    "philosophy-of-science", "philosophy-of-mind-ai", "east-asian-philosophy",
    "modern-archaeology", "global-history", "economic-history", "social-microhistory",
    "intellectual-history", "history-of-science-med", "environmental-history", "cultural-heritage-museology",
    "microeconomics-game-theory", "macroeconomics", "econometrics-causality", "modern-finance",
    "international-trade", "institutional-dev-econ", "behavioral-economics", "modern-management",
    "comparative-politics", "public-policy-governance", "international-relations",
    "jurisprudence-rule-of-law", "international-law", "law-and-economics", "digital-law-ai-gov",
    "social-theory", "cultural-anthropology", "social-stratification-demo", "economic-network-soc",
    "urban-sociology", "family-gender-sociology", "digital-sociology",
    "cognitive-revolution", "neuropsychology-decision", "developmental-edu-psych",
    "social-psychology", "evolutionary-crosscultural", "clinical-psychotherapy", "positive-psychology",
    "modern-linguistics", "semiotics-narratology", "literary-theory", "world-literature",
    "translation-studies", "media-communication", "journalism-public-opinion", "digital-humanities",
    "contemporary-art-history", "contemporary-architecture", "urban-planning-landscape",
    "industrial-ux-design", "film-theory-cinema", "musicology-sound",
    "comparative-religion-myth", "cultural-studies-pop",
}

# Each entry:
#   index, slug, name_zh, name_en, domain_zh, subgroup_zh, profile,
#   qs_subjects, openalex_queries, photo_query
_RAW_FIELDS_96 = [
    # ==================== Ⅰ. 哲学与宗教学 (01-09) ====================
    # 子群 1: 方法论与核心传统
    ("01", "analytic-philosophy", "分析哲学与语言哲学", "Analytic Philosophy & Philosophy of Language",
     "哲学与宗教学", "方法论与核心传统", "balanced",
     [("philosophy", 1.0)],
     ["analytic philosophy", "epistemology", "philosophy of language"],
     "University of Oxford Radcliffe Camera library architecture"),
    ("02", "continental-philosophy", "欧陆哲学与现象学", "Continental Philosophy & Phenomenology",
     "哲学与宗教学", "方法论与核心传统", "canon",
     [("philosophy", 1.0)],
     ["phenomenology", "deconstruction", "hermeneutics", "existentialism"],
     "Sorbonne University Paris courtyard facade"),
    ("03", "formal-logic", "逻辑学与形式哲学", "Mathematical Logic & Formal Philosophy",
     "哲学与宗教学", "方法论与核心传统", "balanced",
     [("philosophy", 1.0)],
     ["mathematical logic", "modal logic", "philosophical logic", "non-classical logic"],
     "University of Vienna library historic reading room"),
    # 子群 2: 规范与价值哲学
    ("04", "ethics-bioethics", "伦理学与生命/科技伦理", "Ethics, Bioethics & Tech Ethics",
     "哲学与宗教学", "规范与价值哲学", "balanced",
     [("philosophy", 0.7), ("law", 0.3)],
     ["bioethics", "moral philosophy", "applied ethics"],
     "Princeton University Nassau Hall campus"),
    ("05", "political-philosophy", "政治哲学与正义理论", "Political Philosophy & Theories of Justice",
     "哲学与宗教学", "规范与价值哲学", "balanced",
     [("philosophy", 0.55), ("politics", 0.45)],
     ["political philosophy", "theory of justice", "democratic theory"],
     "Harvard University Widener Library architecture"),
    # 子群 3: 科学、心智与前沿
    ("06", "philosophy-of-science", "科学哲学与技术哲学", "Philosophy of Science & Technology",
     "哲学与宗教学", "科学、心智与前沿", "balanced",
     [("philosophy", 0.75), ("history", 0.25)],
     ["philosophy of science", "philosophy of technology", "scientific realism"],
     "University of Vienna main building arcade"),
    ("07", "philosophy-of-mind-ai", "心灵哲学与人工智能哲学", "Philosophy of Mind & AI Philosophy",
     "哲学与宗教学", "科学、心智与前沿", "balanced",
     [("philosophy", 0.65), ("psychology", 0.35)],
     ["philosophy of mind", "consciousness philosophy", "artificial intelligence ethics"],
     "King's College Chapel Cambridge University"),
    # 子群 4: 跨文明与宗教传统
    ("08", "east-asian-philosophy", "东亚哲学与比较哲学", "East Asian & Comparative Philosophy",
     "哲学与宗教学", "跨文明与宗教传统", "canon",
     [("philosophy", 0.55), ("modern_languages", 0.45)],
     ["confucianism", "chinese philosophy", "buddhist philosophy", "japanese philosophy"],
     "Peking University West Gate historic architecture"),
    ("09", "comparative-religion-myth", "比较宗教学与神话学", "Comparative Religion & Mythology",
     "哲学与宗教学", "跨文明与宗教传统", "canon",
     [("theology_religion", 1.0)],
     ["religious studies", "comparative religion", "mythology"],
     "Hagia Sophia Istanbul dome interior architecture"),

    # ==================== Ⅱ. 历史学与考古学 (10-19) ====================
    # 子群 1: 物质遗存与古代文明
    ("10", "modern-archaeology", "现代考古学与古人类学", "Modern Archaeology & Paleoanthropology",
     "历史学与考古学", "物质遗存与古代文明", "balanced",
     [("archaeology", 1.0)],
     ["archaeology", "paleoanthropology", "prehistoric archaeology"],
     "archaeological excavation site ruins heritage"),
    ("11", "classics-ancient-history", "古典学与古代文明史", "Classics & Ancient Civilizations",
     "历史学与考古学", "物质遗存与古代文明", "canon",
     [("classics_ancient_history", 0.7), ("history", 0.3)],
     ["classical studies", "ancient history", "epigraphy", "ancient near east"],
     "Acropolis Parthenon Athens ancient marble ruins"),
    # 子群 2: 宏大尺度与现当代史
    ("12", "global-history", "全球史与世界体系研究", "Global History & World-Systems Studies",
     "历史学与考古学", "宏大尺度与现当代史", "balanced",
     [("history", 1.0)],
     ["global history", "world history", "colonial history"],
     "historic world map atlas cartography museum"),
    ("13", "cold-war-contemporary-history", "现当代国际史与冷战史", "Contemporary International & Cold War History",
     "历史学与考古学", "宏大尺度与现当代史", "balanced",
     [("history", 0.7), ("politics", 0.3)],
     ["cold war history", "diplomatic history", "contemporary history", "postwar history"],
     "Berlin Wall East Side Gallery historic monument"),
    # 子群 3: 经济、社会与思想史
    ("14", "economic-history", "经济史与计量史学", "Economic History & Cliometrics",
     "历史学与考古学", "经济、社会与思想史", "empirical",
     [("history", 0.55), ("economics", 0.45)],
     ["economic history", "industrial revolution", "financial history"],
     "historic steam locomotive industrial revolution museum"),
    ("15", "social-microhistory", "社会史、微观史与口述史", "Social History, Microhistory & Oral History",
     "历史学与考古学", "经济、社会与思想史", "canon",
     [("history", 0.75), ("sociology", 0.25)],
     ["social history", "microhistory", "oral history", "memory studies"],
     "historic archive library manuscripts shelves"),
    ("16", "intellectual-history", "思想史与概念史", "Intellectual & Conceptual History",
     "历史学与考古学", "经济、社会与思想史", "canon",
     [("history", 0.65), ("philosophy", 0.35)],
     ["intellectual history", "history of ideas", "conceptual history"],
     "Trinity College Library Dublin Long Room"),
    # 子群 4: 科技、环境与公共记忆
    ("17", "history-of-science-med", "科技史与医学社会史", "History of Science & Medicine",
     "历史学与考古学", "科技、环境与公共记忆", "balanced",
     [("history", 0.75), ("philosophy", 0.25)],
     ["history of science", "history of medicine", "scientific revolution"],
     "historic brass armillary sphere observatory museum"),
    ("18", "environmental-history", "环境史与气候文明史", "Environmental & Climate History",
     "历史学与考古学", "科技、环境与公共记忆", "balanced",
     [("history", 0.55), ("geography", 0.45)],
     ["environmental history", "historical ecology", "climate history"],
     "ancient terraced fields agriculture landscape"),
    ("19", "cultural-heritage-museology", "遗产研究与博物馆学", "Heritage Studies & Museology",
     "历史学与考古学", "科技、环境与公共记忆", "canon",
     [("archaeology", 0.5), ("history_of_art", 0.5)],
     ["cultural heritage", "museology", "museum studies"],
     "British Museum Great Court interior London"),

    # ==================== Ⅲ. 语言学与文学 (20-27) ====================
    # 子群 1: 现代语言学体系
    ("20", "modern-linguistics", "理论语言学与生成语法", "Theoretical Linguistics & Generative Grammar",
     "语言学与文学", "现代语言学体系", "empirical",
     [("linguistics", 1.0)],
     ["generative grammar", "syntax linguistics", "phonology", "semantics linguistics"],
     "Rosetta Stone British Museum inscription"),
    ("21", "sociolinguistics-pragmatics", "社会语言学与语用学", "Sociolinguistics & Pragmatics",
     "语言学与文学", "现代语言学体系", "empirical",
     [("linguistics", 0.8), ("sociology", 0.2)],
     ["sociolinguistics", "pragmatics", "discourse analysis", "language policy"],
     "multilingual street signs cosmopolitan city avenue"),
    ("22", "applied-linguistics-sla", "应用语言学与二语习得", "Applied Linguistics & Second Language Acquisition",
     "语言学与文学", "现代语言学体系", "empirical",
     [("linguistics", 0.65), ("education", 0.35)],
     ["applied linguistics", "second language acquisition", "bilingualism", "language teaching"],
     "university seminar room language books study"),
    ("23", "computational-corpus-linguistics", "计算语言学与语料库语言学", "Computational & Corpus Linguistics",
     "语言学与文学", "现代语言学体系", "empirical",
     [("linguistics", 0.8), ("communication_media", 0.2)],
     ["computational linguistics", "corpus linguistics", "natural language processing linguistics"],
     "ancient manuscripts digital scanning archive library"),
    # 子群 2: 文学理论、比较与跨语际
    ("24", "semiotics-narratology", "符号学与叙事学", "Semiotics & Narratology",
     "语言学与文学", "文学理论、比较与跨语际", "canon",
     [("linguistics", 0.5), ("modern_languages", 0.5)],
     ["semiotics", "narratology", "structuralism literature"],
     "University of Bologna historic portico library"),
    ("25", "literary-theory", "文学理论与批评范式", "Literary Theory & Criticism",
     "语言学与文学", "文学理论、比较与跨语际", "canon",
     [("english_literature", 0.55), ("modern_languages", 0.45)],
     ["literary theory", "literary criticism", "postcolonial literature"],
     "Yale University Beinecke Rare Book Library interior"),
    ("26", "world-literature", "世界文学与比较文学", "World & Comparative Literature",
     "语言学与文学", "文学理论、比较与跨语际", "canon",
     [("modern_languages", 0.65), ("english_literature", 0.35)],
     ["comparative literature", "world literature", "modern literature"],
     "Stockholm Concert Hall Nobel Prize ceremony"),
    ("27", "translation-studies", "翻译学与跨语际研究", "Translation Studies & Cross-Lingual Practice",
     "语言学与文学", "文学理论、比较与跨语际", "balanced",
     [("modern_languages", 0.6), ("linguistics", 0.4)],
     ["translation studies", "literary translation", "interpreting studies"],
     "United Nations simultaneous interpretation booth"),

    # ==================== Ⅳ. 艺术学、建筑与设计 (28-36) ====================
    # 子群 1: 艺术理论与视觉美术
    ("28", "aesthetics-art-theory", "美学与艺术理论", "Aesthetics & Philosophy of Art",
     "艺术学、建筑与设计", "艺术理论与视觉美术", "canon",
     [("philosophy", 0.5), ("history_of_art", 0.5)],
     ["aesthetics", "philosophy of art", "art theory", "aesthetic experience"],
     "Louvre Museum Denon Wing classical sculpture gallery"),
    ("29", "contemporary-art-history", "现当代艺术史与视觉研究", "Contemporary Art History & Visual Studies",
     "艺术学、建筑与设计", "艺术理论与视觉美术", "canon",
     [("history_of_art", 0.75), ("art_design", 0.25)],
     ["contemporary art", "art history", "visual culture"],
     "Tate Modern Turbine Hall London gallery"),
    # 子群 2: 空间建筑与造物设计
    ("30", "contemporary-architecture", "现当代建筑史与建筑理论", "Modern & Contemporary Architectural Theory",
     "艺术学、建筑与设计", "空间建筑与造物设计", "canon",
     [("architecture", 1.0)],
     ["modern architecture", "architectural theory", "architectural history"],
     "Guggenheim Museum Bilbao architecture wide"),
    ("31", "urban-planning-landscape", "城市规划学与景观建筑学", "Urban Planning & Landscape Architecture",
     "艺术学、建筑与设计", "空间建筑与造物设计", "canon",
     [("architecture", 0.6), ("geography", 0.4)],
     ["urban planning", "landscape architecture", "urban design"],
     "Barcelona Eixample aerial urban grid"),
    ("32", "industrial-ux-design", "工业设计与交互设计史", "Industrial & Interaction Design History",
     "艺术学、建筑与设计", "空间建筑与造物设计", "canon",
     [("art_design", 1.0)],
     ["industrial design", "design thinking", "interaction design"],
     "Bauhaus Dessau building modernist architecture"),
    ("33", "visual-design-photo-fashion", "视觉传达、摄影与时尚史", "Graphic Design, Photography & Fashion History",
     "艺术学、建筑与设计", "空间建筑与造物设计", "canon",
     [("art_design", 0.75), ("history_of_art", 0.25)],
     ["history of photography", "fashion studies", "graphic design", "typography"],
     "Victoria and Albert Museum London fashion exhibition hall"),
    # 子群 3: 影像、声音与表演艺术
    ("34", "film-theory-cinema", "电影理论与世界电影史", "Film Theory & World Cinema History",
     "艺术学、建筑与设计", "影像、声音与表演艺术", "canon",
     [("communication_media", 0.5), ("performing_arts", 0.5)],
     ["film studies", "cinema history", "film theory"],
     "vintage 35mm cinema film projector theater"),
    ("35", "musicology-sound", "现代音乐学与声音研究", "Musicology & Sound Studies",
     "艺术学、建筑与设计", "影像、声音与表演艺术", "canon",
     [("performing_arts", 1.0)],
     ["musicology", "ethnomusicology", "sound studies"],
     "Elbphilharmonie Hamburg concert hall interior"),
    ("36", "theatre-dance-performing-arts", "戏剧、舞蹈与表演艺术学", "Theatre, Dance & Performance Studies",
     "艺术学、建筑与设计", "影像、声音与表演艺术", "canon",
     [("performing_arts", 1.0)],
     ["theatre studies", "performance studies", "dramaturgy", "dance studies"],
     "Royal Opera House Covent Garden auditorium stage"),

    # ==================== Ⅴ. 经济学 (37-46) ====================
    # 子群 1: 核心理论与计量方法
    ("37", "microeconomics-game-theory", "微观经济学与博弈论", "Microeconomics & Game Theory",
     "经济学", "核心理论与计量方法", "empirical",
     [("economics", 1.0)],
     ["game theory", "microeconomics", "auction theory"],
     "chess board strategy pieces wooden table"),
    ("38", "macroeconomics", "宏观经济学与货币理论", "Macroeconomics & Monetary Theory",
     "经济学", "核心理论与计量方法", "empirical",
     [("economics", 1.0)],
     ["macroeconomics", "monetary policy", "business cycles"],
     "Bank of England Threadneedle Street London"),
    ("39", "econometrics-causality", "计量经济学与因果推断", "Econometrics & Causal Inference",
     "经济学", "核心理论与计量方法", "empirical",
     [("economics", 1.0)],
     ["econometrics", "causal inference", "panel data"],
     "MIT Great Dome Killian Court Cambridge"),
    # 子群 2: 金融、贸易与增长发展
    ("40", "modern-finance", "金融经济学与资产定价", "Financial Economics & Asset Pricing",
     "经济学", "金融、贸易与增长发展", "empirical",
     [("accounting_finance", 0.7), ("economics", 0.3)],
     ["asset pricing", "corporate finance", "financial markets"],
     "New York Stock Exchange Wall Street facade"),
    ("41", "international-trade", "国际贸易与国际金融", "International Trade & International Finance",
     "经济学", "金融、贸易与增长发展", "empirical",
     [("economics", 0.75), ("business_management", 0.25)],
     ["international trade", "global value chains", "exchange rate economics"],
     "cargo container ship ocean maritime trade"),
    ("42", "institutional-dev-econ", "制度经济学与发展经济学", "Institutional & Development Economics",
     "经济学", "金融、贸易与增长发展", "empirical",
     [("economics", 0.6), ("development_studies", 0.4)],
     ["development economics", "institutional economics", "economic growth"],
     "container port shipping cranes global trade"),
    # 子群 3: 公共、劳动与前沿分支
    ("43", "public-economics-taxation", "公共经济学与财政税收", "Public Economics & Fiscal Taxation",
     "经济学", "公共、劳动与前沿分支", "empirical",
     [("economics", 0.75), ("social_policy", 0.25)],
     ["public economics", "fiscal policy", "optimal taxation", "public choice"],
     "US Treasury Building Washington DC classical colonnade"),
    ("44", "labor-economics-human-capital", "劳动经济学与人力资本", "Labor Economics & Human Capital",
     "经济学", "公共、劳动与前沿分支", "empirical",
     [("economics", 0.85), ("social_policy", 0.15)],
     ["labor economics", "human capital", "wage inequality", "unemployment economics"],
     "modern industrial engineers factory workforce workshop"),
    ("45", "behavioral-economics", "行为经济学与实验经济学", "Behavioral & Experimental Economics",
     "经济学", "公共、劳动与前沿分支", "empirical",
     [("economics", 0.7), ("psychology", 0.3)],
     ["behavioral economics", "experimental economics", "prospect theory"],
     "University of Chicago campus gothic architecture"),
    ("46", "environmental-climate-economics", "环境、资源与气候经济学", "Environmental, Resource & Climate Economics",
     "经济学", "公共、劳动与前沿分支", "empirical",
     [("economics", 0.75), ("geography", 0.25)],
     ["environmental economics", "climate change economics", "carbon pricing", "natural resource economics"],
     "offshore wind turbines renewable energy ocean horizon"),

    # ==================== Ⅵ. 管理学与现代商学 (47-52) ====================
    # 子群 1: 战略与组织基石
    ("47", "modern-management", "战略管理与企业理论", "Strategic Management & Theory of the Firm",
     "管理学与现代商学", "战略与组织基石", "empirical",
     [("business_management", 1.0)],
     ["strategic management", "competitive advantage", "theory of the firm"],
     "modern glass skyscraper financial district skyline"),
    ("48", "organizational-behavior-theory", "组织行为与组织理论", "Organizational Behavior & Organization Theory",
     "管理学与现代商学", "战略与组织基石", "empirical",
     [("business_management", 0.75), ("psychology", 0.25)],
     ["organizational behavior", "organization theory", "leadership management", "organizational culture"],
     "Harvard Business School Baker Library Boston"),
    # 子群 2: 市场、财务与运营职能
    ("49", "marketing-consumer-behavior", "市场营销与消费者行为", "Marketing & Consumer Behavior",
     "管理学与现代商学", "市场、财务与运营职能", "empirical",
     [("marketing", 0.7), ("business_management", 0.3)],
     ["marketing strategy", "consumer behavior", "brand equity", "pricing marketing"],
     "Times Square New York illuminated billboards commerce"),
    ("50", "accounting-corporate-governance", "会计、审计与公司治理", "Accounting, Auditing & Corporate Governance",
     "管理学与现代商学", "市场、财务与运营职能", "empirical",
     [("accounting_finance", 1.0)],
     ["financial accounting", "auditing", "corporate governance", "earnings management"],
     "City of London financial district architecture glass"),
    ("51", "operations-supply-chain", "运营管理与全球供应链", "Operations Management & Global Supply Chains",
     "管理学与现代商学", "市场、财务与运营职能", "empirical",
     [("business_management", 1.0)],
     ["supply chain management", "operations management", "lean manufacturing", "inventory control"],
     "Rotterdam container terminal automated logistics port"),
    # 子群 3: 创新与增长前沿
    ("52", "innovation-entrepreneurship", "创新管理与创业学", "Innovation Management & Entrepreneurship",
     "管理学与现代商学", "创新与增长前沿", "empirical",
     [("business_management", 0.8), ("economics", 0.2)],
     ["innovation management", "entrepreneurship", "venture capital", "open innovation"],
     "Silicon Valley modern tech campus architecture California"),

    # ==================== Ⅶ. 政治学与国际关系 (53-58) ====================
    # 子群 1: 国内政治与公共治理
    ("53", "comparative-politics", "比较政治学与国家理论", "Comparative Politics & State Theory",
     "政治学与国际关系", "国内政治与公共治理", "balanced",
     [("politics", 1.0)],
     ["comparative politics", "democratization", "state formation"],
     "Palace of Westminster Parliament London"),
    ("54", "public-policy-governance", "公共行政与公共政策学", "Public Administration & Public Policy",
     "政治学与国际关系", "国内政治与公共治理", "empirical",
     [("social_policy", 0.7), ("politics", 0.3)],
     ["public policy", "public administration", "governance"],
     "London School of Economics campus architecture"),
    # 子群 2: 国际体系与战略安全
    ("55", "international-relations", "国际关系理论", "International Relations Theory",
     "政治学与国际关系", "国际体系与战略安全", "balanced",
     [("politics", 1.0)],
     ["international relations", "realism liberalism constructivism", "foreign policy"],
     "United Nations Headquarters New York Secretariat"),
    ("56", "geopolitics-strategic-studies", "地缘政治与战略安全研究", "Geopolitics & Strategic Security Studies",
     "政治学与国际关系", "国际体系与战略安全", "balanced",
     [("politics", 0.75), ("geography", 0.25)],
     ["geopolitics", "security studies", "strategic studies", "nuclear deterrence"],
     "Suez Canal maritime chokepoint satellite aerial view"),
    ("57", "global-governance-orgs", "全球治理与国际组织", "Global Governance & International Organizations",
     "政治学与国际关系", "国际体系与战略安全", "balanced",
     [("politics", 0.7), ("law", 0.3)],
     ["global governance", "international organizations", "multilateralism", "international regimes"],
     "World Trade Organization Geneva Lake Leman building"),
    ("58", "peace-conflict-studies", "和平与冲突研究", "Peace & Conflict Studies",
     "政治学与国际关系", "国际体系与战略安全", "balanced",
     [("politics", 0.75), ("sociology", 0.25)],
     ["peace studies", "conflict resolution", "civil war studies", "peacekeeping"],
     "Oslo City Hall Nobel Peace Prize venue Norway"),

    # ==================== Ⅷ. 法学与犯罪学 (59-66) ====================
    # 子群 1: 法学基石与公私法支柱
    ("59", "jurisprudence-rule-of-law", "法理学与法哲学", "Jurisprudence & Legal Philosophy",
     "法学与犯罪学", "法学基石与公私法支柱", "balanced",
     [("law", 1.0)],
     ["jurisprudence", "legal philosophy", "legal positivism", "rule of law"],
     "Peace Palace The Hague International Court"),
    ("60", "constitutional-admin-law", "宪法学与行政法学", "Constitutional & Administrative Law",
     "法学与犯罪学", "法学基石与公私法支柱", "balanced",
     [("law", 0.8), ("politics", 0.2)],
     ["constitutional law", "administrative law", "judicial review", "separation of powers"],
     "Supreme Court of the United States marble facade"),
    ("61", "civil-commercial-corporate-law", "民商法与公司法学", "Civil, Commercial & Corporate Law",
     "法学与犯罪学", "法学基石与公私法支柱", "balanced",
     [("law", 0.8), ("business_management", 0.2)],
     ["contract law", "corporate law", "commercial law", "tort law"],
     "Royal Courts of Justice Strand London gothic facade"),
    ("62", "intellectual-property-law", "知识产权法学", "Intellectual Property Law",
     "法学与犯罪学", "法学基石与公私法支柱", "balanced",
     [("law", 1.0)],
     ["intellectual property law", "patent law", "copyright law", "trademark law"],
     "World Intellectual Property Organization WIPO Geneva building"),
    # 子群 2: 刑事司法与国际法
    ("63", "criminal-law-criminology", "刑法学与现代犯罪学", "Criminal Law & Criminology",
     "法学与犯罪学", "刑事司法与国际法", "empirical",
     [("law", 0.55), ("sociology", 0.45)],
     ["criminology", "criminal justice", "criminal law", "penology"],
     "Old Bailey Central Criminal Court London dome"),
    ("64", "international-law", "国际法学与商事仲裁", "International Law & Commercial Arbitration",
     "法学与犯罪学", "刑事司法与国际法", "balanced",
     [("law", 0.75), ("politics", 0.25)],
     ["international law", "human rights law", "international arbitration"],
     "Palais des Nations Geneva United Nations"),
    # 子群 3: 经济规制与数字前沿法
    ("65", "law-and-economics", "法律经济学与竞争法学", "Law & Economics and Competition Law",
     "法学与犯罪学", "经济规制与数字前沿法", "empirical",
     [("law", 0.6), ("economics", 0.4)],
     ["law and economics", "antitrust law", "competition law"],
     "European Court of Justice Luxembourg architecture"),
    ("66", "digital-law-ai-gov", "数字法学与算法治理", "Digital Law & Algorithmic Governance",
     "法学与犯罪学", "经济规制与数字前沿法", "balanced",
     [("law", 0.65), ("social_policy", 0.35)],
     ["data privacy law", "algorithmic governance", "AI regulation law"],
     "European Parliament Brussels Hemicycle interior"),

    # ==================== Ⅸ. 社会学与人类学 (67-73) ====================
    # 子群 1: 核心理论与人类学传统
    ("67", "social-theory", "现代社会理论与批判理论", "Modern Social & Critical Theory",
     "社会学与人类学", "核心理论与人类学传统", "balanced",
     [("sociology", 0.75), ("philosophy", 0.25)],
     ["social theory", "critical theory", "sociological theory"],
     "Goethe University Frankfurt IG Farben Building"),
    ("68", "cultural-anthropology", "文化人类学与民族志", "Cultural Anthropology & Ethnography",
     "社会学与人类学", "核心理论与人类学传统", "canon",
     [("anthropology", 1.0)],
     ["cultural anthropology", "ethnography", "social anthropology"],
     "Musee du quai Branly Paris ethnography"),
    # 子群 2: 结构、网络与生命历程
    ("69", "social-stratification-demo", "社会分层与现代人口学", "Social Stratification & Demography",
     "社会学与人类学", "结构、网络与生命历程", "empirical",
     [("sociology", 0.7), ("social_policy", 0.3)],
     ["social stratification", "social mobility", "demography"],
     "high density residential apartment buildings city"),
    ("70", "economic-network-soc", "经济社会学与社会网络分析", "Economic Sociology & Social Network Analysis",
     "社会学与人类学", "结构、网络与生命历程", "empirical",
     [("sociology", 0.7), ("economics", 0.3)],
     ["economic sociology", "social network analysis", "social capital"],
     "Columbia University Low Memorial Library New York"),
    ("71", "family-gender-sociology", "家庭、性别与生命历程", "Sociology of Family, Gender & Life Course",
     "社会学与人类学", "结构、网络与生命历程", "balanced",
     [("sociology", 1.0)],
     ["gender studies", "sociology of family", "feminist theory"],
     "European public square people walking city life"),
    # 子群 3: 福利制度与健康社会
    ("72", "social-policy-welfare-work", "社会政策、福利国家与社会工作", "Social Policy, Welfare State & Social Work",
     "社会学与人类学", "福利制度与健康社会", "empirical",
     [("social_policy", 0.65), ("sociology", 0.35)],
     ["welfare state", "social policy", "social work", "social protection"],
     "Stockholm Sweden Nordic civic architecture waterfront"),
    ("73", "medical-sociology-health-humanities", "医学社会学与健康人文", "Medical Sociology & Health Humanities",
     "社会学与人类学", "福利制度与健康社会", "empirical",
     [("sociology", 0.65), ("social_policy", 0.35)],
     ["medical sociology", "health inequalities", "social determinants of health", "health humanities"],
     "World Health Organization headquarters Geneva building"),

    # ==================== Ⅹ. 人文地理与区域研究 (74-77) ====================
    # 子群 1: 空间经济与城市格局
    ("74", "human-economic-geography", "人文地理学与经济地理", "Human & Economic Geography",
     "人文地理与区域研究", "空间经济与城市格局", "empirical",
     [("geography", 1.0)],
     ["economic geography", "human geography", "spatial analysis", "regional development"],
     "aerial view European river port city geography"),
    ("75", "urban-sociology", "城市社会学与空间理论", "Urban Sociology & Spatial Theory",
     "人文地理与区域研究", "空间经济与城市格局", "balanced",
     [("sociology", 0.55), ("geography", 0.45)],
     ["urban sociology", "gentrification", "urbanization", "spatial theory"],
     "Tokyo Shibuya crossing urban metropolis"),
    # 子群 2: 跨界流动与区域文明
    ("76", "migration-mobility-geography", "人口迁徙与全球化地理", "Migration, Mobility & Globalization Geography",
     "人文地理与区域研究", "跨界流动与区域文明", "empirical",
     [("geography", 0.55), ("development_studies", 0.45)],
     ["international migration", "diaspora studies", "transnationalism", "border studies"],
     "international airport departure terminal travelers concourse"),
    ("77", "area-studies-civilizations", "区域国别与跨文明研究", "Area Studies & Cross-Civilizational Studies",
     "人文地理与区域研究", "跨界流动与区域文明", "canon",
     [("modern_languages", 0.4), ("politics", 0.3), ("history", 0.3)],
     ["area studies", "east asian studies", "middle east studies", "latin american studies"],
     "SOAS University of London Russell Square campus"),

    # ==================== Ⅺ. 心理学与认知科学 (78-85) ====================
    # 子群 1: 心智机制与生物基础
    ("78", "cognitive-revolution", "认知心理学与认知科学", "Cognitive Psychology & Cognitive Science",
     "心理学与认知科学", "心智机制与生物基础", "empirical",
     [("psychology", 1.0)],
     ["cognitive psychology", "working memory", "cognitive science"],
     "Stanford University Main Quad architecture"),
    ("79", "neuropsychology-decision", "神经心理学与决策科学", "Neuropsychology & Decision Science",
     "心理学与认知科学", "心智机制与生物基础", "empirical",
     [("psychology", 1.0)],
     ["neuropsychology", "decision making", "cognitive neuroscience"],
     "functional MRI brain scan neuroimaging"),
    # 子群 2: 发展、社会与人格测量
    ("80", "developmental-edu-psych", "发展心理学", "Developmental Psychology",
     "心理学与认知科学", "发展、社会与人格测量", "empirical",
     [("psychology", 0.8), ("education", 0.2)],
     ["developmental psychology", "child development", "cognitive development"],
     "University of Geneva historic building"),
    ("81", "social-psychology", "社会心理学与社会认知", "Social Psychology & Social Cognition",
     "心理学与认知科学", "发展、社会与人格测量", "empirical",
     [("psychology", 1.0)],
     ["social psychology", "social cognition", "intergroup relations"],
     "crowd people walking city plaza aerial"),
    ("82", "personality-psychometrics", "人格心理学与心理测量学", "Personality Psychology & Psychometrics",
     "心理学与认知科学", "发展、社会与人格测量", "empirical",
     [("psychology", 1.0)],
     ["personality psychology", "psychometrics", "item response theory", "big five personality"],
     "University of Minnesota Northrop Auditorium campus"),
    ("83", "evolutionary-crosscultural", "进化与跨文化心理学", "Evolutionary & Cross-Cultural Psychology",
     "心理学与认知科学", "发展、社会与人格测量", "empirical",
     [("psychology", 0.7), ("anthropology", 0.3)],
     ["evolutionary psychology", "cross-cultural psychology", "cultural psychology"],
     "University of Michigan Ann Arbor Law Quad"),
    # 子群 3: 临床干预与组织应用
    ("84", "clinical-psychotherapy", "临床心理学与心理治疗学", "Clinical Psychology & Psychotherapy",
     "心理学与认知科学", "临床干预与组织应用", "empirical",
     [("psychology", 1.0)],
     ["psychotherapy", "clinical psychology", "cognitive behavioral therapy"],
     "Sigmund Freud Museum Vienna Berggasse"),
    ("85", "positive-psychology", "积极心理学与工业组织心理", "Positive & Industrial-Organizational Psychology",
     "心理学与认知科学", "临床干预与组织应用", "empirical",
     [("psychology", 0.75), ("business_management", 0.25)],
     ["positive psychology", "subjective well-being", "industrial organizational psychology"],
     "University of Pennsylvania College Hall campus"),

    # ==================== Ⅻ. 教育学 (86-89) ====================
    # 子群 1: 理论基础与高等教育
    ("86", "education-philosophy-curriculum", "教育哲学与课程教学论", "Philosophy of Education, Curriculum & Pedagogy",
     "教育学", "理论基础与高等教育", "balanced",
     [("education", 1.0)],
     ["philosophy of education", "curriculum studies", "pedagogy", "didactics"],
     "Teachers College Columbia University New York architecture"),
    ("87", "higher-education-studies", "高等教育学与现代大学制度", "Higher Education Studies & Research Universities",
     "教育学", "理论基础与高等教育", "empirical",
     [("education", 1.0)],
     ["higher education", "academic governance", "research university", "university rankings"],
     "Humboldt University Berlin historic main building"),
    # 子群 2: 实证政策与学习前沿
    ("88", "comparative-education-policy", "比较教育与教育政策研究", "Comparative Education & Education Policy",
     "教育学", "实证政策与学习前沿", "empirical",
     [("education", 0.75), ("social_policy", 0.25)],
     ["comparative education", "education policy", "educational inequality", "PISA assessment"],
     "University of Helsinki Finland modern library Oodi"),
    ("89", "learning-sciences-edtech", "学习科学与教育技术学", "Learning Sciences & Educational Technology",
     "教育学", "实证政策与学习前沿", "empirical",
     [("education", 0.7), ("psychology", 0.3)],
     ["learning sciences", "educational technology", "computer supported collaborative learning", "online learning"],
     "modern university lecture hall digital screen students"),

    # ==================== ⅩⅢ. 新闻传播、媒介与信息科学 (90-96) ====================
    # 子群 1: 媒介、新闻与战略传播
    ("90", "media-communication", "媒介理论与传播学史", "Media Theory & Communication Studies",
     "新闻传播、媒介与信息科学", "媒介、新闻与战略传播", "balanced",
     [("communication_media", 1.0)],
     ["media studies", "communication theory", "mass media"],
     "television broadcast studio control room"),
    ("91", "journalism-public-opinion", "新闻学与公共舆论研究", "Journalism & Public Opinion Studies",
     "新闻传播、媒介与信息科学", "媒介、新闻与战略传播", "balanced",
     [("communication_media", 0.75), ("politics", 0.25)],
     ["journalism", "public opinion", "political communication"],
     "newspaper printing press vintage journalism"),
    ("92", "strategic-comm-advertising-pr", "战略传播、广告与公关研究", "Strategic Communication, Advertising & Public Relations",
     "新闻传播、媒介与信息科学", "媒介、新闻与战略传播", "empirical",
     [("communication_media", 0.6), ("marketing", 0.4)],
     ["public relations", "advertising research", "strategic communication", "crisis communication"],
     "Madison Avenue New York skyscrapers urban street"),
    # 子群 2: 数字平台、情报与计算人文
    ("93", "digital-sociology", "数字社会与平台传播研究", "Digital Society & Platform Communication",
     "新闻传播、媒介与信息科学", "数字平台、情报与计算人文", "empirical",
     [("communication_media", 0.55), ("sociology", 0.45)],
     ["digital sociology", "social media society", "platform economy", "computational communication"],
     "city commuters smartphones subway modern society"),
    ("94", "library-info-scientometrics", "图书情报、档案与科学计量学", "Library, Archival & Information Science (Scientometrics)",
     "新闻传播、媒介与信息科学", "数字平台、情报与计算人文", "empirical",
     [("library_information_management", 0.8), ("communication_media", 0.2)],
     ["information science", "bibliometrics", "scientometrics", "archival science", "library science"],
     "Library of Congress Main Reading Room Washington DC"),
    ("95", "digital-humanities", "数字人文与计算文化研究", "Digital Humanities & Computational Cultural Studies",
     "新闻传播、媒介与信息科学", "数字平台、情报与计算人文", "empirical",
     [("linguistics", 0.4), ("history", 0.3), ("communication_media", 0.3)],
     ["digital humanities", "cultural analytics", "text mining humanities"],
     "Bibliotheque nationale de France Paris reading room"),
    # 子群 3: 大众文化与新兴媒介
    ("96", "cultural-studies-pop", "文化研究、流行文化与游戏研究", "Cultural Studies, Global Pop Culture & Game Studies",
     "新闻传播、媒介与信息科学", "大众文化与新兴媒介", "canon",
     [("communication_media", 0.5), ("sociology", 0.5)],
     ["cultural studies", "popular culture", "game studies", "video game culture"],
     "Centre Pompidou Paris modern culture architecture"),
]

FIELDS_H: list[dict] = []
for (idx, slug, name_zh, name_en, domain_zh, subgroup_zh, profile,
     qs_subjects, openalex_queries, photo_query) in _RAW_FIELDS_96:
    dmeta = DOMAIN_META_MAP[domain_zh]
    FIELDS_H.append({
        "index": idx,
        "slug": slug,
        "is_legacy_60": slug in LEGACY_60_SLUGS,
        "name_zh": name_zh,
        "name_en": name_en,
        "part_id": dmeta["part_id"],
        "part_zh": "上篇 · 人文与艺术" if dmeta["part_id"] == "humanities" else "下篇 · 社会科学",
        "domain_roman": dmeta["roman"],
        "domain_zh": domain_zh,
        "domain_en": dmeta["name_en"],
        "domain_std": dmeta["std_code"],
        "domain_color": dmeta["color"],
        "subgroup_zh": subgroup_zh,
        "profile": profile,
        "qs_subjects": qs_subjects,
        "openalex_queries": openalex_queries,
        "photo_query": photo_query,
    })

FIELDS_BY_SLUG = {f["slug"]: f for f in FIELDS_H}
NEW_36_FIELDS = [f for f in FIELDS_H if not f["is_legacy_60"]]
LEGACY_60_FIELDS = [f for f in FIELDS_H if f["is_legacy_60"]]


def validate_catalog() -> dict:
    assert len(DOMAINS_H_META) == 13, f"Expected 13 domains, got {len(DOMAINS_H_META)}"
    assert len(FIELDS_H) == 96, f"Expected 96 fields, got {len(FIELDS_H)}"
    slugs = [f["slug"] for f in FIELDS_H]
    assert len(set(slugs)) == 96, "Duplicate slugs detected!"
    missing_legacy = LEGACY_60_SLUGS - set(slugs)
    assert not missing_legacy, f"Missing legacy slugs: {missing_legacy}"
    assert len(LEGACY_60_FIELDS) == 60, f"Expected 60 legacy fields, got {len(LEGACY_60_FIELDS)}"
    assert len(NEW_36_FIELDS) == 36, f"Expected 36 new fields, got {len(NEW_36_FIELDS)}"
    subgroups = set((f["domain_zh"], f["subgroup_zh"]) for f in FIELDS_H)
    hum_cnt = sum(1 for f in FIELDS_H if f["part_id"] == "humanities")
    soc_cnt = sum(1 for f in FIELDS_H if f["part_id"] == "social_sciences")
    return {
        "domains": len(DOMAINS_H_META),
        "subgroups": len(subgroups),
        "total_fields": len(FIELDS_H),
        "humanities_fields": hum_cnt,
        "social_sciences_fields": soc_cnt,
        "legacy_reused": len(LEGACY_60_FIELDS),
        "new_fields": len(NEW_36_FIELDS),
    }


if __name__ == "__main__":
    stats = validate_catalog()
    print("Catalog v2.0 (13x96) validated successfully:")
    for k, v in stats.items():
        print(f"  {k}: {v}")
