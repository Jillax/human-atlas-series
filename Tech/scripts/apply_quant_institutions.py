"""Build sample-based institution rankings from the saved OpenAlex and CSRankings extracts."""

import json
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
CACHE_60_DIR = ROOT / "web" / "data" / "cache_60"
RANK_CACHE_DIR = SCRIPTS_DIR / "cache_rankings"

from fields_catalog_v5 import FIELDS_V5
from review_institution_evidence import review, FOCUSED_BASELINES
from institution_composite import QUERIES, institution_matcher, publication_sample, composite, turbine_baseline
from refine_quant_institutions import (
    CC_ZH,
    CS_AREAS,
    CSR_CC_HINTS,
    CSR_TO_OA_NAME,
    is_valid_inst_v2,
    load_csrankings,
)

ELITE_JOURNAL_ONLY_SLUGS = {"applied-math", "ceramics-glass", "oil-gas"}

CS_CSR_FALLBACK_SLUGS = {"cybersecurity", "robotics", "industrial-software", "hpc", "software-systems", "cv-graphics", "ai-ml"}

# Editorial combo fields: no own {slug}.json, or own file would drop a named half of the title.
MULTI_CACHE_SLUGS = {
    "hydrogen": ["hydrogen", "geothermal"],
    "polar-water": ["polar-science", "water-resources"],
    "livestock-aquaculture": ["livestock-animal", "aquaculture"],
    "high-speed-rail": ["naval-hsr"],
    "cnc-machine-tools": ["cnc-automation"],
}

# Funding shells / extra umbrellas not already in refine_quant_institutions
EXTRA_EXCLUDE_IDS = {
    "I4210086780",  # Japan Science and Technology Agency (funder)
}

