#!/usr/bin/env python3
"""
Master Catalog for 《人类现代人文社科实力图谱 (1950–2026)》.
8 balanced domains x 60 core humanities & social science fields.
Single Source of Truth for slugs, titles, domain accents, and Wikimedia photo queries.
"""

DOMAINS_H = [
    ("哲学与思想方法", "#F0B94B"),
    ("历史与文明考古", "#FF8A65"),
    ("经济学与管理科学", "#4EE0B0"),
    ("政治、法学与全球治理", "#F483AD"),
    ("社会学与人类学", "#5B9CF6"),
    ("心理学与认知科学", "#76CC5C"),
    ("语言、文学与传播学", "#A67CE0"),
    ("艺术、建筑与文化研究", "#45D0E6"),
]

DOMAIN_COLOR_MAP = dict(DOMAINS_H)

FIELDS_H = [
    # ==================== Ⅰ. 哲学与思想方法 (01-07) ====================
    {"index": "01", "slug": "analytic-philosophy", "name_zh": "分析哲学与语言转向", "name_en": "Analytic Philosophy & Linguistic Turn", "domain_zh": "哲学与思想方法", "photo_query": "University of Oxford Radcliffe Camera library architecture"},
    {"index": "02", "slug": "continental-philosophy", "name_zh": "欧陆哲学与法国理论", "name_en": "Continental Philosophy & French Theory", "domain_zh": "哲学与思想方法", "photo_query": "Sorbonne University Paris courtyard facade"},
    {"index": "03", "slug": "ethics-bioethics", "name_zh": "伦理学与生命伦理学", "name_en": "Ethics & Bioethics", "domain_zh": "哲学与思想方法", "photo_query": "Princeton University Nassau Hall campus"},
    {"index": "04", "slug": "political-philosophy", "name_zh": "政治哲学与正义理论", "name_en": "Political Philosophy & Theories of Justice", "domain_zh": "哲学与思想方法", "photo_query": "Harvard University Widener Library architecture"},
    {"index": "05", "slug": "philosophy-of-science", "name_zh": "科学哲学与技术哲学", "name_en": "Philosophy of Science & Technology", "domain_zh": "哲学与思想方法", "photo_query": "University of Vienna main building arcade"},
    {"index": "06", "slug": "philosophy-of-mind-ai", "name_zh": "心灵哲学与人工智能哲学", "name_en": "Philosophy of Mind & AI Philosophy", "domain_zh": "哲学与思想方法", "photo_query": "King's College Chapel Cambridge University"},
    {"index": "07", "slug": "east-asian-philosophy", "name_zh": "东亚哲学与比较哲学", "name_en": "East Asian & Comparative Philosophy", "domain_zh": "哲学与思想方法", "photo_query": "Peking University West Gate historic architecture"},

    # ==================== Ⅱ. 历史与文明考古 (08-15) ====================
    {"index": "08", "slug": "modern-archaeology", "name_zh": "现代考古学与古人类学", "name_en": "Modern Archaeology & Paleoanthropology", "domain_zh": "历史与文明考古", "photo_query": "archaeological excavation site ruins heritage"},
    {"index": "09", "slug": "global-history", "name_zh": "全球史与世界体系研究", "name_en": "Global History & World-Systems Studies", "domain_zh": "历史与文明考古", "photo_query": "historic world map atlas cartography museum"},
    {"index": "10", "slug": "economic-history", "name_zh": "经济史与计量史学", "name_en": "Economic History & Cliometrics", "domain_zh": "历史与文明考古", "photo_query": "historic steam locomotive industrial revolution museum"},
    {"index": "11", "slug": "social-microhistory", "name_zh": "社会史与微观史学", "name_en": "Social History & Microhistory", "domain_zh": "历史与文明考古", "photo_query": "historic archive library manuscripts shelves"},
    {"index": "12", "slug": "intellectual-history", "name_zh": "思想史与概念史", "name_en": "Intellectual & Conceptual History", "domain_zh": "历史与文明考古", "photo_query": "Trinity College Library Dublin Long Room"},
    {"index": "13", "slug": "history-of-science-med", "name_zh": "科技史与医学社会史", "name_en": "History of Science & Medicine", "domain_zh": "历史与文明考古", "photo_query": "historic brass armillary sphere observatory museum"},
    {"index": "14", "slug": "environmental-history", "name_zh": "环境史与气候文明史", "name_en": "Environmental & Climate History", "domain_zh": "历史与文明考古", "photo_query": "ancient terraced fields agriculture landscape"},
    {"index": "15", "slug": "cultural-heritage-museology", "name_zh": "遗产研究与博物馆学", "name_en": "Heritage Studies & Museology", "domain_zh": "历史与文明考古", "photo_query": "British Museum Great Court interior London"},

    # ==================== Ⅲ. 经济学与管理科学 (16-23) ====================
    {"index": "16", "slug": "microeconomics-game-theory", "name_zh": "微观经济学与博弈论", "name_en": "Microeconomics & Game Theory", "domain_zh": "经济学与管理科学", "photo_query": "chess board strategy pieces wooden table"},
    {"index": "17", "slug": "macroeconomics", "name_zh": "宏观经济学与货币理论", "name_en": "Macroeconomics & Monetary Theory", "domain_zh": "经济学与管理科学", "photo_query": "Bank of England Threadneedle Street London"},
    {"index": "18", "slug": "econometrics-causality", "name_zh": "计量经济学与因果推断", "name_en": "Econometrics & Causal Inference", "domain_zh": "经济学与管理科学", "photo_query": "MIT Great Dome Killian Court Cambridge"},
    {"index": "19", "slug": "modern-finance", "name_zh": "金融经济学与资产定价理论", "name_en": "Financial Economics & Asset Pricing Theory", "domain_zh": "经济学与管理科学", "photo_query": "New York Stock Exchange Wall Street facade"},
    {"index": "20", "slug": "international-trade", "name_zh": "国际贸易理论与价值链研究", "name_en": "International Trade Theory & GVC Studies", "domain_zh": "经济学与管理科学", "photo_query": "cargo container ship ocean maritime trade"},
    {"index": "21", "slug": "institutional-dev-econ", "name_zh": "制度经济学与发展经济学", "name_en": "Institutional & Development Economics", "domain_zh": "经济学与管理科学", "photo_query": "container port shipping cranes global trade"},
    {"index": "22", "slug": "behavioral-economics", "name_zh": "行为经济学与实验经济学", "name_en": "Behavioral & Experimental Economics", "domain_zh": "经济学与管理科学", "photo_query": "University of Chicago campus gothic architecture"},
    {"index": "23", "slug": "modern-management", "name_zh": "现代管理学与战略管理理论", "name_en": "Management Science & Strategic Management", "domain_zh": "经济学与管理科学", "photo_query": "modern glass skyscraper financial district skyline"},

    # ==================== Ⅳ. 政治、法学与全球治理 (24-30) ====================
    {"index": "24", "slug": "comparative-politics", "name_zh": "比较政治学与国家理论", "name_en": "Comparative Politics & State Theory", "domain_zh": "政治、法学与全球治理", "photo_query": "Palace of Westminster Parliament London"},
    {"index": "25", "slug": "public-policy-governance", "name_zh": "公共政策学与治理理论", "name_en": "Public Policy & Governance Theory", "domain_zh": "政治、法学与全球治理", "photo_query": "London School of Economics campus architecture"},
    {"index": "26", "slug": "international-relations", "name_zh": "国际关系理论", "name_en": "International Relations Theory", "domain_zh": "政治、法学与全球治理", "photo_query": "United Nations Headquarters New York Secretariat"},
    {"index": "27", "slug": "jurisprudence-rule-of-law", "name_zh": "法理学与法哲学", "name_en": "Jurisprudence & Legal Philosophy", "domain_zh": "政治、法学与全球治理", "photo_query": "Peace Palace The Hague International Court"},
    {"index": "28", "slug": "international-law", "name_zh": "国际法学与商事仲裁研究", "name_en": "International Law & Arbitration Studies", "domain_zh": "政治、法学与全球治理", "photo_query": "Palais des Nations Geneva United Nations"},
    {"index": "29", "slug": "law-and-economics", "name_zh": "法律经济学与竞争法学", "name_en": "Law & Economics and Competition Law", "domain_zh": "政治、法学与全球治理", "photo_query": "European Court of Justice Luxembourg architecture"},
    {"index": "30", "slug": "digital-law-ai-gov", "name_zh": "数字法学与算法治理研究", "name_en": "Digital Law & Algorithmic Governance", "domain_zh": "政治、法学与全球治理", "photo_query": "European Parliament Brussels Hemicycle interior"},

    # ==================== Ⅴ. 社会学与人类学 (31-37) ====================
    {"index": "31", "slug": "social-theory", "name_zh": "现代社会理论与批判理论", "name_en": "Modern Social & Critical Theory", "domain_zh": "社会学与人类学", "photo_query": "Goethe University Frankfurt IG Farben Building"},
    {"index": "32", "slug": "cultural-anthropology", "name_zh": "文化人类学与民族志", "name_en": "Cultural Anthropology & Ethnography", "domain_zh": "社会学与人类学", "photo_query": "Musee du quai Branly Paris ethnography"},
    {"index": "33", "slug": "social-stratification-demo", "name_zh": "社会分层与现代人口学", "name_en": "Social Stratification & Demography", "domain_zh": "社会学与人类学", "photo_query": "high density residential apartment buildings city"},
    {"index": "34", "slug": "economic-network-soc", "name_zh": "经济社会学与网络分析", "name_en": "Economic Sociology & Social Network Analysis", "domain_zh": "社会学与人类学", "photo_query": "Columbia University Low Memorial Library New York"},
    {"index": "35", "slug": "urban-sociology", "name_zh": "城市社会学与空间理论", "name_en": "Urban Sociology & Spatial Theory", "domain_zh": "社会学与人类学", "photo_query": "Tokyo Shibuya crossing urban metropolis"},
    {"index": "36", "slug": "family-gender-sociology", "name_zh": "家庭与性别社会学", "name_en": "Sociology of Family & Gender", "domain_zh": "社会学与人类学", "photo_query": "European public square people walking city life"},
    {"index": "37", "slug": "digital-sociology", "name_zh": "数字社会学与平台研究", "name_en": "Digital Sociology & Platform Studies", "domain_zh": "社会学与人类学", "photo_query": "city commuters smartphones subway modern society"},

    # ==================== Ⅵ. 心理学与认知科学 (38-44) ====================
    {"index": "38", "slug": "cognitive-revolution", "name_zh": "认知心理学与认知科学", "name_en": "Cognitive Psychology & Cognitive Science", "domain_zh": "心理学与认知科学", "photo_query": "Stanford University Main Quad architecture"},
    {"index": "39", "slug": "neuropsychology-decision", "name_zh": "神经心理学与决策科学", "name_en": "Neuropsychology & Decision Science", "domain_zh": "心理学与认知科学", "photo_query": "functional MRI brain scan neuroimaging"},
    {"index": "40", "slug": "developmental-edu-psych", "name_zh": "发展心理学与学习科学", "name_en": "Developmental Psychology & Learning Sciences", "domain_zh": "心理学与认知科学", "photo_query": "University of Geneva historic building"},
    {"index": "41", "slug": "social-psychology", "name_zh": "社会心理学与社会认知", "name_en": "Social Psychology & Social Cognition", "domain_zh": "心理学与认知科学", "photo_query": "crowd people walking city plaza aerial"},
    {"index": "42", "slug": "evolutionary-crosscultural", "name_zh": "进化与跨文化心理学", "name_en": "Evolutionary & Cross-Cultural Psychology", "domain_zh": "心理学与认知科学", "photo_query": "University of Michigan Ann Arbor Law Quad"},
    {"index": "43", "slug": "clinical-psychotherapy", "name_zh": "临床心理学与心理治疗学", "name_en": "Clinical Psychology & Psychotherapy", "domain_zh": "心理学与认知科学", "photo_query": "Sigmund Freud Museum Vienna Berggasse"},
    {"index": "44", "slug": "positive-psychology", "name_zh": "积极心理学与幸福感研究", "name_en": "Positive Psychology & Well-Being Studies", "domain_zh": "心理学与认知科学", "photo_query": "University of Pennsylvania College Hall campus"},

    # ==================== Ⅶ. 语言、文学与传播学 (45-52) ====================
    {"index": "45", "slug": "modern-linguistics", "name_zh": "现代语言学与生成语法", "name_en": "Modern Linguistics & Generative Grammar", "domain_zh": "语言、文学与传播学", "photo_query": "Rosetta Stone British Museum inscription"},
    {"index": "46", "slug": "semiotics-narratology", "name_zh": "符号学与叙事学", "name_en": "Semiotics & Narratology", "domain_zh": "语言、文学与传播学", "photo_query": "University of Bologna historic portico library"},
    {"index": "47", "slug": "literary-theory", "name_zh": "文学理论与批评范式", "name_en": "Literary Theory & Criticism", "domain_zh": "语言、文学与传播学", "photo_query": "Yale University Beinecke Rare Book Library interior"},
    {"index": "48", "slug": "world-literature", "name_zh": "世界文学与比较文学研究", "name_en": "World & Comparative Literature Studies", "domain_zh": "语言、文学与传播学", "photo_query": "Stockholm Concert Hall Nobel Prize ceremony"},
    {"index": "49", "slug": "translation-studies", "name_zh": "翻译学与跨语际实践", "name_en": "Translation Studies & Cross-Lingual Practice", "domain_zh": "语言、文学与传播学", "photo_query": "United Nations simultaneous interpretation booth"},
    {"index": "50", "slug": "media-communication", "name_zh": "媒介理论与传播学", "name_en": "Media Theory & Communication Studies", "domain_zh": "语言、文学与传播学", "photo_query": "television broadcast studio control room"},
    {"index": "51", "slug": "journalism-public-opinion", "name_zh": "新闻学与公共舆论研究", "name_en": "Journalism & Public Opinion Studies", "domain_zh": "语言、文学与传播学", "photo_query": "newspaper printing press vintage journalism"},
    {"index": "52", "slug": "digital-humanities", "name_zh": "数字人文与计算文化研究", "name_en": "Digital Humanities & Computational Cultural Studies", "domain_zh": "语言、文学与传播学", "photo_query": "Bibliotheque nationale de France Paris reading room"},

    # ==================== Ⅷ. 艺术、建筑与文化研究 (53-60) ====================
    {"index": "53", "slug": "contemporary-art-history", "name_zh": "现当代艺术史与视觉研究", "name_en": "Contemporary Art History & Visual Studies", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Tate Modern Turbine Hall London gallery"},
    {"index": "54", "slug": "contemporary-architecture", "name_zh": "现当代建筑史与建筑理论", "name_en": "Modern & Contemporary Architectural Theory", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Guggenheim Museum Bilbao architecture wide"},
    {"index": "55", "slug": "urban-planning-landscape", "name_zh": "城市规划学与景观建筑学", "name_en": "Urban Planning & Landscape Architecture", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Barcelona Eixample aerial urban grid"},
    {"index": "56", "slug": "industrial-ux-design", "name_zh": "工业设计与交互设计史", "name_en": "Industrial & Interaction Design History", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Bauhaus Dessau building modernist architecture"},
    {"index": "57", "slug": "film-theory-cinema", "name_zh": "电影理论与世界电影史", "name_en": "Film Theory & World Cinema History", "domain_zh": "艺术、建筑与文化研究", "photo_query": "vintage 35mm cinema film projector theater"},
    {"index": "58", "slug": "musicology-sound", "name_zh": "现代音乐学与声音研究", "name_en": "Musicology & Sound Studies", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Elbphilharmonie Hamburg concert hall interior"},
    {"index": "59", "slug": "comparative-religion-myth", "name_zh": "比较宗教学与神话学", "name_en": "Comparative Religion & Mythology", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Hagia Sophia Istanbul dome interior architecture"},
    {"index": "60", "slug": "cultural-studies-pop", "name_zh": "文化研究与全球流行文化", "name_en": "Cultural Studies & Global Pop Culture", "domain_zh": "艺术、建筑与文化研究", "photo_query": "Centre Pompidou Paris modern culture architecture"},
]
