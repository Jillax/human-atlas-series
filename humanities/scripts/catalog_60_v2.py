#!/usr/bin/env python3
"""
V2.0 Converged Master Catalog: 《人类现代人文社科实力图谱 (1950–2026)》
8 balanced domains x 60 civilization-pillar fields (1:1 mirror of Project 1).
Each field maps cleanly to 1 or more source slugs in full_96_data.json so all
real OpenAlex works/cited15, QS 2025, prizes, Soviet calibration, and photos
are mathematically aggregated with zero data loss.
"""

DOMAINS_V2 = [
    ("哲学与人类思想基石", "#E5B85C"),
    ("历史、考古与文明记忆", "#DF7A57"),
    ("经济学、金融与管理科学", "#45B69C"),
    ("政治学、法学与全球治理", "#D96B7E"),
    ("社会学、人类学与人文地理", "#6495DB"),
    ("心理学、认知与教育科学", "#7EBD7A"),
    ("语言、文学与传播学", "#A784D6"),
    ("艺术、建筑与文化研究", "#4FB8C6"),
]

DOMAIN_COLOR_V2 = dict(DOMAINS_V2)

FIELDS_60_V2 = [
    # ==================== Ⅰ. 哲学与人类思想基石 (01-07) ====================
    {"index": "01", "slug": "analytic-philosophy", "name_zh": "分析哲学与逻辑学", "name_en": "Analytic Philosophy & Formal Logic", "domain_zh": "哲学与人类思想基石", "sources": ["analytic-philosophy", "formal-logic"]},
    {"index": "02", "slug": "continental-philosophy", "name_zh": "欧陆哲学与现象学", "name_en": "Continental Philosophy & Phenomenology", "domain_zh": "哲学与人类思想基石", "sources": ["continental-philosophy"]},
    {"index": "03", "slug": "political-philosophy", "name_zh": "政治哲学与正义理论", "name_en": "Political Philosophy & Theories of Justice", "domain_zh": "哲学与人类思想基石", "sources": ["political-philosophy"]},
    {"index": "04", "slug": "philosophy-of-science", "name_zh": "科学哲学与心灵哲学", "name_en": "Philosophy of Science & Mind", "domain_zh": "哲学与人类思想基石", "sources": ["philosophy-of-science", "philosophy-of-mind-ai"]},
    {"index": "05", "slug": "ethics-bioethics", "name_zh": "伦理学与生命科技伦理", "name_en": "Ethics, Bioethics & Tech Ethics", "domain_zh": "哲学与人类思想基石", "sources": ["ethics-bioethics"]},
    {"index": "06", "slug": "east-asian-philosophy", "name_zh": "东亚哲学与比较哲学", "name_en": "East Asian & Comparative Philosophy", "domain_zh": "哲学与人类思想基石", "sources": ["east-asian-philosophy"]},
    {"index": "07", "slug": "comparative-religion-myth", "name_zh": "比较宗教学与神话学", "name_en": "Comparative Religion & Mythology", "domain_zh": "哲学与人类思想基石", "sources": ["comparative-religion-myth"]},

    # ==================== Ⅱ. 历史、考古与文明记忆 (08-15) ====================
    {"index": "08", "slug": "modern-archaeology", "name_zh": "现代考古学与古人类学", "name_en": "Modern Archaeology & Paleoanthropology", "domain_zh": "历史、考古与文明记忆", "sources": ["modern-archaeology"]},
    {"index": "09", "slug": "classics-ancient-history", "name_zh": "古典学与古代文明史", "name_en": "Classics & Ancient History", "domain_zh": "历史、考古与文明记忆", "sources": ["classics-ancient-history"]},
    {"index": "10", "slug": "global-history", "name_zh": "全球史与世界体系研究", "name_en": "Global History & World-Systems Studies", "domain_zh": "历史、考古与文明记忆", "sources": ["global-history"]},
    {"index": "11", "slug": "cold-war-contemporary-history", "name_zh": "现当代国际史与冷战史", "name_en": "Contemporary International & Cold War History", "domain_zh": "历史、考古与文明记忆", "sources": ["cold-war-contemporary-history"]},
    {"index": "12", "slug": "economic-history", "name_zh": "经济史与计量史学", "name_en": "Economic History & Cliometrics", "domain_zh": "历史、考古与文明记忆", "sources": ["economic-history"]},
    {"index": "13", "slug": "social-microhistory", "name_zh": "社会史、思想史与文化史", "name_en": "Social, Intellectual & Cultural History", "domain_zh": "历史、考古与文明记忆", "sources": ["social-microhistory", "intellectual-history"]},
    {"index": "14", "slug": "history-of-science-med", "name_zh": "科技史、医学史与环境史", "name_en": "History of Science, Medicine & Environment", "domain_zh": "历史、考古与文明记忆", "sources": ["history-of-science-med", "environmental-history"]},
    {"index": "15", "slug": "cultural-heritage-museology", "name_zh": "遗产研究与博物馆学", "name_en": "Heritage Studies & Museology", "domain_zh": "历史、考古与文明记忆", "sources": ["cultural-heritage-museology"]},

    # ==================== Ⅲ. 经济学、金融与管理科学 (16-23) ====================
    {"index": "16", "slug": "macroeconomics", "name_zh": "宏观经济学与公共经济学", "name_en": "Macroeconomics & Public Economics", "domain_zh": "经济学、金融与管理科学", "sources": ["macroeconomics", "public-economics-taxation"]},
    {"index": "17", "slug": "microeconomics-game-theory", "name_zh": "微观经济学与博弈论", "name_en": "Microeconomics & Game Theory", "domain_zh": "经济学、金融与管理科学", "sources": ["microeconomics-game-theory"]},
    {"index": "18", "slug": "econometrics-causality", "name_zh": "计量经济学与因果推断", "name_en": "Econometrics & Causal Inference", "domain_zh": "经济学、金融与管理科学", "sources": ["econometrics-causality"]},
    {"index": "19", "slug": "modern-finance", "name_zh": "金融经济学与公司治理研究", "name_en": "Financial Economics & Corporate Governance", "domain_zh": "经济学、金融与管理科学", "sources": ["modern-finance", "accounting-corporate-governance"]},
    {"index": "20", "slug": "international-trade", "name_zh": "国际贸易理论与价值链研究", "name_en": "International Trade Theory & GVC Studies", "domain_zh": "经济学、金融与管理科学", "sources": ["international-trade", "operations-supply-chain"]},
    {"index": "21", "slug": "institutional-dev-econ", "name_zh": "制度经济学与发展经济学", "name_en": "Institutional & Development Economics", "domain_zh": "经济学、金融与管理科学", "sources": ["institutional-dev-econ", "labor-economics-human-capital", "environmental-climate-economics"]},
    {"index": "22", "slug": "behavioral-economics", "name_zh": "行为经济学与实验经济学", "name_en": "Behavioral & Experimental Economics", "domain_zh": "经济学、金融与管理科学", "sources": ["behavioral-economics"]},
    {"index": "23", "slug": "modern-management", "name_zh": "现代管理学与组织战略理论", "name_en": "Management Science & Organizational Strategy", "domain_zh": "经济学、金融与管理科学", "sources": ["modern-management", "organizational-behavior-theory", "marketing-consumer-behavior", "innovation-entrepreneurship"]},

    # ==================== Ⅳ. 政治学、法学与全球治理 (24-31) ====================
    {"index": "24", "slug": "comparative-politics", "name_zh": "比较政治学与国家理论", "name_en": "Comparative Politics & State Theory", "domain_zh": "政治学、法学与全球治理", "sources": ["comparative-politics"]},
    {"index": "25", "slug": "public-policy-governance", "name_zh": "公共政策学与公共行政学", "name_en": "Public Policy & Public Administration", "domain_zh": "政治学、法学与全球治理", "sources": ["public-policy-governance"]},
    {"index": "26", "slug": "international-relations", "name_zh": "国际关系理论与战略研究", "name_en": "International Relations & Strategic Studies", "domain_zh": "政治学、法学与全球治理", "sources": ["international-relations", "geopolitics-strategic-studies", "peace-conflict-studies"]},
    {"index": "27", "slug": "global-governance-orgs", "name_zh": "全球治理与国际组织研究", "name_en": "Global Governance & International Organization Studies", "domain_zh": "政治学、法学与全球治理", "sources": ["global-governance-orgs"]},
    {"index": "28", "slug": "jurisprudence-rule-of-law", "name_zh": "法理学与宪法行政法学", "name_en": "Jurisprudence & Constitutional Law", "domain_zh": "政治学、法学与全球治理", "sources": ["jurisprudence-rule-of-law", "constitutional-admin-law"]},
    {"index": "29", "slug": "law-and-economics", "name_zh": "民商法学与法律经济学", "name_en": "Commercial Law & Law and Economics", "domain_zh": "政治学、法学与全球治理", "sources": ["law-and-economics", "civil-commercial-corporate-law"]},
    {"index": "30", "slug": "criminal-law-criminology", "name_zh": "刑法学与现代犯罪学", "name_en": "Criminal Law & Modern Criminology", "domain_zh": "政治学、法学与全球治理", "sources": ["criminal-law-criminology"]},
    {"index": "31", "slug": "international-law", "name_zh": "国际法学与数字知识产权法", "name_en": "International, IP & Digital Law", "domain_zh": "政治学、法学与全球治理", "sources": ["international-law", "intellectual-property-law", "digital-law-ai-gov"]},

    # ==================== Ⅴ. 社会学、人类学与人文地理 (32-38) ====================
    {"index": "32", "slug": "social-theory", "name_zh": "社会理论与社会网络分析", "name_en": "Social Theory & Social Network Analysis", "domain_zh": "社会学、人类学与人文地理", "sources": ["social-theory", "economic-network-soc"]},
    {"index": "33", "slug": "cultural-anthropology", "name_zh": "文化人类学与民族志", "name_en": "Cultural Anthropology & Ethnography", "domain_zh": "社会学、人类学与人文地理", "sources": ["cultural-anthropology"]},
    {"index": "34", "slug": "social-stratification-demo", "name_zh": "现代人口学与社会分层研究", "name_en": "Demography & Social Stratification Studies", "domain_zh": "社会学、人类学与人文地理", "sources": ["social-stratification-demo", "migration-mobility-geography"]},
    {"index": "35", "slug": "family-gender-sociology", "name_zh": "家庭、性别与福利社会学", "name_en": "Sociology of Family, Gender & Welfare", "domain_zh": "社会学、人类学与人文地理", "sources": ["family-gender-sociology", "social-policy-welfare-work", "medical-sociology-health-humanities"]},
    {"index": "36", "slug": "human-economic-geography", "name_zh": "人文地理学与经济地理学", "name_en": "Human & Economic Geography", "domain_zh": "社会学、人类学与人文地理", "sources": ["human-economic-geography"]},
    {"index": "37", "slug": "urban-sociology", "name_zh": "城市社会学与空间理论", "name_en": "Urban Sociology & Spatial Theory", "domain_zh": "社会学、人类学与人文地理", "sources": ["urban-sociology"]},
    {"index": "38", "slug": "area-studies-civilizations", "name_zh": "区域国别学与跨文明研究", "name_en": "Area & Cross-Civilizational Studies", "domain_zh": "社会学、人类学与人文地理", "sources": ["area-studies-civilizations"]},

    # ==================== Ⅵ. 心理学、认知与教育科学 (39-45) ====================
    {"index": "39", "slug": "cognitive-revolution", "name_zh": "认知心理学与认知科学", "name_en": "Cognitive Psychology & Cognitive Science", "domain_zh": "心理学、认知与教育科学", "sources": ["cognitive-revolution"]},
    {"index": "40", "slug": "neuropsychology-decision", "name_zh": "神经心理学与决策科学", "name_en": "Neuropsychology & Decision Science", "domain_zh": "心理学、认知与教育科学", "sources": ["neuropsychology-decision"]},
    {"index": "41", "slug": "social-psychology", "name_zh": "社会心理学与社会认知", "name_en": "Social Psychology & Social Cognition", "domain_zh": "心理学、认知与教育科学", "sources": ["social-psychology"]},
    {"index": "42", "slug": "developmental-edu-psych", "name_zh": "发展心理学与心理测量学", "name_en": "Developmental Psychology & Psychometrics", "domain_zh": "心理学、认知与教育科学", "sources": ["developmental-edu-psych", "personality-psychometrics"]},
    {"index": "43", "slug": "clinical-psychotherapy", "name_zh": "临床心理学与心理治疗学", "name_en": "Clinical Psychology & Psychotherapy", "domain_zh": "心理学、认知与教育科学", "sources": ["clinical-psychotherapy", "positive-psychology"]},
    {"index": "44", "slug": "evolutionary-crosscultural", "name_zh": "进化与跨文化心理学", "name_en": "Evolutionary & Cross-Cultural Psychology", "domain_zh": "心理学、认知与教育科学", "sources": ["evolutionary-crosscultural"]},
    {"index": "45", "slug": "education-university-system", "name_zh": "现代教育学与高等教育研究", "name_en": "Education Sciences & Higher Education Studies", "domain_zh": "心理学、认知与教育科学", "sources": ["higher-education-studies", "education-philosophy-curriculum", "comparative-education-policy", "learning-sciences-edtech"]},

    # ==================== Ⅶ. 语言、文学与传播学 (46-52) ====================
    {"index": "46", "slug": "modern-linguistics", "name_zh": "现代语言学与计算语言学", "name_en": "Modern & Computational Linguistics", "domain_zh": "语言、文学与传播学", "sources": ["modern-linguistics", "sociolinguistics-pragmatics", "applied-linguistics-sla", "computational-corpus-linguistics"]},
    {"index": "47", "slug": "literary-theory", "name_zh": "文学理论、符号学与叙事学", "name_en": "Literary Theory, Semiotics & Narratology", "domain_zh": "语言、文学与传播学", "sources": ["literary-theory", "semiotics-narratology"]},
    {"index": "48", "slug": "world-literature", "name_zh": "世界文学与比较文学研究", "name_en": "World & Comparative Literature Studies", "domain_zh": "语言、文学与传播学", "sources": ["world-literature"]},
    {"index": "49", "slug": "translation-studies", "name_zh": "翻译学与跨语际研究", "name_en": "Translation & Cross-Lingual Studies", "domain_zh": "语言、文学与传播学", "sources": ["translation-studies"]},
    {"index": "50", "slug": "media-communication", "name_zh": "媒介理论与传播学", "name_en": "Media Theory & Communication Studies", "domain_zh": "语言、文学与传播学", "sources": ["media-communication", "strategic-comm-advertising-pr"]},
    {"index": "51", "slug": "journalism-public-opinion", "name_zh": "新闻学与公共舆论研究", "name_en": "Journalism & Public Opinion Studies", "domain_zh": "语言、文学与传播学", "sources": ["journalism-public-opinion"]},
    {"index": "52", "slug": "digital-humanities", "name_zh": "数字人文与信息科学", "name_en": "Digital Humanities & Information Science", "domain_zh": "语言、文学与传播学", "sources": ["digital-humanities", "digital-sociology", "library-info-scientometrics"]},

    # ==================== Ⅷ. 艺术、建筑与文化研究 (53-60) ====================
    {"index": "53", "slug": "contemporary-art-history", "name_zh": "美学与现当代艺术史", "name_en": "Aesthetics & Contemporary Art History", "domain_zh": "艺术、建筑与文化研究", "sources": ["contemporary-art-history", "aesthetics-art-theory"]},
    {"index": "54", "slug": "contemporary-architecture", "name_zh": "现当代建筑史与建筑理论", "name_en": "Modern & Contemporary Architectural Theory", "domain_zh": "艺术、建筑与文化研究", "sources": ["contemporary-architecture"]},
    {"index": "55", "slug": "urban-planning-landscape", "name_zh": "城市规划学与景观建筑学", "name_en": "Urban Planning & Landscape Architecture", "domain_zh": "艺术、建筑与文化研究", "sources": ["urban-planning-landscape"]},
    {"index": "56", "slug": "film-theory-cinema", "name_zh": "电影理论与世界电影史", "name_en": "Film Theory & World Cinema History", "domain_zh": "艺术、建筑与文化研究", "sources": ["film-theory-cinema"]},
    {"index": "57", "slug": "musicology-sound", "name_zh": "现代音乐学与声音研究", "name_en": "Musicology & Sound Studies", "domain_zh": "艺术、建筑与文化研究", "sources": ["musicology-sound"]},
    {"index": "58", "slug": "theatre-dance-performing-arts", "name_zh": "戏剧学与表演艺术研究", "name_en": "Theatre, Dance & Performance Studies", "domain_zh": "艺术、建筑与文化研究", "sources": ["theatre-dance-performing-arts"]},
    {"index": "59", "slug": "industrial-ux-design", "name_zh": "设计史、交互与视觉研究", "name_en": "Design History, UX & Visual Studies", "domain_zh": "艺术、建筑与文化研究", "sources": ["industrial-ux-design", "visual-design-photo-fashion"]},
    {"index": "60", "slug": "cultural-studies-pop", "name_zh": "文化研究与全球流行文化", "name_en": "Cultural Studies & Global Pop Culture", "domain_zh": "艺术、建筑与文化研究", "sources": ["cultural-studies-pop"]},
]