# Clean Chinese display names for major global universities & labs (for compact 1920x1080 single-line UI)
INST_ZH_MAP = {
    "Massachusetts Institute of Technology": "MIT 麻省理工学院",
    "Stanford University": "斯坦福大学",
    "Harvard University": "哈佛大学",
    "University of California, Berkeley": "加州大学伯克利分校",
    "Princeton University": "普林斯顿大学",
    "California Institute of Technology": "Caltech 加州理工学院",
    "Carnegie Mellon University": "CMU 卡内基梅隆大学",
    "University of Oxford": "牛津大学",
    "University of Cambridge": "剑桥大学",
    "ETH Zurich": "ETH 苏黎世联邦理工",
    "École Polytechnique Fédérale de Lausanne": "EPFL 洛桑联邦理工",
    "Imperial College London": "帝国理工学院",
    "University College London": "UCL 伦敦大学学院",
    "University of Michigan": "密歇根大学",
    "Georgia Institute of Technology": "佐治亚理工学院",
    "University of Illinois Urbana-Champaign": "UIUC 伊利诺伊大学厄巴纳－香槟分校",
    "Columbia University": "哥伦比亚大学",
    "Cornell University": "康奈尔大学",
    "University of Pennsylvania": "宾夕法尼亚大学",
    "University of Washington": "华盛顿大学",
    "University of California, San Diego": "UCSD 加州大学圣迭戈",
    "University of California San Diego": "UCSD 加州大学圣迭戈",
    "University of California, Los Angeles": "UCLA 加州大学洛杉矶",
    "University of California, Santa Barbara": "UCSB 加州大学圣塔芭芭拉",
    "The University of Texas at Austin": "UT Austin 德州大学奥斯汀",
    "University of Texas at Austin": "UT Austin 德州大学奥斯汀",
    "New York University": "纽约大学",
    "Courant Institute School of Mathematics, Computing, and Data Science": "NYU Courant 库朗研究所",
    "Purdue University West Lafayette": "普渡大学",
    "Purdue University": "普渡大学",
    "Northwestern University": "西北大学",
    "Johns Hopkins University": "约翰斯·霍普金斯大学",
    "Yale University": "耶鲁大学",
    "University of Chicago": "芝加哥大学",
    "Duke University": "杜克大学",
    "Brown University": "布朗大学",
    "Pennsylvania State University": "宾夕法尼亚州立大学",
    "University of Maryland, College Park": "马里兰大学",
    "University of Colorado Boulder": "科罗拉多大学博尔德",
    "University of California, San Francisco": "UCSF 加州大学旧金山",
    "University of Southern California": "USC 南加州大学",
    "University of Arizona": "亚利桑那大学",
    "University of Florida": "佛罗里达大学",
    "University of Minnesota": "明尼苏达大学",
    "Arizona State University": "亚利桑那州立大学",
    "University of Wisconsin–Madison": "威斯康星大学麦迪逊",
    "University of North Carolina at Chapel Hill": "北卡罗来纳大学教堂山",
    "University of Waterloo": "滑铁卢大学",
    "University of Toronto": "多伦多大学",
    "Technion – Israel Institute of Technology": "Technion 以色列理工学院",
    "Technion - Israel Institute of Technology": "Technion 以色列理工学院",
    "The University of Tokyo": "东京大学",
    "University of Tokyo": "东京大学",
    "Kyoto University": "京都大学",
    "Tohoku University": "东北大学",
    "Kyushu University": "九州大学",
    "Osaka University": "大阪大学",
    "Technical University of Munich": "TUM 慕尼黑工业大学",
    "RWTH Aachen University": "RWTH 亚琛工业大学",
    "Karlsruhe Institute of Technology": "KIT 卡尔斯鲁厄理工",
    "Technische Universität Darmstadt": "达姆施塔特工业大学",
    "Friedrich-Alexander-Universität Erlangen-Nürnberg": "埃尔朗根-纽伦堡大学",
    "Delft University of Technology": "代尔夫特理工大学",
    "Utrecht University": "乌得勒支大学",
    "Wageningen University & Research": "瓦赫宁根大学",
    "KU Leuven": "鲁汶大学",
    "Ghent University": "根特大学",
    "Politecnico di Milano": "米兰理工大学",
    "Technical University of Denmark": "DTU 丹麦技术大学",
    "Aalborg University": "奥尔堡大学",
    "University of Copenhagen": "哥本哈根大学",
    "Norwegian University of Science and Technology": "NTNU 挪威科技大学",
    "Linköping University": "林雪平大学",
    "University of Geneva": "日内瓦大学",
    "University of Basel": "巴塞尔大学",
    "National University of Singapore": "NUS 新加坡国立大学",
    "Nanyang Technological University": "NTU 南洋理工大学",
    "Korea Advanced Institute of Science and Technology": "KAIST 韩国科学技术院",
    "Seoul National University": "首尔国立大学",
    "Hanyang University": "汉阳大学",
    "Korea Institute of Science and Technology": "KIST 韩国科技研究院",
    "The University of Sydney": "悉尼大学",
    "UNSW Sydney": "新南威尔士大学",
    "University of Wollongong": "卧龙岗大学",
    "Curtin University": "科廷大学",
    "The University of Western Australia": "西澳大学",
    "The University of Adelaide": "阿德莱德大学",
    "University of Southampton": "南安普顿大学",
    "University of Manchester": "曼彻斯特大学",
    "University of Sheffield": "谢菲尔德大学",
    "University of Edinburgh": "爱丁堡大学",
    "Queen Mary University of London": "伦敦玛丽女王大学",
    "University of Massachusetts Amherst": "马萨诸塞大学阿默斯特",
    "Tsinghua University": "清华大学",
    "Peking University": "北京大学",
    "Zhejiang University": "浙江大学",
    "Shanghai Jiao Tong University": "上海交通大学",
    "University of Science and Technology of China": "中国科学技术大学",
    "Fudan University": "复旦大学",
    "Nanjing University": "南京大学",
    "Huazhong University of Science and Technology": "华中科技大学",
    "Harbin Institute of Technology": "哈尔滨工业大学",
    "Xi'an Jiaotong University": "西安交通大学",
    "Beihang University": "北京航空航天大学",
    "Northwestern Polytechnical University": "西北工业大学",
    "Southeast University": "东南大学",
    "Beijing University of Posts and Telecommunications": "北京邮电大学",
    "University of Electronic Science and Technology of China": "电子科技大学",
    "Xidian University": "西安电子科技大学",
    "Beijing Institute of Technology": "北京理工大学",
    "Tongji University": "同济大学",
    "Central South University": "中南大学",
    "Wuhan University": "武汉大学",
    "Sun Yat-sen University": "中山大学",
    "Sichuan University": "四川大学",
    "Tianjin University": "天津大学",
    "Nankai University": "南开大学",
    "Dalian University of Technology": "大连理工大学",
    "South China University of Technology": "华南理工大学",
    "University of Science and Technology Beijing": "北京科技大学",
    "Soochow University": "苏州大学",
    "Jilin University": "吉林大学",
    "Hunan University": "湖南大学",
    "Jiangnan University": "江南大学",
    "China Agricultural University": "中国农业大学",
    "Northwest A&F University": "西北农林科技大学",
    "Huazhong Agricultural University": "华中农业大学",
    "Nanjing Agricultural University": "南京农业大学",
    "Northeast Agricultural University": "东北农业大学",
    "China University of Petroleum, Beijing": "中国石油大学 (北京)",
    "China University of Petroleum, East China": "中国石油大学 (华东)",
    "China University of Geosciences": "中国地质大学",
    "China University of Geosciences (Beijing)": "中国地质大学 (北京)",
    "China University of Mining and Technology": "中国矿业大学",
    "China University of Mining and Technology - Beijing": "中国矿业大学 (北京)",
    "Southwest Jiaotong University": "西南交通大学",
    "Beijing Jiaotong University": "北京交通大学",
    "Harbin Engineering University": "哈尔滨工程大学",
    "North China Electric Power University": "华北电力大学",
    "Beijing Technology and Business University": "北京工商大学",
    "Jiangsu University": "江苏大学",
    "Chinese University of Hong Kong": "香港中文大学",
    "Hong Kong University of Science and Technology": "香港科技大学",
    "Hong Kong Polytechnic University": "香港理工大学",
    "Chinese Academy of Agricultural Sciences": "中国农业科学院",
    "Institute of Physics": "中科院物理研究所",
    "Institute of Chemistry": "中科院化学研究所",
    "Institute of Metal Research": "中科院金属研究所",
    "Dalian Institute of Chemical Physics": "中科院大连化物所",
    "Shanghai Institute of Organic Chemistry": "中科院上海有机所",
    "Aerospace Information Research Institute": "中科院空天信息院",
    "Institute of Automation": "中科院自动化所",
    "Shanghai Advanced Research Institute": "中科院上海高等研究院",
    "Beijing Institute of Nanoenergy and Nanosystems": "中科院北京纳米能源所",
    "Research Institute of Petroleum Exploration and Development": "中石油勘探开发研究院",
    # National Labs & International Research Centers
    "European Organization for Nuclear Research": "CERN 欧洲核子研究中心",
    "Lawrence Berkeley National Laboratory": "LBNL 劳伦斯伯克利实验室",
    "Oak Ridge National Laboratory": "ORNL 橡树岭国家实验室",
    "Argonne National Laboratory": "ANL 阿贡国家实验室",
    "Los Alamos National Laboratory": "LANL 洛斯阿拉莫斯实验室",
    "Lawrence Livermore National Laboratory": "LLNL 劳伦斯利弗莫尔实验室",
    "Idaho National Laboratory": "INL 爱达荷国家实验室",
    "Brookhaven National Laboratory": "BNL 布鲁克海文国家实验室",
    "National Institute of Standards and Technology": "NIST 美国国家标准技术院",
    "National Institutes of Health": "NIH 美国国立卫生研究院",
    "National Cancer Institute": "NCI 美国国家癌症研究所",
    "National Institute of Allergy and Infectious Diseases": "NIAID 美国国家过敏与传染病所",
    "Jet Propulsion Laboratory": "JPL 喷气推进实验室",
    "Goddard Space Flight Center": "NASA 戈达德太空中心",
    "Langley Research Center": "NASA 兰利研究中心",
    "Woods Hole Oceanographic Institution": "WHOI 伍兹霍尔海洋所",
    "Scripps Institution of Oceanography": "SIO 斯克里普斯海洋所",
    "National Oceanic and Atmospheric Administration": "NOAA 美国海洋大气局",
    "NSF National Center for Atmospheric Research": "NCAR 美国大气研究中心",
    "United States Geological Survey": "USGS 美国地质调查局",
    "Agricultural Research Service": "USDA-ARS 美国农业研究局",
    "National Laboratory of the Rockies": "NREL 美国可再生能源实验室",
    "Space Telescope Science Institute": "STScI 太空望远镜科学所",
    "Center for Astrophysics Harvard & Smithsonian": "CfA 哈佛-史密松天体中心",
    "Broad Institute": "Broad Institute 博德研究所",
    "Memorial Sloan Kettering Cancer Center": "MSKCC 斯隆凯特琳癌症中心",
    "Dana-Farber Cancer Institute": "丹娜-法伯癌症研究所",
    "The University of Texas MD Anderson Cancer Center": "MD 安德森癌症中心",
    "Massachusetts General Hospital": "MGH 麻省总医院",
    "Scripps Research Institute": "斯克里普斯研究所",
    "Commissariat à l'Énergie Atomique et aux Énergies Alternatives": "CEA 法国原子能委员会",
    "Institut National de Physique Nucléaire et de Physique des Particules": "IN2P3 法国核与粒子物理所",
    "Institut national de recherche en sciences et technologies du numérique": "INRIA 法国信息与自动化所",
    "Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement": "INRAE 法国农食环境研究院",
    "Institut de Recherche pour le Développement": "IRD 法国发展研究院",
    "Istituto Nazionale di Fisica Nucleare, Laboratori Nazionali di Frascati": "INFN 意大利核物理研究院",
    "National Institute for Astrophysics": "INAF 意大利天体物理院",
    "Deutsches Zentrum für Luft- und Raumfahrt e. V. (DLR)": "DLR 德国宇航中心",
    "Max Planck Institute for Plasma Physics": "IPP 马普等离子体物理所",
    "Max Planck Institute for Polymer Research": "MPI-P 马普高分子所",
    "Max-Planck-Institut für Nachhaltige Materialien": "MPI-SusMat 马普可持续材料所",
    "Max Planck Institute for Chemical Physics of Solids": "MPI-CPfS 马普固体化学物理所",
    "Forschungszentrum Jülich": "FZJ 于利希研究中心",
    "GFZ Helmholtz Centre for Geosciences": "GFZ 德国地学研究中心",
    "GEOMAR Helmholtz Centre for Ocean Research Kiel": "GEOMAR 德国基尔海洋中心",
    "Alfred-Wegener-Institut Helmholtz-Zentrum für Polar- und Meeresforschung": "AWI 德国极地与海洋所",
    "CISPA Helmholtz Center for Information Security": "CISPA 德国信息安全中心",
    "Paul Scherrer Institute": "PSI 保罗·谢勒研究所",
    "Empa": "Empa 瑞士联邦材料实验室",
    "IMEC": "imec 比利时微电子中心",
    "National Oceanography Centre": "NOC 英国国家海洋中心",
    "British Antarctic Survey": "BAS 英国南极调查局",
    "Culham Centre for Fusion Energy": "UKAEA 卡勒姆聚变中心",
    "European Bioinformatics Institute": "EMBL-EBI 欧洲生信所",
    "European Molecular Biology Laboratory": "EMBL 欧洲分子生物学实验室",
    "SIB Swiss Institute of Bioinformatics": "SIB 瑞士生信研究所",
    "Commonwealth Scientific and Industrial Research Organisation": "CSIRO 澳大利亚联邦科工组织",
    "Instituto de Ciencias de La Construcción Eduardo Torroja": "IETcc 西班牙建筑科学所",
    "National Agency for New Technologies, Energy and Sustainable Economic Development": "ENEA 意大利新能源局",
    "Institut polytechnique de Grenoble": "格勒诺布尔理工学院",
    "Center for Organic Photonics and Electronics Research, Kyushu University": "Kyushu OPERA 九州大学 OPERA 中心",
    "Istituto Nazionale di Fisica Nucleare, Sezione di Roma I": "INFN 罗马第一分所",
    "Joint Center for Quantum Information and Computer Science": "QuICS 量子信息中心",
    "Observatoire de Paris": "巴黎天文台",
    "European Space Research and Technology Centre": "ESA ESTEC 欧洲航天技术中心",
    "Leiden University": "莱顿大学",
    "Rice University": "莱斯大学",
    "National University of Defense Technology": "国防科技大学",
    "Singapore Institute of Manufacturing Technology": "新加坡制造技术研究院",
    "Wuhan University of Technology": "武汉理工大学",
    "Japan Aerospace Exploration Agency": "JAXA 宇宙航空研究开发机构",
    "University of Leeds": "利兹大学",
    "Southwest Petroleum University": "西南石油大学",
    "Bureau of Economic Geology": "UT BEG 得州大学经济地质局",
    "Pohang University of Science and Technology": "POSTECH 浦项科技大学",
    "East China University of Science and Technology": "华东理工大学",
    "Uppsala University": "乌普萨拉大学",
    "CEA Cadarache": "CEA 卡达拉什中心",
    "Culham Campus": "UKAEA 卡勒姆校区",
    "University of South Carolina": "南卡罗来纳大学",
    "University of Connecticut": "康涅狄格大学",
    "University of Münster": "明斯特大学",
    "Pamukkale University": "帕慕卡莱大学",
    "Shenyang National Laboratory for Materials Science": "沈阳材料科学国家研究中心",
    "City University of Hong Kong": "香港城市大学",
    "King Abdullah University of Science and Technology": "KAUST 阿卜杜拉国王科技大学",
    "Karolinska Institutet": "卡罗林斯卡学院",
    "Washington University in St. Louis": "华盛顿大学圣路易斯",
    "Wyss Institute for Biologically Inspired Engineering": "Wyss Institute 哈佛生物启发工程所",
    "Cooperative Institute for Research in Environmental Sciences": "CIRES 环境科学合作所",
    "University of British Columbia": "UBC 英属哥伦比亚大学",
    "The University of Osaka": "大阪大学",
    "Physikalisch-Technische Bundesanstalt": "PTB 德国联邦物理技术院",
    "National Physical Laboratory": "NPL 英国国家物理实验室",
    "Bureau international des poids et mesures": "BIPM 国际计量局",
    "Istituto Nazionale di Ricerca Metrologica": "INRIM 意大利计量院",
    "National Metrology Institute of Japan": "NMIJ 日本计量院",
    "National Research Council Canada": "NRC 加拿大国家研究院",
    "National Institute of Metrology": "NIM 中国计量科学研究院",
    "Laboratoire National de Métrologie et d'Essais": "LNE 法国计量院",
    "Korea Research Institute of Standards and Science": "KRISS 韩国标准科学研究院",
    "Swiss Federal Institute of Metrology": "METAS 瑞士计量院",
    "Fraunhofer Institute for Solar Energy Systems": "弗劳恩霍夫太阳能研究所",
    "University of Victoria": "维多利亚大学",
    "Simon Fraser University": "西蒙菲莎大学",
    "University of Calgary": "卡尔加里大学",
    "Queen's University": "女王大学",
    "Royal Military College of Canada": "加拿大皇家军事学院",
    "KTH Royal Institute of Technology": "KTH 瑞典皇家理工",
    "University of Twente": "特温特大学",
    "Hebrew University of Jerusalem": "希伯来大学",
    "University of Utah": "犹他大学",
    "The Ohio State University": "俄亥俄州立大学",
    "University of Alberta": "阿尔伯塔大学",
    "Texas A&M University": "德州农工大学",
    "University of California, Davis": "加州大学戴维斯",
    "Chalmers University of Technology": "查尔姆斯理工大学",
    "University of Mons": "蒙斯大学",
    "Heriot-Watt University": "赫瑞瓦特大学",
    "University of Nottingham": "诺丁汉大学",
    "Loughborough University": "拉夫堡大学",
    "École Centrale Paris": "巴黎中央理工",
    "China Academy of Railway Sciences": "中国铁道科学研究院",
    "University of Florence": "佛罗伦萨大学",
    "Technische Universität Berlin": "柏林工业大学",
    "National Taiwan University": "台湾大学",
    "National Tsing Hua University": "台湾清华大学",
    "National Cheng Kung University": "成功大学",
    "Korea Institute of Energy Research": "韩国能源研究院",
    "Korea University": "高丽大学",
    "University of Delaware": "特拉华大学",
    "University of Stuttgart": "斯图加特大学",
    "University of Windsor": "温莎大学",
    "University of Miami": "迈阿密大学",
    "Newcastle University": "纽卡斯尔大学",
    "King Fahd University of Petroleum and Minerals": "法赫德国王石油矿产大学",
    "University of Saskatchewan": "萨斯喀彻温大学",
    "University of Malaya": "马来亚大学",
    "University of Technology Malaysia": "马来西亚理工大学",
    "Universiti Teknologi Petronas": "国油理工大学",
    "Iowa State University": "爱荷华州立大学",
    "Rutherford Appleton Laboratory": "卢瑟福·阿普尔顿实验室",
    "University of Würzburg": "维尔茨堡大学",
    "Ruhr University Bochum": "鲁尔大学",
    "Freie Universität Berlin": "柏林自由大学",
    "Sandia National Laboratories": "桑迪亚国家实验室",
    "United States Naval Research Laboratory": "美国海军研究实验室",
    "Heidelberg University": "海德堡大学",
    "University of Virginia": "弗吉尼亚大学",
    "Boston University": "波士顿大学",
    "Australian National University": "澳大利亚国立大学",
    "Université Grenoble Alpes": "格勒诺布尔阿尔卑斯大学",
    "RMIT University": "RMIT 皇家墨尔本理工大学",
    "University of California, Riverside": "加州大学河滨",
    "North University of China": "中北大学",
    "University of Ljubljana": "卢布尔雅那大学",
    "Scuola Superiore Sant'Anna": "圣安娜高等师范学校",
    "Cranfield University": "克兰菲尔德大学",
    "University of Lausanne": "洛桑大学",
    "University at Buffalo, State University of New York": "纽约州立大学布法罗",
    "Naval Postgraduate School": "美国海军研究生院",
    "Naval University of Engineering": "海军工程大学",
    "National Institute of Advanced Industrial Science and Technology": "AIST 日本产业技术综合研究所",
    "Conservatoire National des Arts et Métiers": "CNAM 法国国立工艺学院",
    "JILA": "JILA 联合实验室",
    "Measurement Standards Laboratory of New Zealand": "新西兰计量标准实验室",
    "VSL National Metrology Institute": "VSL 荷兰计量院",
    "National Measurement Institute": "澳大利亚国家计量院",
    "Yuan Ze University": "元智大学",
    "Zentrum für Sonnenenergie- und Wasserstoff-Forschung Baden-Württemberg": "ZSW 巴登符腾堡太阳能氢能中心",
    "Helmholtz-Zentrum Berlin für Materialien und Energie": "HZB 柏林亥姆霍兹材料所",
    "Institute for Advanced Energy Technologies": "意大利先进能源技术所",
    "Chang'an University": "长安大学",
    "University of Birmingham": "伯明翰大学",
    "University of Porto": "波尔图大学",
    "Universidade do Porto": "波尔图大学",
    "Norwegian Geotechnical Institute": "挪威岩土研究所",
    "Federal Institute For Materials Research and Testing": "BAM 德国联邦材料研究所",
    "Railway Technical Research Institute": "日本铁道综合技术研究所",
    "Warsaw University of Technology": "华沙工业大学",
    "University of Huddersfield": "哈德斯菲尔德大学",
    "East China Jiaotong University": "华东交通大学",
    "Nihon University": "日本大学",
    "University of Siena": "锡耶纳大学",
    "University of Rome Tor Vergata": "罗马第二大学",
    "Silesian University of Technology": "西里西亚工业大学",
    "Central Queensland University": "中央昆士兰大学",
    "Széchenyi István University": "塞切尼伊什特万大学",
    "University College Dublin": "都柏林大学",
    "Russian University of Transport": "俄罗斯交通大学",
    "Xi'an University of Architecture and Technology": "西安建筑科技大学",
    "University of California, Merced": "加州大学默塞德",
    "Maharishi Markandeshwar University, Mullana": "马哈里希大学",
    "Indian Institute of Technology Guwahati": "印度理工学院瓜哈蒂",
    "Defence Science and Technology Group": "澳大利亚国防科技集团",
    "Centre for Railway Engineering": "铁路工程中心",
    "Laboratoire de Mécanique des Sols, Structures et Matériaux": "MSSMat 土力学实验室",
    "Istituto Nazionale di Fisica Nucleare, Laboratori Nazionali di Frascati": "INFN 意大利核物理研究院",
    "MIT Lincoln Laboratory": "MIT 林肯实验室",
    "The Institute of Scientific and Industrial Research, The University of Osaka": "大阪大学产业科学研究所",
    "Institute for Advanced Study": "普林斯顿高等研究院",
    "Max Planck Institute for Astronomy": "马普天文研究所",
    "Institute for Quantum Computing": "IQC 量子计算研究所",
    "Perimeter Institute": "圆周理论物理研究所",
    "Max Planck Institute of Quantum Optics": "马普量子光学所",
    "Universität Innsbruck": "因斯布鲁克大学",
    "National Yang Ming Chiao Tung University": "阳明交通大学",
    "NTT Basic Research Laboratories": "NTT 基础研究所",
    "Changchun Institute of Applied Chemistry": "中科院长春应化所",
    "Northeastern University": "美国东北大学",
    "University of Pittsburgh": "匹兹堡大学",
    "University of Tehran": "德黑兰大学",
    "University of Aberdeen": "阿伯丁大学",
    "Northeast Petroleum University": "东北石油大学",
    "Glenn Research Center": "NASA 格伦研究中心",
    "Florida State University": "佛罗里达州立大学",
    "University of Zurich": "苏黎世大学",
    "University of Parma": "帕尔马大学",
    "University of Strathclyde": "斯特拉斯克莱德大学",
    "University of Plymouth": "普利茅斯大学",
    "Oregon State University": "俄勒冈州立大学",
    "University of Hawaiʻi at Mānoa": "夏威夷大学马诺阿",
    "Ocean University of China": "中国海洋大学",
    "Carl von Ossietzky Universität Oldenburg": "奥尔登堡大学",
    "University of Technology Sydney": "悉尼科技大学",
    "Eindhoven University of Technology": "埃因霍温理工大学",
    "National Institute for Materials Science": "NIMS 日本物质材料研究机构",
    "Rutgers, The State University of New Jersey": "罗格斯大学",
    "National High Magnetic Field Laboratory": "美国国家强磁场实验室",
    "Brigham and Women's Hospital": "布莱根妇女医院",
    "Rockefeller University": "洛克菲勒大学",
    "University of Tübingen": "图宾根大学",
    "Wadsworth Center": "沃兹沃思中心",
    "Carnegie Institution for Science": "卡内基科学研究所",
    "Institut de physique du globe de Paris": "巴黎地球物理研究所",
    "Pacific Northwest National Laboratory": "PNNL 太平洋西北国家实验室",
    "Environmental Protection Agency": "美国环保署",
    "Universidad de Buenos Aires": "布宜诺斯艾利斯大学",
    "National Agricultural Technology Institute": "INTA 阿根廷农技所",
    "International Crops Research Institute for the Semi-Arid Tropics": "ICRISAT 半干旱热带作物所",
    "South China Agricultural University": "华南农业大学",
    "University of Bonn": "波恩大学",
    "Ben-Gurion University of the Negev": "本古里安大学",
    "Japan Atomic Energy Agency": "JAEA 日本原子能机构",
    "Perimeter Institute for Theoretical Physics": "圆周理论物理研究所",
    "HUN-REN Institute for Computer Science and Control": "匈牙利计算机与控制研究所",
    "University of Auckland": "奥克兰大学",
    "Oregon Institute of Technology": "俄勒冈理工学院",
    "Institut des Géosciences de l'Environnement": "法国环境地球科学所",
    "Institut National de la Recherche Agronomique": "INRA 法国农科院",
    "University of Guelph": "圭尔夫大学",
    "Norwegian Institute of Marine Research": "挪威海洋研究所",
    "Ifremer": "Ifremer 法国海洋开发研究所",
    "French Research Institute for Exploitation of the Sea": "Ifremer 法国海洋开发研究所",
    "University of Iceland": "冰岛大学",
    "Polytechnique Montréal": "蒙特利尔理工学院",
    "University of Bristol": "布里斯托大学",
    "University of Oslo": "奥斯陆大学",
    "University of Alaska Fairbanks": "阿拉斯加大学费尔班克斯",
    "British Antarctic Survey": "BAS 英国南极调查局",
    "Alfred-Wegener-Institut Helmholtz-Zentrum für Polar- und Meeresforschung": "AWI 德国极地与海洋所",
    "New York State Department of Health": "纽约州卫生部",
}

