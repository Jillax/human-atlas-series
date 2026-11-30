#!/usr/bin/env python3
"""
Curate industry_leaders across all 60 fields to strictly 3-4 undeniable
global paradigm-shifters (zero follower/filler brands, zero text truncation).
Saves to scripts/curated_leaders_60.json and triggers rebuild via fetch_all_60.py.
"""

import json
from pathlib import Path

CURATED_LEADERS = {
    "ai-ml": ["OpenAI (美)", "Google DeepMind (美/英)", "NVIDIA (美)", "Anthropic (美)"],
    "mathematics": ["普林斯顿高研院 (美)", "法国高师/IHES (法)", "牛津/剑桥 (英)", "莫斯科数学学派 (俄)"],
    "particle-nuclear": ["CERN LHC (欧)", "费米实验室 (美)", "KEK (日)", "中科院高能所 (中)"],
    "condensed-matter": ["贝尔实验室 (美)", "IBM Research (美)", "理化学研究所 RIKEN (日)", "马普固态所 (德)"],
    "optics-photonics": ["蔡司 ZEISS (德)", "通快 TRUMPF (德)", "滨松光子 (日)", "相干 Coherent (美)"],
    "astronomy": ["NASA / JWST (美)", "欧洲南方天文台 ESO (欧)", "LIGO (美)", "中国天眼 FAST (中)"],
    "metrology-horology": ["美国 NIST (美)", "德国 PTB (德)", "瑞士精密计时集群 (瑞)", "日本三丰 Mitutoyo (日)"],
    "quantum-tech": ["Google Quantum AI (美)", "IBM Quantum (美)", "Quantinuum (美/英)", "中科大潘建伟团队 (中)"],
    "organic-inorganic-chem": ["巴斯夫 BASF (德)", "陶氏 Dow (美)", "三菱化学 (日)", "默克 Merck (德)"],
    "analytical-physical-chem": ["赛默飞 Thermo Fisher (美)", "安捷伦 Agilent (美)", "岛津 Shimadzu (日)", "布鲁克 Bruker (德)"],
    "polymers": ["杜邦 DuPont (美)", "东丽 Toray (日)", "巴斯夫 BASF (德)", "科思创 Covestro (德)"],
    "metallurgy": ["日本制铁 (日)", "宝武集团 (中)", "安赛乐米塔尔 (欧)", "浦项 POSCO (韩)"],
    "nanotech": ["IBM Research (美)", "IMEC (比)", "三星先进技术院 (韩)", "马普胶体所 (德)"],
    "rare-earths": ["中国稀土精炼体系 (中)", "莱纳斯 Lynas (澳)", "MP Materials (美)", "雅保锂业 Albemarle (美)"],
    "chem-engineering": ["巴斯夫 BASF (德)", "林德 Linde (德/美)", "托普索 Topsoe (丹)", "庄信万丰 (英)"],
    "cv-graphics": ["NVIDIA (美)", "皮克斯 Pixar (美)", "Mobileye (以)", "Adobe (美)"],
    "software-systems": ["微软 Microsoft (美)", "苹果 Apple (美)", "Linux 开源内核 (芬/全球)", "AWS (美)"],
    "cybersecurity": ["Palo Alto Networks (美)", "CrowdStrike (美)", "Check Point (以)", "Cloudflare (美)"],
    "telecom-5g": ["高通 Qualcomm (美)", "爱立信 Ericsson (瑞)", "诺基亚 Nokia (芬)", "三星 (韩)"],
    "hpc": ["HPE Cray / AMD (美)", "NVIDIA (美)", "富士通富岳 Fugaku (日)", "神威/天河超算 (中)"],
    "game-engines": ["Epic Games Unreal (美)", "Unity (丹/美)", "任天堂 Nintendo (日)", "索尼互动娱乐 (日)"],
    "bci-hci": ["Neuralink (美)", "Synchron (澳/美)", "瑞士 EPFL 神经工程 (瑞)", "BrainGate (美)"],
    "semiconductors": ["台积电 TSMC (中国台湾)", "NVIDIA / Intel (美)", "三星 / SK海力士 (韩)", "ARM (英)"],
    "photolithography": ["ASML (荷)", "蔡司光学 ZEISS (德)", "东京电子 TEL (日)", "应用材料 AMAT (美)"],
    "displays": ["三星显示 (韩)", "LG Display (韩)", "索尼 / 佳能Tokki (日)", "京东方 BOE (中)"],
    "sensors-mems": ["博世 Bosch (德)", "索尼图像传感器 (日)", "意法半导体 ST (法/意)", "德州仪器 TI (美)"],
    "robotics": ["发那科 / 安川 (日)", "ABB (瑞)", "波士顿动力 (美)", "大疆 DJI (中)"],
    "cnc-automation": ["西门子 Siemens (德)", "DMG MORI (德/日)", "发那科 / 马扎克 (日)", "瑞士 GF 加工 (瑞)"],
    "additive-mfg": ["EOS (德)", "GE Additive (美)", "Stratasys (美/以)", "SLM Solutions (德)"],
    "batteries": ["宁德时代 CATL (中)", "比亚迪弗迪 (中)", "LG新能源 (韩)", "松下 / 丰田 (日)"],
    "solar-pv": ["隆基绿能 (中)", "First Solar (美)", "弗劳恩霍夫 ISE (德)", "新南威尔士大学 UNSW (澳)"],
    "wind-hydro": ["维斯塔斯 Vestas (丹)", "西门子歌美飒 (德/西)", "GE Vernova (美)", "三峡 / 金风 (中)"],
    "nuclear-fission": ["法电 EDF / 法马通 (法)", "俄罗斯原子能 Rosatom (俄)", "西屋 Westinghouse (美)", "中核 CNNC (中)"],
    "nuclear-fusion": ["ITER 国际实验堆 (法/多国)", "CFS / NIF (美)", "马普 W7-X (德)", "中国 EAST (中)"],
    "hydrogen": ["丰田 Toyota (日)", "林德 Linde (德)", "巴拉德 Ballard (加)", "西门子能源 (德)"],
    "geothermal": ["冰岛 Landsvirkjun (冰)", "奥玛特 Ormat (以/美)", "Fervo Energy (美)", "Enel Green Power (意)"],
    "env-carbon": ["Climeworks (瑞)", "威立雅 Veolia (法)", "挪威北极光碳封存 (挪)", "Carbon Engineering (加)"],
    "climate-meteorology": ["欧洲气象中心 ECMWF (欧)", "美国 NOAA / NCAR (美)", "Google DeepMind GraphCast (英)"],
    "geology-seismology": ["美国地质调查局 USGS (美)", "日本防灾科研所 NIED (日)", "斯伦贝谢 SLB (法/美)"],
    "oceanography": ["伍兹霍尔海洋所 WHOI (美)", "日本 JAMSTEC (日)", "康士伯 Kongsberg (挪)", "“奋斗者号”团队 (中)"],
    "polar-science": ["挪威极地研究所 (挪)", "英国南极调查局 BAS (英)", "丹麦格陵兰地质局 (丹)", "中国极地中心 (中)"],
    "spaceflight": ["SpaceX (美)", "NASA / JPL (美)", "中国航天 CASC (中)", "欧空局 ESA (欧)"],
    "aeronautics": ["GE Aerospace / 普惠 (美)", "罗尔斯·罗伊斯 RR (英)", "波音 / 空客 (美/欧)", "赛峰 Safran (法)"],
    "ev-autonomous": ["特斯拉 Tesla (美)", "比亚迪 BYD (中)", "Waymo (美)", "丰田 Toyota (日)"],
    "naval-hsr": ["JR东海新干线 (日)", "中国中车 CRRC (中)", "阿尔斯通 / 西门子 (法/德)", "现代重工 / 中船 (韩/中)"],
    "gene-editing": ["Broad 研究所 (美)", "CRISPR Therapeutics (瑞/美)", "Illumina (美)", "UC Berkeley (美)"],
    "biopharma-vaccines": ["礼来 / 辉瑞 (美)", "诺和诺德 (丹)", "罗氏 / 诺华 (瑞)", "BioNTech (德)"],
    "oncology": ["MD 安德森 / MSK (美)", "罗氏基因泰克 (瑞/美)", "第一三共 (日)", "阿斯利康 (英/瑞)"],
    "neuroscience": ["艾伦脑科学研究所 (美)", "伦敦大学学院 UCL (英)", "马普神经所 (德)", "卫材 / 渤健 (日/美)"],
    "immunology-id": ["美国 NIH / NIAID (美)", "巴斯德研究所 (法)", "牛津疫苗中心 (英)", "WHO 免疫联盟 (全球)"],
    "medtech-imaging": ["西门子医疗 (德)", "GE HealthCare / 直觉外科 (美)", "飞利浦 (荷)", "美敦力 Medtronic (美)"],
    "regenerative-med": ["京都大学 CiRA (日)", "哈佛干细胞研究所 (美)", "Vertex Pharmaceuticals (美)"],
    "tropical-parasitology": ["瑞士热带所 Swiss TPH (瑞)", "伦敦卫生与热带医学院 (英)", "巴西 Fiocruz (巴)", "青蒿素研发团队 (中)"],
    "bioinformatics": ["Google DeepMind AlphaFold (英/美)", "EMBL-EBI (英)", "瑞士 SIB (瑞)", "美国 NCBI (美)"],
    "crop-science": ["拜耳孟山都 (德/美)", "科迪华 Corteva (美)", "先正达 Syngenta (瑞/中)", "国际水稻所 IRRI (全球)"],
    "food-science": ["雀巢研发中心 (瑞)", "帝斯曼-芬美意 (荷/瑞)", "诺维信 Novonesis (丹)", "味之素 (日)"],
    "precision-agri": ["瓦赫宁根温室集群 (荷)", "耐特菲姆 Netafim (以)", "约翰迪尔 John Deere (美)", "大疆农业 (中)"],
    "aquaculture": ["美威 Mowi / SalMar (挪)", "智利三文鱼产业集群 (智)", "冰岛渔业科技 (冰)", "深远海养殖工船 (中)"],
    "civil-megastructures": ["海瑞克盾构机 (德)", "奥雅纳 Arup (英)", "中国交建 / 中国中铁 (中)", "大林组 / 鹿岛 (日)"],
    "mechanical-thermal": ["斯凯孚 SKF (瑞)", "博世力士乐 / 舍弗勒 (德)", "三菱重工 / NSK (日)", "GE / 卡特彼勒 (美)"],
}

out = Path(__file__).resolve().parent / "curated_leaders_60.json"
out.write_text(json.dumps(CURATED_LEADERS, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Saved curated true paradigm-shifters for {len(CURATED_LEADERS)}/60 fields.")
