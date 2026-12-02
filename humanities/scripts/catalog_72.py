#!/usr/bin/env python3
"""
V3.0 Ultimate Master Catalog: 《人类现代人文社科实力图谱 (1950–2026)》
8 balanced domains x 9 civilization-pillar fields = 72 fields (6x12 summary matrix).
Each field either aggregates 1+ verified source slugs from full_96_data.json or
loads from enrich_72_new12.json (for the 12 newly promoted intellectual pillars).
"""

DOMAINS_72 = [
    ("哲学与人类思想基石", "#F0B94B"),
    ("历史、考古与文明记忆", "#FF8A65"),
    ("经济学、金融与商业文明", "#4EE0B0"),
    ("政治、法治与全球治理", "#F483AD"),
    ("社会、人类学与人文地理", "#5B9CF6"),
    ("心理学、认知与现代教育", "#76CC5C"),
    ("语言、文学与人类传播", "#A67CE0"),
    ("艺术、建筑与审美文明", "#45D0E6"),
]

DOMAIN_COLOR_72 = dict(DOMAINS_72)

FIELDS_72 = [
    # ==================== Ⅰ. 哲学与人类思想基石 (01-09) ====================
    {"index": "01", "slug": "analytic-philosophy", "name_zh": "分析哲学与逻辑学", "name_en": "Analytic Philosophy & Formal Logic", "domain_zh": "哲学与人类思想基石", "sources": ["analytic-philosophy", "formal-logic"]},
    {"index": "02", "slug": "continental-philosophy", "name_zh": "存在主义与现象学", "name_en": "Existentialism & Phenomenology", "domain_zh": "哲学与人类思想基石", "sources": ["continental-philosophy"]},
    {"index": "03", "slug": "postmodern-french-theory", "name_zh": "结构主义与后现代思潮", "name_en": "Structuralism, Deconstruction & Postmodernism", "domain_zh": "哲学与人类思想基石", "sources": [], "is_new12": True, "photo_query": "Bibliotheque Sainte Genevieve Paris reading room interior"},
    {"index": "04", "slug": "marxist-critical-philosophy", "name_zh": "马克思主义哲学与批判理论", "name_en": "Marxist Philosophy & Critical Theory", "domain_zh": "哲学与人类思想基石", "sources": [], "is_new12": True, "photo_query": "Humboldt University Berlin historic main building facade"},
    {"index": "05", "slug": "political-philosophy", "name_zh": "政治哲学与正义理论", "name_en": "Political Philosophy & Theories of Justice", "domain_zh": "哲学与人类思想基石", "sources": ["political-philosophy"]},
    {"index": "06", "slug": "philosophy-of-science", "name_zh": "科学哲学与心灵哲学", "name_en": "Philosophy of Science & Mind", "domain_zh": "哲学与人类思想基石", "sources": ["philosophy-of-science", "philosophy-of-mind-ai"]},
    {"index": "07", "slug": "ethics-bioethics", "name_zh": "伦理学与生命/科技伦理", "name_en": "Ethics, Bioethics & Tech Ethics", "domain_zh": "哲学与人类思想基石", "sources": ["ethics-bioethics"]},
    {"index": "08", "slug": "east-asian-philosophy", "name_zh": "东亚哲学与跨文明思想", "name_en": "East Asian & Comparative Philosophy", "domain_zh": "哲学与人类思想基石", "sources": ["east-asian-philosophy"]},
    {"index": "09", "slug": "eco-philosophy-anthropocene", "name_zh": "生态哲学与人类世思想", "name_en": "Ecological Philosophy & Anthropocene Thought", "domain_zh": "哲学与人类思想基石", "sources": [], "is_new12": True, "photo_query": "ancient temperate rainforest mist landscape nature"},

    # ==================== Ⅱ. 历史、考古与文明记忆 (10-18) ====================
    {"index": "10", "slug": "modern-archaeology", "name_zh": "现代考古学与人类起源", "name_en": "Modern Archaeology & Human Origins", "domain_zh": "历史、考古与文明记忆", "sources": ["modern-archaeology"]},
    {"index": "11", "slug": "classics-ancient-history", "name_zh": "古典学与古代文明史", "name_en": "Classics & Ancient Civilizations", "domain_zh": "历史、考古与文明记忆", "sources": ["classics-ancient-history"]},
    {"index": "12", "slug": "global-history", "name_zh": "全球史与世界体系", "name_en": "Global History & World-Systems", "domain_zh": "历史、考古与文明记忆", "sources": ["global-history"]},
    {"index": "13", "slug": "cold-war-contemporary-history", "name_zh": "现当代国际史与冷战史", "name_en": "Contemporary International & Cold War History", "domain_zh": "历史、考古与文明记忆", "sources": ["cold-war-contemporary-history"]},
    {"index": "14", "slug": "economic-history", "name_zh": "经济史与长期增长", "name_en": "Economic History & Long-Run Growth", "domain_zh": "历史、考古与文明记忆", "sources": ["economic-history"]},
    {"index": "15", "slug": "social-microhistory", "name_zh": "社会史、思想史与文化史", "name_en": "Social, Intellectual & Cultural History", "domain_zh": "历史、考古与文明记忆", "sources": ["social-microhistory", "intellectual-history"]},
    {"index": "16", "slug": "history-of-science-med", "name_zh": "科技史、医学史与环境史", "name_en": "History of Science, Medicine & Environment", "domain_zh": "历史、考古与文明记忆", "sources": ["history-of-science-med", "environmental-history"]},
    {"index": "17", "slug": "cultural-heritage-museology", "name_zh": "文化遗产与博物馆学", "name_en": "Cultural Heritage & Museology", "domain_zh": "历史、考古与文明记忆", "sources": ["cultural-heritage-museology"]},
    {"index": "18", "slug": "comparative-religion-myth", "name_zh": "世界宗教史与比较宗教学", "name_en": "World Religions & Comparative Religion", "domain_zh": "历史、考古与文明记忆", "sources": ["comparative-religion-myth"]},

    # ==================== Ⅲ. 经济学、金融与商业文明 (19-27) ====================
    {"index": "19", "slug": "macroeconomics", "name_zh": "宏观经济学与货币政策", "name_en": "Macroeconomics & Monetary Policy", "domain_zh": "经济学、金融与商业文明", "sources": ["macroeconomics", "public-economics-taxation"]},
    {"index": "20", "slug": "microeconomics-game-theory", "name_zh": "微观经济学与博弈论", "name_en": "Microeconomics & Game Theory", "domain_zh": "经济学、金融与商业文明", "sources": ["microeconomics-game-theory"]},
    {"index": "21", "slug": "econometrics-causality", "name_zh": "计量经济学与因果推断", "name_en": "Econometrics & Causal Inference", "domain_zh": "经济学、金融与商业文明", "sources": ["econometrics-causality"]},
    {"index": "22", "slug": "modern-finance", "name_zh": "现代金融与资本市场", "name_en": "Modern Finance & Capital Markets", "domain_zh": "经济学、金融与商业文明", "sources": ["modern-finance", "accounting-corporate-governance"]},
    {"index": "23", "slug": "international-trade", "name_zh": "国际贸易与全球产业链", "name_en": "International Trade & Global Value Chains", "domain_zh": "经济学、金融与商业文明", "sources": ["international-trade", "operations-supply-chain"]},
    {"index": "24", "slug": "institutional-dev-econ", "name_zh": "制度经济学与发展经济学", "name_en": "Institutional & Development Economics", "domain_zh": "经济学、金融与商业文明", "sources": ["institutional-dev-econ", "labor-economics-human-capital", "environmental-climate-economics"]},
    {"index": "25", "slug": "behavioral-economics", "name_zh": "行为经济学与实验经济学", "name_en": "Behavioral & Experimental Economics", "domain_zh": "经济学、金融与商业文明", "sources": ["behavioral-economics"]},
    {"index": "26", "slug": "political-economy-inequality", "name_zh": "政治经济学与不平等研究", "name_en": "Political Economy & Inequality Studies", "domain_zh": "经济学、金融与商业文明", "sources": [], "is_new12": True, "photo_query": "Paris School of Economics or historic European stock exchange hall"},
    {"index": "27", "slug": "modern-management", "name_zh": "现代管理学与创新战略", "name_en": "Modern Management & Innovation Strategy", "domain_zh": "经济学、金融与商业文明", "sources": ["modern-management", "organizational-behavior-theory", "marketing-consumer-behavior", "innovation-entrepreneurship"]},

    # ==================== Ⅳ. 政治、法治与全球治理 (28-36) ====================
    {"index": "28", "slug": "comparative-politics", "name_zh": "比较政治与国家治理", "name_en": "Comparative Politics & State Governance", "domain_zh": "政治、法治与全球治理", "sources": ["comparative-politics"]},
    {"index": "29", "slug": "public-policy-governance", "name_zh": "公共政策与公共行政", "name_en": "Public Policy & Public Administration", "domain_zh": "政治、法治与全球治理", "sources": ["public-policy-governance"]},
    {"index": "30", "slug": "international-relations", "name_zh": "国际关系理论", "name_en": "International Relations Theory", "domain_zh": "政治、法治与全球治理", "sources": ["international-relations"]},
    {"index": "31", "slug": "strategic-peace-studies", "name_zh": "军事战略、核威慑与和平研究", "name_en": "Strategic Studies, Deterrence & Peace Research", "domain_zh": "政治、法治与全球治理", "sources": ["geopolitics-strategic-studies", "peace-conflict-studies"], "is_new12": True, "photo_query": "United Nations Security Council chamber New York"},
    {"index": "32", "slug": "global-governance-orgs", "name_zh": "全球治理与国际组织", "name_en": "Global Governance & International Organizations", "domain_zh": "政治、法治与全球治理", "sources": ["global-governance-orgs"]},
    {"index": "33", "slug": "jurisprudence-rule-of-law", "name_zh": "法理学与宪政法治", "name_en": "Jurisprudence & Constitutional Rule of Law", "domain_zh": "政治、法治与全球治理", "sources": ["jurisprudence-rule-of-law", "constitutional-admin-law"]},
    {"index": "34", "slug": "law-and-economics", "name_zh": "民商法与市场竞争法", "name_en": "Commercial, Corporate & Competition Law", "domain_zh": "政治、法治与全球治理", "sources": ["law-and-economics", "civil-commercial-corporate-law"]},
    {"index": "35", "slug": "criminal-law-criminology", "name_zh": "刑法学与现代犯罪治理", "name_en": "Criminal Law & Modern Criminology", "domain_zh": "政治、法治与全球治理", "sources": ["criminal-law-criminology"]},
    {"index": "36", "slug": "international-law", "name_zh": "国际法与知识产权/数字法", "name_en": "International, IP & Digital Law", "domain_zh": "政治、法治与全球治理", "sources": ["international-law", "intellectual-property-law", "digital-law-ai-gov"]},

    # ==================== Ⅴ. 社会、人类学与人文地理 (37-45) ====================
    {"index": "37", "slug": "social-theory", "name_zh": "现代社会理论与社会网络", "name_en": "Modern Social Theory & Social Networks", "domain_zh": "社会、人类学与人文地理", "sources": ["social-theory", "economic-network-soc"]},
    {"index": "38", "slug": "cultural-anthropology", "name_zh": "文化人类学与民族志", "name_en": "Cultural Anthropology & Ethnography", "domain_zh": "社会、人类学与人文地理", "sources": ["cultural-anthropology"]},
    {"index": "39", "slug": "social-stratification-demo", "name_zh": "人口学与社会分层流动", "name_en": "Demography, Stratification & Migration", "domain_zh": "社会、人类学与人文地理", "sources": ["social-stratification-demo", "migration-mobility-geography"]},
    {"index": "40", "slug": "feminism-gender-theory", "name_zh": "女性主义与性别理论", "name_en": "Feminist Theory & Gender Studies", "domain_zh": "社会、人类学与人文地理", "sources": ["family-gender-sociology"], "is_new12": True, "photo_query": "Simone de Beauvoir footbridge Passerelle Paris Seine"},
    {"index": "41", "slug": "welfare-state-social-policy", "name_zh": "福利国家与社会政策", "name_en": "Welfare State & Social Policy", "domain_zh": "社会、人类学与人文地理", "sources": ["social-policy-welfare-work", "medical-sociology-health-humanities"], "is_new12": True, "photo_query": "Stockholm City Hall Sweden architecture waterfront"},
    {"index": "42", "slug": "postcolonial-global-south", "name_zh": "后殖民理论与全球南方思想", "name_en": "Postcolonial Theory & Global South Thought", "domain_zh": "社会、人类学与人文地理", "sources": [], "is_new12": True, "photo_query": "Bandung Gedung Merdeka historic conference building Indonesia"},
    {"index": "43", "slug": "human-economic-geography", "name_zh": "人文地理与经济地理", "name_en": "Human & Economic Geography", "domain_zh": "社会、人类学与人文地理", "sources": ["human-economic-geography"]},
    {"index": "44", "slug": "urban-sociology", "name_zh": "城市社会学与都市空间", "name_en": "Urban Sociology & Spatial Theory", "domain_zh": "社会、人类学与人文地理", "sources": ["urban-sociology"]},
    {"index": "45", "slug": "area-studies-civilizations", "name_zh": "区域国别与跨文明研究", "name_en": "Area Studies & Cross-Civilizational Studies", "domain_zh": "社会、人类学与人文地理", "sources": ["area-studies-civilizations"]},

    # ==================== Ⅵ. 心理学、认知与现代教育 (46-54) ====================
    {"index": "46", "slug": "cognitive-revolution", "name_zh": "认知心理学与心智科学", "name_en": "Cognitive Psychology & Mind Science", "domain_zh": "心理学、认知与现代教育", "sources": ["cognitive-revolution"]},
    {"index": "47", "slug": "neuropsychology-decision", "name_zh": "神经心理学与决策科学", "name_en": "Neuropsychology & Decision Science", "domain_zh": "心理学、认知与现代教育", "sources": ["neuropsychology-decision"]},
    {"index": "48", "slug": "social-psychology", "name_zh": "社会心理学与群体行为", "name_en": "Social Psychology & Group Behavior", "domain_zh": "心理学、认知与现代教育", "sources": ["social-psychology"]},
    {"index": "49", "slug": "developmental-edu-psych", "name_zh": "发展心理学与人格测量", "name_en": "Developmental Psychology & Psychometrics", "domain_zh": "心理学、认知与现代教育", "sources": ["developmental-edu-psych", "personality-psychometrics"]},
    {"index": "50", "slug": "clinical-psychotherapy", "name_zh": "临床心理与现代心理治疗", "name_en": "Clinical Psychology & Psychotherapy", "domain_zh": "心理学、认知与现代教育", "sources": ["clinical-psychotherapy"]},
    {"index": "51", "slug": "psychoanalysis-depth-psych", "name_zh": "精神分析与深层心理学", "name_en": "Psychoanalysis & Depth Psychology", "domain_zh": "心理学、认知与现代教育", "sources": [], "is_new12": True, "photo_query": "Sigmund Freud Museum London study couch books"},
    {"index": "52", "slug": "evolutionary-crosscultural", "name_zh": "进化心理与跨文化心理", "name_en": "Evolutionary & Cross-Cultural Psychology", "domain_zh": "心理学、认知与现代教育", "sources": ["evolutionary-crosscultural"]},
    {"index": "53", "slug": "positive-psychology", "name_zh": "积极心理学与幸福科学", "name_en": "Positive Psychology & Science of Well-Being", "domain_zh": "心理学、认知与现代教育", "sources": ["positive-psychology"]},
    {"index": "54", "slug": "education-university-system", "name_zh": "现代教育学与研究型大学制度", "name_en": "Modern Education & Research Universities", "domain_zh": "心理学、认知与现代教育", "sources": ["higher-education-studies", "education-philosophy-curriculum", "comparative-education-policy", "learning-sciences-edtech"]},

    # ==================== Ⅶ. 语言、文学与人类传播 (55-63) ====================
    {"index": "55", "slug": "modern-linguistics", "name_zh": "现代语言学", "name_en": "Modern Linguistics", "domain_zh": "语言、文学与人类传播", "sources": ["modern-linguistics", "sociolinguistics-pragmatics", "applied-linguistics-sla", "computational-corpus-linguistics"]},
    {"index": "56", "slug": "literary-theory", "name_zh": "文学理论、符号学与叙事学", "name_en": "Literary Theory, Semiotics & Narratology", "domain_zh": "语言、文学与人类传播", "sources": ["literary-theory", "semiotics-narratology"]},
    {"index": "57", "slug": "world-literature", "name_zh": "世界文学与比较文学", "name_en": "World & Comparative Literature", "domain_zh": "语言、文学与人类传播", "sources": ["world-literature"]},
    {"index": "58", "slug": "translation-studies", "name_zh": "翻译学与跨语际交流", "name_en": "Translation Studies & Cross-Lingual Practice", "domain_zh": "语言、文学与人类传播", "sources": ["translation-studies"]},
    {"index": "59", "slug": "mythology-folklore-oral", "name_zh": "神话学、民俗学与口头传统", "name_en": "Mythology, Folklore & Oral Traditions", "domain_zh": "语言、文学与人类传播", "sources": [], "is_new12": True, "photo_query": "ancient Greek mythology marble relief sculpture museum"},
    {"index": "60", "slug": "media-communication", "name_zh": "媒介理论与大众传播", "name_en": "Media Theory & Mass Communication", "domain_zh": "语言、文学与人类传播", "sources": ["media-communication", "strategic-comm-advertising-pr"]},
    {"index": "61", "slug": "journalism-public-opinion", "name_zh": "新闻学与公共舆论", "name_en": "Journalism & Public Opinion", "domain_zh": "语言、文学与人类传播", "sources": ["journalism-public-opinion"]},
    {"index": "62", "slug": "digital-humanities", "name_zh": "数字文明与信息社会", "name_en": "Digital Civilization & Information Society", "domain_zh": "语言、文学与人类传播", "sources": ["digital-humanities", "digital-sociology", "library-info-scientometrics"]},
    {"index": "63", "slug": "cultural-studies-pop", "name_zh": "文化研究与消费社会理论", "name_en": "Cultural Studies & Consumer Society", "domain_zh": "语言、文学与人类传播", "sources": ["cultural-studies-pop"]},

    # ==================== Ⅷ. 艺术、建筑与审美文明 (64-72) ====================
    {"index": "64", "slug": "contemporary-art-history", "name_zh": "美学与现当代艺术史", "name_en": "Aesthetics & Contemporary Art History", "domain_zh": "艺术、建筑与审美文明", "sources": ["contemporary-art-history", "aesthetics-art-theory"]},
    {"index": "65", "slug": "contemporary-architecture", "name_zh": "现代与当代建筑学", "name_en": "Modern & Contemporary Architecture", "domain_zh": "艺术、建筑与审美文明", "sources": ["contemporary-architecture"]},
    {"index": "66", "slug": "urban-planning-landscape", "name_zh": "城市规划与景观设计", "name_en": "Urban Planning & Landscape Architecture", "domain_zh": "艺术、建筑与审美文明", "sources": ["urban-planning-landscape"]},
    {"index": "67", "slug": "film-theory-cinema", "name_zh": "电影艺术与世界电影史", "name_en": "Film Theory & World Cinema History", "domain_zh": "艺术、建筑与审美文明", "sources": ["film-theory-cinema"]},
    {"index": "68", "slug": "photography-documentary", "name_zh": "摄影艺术与纪录片美学", "name_en": "Photography Art & Documentary Aesthetics", "domain_zh": "艺术、建筑与审美文明", "sources": ["visual-design-photo-fashion"], "is_new12": True, "photo_query": "vintage Leica rangefinder film camera lens closeup"},
    {"index": "69", "slug": "musicology-sound", "name_zh": "音乐学与现代声音文化", "name_en": "Musicology & Modern Sound Culture", "domain_zh": "艺术、建筑与审美文明", "sources": ["musicology-sound"]},
    {"index": "70", "slug": "theatre-dance-performing-arts", "name_zh": "戏剧、舞蹈与表演艺术", "name_en": "Theatre, Dance & Performing Arts", "domain_zh": "艺术、建筑与审美文明", "sources": ["theatre-dance-performing-arts"]},
    {"index": "71", "slug": "industrial-ux-design", "name_zh": "现代设计与视觉传达史", "name_en": "Modern Design, UX & Visual Culture", "domain_zh": "艺术、建筑与审美文明", "sources": ["industrial-ux-design"]},
    {"index": "72", "slug": "game-studies-interactive-art", "name_zh": "电子游戏学与交互艺术", "name_en": "Game Studies & Interactive Virtual Art", "domain_zh": "艺术、建筑与审美文明", "sources": [], "is_new12": True, "photo_query": "retro arcade video game museum exhibition neon"},
]