# Clean sub-campus / duplicate university names that may appear in OpenAlex
MERGE_ALIAS = {
    "Integrated Systems Laboratory": "ETH Zurich",
    "Scripps Institution of Oceanography": "University of California San Diego",
    "National Cancer Institute": "National Institutes of Health",
    "National Institute of Allergy and Infectious Diseases": "National Institutes of Health",
    "National Laboratory of Solid State Microstructures": "Nanjing University",
    "Stanford Medicine": "Stanford University",
    "Institute for Materials Research, Tohoku University": "Tohoku University",
    "Center for Astrophysics Harvard & Smithsonian": "Center for Astrophysics Harvard & Smithsonian",
    "MIT Lincoln Laboratory": "Massachusetts Institute of Technology",
    "The Institute of Scientific and Industrial Research, The University of Osaka": "The University of Osaka",
    "Center for Organic Photonics and Electronics Research, Kyushu University": "Kyushu University",
    "Culham Campus": "Culham Centre for Fusion Energy",
    "CEA Cadarache": "Commissariat à l'Énergie Atomique et aux Énergies Alternatives",
    "CEA Grenoble": "Commissariat à l'Énergie Atomique et aux Énergies Alternatives",
    "Shenyang National Laboratory for Materials Science": "Institute of Metal Research",
    "Joint Center for Quantum Information and Computer Science": "University of Maryland, College Park",
    "Cooperative Institute for Research in Environmental Sciences": "University of Colorado Boulder",
    "Bureau of Economic Geology": "The University of Texas at Austin",
    "Lamont-Doherty Earth Observatory": "Columbia University",
    "China Medical University Hospital": "China Medical University",
    "Institute for Quantum Computing": "University of Waterloo",
    "Donnelly Centre for Cellular and Biomolecular Research": "University of Toronto",
    "Swartz Center for Computational Neuroscience": "University of California San Diego",
    "Institut National de la Recherche Agronomique": "Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement",
    "New York State Department of Health": "Wadsworth Center",
}


# Compact English when the official English name is too long for one beacon line.
INST_EN_SHORT = {
    "Stanford University": "Stanford",
    "Harvard University": "Harvard",
    "University of California, Berkeley": "UC Berkeley",
    "University of California, Davis": "UC Davis",
    "University of California, Riverside": "UC Riverside",
    "University of California, Merced": "UC Merced",
    "Princeton University": "Princeton",
    "University of Oxford": "Oxford",
    "University of Cambridge": "Cambridge",
    "Imperial College London": "Imperial",
    "University of Michigan": "Michigan",
    "Georgia Institute of Technology": "Georgia Tech",
    "Columbia University": "Columbia",
    "Cornell University": "Cornell",
    "University of Pennsylvania": "Penn",
    "University of Washington": "UW",
    "New York University": "NYU",
    "Purdue University": "Purdue",
    "Purdue University West Lafayette": "Purdue",
    "Northwestern University": "Northwestern",
    "Johns Hopkins University": "Johns Hopkins",
    "Yale University": "Yale",
    "University of Chicago": "UChicago",
    "Duke University": "Duke",
    "Brown University": "Brown",
    "Pennsylvania State University": "Penn State",
    "University of Maryland, College Park": "Maryland",
    "University of Colorado Boulder": "CU Boulder",
    "University of Arizona": "Arizona",
    "University of Florida": "Florida",
    "University of Minnesota": "Minnesota",
    "Arizona State University": "ASU",
    "University of Wisconsin–Madison": "Wisconsin–Madison",
    "University of North Carolina at Chapel Hill": "UNC Chapel Hill",
    "University of Massachusetts Amherst": "UMass Amherst",
    "University of Waterloo": "Waterloo",
    "University of Toronto": "Toronto",
    "The University of Tokyo": "UTokyo",
    "University of Tokyo": "UTokyo",
    "Tsinghua University": "Tsinghua",
    "Peking University": "Peking University",
    "Shanghai Jiao Tong University": "SJTU",
    "University of Science and Technology of China": "USTC",
    "Fudan University": "Fudan",
    "Huazhong University of Science and Technology": "HUST",
    "Harbin Institute of Technology": "HIT",
    "Xi'an Jiaotong University": "XJTU",
    "Beihang University": "Beihang",
    "Northwestern Polytechnical University": "NWPU",
    "Southeast University": "SEU",
    "Beijing University of Posts and Telecommunications": "BUPT",
    "University of Electronic Science and Technology of China": "UESTC",
    "Beijing Institute of Technology": "BIT",
    "Tongji University": "Tongji",
    "Central South University": "CSU",
    "Sun Yat-sen University": "Sun Yat-sen",
    "Nankai University": "Nankai",
    "Dalian University of Technology": "DUT",
    "South China University of Technology": "SCUT",
    "University of Science and Technology Beijing": "USTB",
    "Soochow University": "Soochow",
    "China Agricultural University": "CAU",
    "Northwest A&F University": "NWAFU",
    "Huazhong Agricultural University": "HZAU",
    "Nanjing Agricultural University": "NAU",
    "Northeast Agricultural University": "NEAU",
    "China University of Petroleum, Beijing": "CUP Beijing",
    "China University of Petroleum, East China": "CUP East China",
    "China University of Geosciences": "CUG",
    "China University of Geosciences (Beijing)": "CUG Beijing",
    "China University of Mining and Technology": "CUMT",
    "China University of Mining and Technology - Beijing": "CUMT Beijing",
    "Southwest Jiaotong University": "SWJTU",
    "Beijing Jiaotong University": "BJTU",
    "Harbin Engineering University": "HEU",
    "North China Electric Power University": "NCEPU",
    "Beijing Technology and Business University": "BTBU",
    "Chinese University of Hong Kong": "CUHK",
    "Hong Kong University of Science and Technology": "HKUST",
    "Hong Kong Polytechnic University": "PolyU",
    "City University of Hong Kong": "CityU",
    "Chinese Academy of Agricultural Sciences": "CAAS",
    "Institute of Physics": "CAS IOP",
    "Institute of Chemistry": "CAS ICCAS",
    "Institute of Metal Research": "CAS IMR",
    "Dalian Institute of Chemical Physics": "CAS DICP",
    "Shanghai Institute of Organic Chemistry": "CAS SIOC",
    "Aerospace Information Research Institute": "CAS AIR",
    "Institute of Automation": "CAS IA",
    "Shanghai Advanced Research Institute": "CAS SARI",
    "Beijing Institute of Nanoenergy and Nanosystems": "CAS BINN",
    "Research Institute of Petroleum Exploration and Development": "RIPED",
    "Dana-Farber Cancer Institute": "Dana-Farber",
    "Scripps Research Institute": "Scripps Research",
    "Observatoire de Paris": "Paris Observatory",
    "Rice University": "Rice",
    "National University of Defense Technology": "NUDT",
    "Singapore Institute of Manufacturing Technology": "SIMTech",
    "Wuhan University of Technology": "WUT",
    "University of Leeds": "Leeds",
    "Southwest Petroleum University": "SWPU",
    "East China University of Science and Technology": "ECUST",
    "Uppsala University": "Uppsala",
    "University of South Carolina": "South Carolina",
    "University of Connecticut": "UConn",
    "University of Münster": "Münster",
    "Shenyang National Laboratory for Materials Science": "Shenyang National Lab",
    "Washington University in St. Louis": "WashU",
    "Fraunhofer Institute for Solar Energy Systems": "Fraunhofer ISE",
    "Delft University of Technology": "TU Delft",
    "Wageningen University & Research": "Wageningen",
    "Friedrich-Alexander-Universität Erlangen-Nürnberg": "FAU Erlangen",
    "Technische Universität Darmstadt": "TU Darmstadt",
    "Technische Universität Berlin": "TU Berlin",
    "Institut polytechnique de Grenoble": "Grenoble INP",
    "King Fahd University of Petroleum and Minerals": "KFUPM",
    "The Ohio State University": "Ohio State",
    "Texas A&M University": "Texas A&M",
    "The University of Sydney": "Sydney",
    "UNSW Sydney": "UNSW",
    "The University of Western Australia": "UWA",
    "The University of Adelaide": "Adelaide",
    "Queen Mary University of London": "QMUL",
    "National Taiwan University": "NTU Taiwan",
    "National Tsing Hua University": "NTHU",
    "National Cheng Kung University": "NCKU",
    "University at Buffalo, State University of New York": "SUNY Buffalo",
    "Indian Institute of Technology Guwahati": "IIT Guwahati",
    "Rutherford Appleton Laboratory": "RAL",
    "Sandia National Laboratories": "Sandia",
    "United States Naval Research Laboratory": "US Naval Research Lab",
    "The University of Tokyo": "UTokyo",
    "The University of Osaka": "Osaka University",
}


INST_EN_SHORT.update({
    "Institut de physique du globe de Paris": "IPGP",
    "Norwegian Institute of Marine Research": "IMR Norway",
    "Oregon State University": "Oregon State",
    "Ocean University of China": "OUC",
    "Seoul National University": "SNU",
    "University of Southampton": "Southampton",
    "Florida State University": "FSU",
    "University of Strathclyde": "Strathclyde",
    "Brigham and Women's Hospital": "BWH",
    "Northeast Petroleum University": "NEPU",
    "Universidad de Buenos Aires": "UBA",
    "Oregon Institute of Technology": "Oregon Tech",
    "University of Hawaiʻi at Mānoa": "UH Mānoa",
    "Institute for Advanced Study": "IAS",
    "Ben-Gurion University of the Negev": "BGU",
    "Environmental Protection Agency": "EPA",
    "Carnegie Institution for Science": "Carnegie Science",
    "South China Agricultural University": "SCAU",
    "Max Planck Institute for Astronomy": "MPIA",
    "Eindhoven University of Technology": "TU/e",
    "Max Planck Institute of Quantum Optics": "MPQ",
    "National Yang Ming Chiao Tung University": "NYCU",
    "Carl von Ossietzky Universität Oldenburg": "Oldenburg",
    "Rutgers, The State University of New Jersey": "Rutgers",
    "Changchun Institute of Applied Chemistry": "CIAC",
    "National High Magnetic Field Laboratory": "MagLab",
    "Institut des Géosciences de l'Environnement": "IGE",
    "HUN-REN Institute for Computer Science and Control": "SZTAKI",
    "The Institute of Scientific and Industrial Research, The University of Osaka": "SANKEN"
})

INST_ZH_MAP.update({
    "Silesian University of Technology": "Silesian Tech 西里西亚工业大学",
    "Chalmers University of Technology": "Chalmers 查尔姆斯理工大学",
    "China Academy of Railway Sciences": "CARS 中国铁道科学研究院"
})

INST_ZH_MAP.update({
    "Graz University of Technology": "TU Graz 格拉茨工业大学",
    "Institute of Environmental Engineering": "IEE 环境工程研究所",
    "Istituto Nazionale di Geofisica e Vulcanologia": "INGV 意大利国家地球物理与火山学研究所",
    "Met Office": "Met Office 英国气象局",
    "Monash University": "Monash 莫纳什大学",
    "Swedish University of Agricultural Sciences": "SLU 瑞典农业科学大学",
    "University of Oklahoma": "OU 俄克拉何马大学",
    "University of Stirling": "Stirling 斯特灵大学"
})

INST_ZH_MAP.update({
    "Beijing National Laboratory for Molecular Sciences": "BNLMS 北京分子科学国家研究中心",
    "Instituto Superior Técnico": "Técnico 里斯本高等技术学院",
    "Max-Planck-Institut für Kohlenforschung": "MPI-Kofo 马普煤炭研究所",
    "Sungkyunkwan University": "SKKU 成均馆大学",
    "University of Lisbon": "ULisboa 里斯本大学",
    "University of Notre Dame": "Notre Dame 圣母大学",
    "University of Rochester": "Rochester 罗切斯特大学",
    "Université Laval": "Laval 拉瓦尔大学",
    "Vanderbilt University": "Vanderbilt 范德堡大学",
    "Yangzhou University": "YZU 扬州大学"
})

INST_ZH_MAP.update({
    "Ames Research Center": "NASA Ames 艾姆斯研究中心",
    "Chongqing University": "CQU 重庆大学",
    "Colorado School of Mines": "Mines 科罗拉多矿业学院",
    "Durham University": "Durham 杜伦大学",
    "Guangdong University of Technology": "GDUT 广东工业大学",
    "Institute of Microelectronics": "IME 微电子研究院",
    "Instituto de Telecomunicações": "IT 葡萄牙电信研究所",
    "Istituto Nazionale di Fisica Nucleare": "INFN 意大利国家核物理研究所",
    "Joint Institute for Nuclear Research": "JINR 联合核研究所",
    "King Saud University": "KSU 沙特国王大学",
    "Kunming University of Science and Technology": "KUST 昆明理工大学",
    "Nanjing University of Aeronautics and Astronautics": "NUAA 南京航空航天大学",
    "Nanjing University of Science and Technology": "NJUST 南京理工大学",
    "Shandong University": "SDU 山东大学",
    "Tel Aviv University": "TAU 特拉维夫大学",
    "Tokyo Institute of Technology": "Tokyo Tech 东京工业大学",
    "Universidade de Vigo": "UVigo 维戈大学",
    "University of St Andrews": "St Andrews 圣安德鲁斯大学",
    "University of Trento": "UniTrento 特伦托大学",
    "University of Warwick": "Warwick 华威大学"
})

INST_ZH_MAP.update({
    "Ruhr-University Bochum": "RUB 波鸿鲁尔大学",
    "National Laboratory of Solid State Microstructures": "NLSSM 固体微结构物理国家实验室",
    "Babol Noshirvani University of Technology": "BNUT 巴博勒努希尔瓦尼理工大学",
    "Khazar University": "Khazar 哈扎尔大学",
    "Ton Duc Thang University": "TDTU 孙德胜大学",
    "Institut Agro Montpellier": "Institut Agro 蒙彼利埃农学院",
    "McGill University": "McGill 麦吉尔大学",
    "King Abdulaziz University": "KAU 阿卜杜勒阿齐兹国王大学",
    "Ames National Laboratory": "Ames 艾姆斯国家实验室",
    "Stanford Medicine": "Stanford Med 斯坦福医学中心",
    "Donnelly Centre for Cellular and Biomolecular Research": "Donnelly 多伦多大学唐纳利中心",
    "Ngee Ann Polytechnic": "NP 义安理工学院",
    "Singapore University of Social Sciences": "SUSS 新加坡社科大学",
    "Lamont-Doherty Earth Observatory": "LDEO 拉蒙特－多尔蒂地球观测站",
})
ADMINISTRATIVE_BODIES = {
    "Hungarian Academy of Sciences", "United States Department of Agriculture",
    "Consejo Nacional de Investigaciones Científicas y Técnicas",
    "Technologies & méthodes pour les agricultures de demain",
}


INST_ZH_MAP.update({
    "Nanjing University of Posts and Telecommunications": "NJUPT 南京邮电大学",
    "Fuzhou University": "FZU 福州大学",
    "The University of Melbourne": "Melbourne 墨尔本大学",
    "Virginia Tech": "Virginia Tech 弗吉尼亚理工大学",
    "University of Surrey": "Surrey 萨里大学",
    "Keio University": "Keio 庆应义塾大学",
    "University of Amsterdam": "UvA 阿姆斯特丹大学",
    "University of Glasgow": "Glasgow 格拉斯哥大学",
    "Beijing University of Technology": "BJUT 北京工业大学",
    "National Chin-Yi University of Technology": "NCUT 勤益科技大学",
    "National Technical University of Athens": "NTUA 雅典国家技术大学",
    "Shanghai University": "SHU 上海大学",
    "Marshall Space Flight Center": "NASA MSFC 马歇尔航天中心",
    "Politecnico di Torino": "PoliTO 都灵理工大学",
    "National Research Council": "CNR 意大利国家研究委员会",
    "Ontario Tech University": "Ontario Tech 安大略理工大学",
    "Universidade de São Paulo": "USP 圣保罗大学",
    "Centers for Disease Control and Prevention": "CDC 美国疾控中心",
    "The University of Queensland": "UQ 昆士兰大学",
    "University of Georgia": "UGA 佐治亚大学",
    "Mayo Clinic": "Mayo 梅奥诊所",
    "Indian Agricultural Research Institute": "IARI 印度农业研究所",
    "Stony Brook University": "Stony Brook 石溪大学",
    "University of Iowa": "Iowa 艾奥瓦大学",
    "University of Toledo": "Toledo 托莱多大学",
    "University of Nebraska–Lincoln": "UNL 内布拉斯加大学林肯分校",
    "Agricultural University of Athens": "AUA 雅典农业大学",
    "Chongqing Jiaotong University": "CQJTU 重庆交通大学",
    "Shijiazhuang Tiedao University": "STDU 石家庄铁道大学"
})


INST_ZH_MAP.update({
    "Austrian Academy of Sciences": "ÖAW 奥地利科学院",
    "University of Bologna": "UniBo 博洛尼亚大学"
})


INST_ZH_MAP.update({
    "Chinese University of Hong Kong, Shenzhen": "CUHK Shenzhen 香港中文大学（深圳）"
})


INST_ZH_MAP["Association of Super-Advanced Electronics"] = "ASET 超先进电子技术开发机构"


INST_ZH_MAP.update({
    "Cardiff University": "Cardiff 卡迪夫大学",
    "Singapore University of Technology and Design": "SUTD 新加坡科技设计大学",
    "Helmholtz-Zentrum Dresden-Rossendorf": "HZDR 德累斯顿－罗森多夫亥姆霍兹中心",
    "Dalian Maritime University": "DMU 大连海事大学",
    "Shanghai Maritime University": "SMU 上海海事大学",
    "Yangtze University": "Yangtze 长江大学",
    "University of Kentucky": "Kentucky 肯塔基大学",
})

def format_inst(name: str, cc: str) -> str:
    zh = INST_ZH_MAP.get(name, "")
    if name == "Northeastern University":
        zh = "美国东北大学" if cc == "US" else "东北大学"
    match = re.search(r"[\u3400-\u9fff]", zh)
    if not match:
        raise ValueError(f"Missing Chinese label: {name} ({cc})")
    en = zh[:match.start()].strip() or INST_EN_SHORT.get(name, name)
    region = CC_ZH.get(cc) or {"AR":"阿", "AZ":"阿塞", "HU":"匈", "IS":"冰", "LU":"卢", "VN":"越"}.get(cc, cc)
    if cc == "TW":
        return f"中国台湾 · {en} {zh[match.start():]}"
    return f"{en} {zh[match.start():]} ({region})"


# These fields have a dedicated recent search in the cached extraction scripts.
RECENT_SPECIFIC = ELITE_JOURNAL_ONLY_SLUGS | {
    "packaging-power-semi", "electronic-materials", "aero-engines",
    "shipbuilding-marine", "uhv-smart-grid",
}
PROXIES = {
    "industrial-software": ("software-systems", "软件工程"),
    "silicon-photonics": ("optics-photonics", "光学与激光"),
    "industrial-automation": ("cnc-automation", "自动化与机床"),
    "cnc-machine-tools": ("cnc-automation", "自动化与机床"),
    "drones-low-altitude": ("robotics", "机器人"),
    "high-speed-rail": ("naval-hsr", "船舶与高铁"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rank_field(field, recent, meta, csr, match, *, audit_tasks=None):
    slug = field["slug"]
    entries = {}
    if slug in PROXIES and slug not in CS_CSR_FALLBACK_SLUGS:
        method = "本领域 Crossref 标题专题样本"
    elif slug in CS_CSR_FALLBACK_SLUGS:
        hint = "会议折算篇数"
        method = "CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 " + ", ".join(sorted(CS_AREAS[slug]))
        for dept, count in csr[slug].items():
            name = CSR_TO_OA_NAME.get(dept, dept)
            entries[dept] = (name, CSR_CC_HINTS.get(dept), round(count, 6))
    else:
        if slug in RECENT_SPECIFIC:
            samples = [(slug, recent[slug])]
            years = "2016–2025"
        else:
            keys = MULTI_CACHE_SLUGS.get(slug, [slug])
            samples = [(key, read_json(CACHE_60_DIR / (key + ".json"))) for key in keys]
            years = "1950–2024"
        combined = len(samples) > 1
        hint = "分主题等权" if combined else "样本文献数"
        details = []
        for key, sample in samples:
            counts = {}
            for group in sample["inst_groups"]:
                iid = group["key"].split("/")[-1]
                m = meta[iid]
                name = m["display_name"]
                if name in ADMINISTRATIVE_BODIES or iid in EXTRA_EXCLUDE_IDS or m["type"] in {"company","funder"} or not is_valid_inst_v2(name, iid, m):
                    continue
                counts[iid] = group["count"]
            peak = max(counts.values())
            details.append(f"{key} ({sample['tier']}, n={sample['total']})")
            for iid,count in counts.items():
                old = entries.get(iid, (None, None, 0))[2]
                score = Fraction(count, peak * len(samples)) if combined else count
                entries[iid] = (meta[iid]["display_name"], meta[iid]["country_code"], old + score)
        method = f"OpenAlex {years} · " + " + ".join(details)
        if slug == "packaging-power-semi":
            hint = "封装与材料混合样本"
            method += "；封装、碳化硅与宽禁带词汇合并搜索，各子题权重未知"
        if slug == "gene-editing":
            hint = "生命科学子学科样本"
            method += "；使用 1312、1311 两个子学科及指定期刊，未限定基因编辑论文"
        if slug == "biopharma-vaccines":
            hint = "药学大类样本"
            method += "；使用 OpenAlex field 30 及指定期刊，未单独限定疫苗"
        if combined:
            method += "；各主题按最高机构计数归一化后等权平均"
    def eligible(iid):
        m = meta[iid]
        return (m["display_name"] not in ADMINISTRATIVE_BODIES and iid not in EXTRA_EXCLUDE_IDS
                and m.get("country_code") and m["type"] not in {"company","funder"}
                and is_valid_inst_v2(m["display_name"], iid, m))

    if slug == "aero-engines":
        entries, method = turbine_baseline(meta, match, eligible)
    sample = publication_sample(slug, match)
    # Broad field/subfield extracts and the mixed semiconductor-materials
    # keyword extract cannot independently rank these narrower fields.
    off_scope = {"mining-geo", "packaging-power-semi", "electronic-materials", "gene-editing",
                 "biopharma-vaccines", "rf-radar", "semiconductors", "cloud-computing", "telecom-5g"}
    base_weight = 0 if (slug in PROXIES and slug not in CS_CSR_FALLBACK_SLUGS) or slug in off_scope else .5
    if not base_weight:
        entries = {}
        method = "按本领域专题样本计分"
    focused_path = RANK_CACHE_DIR / "focused_baselines" / (slug + ".json")
    if slug in FOCUSED_BASELINES:
        focused = read_json(focused_path)
        entries = {}
        for group in focused["groups"]:
            iid = group["key"].split("/")[-1]
            if iid in meta and eligible(iid):
                inst = meta[iid]
                entries[iid] = (inst["display_name"], inst["country_code"], group["count"])
        if not entries:
            raise ValueError(f"{slug}: empty focused baseline")
        method = (f"OpenAlex {focused['years']} 领域题名基线（n={focused['count']}，作者机构分组）；"
                  f"实际主题式 {focused['query'].replace('|','/')}")
        base_weight = .5
    support, review_count, journal = review(slug, match)
    entries, evidence = composite(entries, sample, meta, eligible, base_weight)
    method += f"；专题检索 {' / '.join(QUERIES[slug])}，可识别署名 {sample[3]}/{sample[4]} 篇；基础样本权重 {base_weight:.0%}"
    hint = "按综合实力排序"
    # Retain only independently attested institutions. CSRankings names can
    # differ from OpenAlex; require an explicit name or alias for that join.
    names_to_ids = {(m["display_name"],m.get("country_code")):key for key,m in meta.items()}
    if audit_tasks is not None:
        ordered = sorted(entries, key=lambda k: (-entries[k][2], entries[k][0], k))
        for key in ordered[:16]:
            name, cc, value = entries[key]
            iid = key if key in meta else names_to_ids.get((name,cc))
            if iid and len(support.get(iid, {})) < 2:
                for term in QUERIES[slug]:
                    audit_tasks.append((slug, name, term))
        return
    linked = {}
    for key,(name,cc,value) in entries.items():
        iid = key if key in meta else names_to_ids.get((name,cc))
        papers = support.get(iid, {})
        if len(papers) >= 2:
            linked[key] = papers
    entries = {key:v for key,v in entries.items() if key in linked}
    # Suppress known component/parent duplicates only when both occur in the
    # same sample. Group counts cannot be added without work-level deduplication.
    present = {(name, cc) for name, cc, _ in entries.values()}
    entries = {
        key: entry for key, entry in entries.items()
        if (MERGE_ALIAS.get(entry[0]), entry[1]) not in present
        or MERGE_ALIAS.get(entry[0]) == entry[0]
    }
    if len(entries) < 8:
        raise ValueError(f"Insufficient ranked institutions: {slug} ({len(entries)}/8)")
    rows = []
    previous = None
    for position,(key,(name,cc,value)) in enumerate(sorted(entries.items(), key=lambda x: (-x[1][2], x[1][0], x[0]))[:8], 1):
        if value != previous:
            rank = position
        previous = value
        if not cc:
            raise ValueError(f"Missing country: {name}")
        score = round(float(value), 6) if not isinstance(value,int) else value
        rows.append(dict(label=format_inst(name, cc), raw_name=name, cc=cc, score=score, rank=rank, source_id=key, evidence=evidence[key],
                         verification_count=len(linked[key]), verification=list(linked[key].values())[:3]))
    alternate = sorted(entries, key=lambda key: (-evidence[key]["alternate"], entries[key][0], key))[:8]
    stable = len(set(alternate) & {r["source_id"] for r in rows})
    return dict(index=field["index"], name_zh=field["name_zh"], method=method, hint=hint,
                top8=rows, review_count=review_count, review_journal=journal, sensitivity_overlap=stable, matched=sample[3], retrieved=sample[4])


def main():
    recent = read_json(RANK_CACHE_DIR / "openalex_recent_2016_2025.json")
    meta = read_json(RANK_CACHE_DIR / "openalex_inst_meta.json")
    csr = load_csrankings()
    match = institution_matcher(meta)
    results = {f["slug"]: rank_field(f, recent, meta, csr, match) for f in FIELDS_V5}
    for slug, result in results.items():
        top = result["top8"]
        if len(top) != 8 or len({r["source_id"] for r in top}) != 8:
            raise ValueError(f"{slug}: eight distinct institutions required")
        if not 0 < result["matched"] <= result["retrieved"]:
            raise ValueError(f"{slug}: missing topic-specific affiliation evidence")
        for row in top:
            if not 0 <= row["score"] <= 100:
                raise ValueError(f"{slug}: invalid composite score")
            if row["cc"] == "TW" and not row["label"].startswith("中国台湾 · "):
                raise ValueError(f"{slug}: incorrect TW region")
    for filename in ("v4_enrich_01_20.json","v4_enrich_21_40.json","v4_enrich_41_60.json","v5_enrich_new.json"):
        path = SCRIPTS_DIR / filename
        data = read_json(path)
        for slug in data.keys() & results.keys():
            item = results[slug]
            data[slug]["science_hubs"] = [r["label"] for r in item["top8"]]
            data[slug]["science_ranking"] = dict(hint=item["hint"], method=item["method"], ranks=[r["rank"] for r in item["top8"]])
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    (RANK_CACHE_DIR / "quant_top8_all72.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")
    lines = [
        "# 72 个领域的科研机构排名与企业案例口径", "",
        "院校综合分衡量专题科研表现。已有可用基础样本的页面，基础指标与专题指标各占 50%；对无独立基础样本或已有基础抽样过宽的领域，仅使用本领域专题指标，具体比例逐页列出。基础指标在候选机构内按最高值归一。专题分含 65% 合作分摊产出和 35% 引用表现。后者按两年发表期分组，在同领域内计算引用百分位，按五篇等效论文向中位数平滑。总分用百分制，仅限本页比较。权重是本片编辑设定。",
        "专题数据源为 Crossref。每个关键词读取 2016–2025 年含署名的期刊论文相关性前 250 条，要求标题涵盖检索词，跨词按 DOI 去重。根据现有机构字典匹配作者地址，按识别出的机构数分摊；只有专题样本的新候选至少有两篇。未识别地址、会议论文覆盖不足、英语用词和相关性截断均影响结果。专题缺测不计贡献，不等于该机构没有成果。原始请求、标题、署名、引用数及 DOI 均保存在 cache_rankings/crossref_topics。来源 https://www.crossref.org/documentation/retrieve-metadata/rest-api/ 。",
        "右栏保留项目已有的领域代表实体编辑顺序，企业单项实绩可点选查来源；其名次没有按院校模型计算。", "",
        "国家产业图与企业使用不同统计主体。钢铁国家模型约 53% 粗钢、32% 特钢与合金、15% 专利，这组权重不能直接分配给企业。若制作企业综合分，应先界定同业与合并范围，在同一年度按吨数衡量规模、按约定牌号的外销量或销售额衡量高端产品、按去重的同类专利族衡量研发。各维度用一致分母换算份额，避免产品营收与总营收重复加权。缺失值单列，权重变动后检查名次是否稳定。当前企业资料不足以支撑该比较。", "",
        "|领域|数据范围与排序方法|机构（名次、指标值）|","|---|---|---|",
    ]
    for obj in results.values():
        labels = " · ".join(f"{r['rank']}. {r['label']}（{r['score']}）" for r in obj["top8"])
        lines.append(f"|{obj['index']} {obj['name_zh']}|{obj['method']}|{labels}|")
    lines.extend(["", "## 权重敏感性", "", "基础权重由 50% 改为 40%；纯专题页将产出与引用权重从 65/35 改为 55/45。以下为前八保留席数。", "", *[f"- {obj['index']} {obj['name_zh']}：{obj['sensitivity_overlap']}/8" for obj in results.values()]])
    lines.extend(["", "## 逐领域敏感性检查", "",
        "对照同领域近十年 OpenAlex 缓存的机构前八。两份样本可能沿用相同或相邻主题；重合数只用于识别对检索范围和时段的依赖。直接使用该缓存的页面缺少第二套证据，列为同源。机构国别由来源记录决定。", "",
        "|页|领域|最多席位的地区|近十年样本重合席位|", "|---|---|---|---|"])
    for field in FIELDS_V5:
        slug = field["slug"]
        rows = results[slug]["top8"]
        counts = {}
        for row in rows:
            counts[row["cc"]] = counts.get(row["cc"], 0) + 1
        peak = max(counts.values())
        regions = "/".join(sorted(cc for cc, n in counts.items() if n == peak))
        sample = recent.get(slug, {})
        candidates = []
        for g in sample.get("inst_groups", []):
            iid = g["key"].split("/")[-1]
            m = meta[iid]
            name = m["display_name"]
            if name in ADMINISTRATIVE_BODIES or iid in EXTRA_EXCLUDE_IDS or m["type"] in {"company","funder"} or not is_valid_inst_v2(name,iid,m):
                continue
            candidates.append((name,m["country_code"],g["count"],iid))
        present = {(n,c) for n,c,_,_ in candidates}
        ordered = sorted((r for r in candidates if MERGE_ALIAS.get(r[0]) == r[0] or (MERGE_ALIAS.get(r[0]),r[1]) not in present), key=lambda r:(-r[2],r[0],r[3]))
        common = len({r["source_id"] for r in rows} & {r[3] for r in ordered[:8]})
        check = "基础分同源" if slug in RECENT_SPECIFIC and slug != "aero-engines" else "机构标识体系不同" if slug in CS_CSR_FALLBACK_SLUGS else str(common) if len(ordered)>=8 else "资料不足"
        lines.append(f"|{field['index']}|{field['name_zh']}|{regions} · {peak}/8|{check}|")
    from itertools import combinations
    lines.extend(["", "## 跨领域名单重合（至少六席）", "",
                  "按来源机构原名与地区比对。共用研究机构可以跨榜出现；表中列出两份样本供复核。", "",
                  "|领域 A|领域 B|重合席位|样本 A|样本 B|", "|---|---|---:|---|---|"])
    for a, b in combinations(results.values(), 2):
        names_a = {(r["raw_name"], r["cc"]) for r in a["top8"]}
        names_b = {(r["raw_name"], r["cc"]) for r in b["top8"]}
        overlap = len(names_a & names_b)
        if overlap >= 6:
            lines.append(f"|{a['index']} {a['name_zh']}|{b['index']} {b['name_zh']}|{overlap}|{a['method']}|{b['method']}|")
    lines.extend(["", "## 全部 576 席的署名复核", "",
                  "每页核对高引用专题检索、相关性检索第 251–500 条、定向机构署名检索和专业期刊样本；排除原专题检索返回的全部 DOI，航发页额外排除计分专刊的既有 DOI。每个入选机构至少须有两篇不同 DOI 的另取文献署名，部分席位用 OpenAlex 作者机构标识交叉核对。OpenAlex 历史聚合未提供 DOI，无法排除它与复核样本的交集。期刊缺失署名、只覆盖一个子方向及机构英文名匹配会影响覆盖。证据证明具体研究活动，无法单独证明全世界的绝对名次。"])
    scope_notes = read_json(SCRIPTS_DIR / "institution_scope_review.json")
    for slug, obj in results.items():
        lines.extend(["", f"### {obj['index']} {obj['name_zh']}", "", scope_notes[slug], "", f"计分：{obj['method']}。复核专题或期刊文献共 {obj['review_count']} 篇；选刊 {obj['review_journal']}。", "",
                      "|名次|机构|综合分|另取署名文献数|示例 DOI|","|---:|---|---:|---:|---|"])
        for row in obj["top8"]:
            refs = " · ".join(f"[{r['doi']}](https://doi.org/{r['doi']})" for r in row["verification"])
            lines.append(f"|{row['rank']}|{row['label']}|{row['score']:.2f}|{row['verification_count']}|{refs}|")
    (ROOT / "INSTITUTION_METHODOLOGY_72.md").write_text("\n".join(lines)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
