# 72 个领域的科研机构排名与企业案例口径

院校综合分衡量专题科研表现。已有可用基础样本的页面，基础指标与专题指标各占 50%；对无独立基础样本或已有基础抽样过宽的领域，仅使用本领域专题指标，具体比例逐页列出。基础指标在候选机构内按最高值归一。专题分含 65% 合作分摊产出和 35% 引用表现。后者按两年发表期分组，在同领域内计算引用百分位，按五篇等效论文向中位数平滑。总分用百分制，仅限本页比较。权重是本片编辑设定。
专题数据源为 Crossref。每个关键词读取 2016–2025 年含署名的期刊论文相关性前 250 条，要求标题涵盖检索词，跨词按 DOI 去重。根据现有机构字典匹配作者地址，按识别出的机构数分摊；只有专题样本的新候选至少有两篇。未识别地址、会议论文覆盖不足、英语用词和相关性截断均影响结果。专题缺测不计贡献，不等于该机构没有成果。原始请求、标题、署名、引用数及 DOI 均保存在 cache_rankings/crossref_topics。来源 https://www.crossref.org/documentation/retrieve-metadata/rest-api/ 。
右栏保留项目已有的领域代表实体编辑顺序，企业单项实绩可点选查来源；其名次没有按院校模型计算。

国家产业图与企业使用不同统计主体。钢铁国家模型约 53% 粗钢、32% 特钢与合金、15% 专利，这组权重不能直接分配给企业。若制作企业综合分，应先界定同业与合并范围，在同一年度按吨数衡量规模、按约定牌号的外销量或销售额衡量高端产品、按去重的同类专利族衡量研发。各维度用一致分母换算份额，避免产品营收与总营收重复加权。缺失值单列，权重变动后检查名次是否稳定。当前企业资料不足以支撑该比较。

|领域|数据范围与排序方法|机构（名次、指标值）|
|---|---|---|
|01 数学|OpenAlex 1950–2024 · mathematics (T1(Elite+Top10%+>50), n=5223)；专题检索 number theory / algebraic geometry / partial differential equations，可识别署名 347/578 篇；基础样本权重 50%|1. MIT 麻省理工学院 (美)（74.259895） · 2. Harvard 哈佛大学 (美)（72.020878） · 3. Princeton 普林斯顿大学 (美)（70.906837） · 4. Stanford 斯坦福大学 (美)（64.800159） · 5. Oxford 牛津大学 (英)（53.100758） · 6. UC Berkeley 加州大学伯克利分校 (美)（48.077933） · 7. Michigan 密歇根大学 (美)（44.368447） · 8. Warwick 华威大学 (英)（43.194557）|
|02 粒子与核物理|OpenAlex 1950–2024 · particle-nuclear (T1(Elite+Top10%+>50), n=11680)；专题检索 particle physics / nuclear physics，可识别署名 230/387 篇；基础样本权重 50%|1. MIT 麻省理工学院 (美)（72.782814） · 2. UTokyo 东京大学 (日)（68.260318） · 3. LBNL 劳伦斯伯克利实验室 (美)（61.78478） · 4. ANL 阿贡国家实验室 (美)（60.787064） · 5. CERN 欧洲核子研究中心 (瑞士)（60.744384） · 6. JINR 联合核研究所 (俄)（57.807101） · 7. BNL 布鲁克海文国家实验室 (美)（57.061978） · 8. UC Berkeley 加州大学伯克利分校 (美)（50.79092）|
|03 凝聚态物理|OpenAlex 1950–2024 · condensed-matter (T1(Elite+Top10%+>50), n=17086)；专题检索 condensed matter / quantum materials，可识别署名 317/420 篇；基础样本权重 50%|1. UTokyo 东京大学 (日)（92.451404） · 2. MIT 麻省理工学院 (美)（66.284648） · 3. Princeton 普林斯顿大学 (美)（60.662849） · 4. Stanford 斯坦福大学 (美)（56.333765） · 5. CAS IOP 中科院物理研究所 (中)（55.083681） · 6. LANL 洛斯阿拉莫斯实验室 (美)（52.320481） · 7. Harvard 哈佛大学 (美)（50.686653） · 8. BNL 布鲁克海文国家实验室 (美)（49.893277）|
|04 天文学与天体物理|OpenAlex 1950–2024 · astronomy (T1(Elite+Top10%+>50), n=42922)；专题检索 galaxy formation / exoplanet，可识别署名 368/465 篇；基础样本权重 50%|1. Cambridge 剑桥大学 (英)（72.087406） · 2. Caltech 加州理工学院 (美)（71.497589） · 3. CfA 哈佛-史密松天体中心 (美)（61.148042） · 4. MIT 麻省理工学院 (美)（57.196058） · 5. UC Berkeley 加州大学伯克利分校 (美)（53.595864） · 6. STScI 太空望远镜科学所 (美)（46.984642） · 7. Durham 杜伦大学 (英)（45.342137） · 8. Arizona 亚利桑那大学 (美)（45.149108）|
|05 量子计算与量子通信|OpenAlex 1950–2024 · quantum-tech (T1(Elite+Top10%+>50), n=695)；专题检索 quantum computing / quantum communication，可识别署名 299/493 篇；基础样本权重 50%|1. MIT 麻省理工学院 (美)（82.163289） · 2. USTC 中国科学技术大学 (中)（56.375994） · 3. Tsinghua 清华大学 (中)（54.978279） · 4. Waterloo 滑铁卢大学 (加)（49.946523） · 5. NIST 美国国家标准技术院 (美)（37.782865） · 6. LANL 洛斯阿拉莫斯实验室 (美)（37.421602） · 7. Maryland 马里兰大学 (美)（33.908158） · 8. ÖAW 奥地利科学院 (奥)（33.395159）|
|06 光学与激光物理|OpenAlex 1950–2024 · optics-photonics (T1(Elite+Top10%+>50), n=17336)；专题检索 nonlinear optics / laser spectroscopy，可识别署名 346/487 篇；基础样本权重 50%|1. NIST 美国国家标准技术院 (美)（67.781395） · 2. MIT 麻省理工学院 (美)（57.855554） · 3. USTC 中国科学技术大学 (中)（54.721451） · 4. MPQ 马普量子光学所 (德)（48.074491） · 5. Harvard 哈佛大学 (美)（47.004682） · 6. UTokyo 东京大学 (日)（45.357102） · 7. Nankai 南开大学 (中)（44.695184） · 8. Stanford 斯坦福大学 (美)（43.388476）|
|07 精密测量与原子计时|OpenAlex 1950–2024 · metrology-horology (T1(Elite+Top10%+>50), n=321)；专题检索 atomic clock / frequency metrology，可识别署名 95/111 篇；基础样本权重 50%|1. NIST 美国国家标准技术院 (美)（73.576105） · 2. NPL 英国国家物理实验室 (英)（48.85777） · 3. PTB 德国联邦物理技术院 (德)（47.566192） · 4. INRIM 意大利计量院 (意)（37.366453） · 5. NIM 中国计量科学研究院 (中)（30.970721） · 6. CU Boulder 科罗拉多大学博尔德 (美)（30.365949） · 7. BIPM 国际计量局 (法)（29.861111） · 8. Paris Observatory 巴黎天文台 (法)（22.468271）|
|08 应用数学与复杂系统|OpenAlex 2016–2025 · applied-math (elite-journals-top10%, n=3188)；专题检索 numerical analysis / stochastic optimization / complex systems，可识别署名 416/747 篇；基础样本权重 50%|1. Stanford 斯坦福大学 (美)（77.555207） · 2. MIT 麻省理工学院 (美)（77.547578） · 3. Brown 布朗大学 (美)（67.454578） · 4. Peking University 北京大学 (中)（62.496415） · 5. EPFL 洛桑联邦理工 (瑞士)（59.005166） · 6. Purdue 普渡大学 (美)（58.61388） · 7. Imperial 帝国理工学院 (英)（57.866687） · 8. Tsinghua 清华大学 (中)（57.486477）|
|09 人工智能与大模型|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 aaai, acl, emnlp, iclr, icml, ijcai, naacl, nips；专题检索 machine learning / large language models，可识别署名 315/494 篇；基础样本权重 50%|1. Tsinghua 清华大学 (中)（78.076773） · 2. CMU 卡内基梅隆大学 (美)（75.610965） · 3. Stanford 斯坦福大学 (美)（72.913832） · 4. Peking University 北京大学 (中)（61.094145） · 5. MIT 麻省理工学院 (美)（57.846932） · 6. Nanjing University 南京大学 (中)（55.621433） · 7. UW 华盛顿大学 (美)（49.137425） · 8. SJTU 上海交通大学 (中)（48.505828）|
|10 计算机视觉与计算机图形学|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 cvpr, eccv, eurographics, iccv, siggraph, siggraph-asia, vis, vr；专题检索 computer vision / computer graphics，可识别署名 178/426 篇；基础样本权重 50%|1. Zhejiang University 浙江大学 (中)（76.300858） · 2. Peking University 北京大学 (中)（67.626078） · 3. SJTU 上海交通大学 (中)（58.338421） · 4. Tsinghua 清华大学 (中)（51.914891） · 5. UW 华盛顿大学 (美)（50.851085） · 6. NTU 南洋理工大学 (新)（50.000167） · 7. Stanford 斯坦福大学 (美)（46.884751） · 8. SNU 首尔国立大学 (韩)（44.996411）|
|11 操作系统与基础软件|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 asplos, eurosys, fast, fse, icse, osdi, pldi, popl, sigmod, sosp, usenixatc, vldb；专题检索 operating systems / database systems，可识别署名 215/431 篇；基础样本权重 50%|1. Tsinghua 清华大学 (中)（82.558138） · 2. NUS 新加坡国立大学 (新)（66.41268） · 3. SJTU 上海交通大学 (中)（64.858646） · 4. HUST 华中科技大学 (中)（58.518862） · 5. CMU 卡内基梅隆大学 (美)（58.279128） · 6. Nanjing University 南京大学 (中)（54.699188） · 7. Zhejiang University 浙江大学 (中)（53.206903） · 8. Peking University 北京大学 (中)（53.013749）|
|12 云计算与数据中心|OpenAlex 1995-2015 领域题名基线（n=2894，作者机构分组）；实际主题式 "cloud computing" OR "grid computing" OR "data center" OR "data centre"；专题检索 cloud computing / data center，可识别署名 201/499 篇；基础样本权重 50%|1. Tsinghua 清华大学 (中)（68.810212） · 2. Melbourne 墨尔本大学 (澳)（59.982177） · 3. UESTC 电子科技大学 (中)（49.971414） · 4. HUST 华中科技大学 (中)（48.276328） · 5. Xidian University 西安电子科技大学 (中)（42.707054） · 6. NJUPT 南京邮电大学 (中)（42.338926） · 7. NTU 南洋理工大学 (新)（37.788342） · 8. BUPT 北京邮电大学 (中)（37.390761）|
|13 工业软件与 EDA/CAD|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 cav, dac, emsoft, iccad；专题检索 electronic design automation / logic synthesis / computer aided engineering，可识别署名 104/174 篇；基础样本权重 50%|1. Peking University 北京大学 (中)（72.101815） · 2. SJTU 上海交通大学 (中)（58.989131） · 3. Tsinghua 清华大学 (中)（53.214389） · 4. TUM 慕尼黑工业大学 (德)（42.265722） · 5. Michigan 密歇根大学 (美)（41.012517） · 6. 中国台湾 · NTU Taiwan 台湾大学（39.492157） · 7. Duke 杜克大学 (美)（37.614961） · 8. Georgia Tech 佐治亚理工学院 (美)（37.603633）|
|14 高性能计算与超算|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 hpca, hpdc, ics, isca, micro, sc；专题检索 high performance computing / supercomputing，可识别署名 167/275 篇；基础样本权重 50%|1. UIUC 伊利诺伊大学厄巴纳－香槟分校 (美)（61.493018） · 2. Georgia Tech 佐治亚理工学院 (美)（60.461881） · 3. ORNL 橡树岭国家实验室 (美)（43.272658） · 4. Penn State 宾夕法尼亚州立大学 (美)（31.230444） · 5. UChicago 芝加哥大学 (美)（27.158526） · 6. Beihang 北京航空航天大学 (中)（22.592349） · 7. ANL 阿贡国家实验室 (美)（20.62163） · 8. Peking University 北京大学 (中)（19.069646）|
|15 无线通信与 5G/6G|OpenAlex 1990-2015 领域题名基线（n=2879，作者机构分组）；实际主题式 "wireless communication" OR "mobile communication" OR "cellular network" OR "wireless network"；专题检索 wireless communication / 5G networks，可识别署名 281/494 篇；基础样本权重 50%|1. BUPT 北京邮电大学 (中)（75.969668） · 2. Waterloo 滑铁卢大学 (加)（66.384596） · 3. HKUST 香港科技大学 (中)（54.630714） · 4. SJTU 上海交通大学 (中)（46.387329） · 5. Tsinghua 清华大学 (中)（42.100431） · 6. Zhejiang University 浙江大学 (中)（37.043718） · 7. Princeton 普林斯顿大学 (美)（36.803055） · 8. Xidian University 西安电子科技大学 (中)（34.45856）|
|16 网络安全与密码学|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 ccs, crypto, eurocrypt, ndss, oakland, usenixsec；专题检索 cryptography / computer security，可识别署名 156/428 篇；基础样本权重 50%|1. ETH 苏黎世联邦理工 (瑞士)（54.252348） · 2. Tsinghua 清华大学 (中)（48.194308） · 3. Georgia Tech 佐治亚理工学院 (美)（46.041947） · 4. TAU 特拉维夫大学 (以)（45.350572） · 5. Zhejiang University 浙江大学 (中)（45.150516） · 6. UW 华盛顿大学 (美)（45.142861） · 7. SJTU 上海交通大学 (中)（41.744454） · 8. TU Darmstadt 达姆施塔特工业大学 (德)（40.355799）|
|17 芯片设计与集成电路|OpenAlex 1980-2015 领域题名基线（n=1015，作者机构分组）；实际主题式 "integrated circuit" OR "CMOS circuit" OR "analog CMOS" OR "VLSI circuit" OR "chip design"；专题检索 integrated circuit design / CMOS circuit，可识别署名 144/268 篇；基础样本权重 50%|1. MIT 麻省理工学院 (美)（50.580195） · 2. UESTC 电子科技大学 (中)（40.413675） · 3. Georgia Tech 佐治亚理工学院 (美)（36.529812） · 4. EPFL 洛桑联邦理工 (瑞士)（35.510426） · 5. Tianjin University 天津大学 (中)（34.298593） · 6. SKKU 成均馆大学 (韩)（31.372506） · 7. HIT 哈尔滨工业大学 (中)（28.605004） · 8. SEU 东南大学 (中)（26.964569）|
|18 光刻机与晶圆制造装备|OpenAlex 1950–2024 · photolithography (T1(Elite+Top10%+>50), n=157)；专题检索 extreme ultraviolet lithography / semiconductor manufacturing equipment / EUV lithography / optical lithography / semiconductor lithography / photoresist lithography，可识别署名 256/451 篇；基础样本权重 50%|1. Wisconsin–Madison 威斯康星大学麦迪逊 (美)（35.599968） · 2. PSI 保罗·谢勒研究所 (瑞士)（33.8204） · 3. UC Berkeley 加州大学伯克利分校 (美)（25.360564） · 4. Sandia 桑迪亚国家实验室 (美)（19.002563） · 5. LBNL 劳伦斯伯克利实验室 (美)（17.783954） · 6. SKKU 成均馆大学 (韩)（12.512546） · 7. LLNL 劳伦斯利弗莫尔实验室 (美)（10.0） · 8. ASET 超先进电子技术开发机构 (日)（7.5）|
|19 先进封装与功率半导体|按本领域专题样本计分；专题检索 advanced packaging / chiplet / power semiconductor / power electronic devices，可识别署名 267/514 篇；基础样本权重 0%|1. Xidian University 西安电子科技大学 (中)（86.239684） · 2. SJTU 上海交通大学 (中)（53.063627） · 3. Georgia Tech 佐治亚理工学院 (美)（50.715462） · 4. Tsinghua 清华大学 (中)（36.336316） · 5. Zhejiang University 浙江大学 (中)（33.135112） · 6. Hanyang University 汉阳大学 (韩)（32.256623） · 7. NCEPU 华北电力大学 (中)（31.85432） · 8. Peking University 北京大学 (中)（31.375346）|
|20 显示技术与光电子|OpenAlex 1950–2024 · displays (T1(Elite+Top10%+>50), n=647)；专题检索 display technology / organic light emitting diode，可识别署名 150/364 篇；基础样本权重 50%|1. 中国台湾 · NTHU 台湾清华大学（66.08081） · 2. Tsinghua 清华大学 (中)（51.699872） · 3. SCUT 华南理工大学 (中)（51.028086） · 4. Cambridge 剑桥大学 (英)（50.0） · 5. 中国台湾 · NTU Taiwan 台湾大学（48.757278） · 6. St Andrews 圣安德鲁斯大学 (英)（47.075627） · 7. Jilin University 吉林大学 (中)（45.848384） · 8. Kyushu University 九州大学 (日)（43.415773）|
|21 传感器与微机电 MEMS|OpenAlex 1950–2024 · sensors-mems (T2(GlobalTop1%+>50), n=246)；专题检索 microelectromechanical systems / MEMS sensors，可识别署名 283/429 篇；基础样本权重 50%|1. SEU 东南大学 (中)（79.567336） · 2. Wuhan University 武汉大学 (中)（62.595817） · 3. North University of China 中北大学 (中)（44.113593） · 4. KTH 瑞典皇家理工 (瑞典)（42.002539） · 5. University of Twente 特温特大学 (荷)（39.338259） · 6. Stanford 斯坦福大学 (美)（39.004108） · 7. Tsinghua 清华大学 (中)（38.531991） · 8. Waterloo 滑铁卢大学 (加)（38.182198）|
|22 硅光子与光通信器件|按本领域专题样本计分；专题检索 silicon photonics / optical interconnect，可识别署名 200/278 篇；基础样本权重 0%|1. Southampton 南安普顿大学 (英)（83.223803） · 2. SJTU 上海交通大学 (中)（69.787794） · 3. Zhejiang University 浙江大学 (中)（64.44472） · 4. Ghent University 根特大学 (比)（62.666999） · 5. UCSB 加州大学圣塔芭芭拉 (美)（60.197674） · 6. AIST 日本产业技术综合研究所 (日)（43.45292） · 7. 中国台湾 · NYCU 阳明交通大学（41.469202） · 8. NTU 南洋理工大学 (新)（39.438112）|
|23 电子化学品与半导体材料|按本领域专题样本计分；专题检索 photoresist / semiconductor materials，可识别署名 298/489 篇；基础样本权重 0%|1. Tohoku University 东北大学 (日)（64.814166） · 2. DUT 大连理工大学 (中)（62.609102） · 3. SNU 首尔国立大学 (韩)（55.588551） · 4. KU Leuven 鲁汶大学 (比)（55.153647） · 5. Université Grenoble Alpes 格勒诺布尔阿尔卑斯大学 (法)（53.752008） · 6. Zhejiang University 浙江大学 (中)（46.840216） · 7. UvA 阿姆斯特丹大学 (荷)（44.924557） · 8. Peking University 北京大学 (中)（42.769997）|
|24 射频微波与雷达工程|OpenAlex 1980-2015 领域题名基线（n=636，作者机构分组）；实际主题式 "radar signal processing" OR "phased array radar" OR "microwave circuit" OR "radio frequency circuit" OR "synthetic aperture radar"；专题检索 radio frequency circuits / radar signal processing，可识别署名 87/133 篇；基础样本权重 50%|1. Xidian University 西安电子科技大学 (中)（59.086521） · 2. NUDT 国防科技大学 (中)（41.877457） · 3. NJUST 南京理工大学 (中)（41.150526） · 4. BIT 北京理工大学 (中)（33.784422） · 5. UESTC 电子科技大学 (中)（30.140013） · 6. Waterloo 滑铁卢大学 (加)（23.57082） · 7. NUAA 南京航空航天大学 (中)（22.419352） · 8. HIT 哈尔滨工业大学 (中)（21.284949）|
|25 工业机器人与具身智能|CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 icra, iros, rss；专题检索 industrial robots / embodied intelligence，可识别署名 183/322 篇；基础样本权重 50%|1. CMU 卡内基梅隆大学 (美)（64.101115） · 2. Tsinghua 清华大学 (中)（49.26777） · 3. UC Berkeley 加州大学伯克利分校 (美)（47.906293） · 4. HUST 华中科技大学 (中)（42.686141） · 5. Georgia Tech 佐治亚理工学院 (美)（39.940518） · 6. SJTU 上海交通大学 (中)（31.874248） · 7. HIT 哈尔滨工业大学 (中)（29.156916） · 8. Beihang 北京航空航天大学 (中)（28.920434）|
|26 高端数控机床与精密加工|按本领域专题样本计分；专题检索 machine tool / precision machining，可识别署名 221/414 篇；基础样本权重 0%|1. Jilin University 吉林大学 (中)（83.748552） · 2. HIT 哈尔滨工业大学 (中)（67.617323） · 3. Tianjin University 天津大学 (中)（60.325996） · 4. CQU 重庆大学 (中)（53.504108） · 5. PolyU 香港理工大学 (中)（49.070534） · 6. NWPU 西北工业大学 (中)（47.053632） · 7. Kyoto University 京都大学 (日)（45.763975） · 8. GDUT 广东工业大学 (中)（44.094034）|
|27 工业自动化与智能控制|按本领域专题样本计分；专题检索 industrial automation / industrial process control / manufacturing automation / industrial control systems / programmable logic controller / industrial cyber physical systems，可识别署名 356/733 篇；基础样本权重 0%|1. Cardiff 卡迪夫大学 (英)（87.613647） · 2. HIT 哈尔滨工业大学 (中)（77.392377） · 3. SJTU 上海交通大学 (中)（69.867537） · 4. SEU 东南大学 (中)（68.57474） · 5. Zhejiang University 浙江大学 (中)（68.427758） · 6. Northeastern University 东北大学 (中)（61.742936） · 7. SUTD 新加坡科技设计大学 (新)（56.879093） · 8. KSU 沙特国王大学 (沙)（53.969099）|
|28 增材制造与 3D 打印|OpenAlex 1950–2024 · additive-mfg (T1(Elite+Top10%+>50), n=1129)；专题检索 additive manufacturing / 3D printing，可识别署名 271/495 篇；基础样本权重 50%|1. NTU 南洋理工大学 (新)（86.777551） · 2. LLNL 劳伦斯利弗莫尔实验室 (美)（72.426448） · 3. ORNL 橡树岭国家实验室 (美)（63.845694） · 4. Penn State 宾夕法尼亚州立大学 (美)（62.489075） · 5. HUST 华中科技大学 (中)（46.786051） · 6. ETH 苏黎世联邦理工 (瑞士)（44.585268） · 7. NUS 新加坡国立大学 (新)（43.796834） · 8. KU Leuven 鲁汶大学 (比)（41.666667）|
|29 航空发动机与燃气轮机|两本 ASME 专刊 1986–2025 高被引样本，各刊与三个时段等权，合作机构分摊；0889-504X 1986–2004: 299/500；0889-504X 2005–2015: 354/500；0889-504X 2016–2025: 376/500；0742-4795 1986–2004: 64/152；0742-4795 2005–2015: 77/132；0742-4795 2016–2025: 90/135；专题检索 gas turbine / aero engine，可识别署名 254/493 篇；基础样本权重 50%|1. Cambridge 剑桥大学 (英)（62.559362） · 2. Cranfield University 克兰菲尔德大学 (英)（42.879472） · 3. NUAA 南京航空航天大学 (中)（42.445188） · 4. NASA 格伦研究中心 (美)（38.816916） · 5. MIT 麻省理工学院 (美)（37.516955） · 6. Imperial 帝国理工学院 (英)（31.696572） · 7. Beihang 北京航空航天大学 (中)（30.151049） · 8. Texas A&M 德州农工大学 (美)（28.513714）|
|30 机械工程与热力学装备|OpenAlex 1950–2024 · mechanical-thermal (T1(Elite+Top10%+>50), n=3898)；专题检索 thermal engineering / mechanical engineering，可识别署名 271/485 篇；基础样本权重 50%|1. Purdue 普渡大学 (美)（76.453375） · 2. XJTU 西安交通大学 (中)（64.173527） · 3. Zhejiang University 浙江大学 (中)（55.75258） · 4. Tsinghua 清华大学 (中)（52.604638） · 5. HUST 华中科技大学 (中)（47.020755） · 6. SJTU 上海交通大学 (中)（46.333313） · 7. UTokyo 东京大学 (日)（46.250656） · 8. MIT 麻省理工学院 (美)（43.903804）|
|31 超级土木与现代基建|OpenAlex 1950–2024 · civil-megastructures (T1(Elite+Top10%+>50), n=3706)；专题检索 structural engineering / bridge engineering，可识别署名 211/356 篇；基础样本权重 50%|1. EPFL 洛桑联邦理工 (瑞士)（65.223945） · 2. Tsinghua 清华大学 (中)（49.176095） · 3. Jilin University 吉林大学 (中)（42.618637） · 4. ETH 苏黎世联邦理工 (瑞士)（39.425638） · 5. PolyU 香港理工大学 (中)（31.589284） · 6. Ghent University 根特大学 (比)（30.519277） · 7. SCUT 华南理工大学 (中)（27.687663） · 8. USTC 中国科学技术大学 (中)（26.672848）|
|32 现代采矿与深地资源|按本领域专题样本计分；专题检索 mining engineering / mineral processing / froth flotation / ore processing / rock mass mining / mineral exploration，可识别署名 464/888 篇；基础样本权重 0%|1. CSU 中南大学 (中)（87.533006） · 2. CUMT 中国矿业大学 (中)（60.098091） · 3. HZDR 德累斯顿－罗森多夫亥姆霍兹中心 (德)（45.467252） · 4. McGill 麦吉尔大学 (加)（41.233096） · 5. Northeastern University 东北大学 (中)（39.97876） · 6. CUG Beijing 中国地质大学 (北京) (中)（38.651262） · 7. Jilin University 吉林大学 (中)（37.858324） · 8. KUST 昆明理工大学 (中)（37.598345）|
|33 航天发射与卫星互联网|OpenAlex 1950–2024 · spaceflight (T2(GlobalTop1%+>50), n=489)；专题检索 launch vehicle / satellite constellation，可识别署名 248/398 篇；基础样本权重 50%|1. HIT 哈尔滨工业大学 (中)（86.09673） · 2. Beihang 北京航空航天大学 (中)（80.280504） · 3. JPL 喷气推进实验室 (美)（62.353583） · 4. BIT 北京理工大学 (中)（59.55323） · 5. Caltech 加州理工学院 (美)（44.786015） · 6. NUDT 国防科技大学 (中)（35.709493） · 7. NUAA 南京航空航天大学 (中)（33.403224） · 8. Michigan 密歇根大学 (美)（31.727385）|
|34 卫星导航与空间遥感|OpenAlex 1950–2024 · gnss-remote-sensing (V5-T2(GlobalTop1%+>50), n=8249)；专题检索 satellite navigation / satellite remote sensing，可识别署名 302/490 篇；基础样本权重 50%|1. Wuhan University 武汉大学 (中)（75.27211） · 2. JPL 喷气推进实验室 (美)（64.012363） · 3. NASA 戈达德太空中心 (美)（62.07649） · 4. Caltech 加州理工学院 (美)（46.704671） · 5. NUDT 国防科技大学 (中)（40.04435） · 6. Maryland 马里兰大学 (美)（34.440336） · 7. CU Boulder 科罗拉多大学博尔德 (美)（33.920057） · 8. CAS AIR 中科院空天信息院 (中)（31.622372）|
|35 大型民航客机与航空工程|OpenAlex 1950–2024 · aeronautics (T1(Elite+Top10%+>50), n=1846)；专题检索 aircraft design / aircraft aerodynamics，可识别署名 159/290 篇；基础样本权重 50%|1. NASA 兰利研究中心 (美)（75.147843） · 2. MIT 麻省理工学院 (美)（67.639056） · 3. Cambridge 剑桥大学 (英)（66.068259） · 4. NASA 格伦研究中心 (美)（57.105329） · 5. Georgia Tech 佐治亚理工学院 (美)（55.81007） · 6. TU Delft 代尔夫特理工大学 (荷)（54.303396） · 7. Imperial 帝国理工学院 (英)（44.997955） · 8. Southampton 南安普顿大学 (英)（41.620432）|
|36 无人机与低空飞行系统|按本领域专题样本计分；专题检索 unmanned aerial vehicle / urban air mobility，可识别署名 236/465 篇；基础样本权重 0%|1. Georgia Tech 佐治亚理工学院 (美)（82.52109） · 2. NUAA 南京航空航天大学 (中)（72.947817） · 3. Beihang 北京航空航天大学 (中)（65.425439） · 4. NASA Ames 艾姆斯研究中心 (美)（65.365153） · 5. MIT 麻省理工学院 (美)（61.61545） · 6. Tongji 同济大学 (中)（60.543649） · 7. Iowa State University 爱荷华州立大学 (美)（60.255011） · 8. Cranfield University 克兰菲尔德大学 (英)（59.834263）|
|37 新能源汽车与智能驾驶|OpenAlex 1950–2024 · ev-autonomous (T1(Elite+Top10%+>50), n=386)；专题检索 electric vehicles / autonomous driving，可识别署名 240/493 篇；基础样本权重 50%|1. Tsinghua 清华大学 (中)（93.20302） · 2. Tongji 同济大学 (中)（49.685635） · 3. UCSD 加州大学圣迭戈 (美)（36.572095） · 4. Michigan 密歇根大学 (美)（36.521794） · 5. BIT 北京理工大学 (中)（36.205665） · 6. Waterloo 滑铁卢大学 (加)（34.542346） · 7. Chalmers 查尔姆斯理工大学 (瑞典)（32.16322） · 8. TUM 慕尼黑工业大学 (德)（32.032411）|
|38 高速铁路与轨道交通|按本领域专题样本计分；专题检索 high speed rail / high speed train，可识别署名 349/455 篇；基础样本权重 0%|1. BJTU 北京交通大学 (中)（82.196462） · 2. SWJTU 西南交通大学 (中)（77.400413） · 3. CSU 中南大学 (中)（36.49854） · 4. CARS 中国铁道科学研究院 (中)（33.847409） · 5. Southampton 南安普顿大学 (英)（28.526571） · 6. CQU 重庆大学 (中)（28.239463） · 7. Zhejiang University 浙江大学 (中)（28.233435） · 8. University of Birmingham 伯明翰大学 (英)（27.775286）|
|39 现代造船与海洋工程|OpenAlex 2016–2025 · shipbuilding-marine (top1%, n=669)；专题检索 naval architecture / ship hydrodynamics / ship resistance / offshore structures / ship design / marine hydrodynamics / ship structural design / ship propulsion，可识别署名 427/740 篇；基础样本权重 50%|1. Strathclyde 斯特拉斯克莱德大学 (英)（75.410853） · 2. DUT 大连理工大学 (中)（71.898458） · 3. SJTU 上海交通大学 (中)（68.721671） · 4. NTNU 挪威科技大学 (挪)（59.4919） · 5. WUT 武汉理工大学 (中)（54.96271） · 6. DMU 大连海事大学 (中)（53.161659） · 7. HEU 哈尔滨工程大学 (中)（53.130948） · 8. SMU 上海海事大学 (中)（48.430037）|
|40 深海探测与海洋科学|OpenAlex 1950–2024 · oceanography (T1(Elite+Top10%+>50), n=2700)；专题检索 deep sea exploration / ocean circulation，可识别署名 214/262 篇；基础样本权重 50%|1. WHOI 伍兹霍尔海洋所 (美)（90.898847） · 2. UW 华盛顿大学 (美)（69.507291） · 3. MIT 麻省理工学院 (美)（60.115336） · 4. UCSD 加州大学圣迭戈 (美)（52.875933） · 5. Columbia 哥伦比亚大学 (美)（48.709109） · 6. Oregon State 俄勒冈州立大学 (美)（47.551896） · 7. University of Miami 迈阿密大学 (美)（36.173291） · 8. UH Mānoa 夏威夷大学马诺阿 (美)（34.971537）|
|41 油气勘探与深水开采|OpenAlex 2016–2025 · oil-gas (elite-journals-top10%, n=2446)；专题检索 petroleum engineering / offshore drilling / reservoir engineering / petroleum reservoir / offshore oil / drilling fluid，可识别署名 408/752 篇；基础样本权重 50%|1. CUP Beijing 中国石油大学 (北京) (中)（83.116916） · 2. CUP East China 中国石油大学 (华东) (中)（73.430237） · 3. SWPU 西南石油大学 (中)（46.50659） · 4. UT Austin 德州大学奥斯汀 (美)（43.165843） · 5. CUG 中国地质大学 (中)（39.116931） · 6. CUG Beijing 中国地质大学 (北京) (中)（31.79652） · 7. Yangtze 长江大学 (中)（29.576594） · 8. RIPED 中石油勘探开发研究院 (中)（26.843566）|
|42 动力电池与电化学储能|OpenAlex 1950–2024 · batteries (T1(Elite+Top10%+>50), n=2947)；专题检索 lithium ion batteries / electrochemical energy storage，可识别署名 303/393 篇；基础样本权重 50%|1. ANL 阿贡国家实验室 (美)（68.968005） · 2. CSU 中南大学 (中)（64.196169） · 3. Hanyang University 汉阳大学 (韩)（60.616962） · 4. Zhejiang University 浙江大学 (中)（49.973743） · 5. NTU 南洋理工大学 (新)（49.38045） · 6. Fudan 复旦大学 (中)（47.451516） · 7. UT Austin 德州大学奥斯汀 (美)（45.949811） · 8. YZU 扬州大学 (中)（41.84697）|
|43 光伏与太阳能发电|OpenAlex 1950–2024 · solar-pv (T1(Elite+Top10%+>50), n=383)；专题检索 photovoltaic cells / solar power，可识别署名 249/487 篇；基础样本权重 50%|1. EPFL 洛桑联邦理工 (瑞士)（85.438975） · 2. 中国台湾 · NTU Taiwan 台湾大学（54.783921） · 3. BNLMS 北京分子科学国家研究中心 (中)（51.218865） · 4. Korea University 高丽大学 (韩)（44.485478） · 5. NWPU 西北工业大学 (中)（41.823402） · 6. OUC 中国海洋大学 (中)（40.834607） · 7. CAS IOP 中科院物理研究所 (中)（36.718598） · 8. KTH 瑞典皇家理工 (瑞典)（35.401795）|
|44 风能与水力发电|OpenAlex 1950–2024 · wind-hydro (T3(GlobalTop10%+>30), n=1538)；专题检索 wind turbines / hydropower，可识别署名 243/494 篇；基础样本权重 50%|1. DTU 丹麦技术大学 (丹)（65.133809） · 2. NTNU 挪威科技大学 (挪)（50.902234） · 3. NREL 美国可再生能源实验室 (美)（44.396552） · 4. CU Boulder 科罗拉多大学博尔德 (美)（35.300033） · 5. TU Delft 代尔夫特理工大学 (荷)（33.057702） · 6. UTokyo 东京大学 (日)（29.061451） · 7. NCEPU 华北电力大学 (中)（27.787684） · 8. EPFL 洛桑联邦理工 (瑞士)（26.767135）|
|45 特高压与智能电网|OpenAlex 2016–2025 · uhv-smart-grid (top1%, n=2845)；专题检索 ultra high voltage transmission / smart grid，可识别署名 134/278 篇；基础样本权重 50%|1. Aalborg University 奥尔堡大学 (丹)（68.290408） · 2. CQU 重庆大学 (中)（52.466581） · 3. Zhejiang University 浙江大学 (中)（48.923665） · 4. Tsinghua 清华大学 (中)（35.17026） · 5. NTU 南洋理工大学 (新)（33.101865） · 6. NTNU 挪威科技大学 (挪)（32.890976） · 7. HUST 华中科技大学 (中)（32.275624） · 8. SKKU 成均馆大学 (韩)（30.684769）|
|46 先进核裂变与小型堆 SMR|OpenAlex 1950–2024 · nuclear-fission (T2(GlobalTop1%+>50), n=676)；专题检索 nuclear reactor / small modular reactor，可识别署名 231/415 篇；基础样本权重 50%|1. ORNL 橡树岭国家实验室 (美)（77.808688） · 2. INL 爱达荷国家实验室 (美)（56.953573） · 3. ANL 阿贡国家实验室 (美)（54.88866） · 4. LANL 洛斯阿拉莫斯实验室 (美)（51.948148） · 5. Tsinghua 清华大学 (中)（51.736699） · 6. JAEA 日本原子能机构 (日)（51.552822） · 7. XJTU 西安交通大学 (中)（40.094559） · 8. Politecnico di Milano 米兰理工大学 (意)（38.847048）|
|47 可控核聚变|OpenAlex 1950–2024 · nuclear-fusion (T1(Elite+Top10%+>50), n=173)；专题检索 magnetic confinement fusion / inertial confinement fusion，可识别署名 214/259 篇；基础样本权重 50%|1. IPP 马普等离子体物理所 (德)（60.164529） · 2. LLNL 劳伦斯利弗莫尔实验室 (美)（55.084274） · 3. LANL 洛斯阿拉莫斯实验室 (美)（46.787913） · 4. MIT 麻省理工学院 (美)（40.03607） · 5. ORNL 橡树岭国家实验室 (美)（37.174323） · 6. Rochester 罗切斯特大学 (美)（33.823116） · 7. Sandia 桑迪亚国家实验室 (美)（18.897056） · 8. Imperial 帝国理工学院 (英)（12.80986）|
|48 氢能、地热与长时储能|OpenAlex 1950–2024 · hydrogen (T1(Elite+Top10%+>50), n=1821) + geothermal (T1(Elite+Top10%+>50), n=105)；各主题按最高机构计数归一化后等权平均；专题检索 hydrogen energy / geothermal energy / long duration energy storage，可识别署名 256/492 篇；基础样本权重 50%|1. LBNL 劳伦斯伯克利实验室 (美)（76.452887） · 2. Penn State 宾夕法尼亚州立大学 (美)（50.877754） · 3. CAS DICP 中科院大连化物所 (中)（50.0） · 4. Stanford 斯坦福大学 (美)（47.914881） · 5. University of Iceland 冰岛大学 (冰)（44.711354） · 6. Waterloo 滑铁卢大学 (加)（44.12901） · 7. Tianjin University 天津大学 (中)（41.159556） · 8. Tsinghua 清华大学 (中)（41.071516）|
|49 有机与无机基础化学|OpenAlex 1950–2024 · organic-inorganic-chem (T1(Elite+Top10%+>50), n=46687)；专题检索 organic synthesis / inorganic chemistry，可识别署名 262/422 篇；基础样本权重 50%|1. UTokyo 东京大学 (日)（75.677624） · 2. MIT 麻省理工学院 (美)（67.818818） · 3. Kyoto University 京都大学 (日)（64.733317） · 4. UC Berkeley 加州大学伯克利分校 (美)（58.740268） · 5. MPI-Kofo 马普煤炭研究所 (德)（55.099558） · 6. CAS SIOC 中科院上海有机所 (中)（53.709717） · 7. Stanford 斯坦福大学 (美)（52.457168） · 8. Scripps Research 斯克里普斯研究所 (美)（50.0）|
|50 分析与物理化学|OpenAlex 1950–2024 · analytical-physical-chem (T1(Elite+Top10%+>50), n=5433)；专题检索 analytical chemistry / physical chemistry，可识别署名 275/492 篇；基础样本权重 50%|1. Caltech 加州理工学院 (美)（56.857535） · 2. Northwestern 西北大学 (美)（50.0） · 3. UC Berkeley 加州大学伯克利分校 (美)（40.195495） · 4. UT Austin 德州大学奥斯汀 (美)（39.638376） · 5. Notre Dame 圣母大学 (美)（38.267891） · 6. UCSD 加州大学圣迭戈 (美)（37.227731） · 7. Cambridge 剑桥大学 (英)（35.590495） · 8. Minnesota 明尼苏达大学 (美)（34.533219）|
|51 高分子与特种工程塑料|OpenAlex 1950–2024 · polymers (T1(Elite+Top10%+>50), n=736)；专题检索 polymer science / engineering thermoplastics / polymer composites / polymer processing / polymer blends / thermoplastic composites，可识别署名 621/1083 篇；基础样本权重 50%|1. Sichuan University 四川大学 (中)（66.472257） · 2. TU/e 埃因霍温理工大学 (荷)（65.123162） · 3. Linköping University 林雪平大学 (瑞典)（65.073879） · 4. Georgia Tech 佐治亚理工学院 (美)（63.392468） · 5. Stanford 斯坦福大学 (美)（62.584686） · 6. MIT 麻省理工学院 (美)（60.803741） · 7. Northwestern 西北大学 (美)（59.540686） · 8. Cornell 康奈尔大学 (美)（58.546042）|
|52 金属材料与现代冶金|OpenAlex 1950–2024 · metallurgy (T1(Elite+Top10%+>50), n=2634)；专题检索 physical metallurgy / high strength steel / superalloys，可识别署名 263/497 篇；基础样本权重 50%|1. CAS IMR 中科院金属研究所 (中)（58.279947） · 2. USTB 北京科技大学 (中)（54.409771） · 3. Tohoku University 东北大学 (日)（38.06282） · 4. NIMS 日本物质材料研究机构 (日)（34.827527） · 5. Cambridge 剑桥大学 (英)（34.148106） · 6. ORNL 橡树岭国家实验室 (美)（33.076588） · 7. RWTH 亚琛工业大学 (德)（31.85388） · 8. Oxford 牛津大学 (英)（31.213459）|
|53 先进陶瓷与特种玻璃|OpenAlex 2016–2025 · ceramics-glass (elite-journals-top10%, n=5785)；专题检索 advanced ceramics / specialty glass / glass ceramics / silicon nitride ceramics，可识别署名 158/293 篇；基础样本权重 50%|1. USTB 北京科技大学 (中)（59.765468） · 2. XJTU 西安交通大学 (中)（53.93405） · 3. Tsinghua 清华大学 (中)（52.303041） · 4. HIT 哈尔滨工业大学 (中)（52.110759） · 5. NWPU 西北工业大学 (中)（50.0） · 6. NIMS 日本物质材料研究机构 (日)（45.056863） · 7. AIST 日本产业技术综合研究所 (日)（43.544443） · 8. CSU 中南大学 (中)（43.236695）|
|54 纳米科技与超材料|OpenAlex 1950–2024 · nanotech (T1(Elite+Top10%+>50), n=2599)；专题检索 nanomaterials / metamaterials，可识别署名 357/497 篇；基础样本权重 50%|1. NTU 南洋理工大学 (新)（74.488829） · 2. Tsinghua 清华大学 (中)（72.564197） · 3. UC Berkeley 加州大学伯克利分校 (美)（62.021595） · 4. Zhejiang University 浙江大学 (中)（61.520315） · 5. LBNL 劳伦斯伯克利实验室 (美)（60.104674） · 6. CAS IOP 中科院物理研究所 (中)（59.979442） · 7. Penn State 宾夕法尼亚州立大学 (美)（57.955538） · 8. UTokyo 东京大学 (日)（57.16536）|
|55 关键矿产与稀土冶炼|OpenAlex 1995-2025 领域题名基线（n=4079，作者机构分组）；实际主题式 "rare earth" AND (extraction OR separation OR leaching OR flotation OR recovery OR recycling OR metallurgy OR hydrometallurgy)；专题检索 rare earth separation / rare earth metallurgy / rare earth extraction / rare earth recovery / rare earth processing / rare earth flotation，可识别署名 277/431 篇；基础样本权重 50%|1. CSU 中南大学 (中)（92.547467） · 2. Northeastern University 东北大学 (中)（66.833674） · 3. ORNL 橡树岭国家实验室 (美)（61.214422） · 4. Kentucky 肯塔基大学 (美)（55.056645） · 5. USTC 中国科学技术大学 (中)（46.178253） · 6. INL 爱达荷国家实验室 (美)（45.859253） · 7. Toronto 多伦多大学 (加)（42.062063） · 8. RWTH 亚琛工业大学 (德)（32.661665）|
|56 石油化工与工业催化|OpenAlex 1950–2024 · chem-engineering (T1(Elite+Top10%+>50), n=3010)；专题检索 chemical engineering / industrial catalysis，可识别署名 172/266 篇；基础样本权重 50%|1. MIT 麻省理工学院 (美)（59.843745） · 2. UC Berkeley 加州大学伯克利分校 (美)（56.132601） · 3. CAS DICP 中科院大连化物所 (中)（47.777778） · 4. Polytechnique Montréal 蒙特利尔理工学院 (加)（44.596365） · 5. LBNL 劳伦斯伯克利实验室 (美)（42.799268） · 6. Tianjin University 天津大学 (中)（42.066939） · 7. Tsinghua 清华大学 (中)（41.50608） · 8. University of Delaware 特拉华大学 (美)（41.449181）|
|57 基因编辑与合成生物学|按本领域专题样本计分；专题检索 gene editing / synthetic biology，可识别署名 312/489 篇；基础样本权重 0%|1. University of Edinburgh 爱丁堡大学 (英)（85.793959） · 2. Imperial 帝国理工学院 (英)（83.398707） · 3. Oxford 牛津大学 (英)（81.319536） · 4. Stanford 斯坦福大学 (美)（61.124227） · 5. UCL 伦敦大学学院 (英)（52.342152） · 6. Penn 宾夕法尼亚大学 (美)（48.612917） · 7. University of Bristol 布里斯托大学 (英)（47.918383） · 8. University of Manchester 曼彻斯特大学 (英)（47.689821）|
|58 生物制药与创新疫苗|按本领域专题样本计分；专题检索 biopharmaceuticals / vaccine development，可识别署名 219/449 篇；基础样本权重 0%|1. University of Copenhagen 哥本哈根大学 (丹)（67.384108） · 2. NIH 美国国立卫生研究院 (美)（62.990448） · 3. Fudan 复旦大学 (中)（59.21702） · 4. CDC 美国疾控中心 (美)（52.671802） · 5. UQ 昆士兰大学 (澳)（52.016284） · 6. UW 华盛顿大学 (美)（51.322469） · 7. Penn 宾夕法尼亚大学 (美)（50.406514） · 8. MIT 麻省理工学院 (美)（49.972162）|
|59 AI 制药与生物信息学|OpenAlex 1950–2024 · bioinformatics (T1(Elite+Top10%+>50), n=995)；专题检索 drug discovery machine learning / bioinformatics，可识别署名 215/360 篇；基础样本权重 50%|1. Toronto 多伦多大学 (加)（78.095155） · 2. EMBL-EBI 欧洲生信所 (英)（63.922151） · 3. Harvard 哈佛大学 (美)（50.0） · 4. Cambridge 剑桥大学 (英)（43.248417） · 5. UESTC 电子科技大学 (中)（42.563508） · 6. UCSD 加州大学圣迭戈 (美)（41.974986） · 7. Stanford 斯坦福大学 (美)（40.651749） · 8. NIH 美国国立卫生研究院 (美)（37.404791）|
|60 肿瘤学与精准治疗|OpenAlex 1950–2024 · oncology (T1(Elite+Top10%+>50), n=6979)；专题检索 precision oncology / cancer therapy，可识别署名 302/493 篇；基础样本权重 50%|1. MD 安德森癌症中心 (美)（62.434682） · 2. Harvard 哈佛大学 (美)（59.591） · 3. Dana-Farber 丹娜-法伯癌症研究所 (美)（58.247189） · 4. MSKCC 斯隆凯特琳癌症中心 (美)（56.702279） · 5. NIH 美国国立卫生研究院 (美)（42.560224） · 6. Penn 宾夕法尼亚大学 (美)（37.587224） · 7. UCSF 加州大学旧金山 (美)（37.54817） · 8. Mayo 梅奥诊所 (美)（36.374384）|
|61 免疫学与传染病防控|OpenAlex 1950–2024 · immunology-id (T1(Elite+Top10%+>50), n=18724)；专题检索 immunology / infectious disease，可识别署名 277/494 篇；基础样本权重 50%|1. NIH 美国国立卫生研究院 (美)（67.062588） · 2. Harvard 哈佛大学 (美)（61.10568） · 3. Stanford 斯坦福大学 (美)（59.120724） · 4. Oxford 牛津大学 (英)（43.492984） · 5. UW 华盛顿大学 (美)（36.943095） · 6. Yale 耶鲁大学 (美)（36.530211） · 7. UCSF 加州大学旧金山 (美)（32.737245） · 8. MGH 麻省总医院 (美)（29.602598）|
|62 神经科学与脑科学|OpenAlex 1950–2024 · neuroscience (T1(Elite+Top10%+>50), n=20356)；专题检索 neuroscience / neural circuits，可识别署名 309/491 篇；基础样本权重 50%|1. Harvard 哈佛大学 (美)（71.426553） · 2. Stanford 斯坦福大学 (美)（54.804065） · 3. Vanderbilt 范德堡大学 (美)（45.264931） · 4. Columbia 哥伦比亚大学 (美)（40.788555） · 5. MIT 麻省理工学院 (美)（40.579399） · 6. UCSF 加州大学旧金山 (美)（39.721111） · 7. UCSD 加州大学圣迭戈 (美)（39.555004） · 8. Cambridge 剑桥大学 (英)（38.079545）|
|63 脑机接口与神经工程|OpenAlex 1950–2024 · bci-hci (T2(GlobalTop1%+>50), n=799)；专题检索 brain computer interface / neural engineering，可识别署名 233/405 篇；基础样本权重 50%|1. NTU 南洋理工大学 (新)（63.374714） · 2. UCSD 加州大学圣迭戈 (美)（63.163731） · 3. NUS 新加坡国立大学 (新)（60.03671） · 4. Tsinghua 清华大学 (中)（58.565863） · 5. University of Pittsburgh 匹兹堡大学 (美)（52.051072） · 6. TU Graz 格拉茨工业大学 (奥)（51.550163） · 7. KSU 沙特国王大学 (沙)（50.076061） · 8. MGH 麻省总医院 (美)（49.224838）|
|64 医学影像与高端医疗器械|OpenAlex 1950–2024 · medtech-imaging (T1(Elite+Top10%+>50), n=947)；专题检索 medical imaging / medical devices，可识别署名 245/498 篇；基础样本权重 50%|1. Harvard 哈佛大学 (美)（71.88231） · 2. Stanford 斯坦福大学 (美)（51.115548） · 3. MIT 麻省理工学院 (美)（43.500846） · 4. Monash 莫纳什大学 (澳)（41.2251） · 5. NIH 美国国立卫生研究院 (美)（37.567231） · 6. MGH 麻省总医院 (美)（35.244305） · 7. Michigan 密歇根大学 (美)（35.192499） · 8. UCSF 加州大学旧金山 (美)（33.301566）|
|65 大气科学与气候变化|OpenAlex 1950–2024 · climate-meteorology (T1(Elite+Top10%+>50), n=3781)；专题检索 climate change / weather forecasting，可识别署名 267/494 篇；基础样本权重 50%|1. Columbia 哥伦比亚大学 (美)（66.242655） · 2. CU Boulder 科罗拉多大学博尔德 (美)（63.346529） · 3. UW 华盛顿大学 (美)（55.335825） · 4. NOAA 美国海洋大气局 (美)（50.810437） · 5. NCAR 美国大气研究中心 (美)（50.13288） · 6. Met Office 英国气象局 (英)（43.999918） · 7. Caltech 加州理工学院 (美)（42.196938） · 8. OU 俄克拉何马大学 (美)（40.676382）|
|66 地质、地震与地球深部|OpenAlex 1950–2024 · geology-seismology (T1(Elite+Top10%+>50), n=4797)；专题检索 seismology / earth interior，可识别署名 155/215 篇；基础样本权重 50%|1. Caltech 加州理工学院 (美)（69.162926） · 2. Stanford 斯坦福大学 (美)（57.514373） · 3. UTokyo 东京大学 (日)（53.88988） · 4. INGV 意大利国家地球物理与火山学研究所 (意)（53.833709） · 5. UCSD 加州大学圣迭戈 (美)（46.543798） · 6. Australian National University 澳大利亚国立大学 (澳)（46.458686） · 7. ETH 苏黎世联邦理工 (瑞士)（42.696114） · 8. Carnegie Science 卡内基科学研究所 (美)（38.617835）|
|67 极地科学与水资源工程|OpenAlex 1950–2024 · polar-science (T1(Elite+Top10%+>50), n=889) + water-resources (V5-T2(GlobalTop1%+>50), n=9044)；各主题按最高机构计数归一化后等权平均；专题检索 polar science / water resources，可识别署名 111/285 篇；基础样本权重 50%|1. Tsinghua 清华大学 (中)（63.215203） · 2. Arizona 亚利桑那大学 (美)（60.642379） · 3. Utrecht University 乌得勒支大学 (荷)（60.625676） · 4. UW 华盛顿大学 (美)（56.623647） · 5. ETH 苏黎世联邦理工 (瑞士)（56.510586） · 6. Hunan University 湖南大学 (中)（50.0） · 7. CU Boulder 科罗拉多大学博尔德 (美)（48.93874） · 8. HIT 哈尔滨工业大学 (中)（47.8125）|
|68 碳捕集与环境工程|OpenAlex 1950–2024 · env-carbon (T1(Elite+Top10%+>50), n=2026)；专题检索 carbon capture / environmental engineering，可识别署名 286/494 篇；基础样本权重 50%|1. ETH 苏黎世联邦理工 (瑞士)（72.330653） · 2. Stanford 斯坦福大学 (美)（72.162873） · 3. Michigan 密歇根大学 (美)（64.291737） · 4. PNNL 太平洋西北国家实验室 (美)（62.04016） · 5. ASU 亚利桑那州立大学 (美)（58.22964） · 6. MIT 麻省理工学院 (美)（54.738343） · 7. CMU 卡内基梅隆大学 (美)（51.71288） · 8. Penn State 宾夕法尼亚州立大学 (美)（50.0）|
|69 作物育种与农业生物|OpenAlex 1950–2024 · crop-science (T1(Elite+Top10%+>50), n=891)；专题检索 plant breeding / crop science，可识别署名 115/281 篇；基础样本权重 50%|1. Wageningen 瓦赫宁根大学 (荷)（57.9396） · 2. CAAS 中国农业科学院 (中)（46.152501） · 3. SLU 瑞典农业科学大学 (瑞典)（43.1199） · 4. UWA 西澳大学 (澳)（43.037273） · 5. University of Guelph 圭尔夫大学 (加)（41.493102） · 6. Iowa State University 爱荷华州立大学 (美)（36.400714） · 7. Cornell 康奈尔大学 (美)（34.198843） · 8. Florida 佛罗里达大学 (美)（33.742741）|
|70 精准农业与智慧农机|OpenAlex 1950–2024 · precision-agri (T1(Elite+Top10%+>50), n=112)；专题检索 precision agriculture / agricultural robotics，可识别署名 112/279 篇；基础样本权重 50%|1. Wageningen 瓦赫宁根大学 (荷)（69.594436） · 2. Florida 佛罗里达大学 (美)（63.615508） · 3. Purdue 普渡大学 (美)（55.642244） · 4. University of Bonn 波恩大学 (德)（51.074034） · 5. CAU 中国农业大学 (中)（41.147451） · 6. University of Guelph 圭尔夫大学 (加)（39.90293） · 7. PoliTO 都灵理工大学 (意)（39.097077） · 8. CNR 意大利国家研究委员会 (意)（25.154017）|
|71 现代畜牧与水产养殖|OpenAlex 1950–2024 · livestock-animal (V5-T2(GlobalTop1%+>50), n=10493) + aquaculture (T1(Elite+Top10%+>50), n=3273)；各主题按最高机构计数归一化后等权平均；专题检索 animal breeding / aquaculture，可识别署名 160/338 篇；基础样本权重 50%|1. Florida 佛罗里达大学 (美)（71.852997） · 2. USDA-ARS 美国农业研究局 (美)（63.155046） · 3. Wageningen 瓦赫宁根大学 (荷)（62.053964） · 4. Stirling 斯特灵大学 (英)（61.031984） · 5. Cornell 康奈尔大学 (美)（55.504171） · 6. OUC 中国海洋大学 (中)（51.824976） · 7. CAU 中国农业大学 (中)（51.047676） · 8. Texas A&M 德州农工大学 (美)（48.01724）|
|72 食品工程与生物制造|OpenAlex 1950–2024 · food-science (T1(Elite+Top10%+>50), n=4898)；专题检索 food engineering / food biotechnology / food processing / food preservation / food fermentation / food drying，可识别署名 484/1032 篇；基础样本权重 50%|1. Jiangnan University 江南大学 (中)（92.408709） · 2. CAU 中国农业大学 (中)（50.186178） · 3. CAAS 中国农业科学院 (中)（47.030708） · 4. Jiangsu University 江苏大学 (中)（41.675984） · 5. UMass Amherst 马萨诸塞大学阿默斯特 (美)（40.730015） · 6. SCUT 华南理工大学 (中)（36.918635） · 7. BTBU 北京工商大学 (中)（36.052278） · 8. NEAU 东北农业大学 (中)（32.352001）|

## 权重敏感性

基础权重由 50% 改为 40%；纯专题页将产出与引用权重从 65/35 改为 55/45。以下为前八保留席数。

- 01 数学：7/8
- 02 粒子与核物理：7/8
- 03 凝聚态物理：7/8
- 04 天文学与天体物理：7/8
- 05 量子计算与量子通信：6/8
- 06 光学与激光物理：7/8
- 07 精密测量与原子计时：8/8
- 08 应用数学与复杂系统：7/8
- 09 人工智能与大模型：7/8
- 10 计算机视觉与计算机图形学：7/8
- 11 操作系统与基础软件：7/8
- 12 云计算与数据中心：8/8
- 13 工业软件与 EDA/CAD：7/8
- 14 高性能计算与超算：7/8
- 15 无线通信与 5G/6G：8/8
- 16 网络安全与密码学：8/8
- 17 芯片设计与集成电路：8/8
- 18 光刻机与晶圆制造装备：8/8
- 19 先进封装与功率半导体：8/8
- 20 显示技术与光电子：6/8
- 21 传感器与微机电 MEMS：8/8
- 22 硅光子与光通信器件：8/8
- 23 电子化学品与半导体材料：8/8
- 24 射频微波与雷达工程：8/8
- 25 工业机器人与具身智能：7/8
- 26 高端数控机床与精密加工：8/8
- 27 工业自动化与智能控制：8/8
- 28 增材制造与 3D 打印：7/8
- 29 航空发动机与燃气轮机：7/8
- 30 机械工程与热力学装备：8/8
- 31 超级土木与现代基建：7/8
- 32 现代采矿与深地资源：8/8
- 33 航天发射与卫星互联网：8/8
- 34 卫星导航与空间遥感：7/8
- 35 大型民航客机与航空工程：7/8
- 36 无人机与低空飞行系统：8/8
- 37 新能源汽车与智能驾驶：8/8
- 38 高速铁路与轨道交通：8/8
- 39 现代造船与海洋工程：8/8
- 40 深海探测与海洋科学：7/8
- 41 油气勘探与深水开采：7/8
- 42 动力电池与电化学储能：8/8
- 43 光伏与太阳能发电：7/8
- 44 风能与水力发电：7/8
- 45 特高压与智能电网：7/8
- 46 先进核裂变与小型堆 SMR：8/8
- 47 可控核聚变：8/8
- 48 氢能、地热与长时储能：7/8
- 49 有机与无机基础化学：6/8
- 50 分析与物理化学：6/8
- 51 高分子与特种工程塑料：6/8
- 52 金属材料与现代冶金：8/8
- 53 先进陶瓷与特种玻璃：7/8
- 54 纳米科技与超材料：6/8
- 55 关键矿产与稀土冶炼：8/8
- 56 石油化工与工业催化：8/8
- 57 基因编辑与合成生物学：7/8
- 58 生物制药与创新疫苗：8/8
- 59 AI 制药与生物信息学：8/8
- 60 肿瘤学与精准治疗：8/8
- 61 免疫学与传染病防控：8/8
- 62 神经科学与脑科学：7/8
- 63 脑机接口与神经工程：7/8
- 64 医学影像与高端医疗器械：7/8
- 65 大气科学与气候变化：7/8
- 66 地质、地震与地球深部：7/8
- 67 极地科学与水资源工程：6/8
- 68 碳捕集与环境工程：6/8
- 69 作物育种与农业生物：7/8
- 70 精准农业与智慧农机：7/8
- 71 现代畜牧与水产养殖：7/8
- 72 食品工程与生物制造：7/8

## 逐领域敏感性检查

对照同领域近十年 OpenAlex 缓存的机构前八。两份样本可能沿用相同或相邻主题；重合数只用于识别对检索范围和时段的依赖。直接使用该缓存的页面缺少第二套证据，列为同源。机构国别由来源记录决定。

|页|领域|最多席位的地区|近十年样本重合席位|
|---|---|---|---|
|01|数学|US · 6/8|5|
|02|粒子与核物理|US · 5/8|2|
|03|凝聚态物理|US · 6/8|5|
|04|天文学与天体物理|US · 6/8|5|
|05|量子计算与量子通信|US · 4/8|3|
|06|光学与激光物理|US · 4/8|4|
|07|精密测量与原子计时|FR/US · 2/8|0|
|08|应用数学与复杂系统|US · 4/8|基础分同源|
|09|人工智能与大模型|CN/US · 4/8|机构标识体系不同|
|10|计算机视觉与计算机图形学|CN · 4/8|机构标识体系不同|
|11|操作系统与基础软件|CN · 6/8|机构标识体系不同|
|12|云计算与数据中心|CN · 6/8|4|
|13|工业软件与 EDA/CAD|CN/US · 3/8|机构标识体系不同|
|14|高性能计算与超算|US · 6/8|机构标识体系不同|
|15|无线通信与 5G/6G|CN · 5/8|4|
|16|网络安全与密码学|CN · 3/8|机构标识体系不同|
|17|芯片设计与集成电路|CN · 4/8|0|
|18|光刻机与晶圆制造装备|US · 5/8|1|
|19|先进封装与功率半导体|CN · 6/8|基础分同源|
|20|显示技术与光电子|CN · 3/8|4|
|21|传感器与微机电 MEMS|CN · 4/8|2|
|22|硅光子与光通信器件|CN · 2/8|0|
|23|电子化学品与半导体材料|CN · 3/8|基础分同源|
|24|射频微波与雷达工程|CN · 7/8|3|
|25|工业机器人与具身智能|CN · 5/8|机构标识体系不同|
|26|高端数控机床与精密加工|CN · 6/8|1|
|27|工业自动化与智能控制|CN · 5/8|2|
|28|增材制造与 3D 打印|US · 3/8|5|
|29|航空发动机与燃气轮机|GB/US · 3/8|0|
|30|机械工程与热力学装备|CN · 5/8|4|
|31|超级土木与现代基建|CN · 4/8|1|
|32|现代采矿与深地资源|CN · 6/8|3|
|33|航天发射与卫星互联网|CN · 5/8|4|
|34|卫星导航与空间遥感|US · 5/8|4|
|35|大型民航客机与航空工程|US · 4/8|1|
|36|无人机与低空飞行系统|US · 4/8|0|
|37|新能源汽车与智能驾驶|CN · 3/8|2|
|38|高速铁路与轨道交通|CN · 6/8|5|
|39|现代造船与海洋工程|CN · 6/8|基础分同源|
|40|深海探测与海洋科学|US · 8/8|2|
|41|油气勘探与深水开采|CN · 7/8|基础分同源|
|42|动力电池与电化学储能|CN · 4/8|3|
|43|光伏与太阳能发电|CN · 4/8|1|
|44|风能与水力发电|US · 2/8|5|
|45|特高压与智能电网|CN · 4/8|基础分同源|
|46|先进核裂变与小型堆 SMR|US · 4/8|5|
|47|可控核聚变|US · 6/8|2|
|48|氢能、地热与长时储能|CN/US · 3/8|1|
|49|有机与无机基础化学|US · 4/8|1|
|50|分析与物理化学|US · 7/8|0|
|51|高分子与特种工程塑料|US · 5/8|1|
|52|金属材料与现代冶金|CN/GB/JP · 2/8|2|
|53|先进陶瓷与特种玻璃|CN · 6/8|基础分同源|
|54|纳米科技与超材料|CN/US · 3/8|1|
|55|关键矿产与稀土冶炼|CN/US · 3/8|0|
|56|石油化工与工业催化|US · 4/8|2|
|57|基因编辑与合成生物学|GB · 6/8|1|
|58|生物制药与创新疫苗|US · 5/8|1|
|59|AI 制药与生物信息学|US · 4/8|4|
|60|肿瘤学与精准治疗|US · 8/8|6|
|61|免疫学与传染病防控|US · 7/8|4|
|62|神经科学与脑科学|US · 7/8|5|
|63|脑机接口与神经工程|US · 3/8|3|
|64|医学影像与高端医疗器械|US · 7/8|1|
|65|大气科学与气候变化|US · 7/8|4|
|66|地质、地震与地球深部|US · 4/8|3|
|67|极地科学与水资源工程|CN/US · 3/8|4|
|68|碳捕集与环境工程|US · 7/8|1|
|69|作物育种与农业生物|US · 3/8|2|
|70|精准农业与智慧农机|IT/US · 2/8|0|
|71|现代畜牧与水产养殖|US · 4/8|3|
|72|食品工程与生物制造|CN · 7/8|8|

## 跨领域名单重合（至少六席）

按来源机构原名与地区比对。共用研究机构可以跨榜出现；表中列出两份样本供复核。

|领域 A|领域 B|重合席位|样本 A|样本 B|
|---|---|---:|---|---|

## 全部 576 席的署名复核

每页核对高引用专题检索、相关性检索第 251–500 条、定向机构署名检索和专业期刊样本；排除原专题检索返回的全部 DOI，航发页额外排除计分专刊的既有 DOI。每个入选机构至少须有两篇不同 DOI 的另取文献署名，部分席位用 OpenAlex 作者机构标识交叉核对。OpenAlex 历史聚合未提供 DOI，无法排除它与复核样本的交集。期刊缺失署名、只覆盖一个子方向及机构英文名匹配会影响覆盖。证据证明具体研究活动，无法单独证明全世界的绝对名次。

### 01 数学

数论、代数几何和偏微分方程是专题切面，《数学年刊》作为数学研究的补充证据。

计分：OpenAlex 1950–2024 · mathematics (T1(Elite+Top10%+>50), n=5223)；专题检索 number theory / algebraic geometry / partial differential equations，可识别署名 347/578 篇；基础样本权重 50%。复核专题或期刊文献共 583 篇；选刊 Annals of Mathematics。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MIT 麻省理工学院 (美)|74.26|27|[10.1515/nanoph-2023-0732](https://doi.org/10.1515/nanoph-2023-0732) · [10.1515/ans-2023-3000](https://doi.org/10.1515/ans-2023-3000) · [10.4007/annals.2017.186.2.5](https://doi.org/10.4007/annals.2017.186.2.5)|
|2|Harvard 哈佛大学 (美)|72.02|8|[10.4007/annals.2018.188.1.5](https://doi.org/10.4007/annals.2018.188.1.5) · [10.4007/annals.2023.198.1.4](https://doi.org/10.4007/annals.2023.198.1.4) · [10.4007/annals.2017.185.3.6](https://doi.org/10.4007/annals.2017.185.3.6)|
|3|Princeton 普林斯顿大学 (美)|70.91|31|[10.1093/pnasnexus/pgaf018](https://doi.org/10.1093/pnasnexus/pgaf018) · [10.4007/annals.2019.189.1.3](https://doi.org/10.4007/annals.2019.189.1.3) · [10.4007/annals.2020.192.3.4](https://doi.org/10.4007/annals.2020.192.3.4)|
|4|Stanford 斯坦福大学 (美)|64.80|16|[10.1097/acm.0000000000005823](https://doi.org/10.1097/acm.0000000000005823) · [10.4007/annals.2021.194.2.2](https://doi.org/10.4007/annals.2021.194.2.2) · [10.4007/annals.2017.186.1.4](https://doi.org/10.4007/annals.2017.186.1.4)|
|5|Oxford 牛津大学 (英)|53.10|11|[10.4213/tm4254](https://doi.org/10.4213/tm4254) · [10.4007/annals.2019.189.3.6](https://doi.org/10.4007/annals.2019.189.3.6) · [10.4007/annals.2020.192.1.5](https://doi.org/10.4007/annals.2020.192.1.5)|
|6|UC Berkeley 加州大学伯克利分校 (美)|48.08|10|[10.1097/acm.0000000000005823](https://doi.org/10.1097/acm.0000000000005823) · [10.4007/annals.2021.194.3.5](https://doi.org/10.4007/annals.2021.194.3.5) · [10.4007/annals.2018.188.3.2](https://doi.org/10.4007/annals.2018.188.3.2)|
|7|Michigan 密歇根大学 (美)|44.37|7|[10.1080/14697688.2023.2259954](https://doi.org/10.1080/14697688.2023.2259954) · [10.4007/annals.2022.195.2.4](https://doi.org/10.4007/annals.2022.195.2.4) · [10.4007/annals.2023.198.2.4](https://doi.org/10.4007/annals.2023.198.2.4)|
|8|Warwick 华威大学 (英)|43.19|3|[10.1137/24m169713x](https://doi.org/10.1137/24m169713x) · [10.4007/annals.2017.185.2.6](https://doi.org/10.4007/annals.2017.185.2.6) · [10.4007/annals.2020.191.2.2](https://doi.org/10.4007/annals.2020.191.2.2)|

### 02 粒子与核物理

粒子与核物理都需要覆盖；核物理机构在高能合作论文中的大团队署名按机构分摊。

计分：OpenAlex 1950–2024 · particle-nuclear (T1(Elite+Top10%+>50), n=11680)；专题检索 particle physics / nuclear physics，可识别署名 230/387 篇；基础样本权重 50%。复核专题或期刊文献共 52 篇；选刊 Physical Review D。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MIT 麻省理工学院 (美)|72.78|2|[10.13182/fst07-a1431](https://doi.org/10.13182/fst07-a1431) · [10.1119/1.4885795](https://doi.org/10.1119/1.4885795)|
|2|UTokyo 东京大学 (日)|68.26|2|[10.1143/jpsj.76.111001](https://doi.org/10.1143/jpsj.76.111001) · [10.1585/jspf.78.668](https://doi.org/10.1585/jspf.78.668)|
|3|LBNL 劳伦斯伯克利实验室 (美)|61.78|4|[10.1088/0034-4885/79/12/124201](https://doi.org/10.1088/0034-4885/79/12/124201) · [10.1063/1.882054](https://doi.org/10.1063/1.882054) · [10.1119/1.1643373](https://doi.org/10.1119/1.1643373)|
|4|ANL 阿贡国家实验室 (美)|60.79|3|[10.1088/0954-3899/42/3/034031](https://doi.org/10.1088/0954-3899/42/3/034031) · [10.1098/rsta.2013.0381](https://doi.org/10.1098/rsta.2013.0381) · [10.1063/1.2804866](https://doi.org/10.1063/1.2804866)|
|5|CERN 欧洲核子研究中心 (瑞士)|60.74|2|[10.1142/s0217732303011939](https://doi.org/10.1142/s0217732303011939) · [10.3390/mi5030594](https://doi.org/10.3390/mi5030594)|
|6|JINR 联合核研究所 (俄)|57.81|2|[10.3367/ufnr.2024.05.039792](https://doi.org/10.3367/ufnr.2024.05.039792) · [10.3367/ufne.2024.05.039792](https://doi.org/10.3367/ufne.2024.05.039792)|
|7|BNL 布鲁克海文国家实验室 (美)|57.06|2|[10.26583/sv.10.5.03](https://doi.org/10.26583/sv.10.5.03) · [10.1142/s0217751x04018683](https://doi.org/10.1142/s0217751x04018683)|
|8|UC Berkeley 加州大学伯克利分校 (美)|50.79|2|[10.1142/s0218625x96000024](https://doi.org/10.1142/s0218625x96000024) · [10.1119/1.1643373](https://doi.org/10.1119/1.1643373)|

### 03 凝聚态物理

凝聚态与量子材料有交集，合并检索时一篇论文仅计一次。

计分：OpenAlex 1950–2024 · condensed-matter (T1(Elite+Top10%+>50), n=17086)；专题检索 condensed matter / quantum materials，可识别署名 317/420 篇；基础样本权重 50%。复核专题或期刊文献共 271 篇；选刊 Physical Review B。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|UTokyo 东京大学 (日)|92.45|2|[10.4131/jshpreview.26.14](https://doi.org/10.4131/jshpreview.26.14) · [10.1380/jsssj.33.308](https://doi.org/10.1380/jsssj.33.308)|
|2|MIT 麻省理工学院 (美)|66.28|2|[10.1021/acs.jpclett.8b01606](https://doi.org/10.1021/acs.jpclett.8b01606) · [10.1146/annurev-conmatphys-062910-140530](https://doi.org/10.1146/annurev-conmatphys-062910-140530)|
|3|Princeton 普林斯顿大学 (美)|60.66|7|[10.1063/5.0160321](https://doi.org/10.1063/5.0160321) · [10.1021/acs.jpclett.4c00264](https://doi.org/10.1021/acs.jpclett.4c00264) · [10.1039/d2cp02827a](https://doi.org/10.1039/d2cp02827a)|
|4|Stanford 斯坦福大学 (美)|56.33|4|[10.1063/1.4974356](https://doi.org/10.1063/1.4974356) · [10.1002/adma.202204120](https://doi.org/10.1002/adma.202204120) · [10.1146/annurev-conmatphys-070909-103925](https://doi.org/10.1146/annurev-conmatphys-070909-103925)|
|5|CAS IOP 中科院物理研究所 (中)|55.08|6|[10.1002/wcms.1492](https://doi.org/10.1002/wcms.1492) · [10.1039/d2cp02827a](https://doi.org/10.1039/d2cp02827a) · [10.1021/acs.chemmater.9b01281](https://doi.org/10.1021/acs.chemmater.9b01281)|
|6|LANL 洛斯阿拉莫斯实验室 (美)|52.32|3|[10.1080/08957950412331331709](https://doi.org/10.1080/08957950412331331709) · [10.1142/s0218127497000790](https://doi.org/10.1142/s0218127497000790) · [10.1080/13642810108216534](https://doi.org/10.1080/13642810108216534)|
|7|Harvard 哈佛大学 (美)|50.69|7|[10.1093/mam/ozaf048.162](https://doi.org/10.1093/mam/ozaf048.162) · [10.1021/jacs.2c04390](https://doi.org/10.1021/jacs.2c04390) · [10.1093/mam/ozae044.746](https://doi.org/10.1093/mam/ozae044.746)|
|8|BNL 布鲁克海文国家实验室 (美)|49.89|3|[10.1093/mam/ozaf048.688](https://doi.org/10.1093/mam/ozaf048.688) · [10.1021/acsami.1c09085](https://doi.org/10.1021/acsami.1c09085) · [10.1098/rsta.2017.0480](https://doi.org/10.1098/rsta.2017.0480)|

### 04 天文学与天体物理

星系形成与系外行星只覆盖部分天体物理，历史天文样本补充不同研究路线。

计分：OpenAlex 1950–2024 · astronomy (T1(Elite+Top10%+>50), n=42922)；专题检索 galaxy formation / exoplanet，可识别署名 368/465 篇；基础样本权重 50%。复核专题或期刊文献共 338 篇；选刊 Astrophysical Journal。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Cambridge 剑桥大学 (英)|72.09|12|[10.1093/mnras/sty655](https://doi.org/10.1093/mnras/sty655) · [10.1093/mnras/stae1422](https://doi.org/10.1093/mnras/stae1422) · [10.1093/mnras/stz363](https://doi.org/10.1093/mnras/stz363)|
|2|Caltech 加州理工学院 (美)|71.50|21|[10.1093/mnras/stz1156](https://doi.org/10.1093/mnras/stz1156) · [10.1093/mnras/staf1774](https://doi.org/10.1093/mnras/staf1774) · [10.1093/mnras/stac1791](https://doi.org/10.1093/mnras/stac1791)|
|3|CfA 哈佛-史密松天体中心 (美)|61.15|20|[10.1093/mnras/stac2514](https://doi.org/10.1093/mnras/stac2514) · [10.1093/mnras/stab3524](https://doi.org/10.1093/mnras/stab3524) · [10.1093/rasti/rzad009](https://doi.org/10.1093/rasti/rzad009)|
|4|MIT 麻省理工学院 (美)|57.20|22|[10.1093/mnras/stz712](https://doi.org/10.1093/mnras/stz712) · [10.1093/mnras/stae990](https://doi.org/10.1093/mnras/stae990) · [10.1093/mnras/staa3122](https://doi.org/10.1093/mnras/staa3122)|
|5|UC Berkeley 加州大学伯克利分校 (美)|53.60|3|[10.1093/mnras/stae1010](https://doi.org/10.1093/mnras/stae1010) · [10.3847/25c2cfeb.cc2bd2e8](https://doi.org/10.3847/25c2cfeb.cc2bd2e8) · [10.1017/pasa.2025.10060](https://doi.org/10.1017/pasa.2025.10060)|
|6|STScI 太空望远镜科学所 (美)|46.98|21|[10.1093/mnras/stab2094](https://doi.org/10.1093/mnras/stab2094) · [10.1093/mnras/sty3335](https://doi.org/10.1093/mnras/sty3335) · [10.1093/mnras/staa1978](https://doi.org/10.1093/mnras/staa1978)|
|7|Durham 杜伦大学 (英)|45.34|12|[10.1093/mnras/sty879](https://doi.org/10.1093/mnras/sty879) · [10.1093/mnras/stx1466](https://doi.org/10.1093/mnras/stx1466) · [10.1093/mnras/stae659](https://doi.org/10.1093/mnras/stae659)|
|8|Arizona 亚利桑那大学 (美)|45.15|21|[10.1093/mnras/sty3335](https://doi.org/10.1093/mnras/sty3335) · [10.1093/mnras/staa3654](https://doi.org/10.1093/mnras/staa3654) · [10.1093/rasti/rzad009](https://doi.org/10.1093/rasti/rzad009)|

### 05 量子计算与量子通信

量子计算与通信分别检索；单一方向产出可以支持上榜，不能推断另一方向同样领先。

计分：OpenAlex 1950–2024 · quantum-tech (T1(Elite+Top10%+>50), n=695)；专题检索 quantum computing / quantum communication，可识别署名 299/493 篇；基础样本权重 50%。复核专题或期刊文献共 652 篇；选刊 Quantum Science and Technology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MIT 麻省理工学院 (美)|82.16|14|[10.1063/1.5088164](https://doi.org/10.1063/1.5088164) · [10.22331/q-2023-07-25-1066](https://doi.org/10.22331/q-2023-07-25-1066) · [10.1126/science.adu6894](https://doi.org/10.1126/science.adu6894)|
|2|USTC 中国科学技术大学 (中)|56.38|14|[10.34133/icomputing.0115](https://doi.org/10.34133/icomputing.0115) · [10.1063/5.0088879](https://doi.org/10.1063/5.0088879) · [10.1103/qwvv-mz8s](https://doi.org/10.1103/qwvv-mz8s)|
|3|Tsinghua 清华大学 (中)|54.98|14|[10.1002/spe.3049](https://doi.org/10.1002/spe.3049) · [10.34133/research.0947](https://doi.org/10.34133/research.0947) · [10.1109/tcomm.2024.3375814](https://doi.org/10.1109/tcomm.2024.3375814)|
|4|Waterloo 滑铁卢大学 (加)|49.95|21|[10.1080/00107514.2023.2217790](https://doi.org/10.1080/00107514.2023.2217790) · [10.1287/mnsc.2023.00314](https://doi.org/10.1287/mnsc.2023.00314) · [10.1139/cjp-2023-0190](https://doi.org/10.1139/cjp-2023-0190)|
|5|NIST 美国国家标准技术院 (美)|37.78|9|[10.1103/physreva.105.022420](https://doi.org/10.1103/physreva.105.022420) · [10.1063/5.0149478](https://doi.org/10.1063/5.0149478) · [10.1063/1.5061759](https://doi.org/10.1063/1.5061759)|
|6|LANL 洛斯阿拉莫斯实验室 (美)|37.42|6|[10.1103/vs78-kwgz](https://doi.org/10.1103/vs78-kwgz) · [10.1103/3y65-f5w6](https://doi.org/10.1103/3y65-f5w6) · [10.1103/physrevapplied.15.054030](https://doi.org/10.1103/physrevapplied.15.054030)|
|7|Maryland 马里兰大学 (美)|33.91|5|[10.1126/science.abb2823](https://doi.org/10.1126/science.abb2823) · [10.1073/pnas.1618020114](https://doi.org/10.1073/pnas.1618020114) · [10.1103/physrevb.109.125405](https://doi.org/10.1103/physrevb.109.125405)|
|8|ÖAW 奥地利科学院 (奥)|33.40|5|[10.22331/q-2024-03-14-1286](https://doi.org/10.22331/q-2024-03-14-1286) · [10.22331/q-2020-09-07-316](https://doi.org/10.22331/q-2020-09-07-316) · [10.1088/2058-9565/aa7f03](https://doi.org/10.1088/2058-9565/aa7f03)|

### 06 光学与激光物理

非线性光学和激光光谱均属本页，普通光学成果不直接证明硅光子工程能力。

计分：OpenAlex 1950–2024 · optics-photonics (T1(Elite+Top10%+>50), n=17336)；专题检索 nonlinear optics / laser spectroscopy，可识别署名 346/487 篇；基础样本权重 50%。复核专题或期刊文献共 746 篇；选刊 Optics Letters。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NIST 美国国家标准技术院 (美)|67.78|6|[10.1021/acs.analchem.4c01772](https://doi.org/10.1021/acs.analchem.4c01772) · [10.1364/ol.435603](https://doi.org/10.1364/ol.435603) · [10.1364/ol.427083](https://doi.org/10.1364/ol.427083)|
|2|MIT 麻省理工学院 (美)|57.86|9|[10.1073/pnas.2219208120](https://doi.org/10.1073/pnas.2219208120) · [10.1021/acsphotonics.9b01758](https://doi.org/10.1021/acsphotonics.9b01758) · [10.1364/ol.456873](https://doi.org/10.1364/ol.456873)|
|3|USTC 中国科学技术大学 (中)|54.72|13|[10.1021/acs.jpca.3c04617](https://doi.org/10.1021/acs.jpca.3c04617) · [10.1177/0003702815626662](https://doi.org/10.1177/0003702815626662) · [10.1364/ol.431933](https://doi.org/10.1364/ol.431933)|
|4|MPQ 马普量子光学所 (德)|48.07|2|[10.1364/ol.440303](https://doi.org/10.1364/ol.440303) · [10.21468/scipostphysproc.5.026](https://doi.org/10.21468/scipostphysproc.5.026)|
|5|Harvard 哈佛大学 (美)|47.00|6|[10.1073/pnas.2219208120](https://doi.org/10.1073/pnas.2219208120) · [10.1021/acs.jpclett.2c03040](https://doi.org/10.1021/acs.jpclett.2c03040) · [10.1364/ol.456873](https://doi.org/10.1364/ol.456873)|
|6|UTokyo 东京大学 (日)|45.36|5|[10.2322/tjsass.63.281](https://doi.org/10.2322/tjsass.63.281) · [10.1364/ol.418240](https://doi.org/10.1364/ol.418240) · [10.1364/ol.431735](https://doi.org/10.1364/ol.431735)|
|7|Nankai 南开大学 (中)|44.70|2|[10.1364/ol.425178](https://doi.org/10.1364/ol.425178) · [10.1364/ol.450547](https://doi.org/10.1364/ol.450547)|
|8|Stanford 斯坦福大学 (美)|43.39|14|[10.1063/5.0019663](https://doi.org/10.1063/5.0019663) · [10.1177/0003702819888503](https://doi.org/10.1177/0003702819888503) · [10.2514/1.j060274](https://doi.org/10.2514/1.j060274)|

### 07 精密测量与原子计时

区分国家计量院与大学实验室，用 Metrologia 补核；机构名称可能因国家或年代重名。

计分：OpenAlex 1950–2024 · metrology-horology (T1(Elite+Top10%+>50), n=321)；专题检索 atomic clock / frequency metrology，可识别署名 95/111 篇；基础样本权重 50%。复核专题或期刊文献共 411 篇；选刊 Metrologia。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NIST 美国国家标准技术院 (美)|73.58|71|[10.1088/1681-7575/aa781e](https://doi.org/10.1088/1681-7575/aa781e) · [10.1088/1681-7575/aa7bf5](https://doi.org/10.1088/1681-7575/aa7bf5) · [10.1088/0026-1394/52/5/654](https://doi.org/10.1088/0026-1394/52/5/654)|
|2|NPL 英国国家物理实验室 (英)|48.86|16|[10.1088/0026-1394/52/1a/08001](https://doi.org/10.1088/0026-1394/52/1a/08001) · [10.1088/0026-1394/54/1a/08029](https://doi.org/10.1088/0026-1394/54/1a/08029) · [10.1088/0026-1394/53/1a/09004](https://doi.org/10.1088/0026-1394/53/1a/09004)|
|3|PTB 德国联邦物理技术院 (德)|47.57|83|[10.1088/1361-6633/aab409](https://doi.org/10.1088/1361-6633/aab409) · [10.1088/1681-7575/aa8a4d](https://doi.org/10.1088/1681-7575/aa8a4d) · [10.1088/0026-1394/52/5/s217](https://doi.org/10.1088/0026-1394/52/5/s217)|
|4|INRIM 意大利计量院 (意)|37.37|31|[10.1088/1681-7575/aa7bf5](https://doi.org/10.1088/1681-7575/aa7bf5) · [10.1088/0026-1394/52/5/s274](https://doi.org/10.1088/0026-1394/52/5/s274) · [10.1088/0026-1394/52/5/s263](https://doi.org/10.1088/0026-1394/52/5/s263)|
|5|NIM 中国计量科学研究院 (中)|30.97|35|[10.1088/0026-1394/52/1a/07009](https://doi.org/10.1088/0026-1394/52/1a/07009) · [10.1088/0026-1394/52/1a/08001](https://doi.org/10.1088/0026-1394/52/1a/08001) · [10.1088/0026-1394/54/1a/08007](https://doi.org/10.1088/0026-1394/54/1a/08007)|
|6|CU Boulder 科罗拉多大学博尔德 (美)|30.37|3|[10.1126/science.1240420](https://doi.org/10.1126/science.1240420) · [10.1063/1.1149844](https://doi.org/10.1063/1.1149844) · [10.1115/1.4000211](https://doi.org/10.1115/1.4000211)|
|7|BIPM 国际计量局 (法)|29.86|35|[10.1088/0026-1394/52/3/s172](https://doi.org/10.1088/0026-1394/52/3/s172) · [10.1088/0026-1394/52/2/384](https://doi.org/10.1088/0026-1394/52/2/384) · [10.1088/0026-1394/52/5/666](https://doi.org/10.1088/0026-1394/52/5/666)|
|8|Paris Observatory 巴黎天文台 (法)|22.47|4|[10.1088/0026-1394/52/2/433](https://doi.org/10.1088/0026-1394/52/2/433) · [10.1063/1.3112574](https://doi.org/10.1063/1.3112574) · [10.1142/s0218271807011681](https://doi.org/10.1142/s0218271807011681)|

### 08 应用数学与复杂系统

应用数学、优化和复杂系统的专长不同，《SIAM 应用数学》只验证其中一个方向。

计分：OpenAlex 2016–2025 · applied-math (elite-journals-top10%, n=3188)；专题检索 numerical analysis / stochastic optimization / complex systems，可识别署名 416/747 篇；基础样本权重 50%。复核专题或期刊文献共 1179 篇；选刊 SIAM Journal on Applied Mathematics。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Stanford 斯坦福大学 (美)|77.56|10|[10.1080/00949655.2017.1402331](https://doi.org/10.1080/00949655.2017.1402331) · [10.4310/amsa.2020.v5.n2.a5](https://doi.org/10.4310/amsa.2020.v5.n2.a5) · [10.1002/cpt.650](https://doi.org/10.1002/cpt.650)|
|2|MIT 麻省理工学院 (美)|77.55|7|[10.1155/2020/6105872](https://doi.org/10.1155/2020/6105872) · [10.2514/1.11889](https://doi.org/10.2514/1.11889) · [10.1063/1.476127](https://doi.org/10.1063/1.476127)|
|3|Brown 布朗大学 (美)|67.45|2|[10.1137/25m1740310](https://doi.org/10.1137/25m1740310) · [10.1137/25m1777438](https://doi.org/10.1137/25m1777438)|
|4|Peking University 北京大学 (中)|62.50|8|[10.1137/21m1447404](https://doi.org/10.1137/21m1447404) · [10.1137/23m1593061](https://doi.org/10.1137/23m1593061) · [10.1137/23m1604606](https://doi.org/10.1137/23m1604606)|
|5|EPFL 洛桑联邦理工 (瑞士)|59.01|3|[10.1057/jors.2014.40](https://doi.org/10.1057/jors.2014.40) · [10.1080/09613218.2016.1235911](https://doi.org/10.1080/09613218.2016.1235911) · [10.1039/c9ta00490d](https://doi.org/10.1039/c9ta00490d)|
|6|Purdue 普渡大学 (美)|58.61|7|[10.1109/tac.2021.3133372](https://doi.org/10.1109/tac.2021.3133372) · [10.1137/23m1586331](https://doi.org/10.1137/23m1586331) · [10.1137/24m1694483](https://doi.org/10.1137/24m1694483)|
|7|Imperial 帝国理工学院 (英)|57.87|19|[10.1002/app.44749](https://doi.org/10.1002/app.44749) · [10.1073/pnas.2110077118](https://doi.org/10.1073/pnas.2110077118) · [10.1093/nc/niad017](https://doi.org/10.1093/nc/niad017)|
|8|Tsinghua 清华大学 (中)|57.49|33|[10.3390/app14093589](https://doi.org/10.3390/app14093589) · [10.1109/tte.2024.3361692](https://doi.org/10.1109/tte.2024.3361692) · [10.1145/3566128](https://doi.org/10.1145/3566128)|

### 09 人工智能与大模型

机器学习与大模型不是同义词；传统 AI 贡献还需基础样本补充。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 aaai, acl, emnlp, iclr, icml, ijcai, naacl, nips；专题检索 machine learning / large language models，可识别署名 315/494 篇；基础样本权重 50%。复核专题或期刊文献共 721 篇；选刊 Artificial Intelligence。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tsinghua 清华大学 (中)|78.08|28|[10.3390/drones9040238](https://doi.org/10.3390/drones9040238) · [10.5465/amproc.2025.15558abstract](https://doi.org/10.5465/amproc.2025.15558abstract) · [10.1162/tacl_a_00642](https://doi.org/10.1162/tacl_a_00642)|
|2|CMU 卡内基梅隆大学 (美)|75.61|28|[10.1145/3485128](https://doi.org/10.1145/3485128) · [10.1126/science.aap8062](https://doi.org/10.1126/science.aap8062) · [10.1146/annurev-physchem-062123-024417](https://doi.org/10.1146/annurev-physchem-062123-024417)|
|3|Stanford 斯坦福大学 (美)|72.91|39|[10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378) · [10.1039/c7sc02664a](https://doi.org/10.1039/c7sc02664a) · [10.1056/nejmp1714229](https://doi.org/10.1056/nejmp1714229)|
|4|Peking University 北京大学 (中)|61.09|8|[10.1093/rfs/hhaf066](https://doi.org/10.1093/rfs/hhaf066) · [10.1145/3641289](https://doi.org/10.1145/3641289) · [10.1017/flo.2025.10032](https://doi.org/10.1017/flo.2025.10032)|
|5|MIT 麻省理工学院 (美)|57.85|30|[10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378) · [10.1111/ectj.12097](https://doi.org/10.1111/ectj.12097) · [10.1145/3485128](https://doi.org/10.1145/3485128)|
|6|Nanjing University 南京大学 (中)|55.62|3|[10.1145/3699598](https://doi.org/10.1145/3699598) · [10.1080/01916122.2025.2547645](https://doi.org/10.1080/01916122.2025.2547645) · [10.1039/d4sc00924j](https://doi.org/10.1039/d4sc00924j)|
|7|UW 华盛顿大学 (美)|49.14|6|[10.1146/annurev-fluid-010719-060214](https://doi.org/10.1146/annurev-fluid-010719-060214) · [10.1287/mnsc.2018.3255](https://doi.org/10.1287/mnsc.2018.3255) · [10.1073/pnas.2300990120](https://doi.org/10.1073/pnas.2300990120)|
|8|SJTU 上海交通大学 (中)|48.51|2|[10.1126/sciadv.adw3725](https://doi.org/10.1126/sciadv.adw3725) · [10.1162/tacl_a_00642](https://doi.org/10.1162/tacl_a_00642)|

### 10 计算机视觉与计算机图形学

计算机视觉与图形学分别检索；模式识别期刊与其中视觉方向更接近。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 cvpr, eccv, eurographics, iccv, siggraph, siggraph-asia, vis, vr；专题检索 computer vision / computer graphics，可识别署名 178/426 篇；基础样本权重 50%。复核专题或期刊文献共 370 篇；选刊 Pattern Analysis and Machine Intelligence。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Zhejiang University 浙江大学 (中)|76.30|16|[10.1109/tdsc.2023.3334618](https://doi.org/10.1109/tdsc.2023.3334618) · [10.1109/tpami.2024.3430860](https://doi.org/10.1109/tpami.2024.3430860) · [10.1145/3645093](https://doi.org/10.1145/3645093)|
|2|Peking University 北京大学 (中)|67.63|4|[10.1109/tpami.2024.3430860](https://doi.org/10.1109/tpami.2024.3430860) · [10.3233/ais-170424](https://doi.org/10.3233/ais-170424) · [10.1093/ejcts/ezac154](https://doi.org/10.1093/ejcts/ezac154)|
|3|SJTU 上海交通大学 (中)|58.34|5|[10.1145/3645093](https://doi.org/10.1145/3645093) · [10.1002/jsfa.13049](https://doi.org/10.1002/jsfa.13049) · [10.1002/fsn3.1484](https://doi.org/10.1002/fsn3.1484)|
|4|Tsinghua 清华大学 (中)|51.91|16|[10.1109/twc.2022.3217664](https://doi.org/10.1109/twc.2022.3217664) · [10.1049/el.2018.6712](https://doi.org/10.1049/el.2018.6712) · [10.1145/3447878](https://doi.org/10.1145/3447878)|
|5|UW 华盛顿大学 (美)|50.85|6|[10.1142/s0218001496000347](https://doi.org/10.1142/s0218001496000347) · [10.1145/1140123.1140192](https://doi.org/10.1145/1140123.1140192) · [10.1039/d5ta03199k](https://doi.org/10.1039/d5ta03199k)|
|6|NTU 南洋理工大学 (新)|50.00|8|[10.1080/23249935.2022.2145862](https://doi.org/10.1080/23249935.2022.2145862) · [10.2514/1.d0410](https://doi.org/10.2514/1.d0410) · [10.1145/3626186](https://doi.org/10.1145/3626186)|
|7|Stanford 斯坦福大学 (美)|46.88|20|[10.1177/1553350620956425](https://doi.org/10.1177/1553350620956425) · [10.1001/jamanetworkopen.2021.7851](https://doi.org/10.1001/jamanetworkopen.2021.7851) · [10.1055/a-2698-0841](https://doi.org/10.1055/a-2698-0841)|
|8|SNU 首尔国立大学 (韩)|45.00|3|[10.55785/jcar.1.2.7](https://doi.org/10.55785/jcar.1.2.7) · [10.1109/mwc.016.2300526](https://doi.org/10.1109/mwc.016.2300526) · [10.1109/mwc.007.2200155](https://doi.org/10.1109/mwc.007.2200155)|

### 11 操作系统与基础软件

操作系统与数据库是不同系统软件子题，用系统软件期刊和定向署名互查。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 asplos, eurosys, fast, fse, icse, osdi, pldi, popl, sigmod, sosp, usenixatc, vldb；专题检索 operating systems / database systems，可识别署名 215/431 篇；基础样本权重 50%。复核专题或期刊文献共 562 篇；选刊 Transactions on Computer Systems。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tsinghua 清华大学 (中)|82.56|4|[10.1145/2701417](https://doi.org/10.1145/2701417) · [10.1145/3695250](https://doi.org/10.1145/3695250) · [10.1145/3381990](https://doi.org/10.1145/3381990)|
|2|NUS 新加坡国立大学 (新)|66.41|3|[10.1002/ece3.2579](https://doi.org/10.1002/ece3.2579) · [10.1145/3709674](https://doi.org/10.1145/3709674) · [10.1145/3548681](https://doi.org/10.1145/3548681)|
|3|SJTU 上海交通大学 (中)|64.86|8|[10.1145/3092701](https://doi.org/10.1145/3092701) · [10.1145/3532861](https://doi.org/10.1145/3532861) · [10.1145/3719653](https://doi.org/10.1145/3719653)|
|4|HUST 华中科技大学 (中)|58.52|3|[10.3390/pr13082583](https://doi.org/10.3390/pr13082583) · [10.1145/3310361](https://doi.org/10.1145/3310361) · [10.1177/14644193251374851](https://doi.org/10.1177/14644193251374851)|
|5|CMU 卡内基梅隆大学 (美)|58.28|20|[10.14778/3681954.3682030](https://doi.org/10.14778/3681954.3682030) · [10.14778/3725688.3725719](https://doi.org/10.14778/3725688.3725719) · [10.14778/3749646.3749690](https://doi.org/10.14778/3749646.3749690)|
|6|Nanjing University 南京大学 (中)|54.70|4|[10.1049/gtd2.12609](https://doi.org/10.1049/gtd2.12609) · [10.1145/3709674](https://doi.org/10.1145/3709674) · [10.1145/3466820](https://doi.org/10.1145/3466820)|
|7|Zhejiang University 浙江大学 (中)|53.21|3|[10.1002/ece3.2579](https://doi.org/10.1002/ece3.2579) · [10.1145/3643886](https://doi.org/10.1145/3643886) · [10.1145/3734521](https://doi.org/10.1145/3734521)|
|8|Peking University 北京大学 (中)|53.01|5|[10.1145/3768628](https://doi.org/10.1145/3768628) · [10.1145/3639564](https://doi.org/10.1145/3639564) · [10.1145/3725985](https://doi.org/10.1145/3725985)|

### 12 云计算与数据中心

网络与计算机通信大类过宽。机构基础分改用 2016 年以前的本领域高引用论文题名检索，另外计入 2016–2025 年专题产出和引用。两个时期的检索分开进行。

计分：OpenAlex 1995-2015 领域题名基线（n=2894，作者机构分组）；实际主题式 "cloud computing" OR "grid computing" OR "data center" OR "data centre"；专题检索 cloud computing / data center，可识别署名 201/499 篇；基础样本权重 50%。复核专题或期刊文献共 803 篇；选刊 Cloud Computing。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tsinghua 清华大学 (中)|68.81|13|[10.1109/comst.2022.3218527](https://doi.org/10.1109/comst.2022.3218527) · [10.1109/access.2024.3488835](https://doi.org/10.1109/access.2024.3488835) · [10.1111/poms.13355](https://doi.org/10.1111/poms.13355)|
|2|Melbourne 墨尔本大学 (澳)|59.98|2|[10.1109/tcc.2017.2648788](https://doi.org/10.1109/tcc.2017.2648788) · [10.1109/tcc.2021.3129768](https://doi.org/10.1109/tcc.2021.3129768)|
|3|UESTC 电子科技大学 (中)|49.97|26|[10.1109/tits.2025.3588799](https://doi.org/10.1109/tits.2025.3588799) · [10.1109/tcc.2025.3570332](https://doi.org/10.1109/tcc.2025.3570332) · [10.1109/tnet.2022.3187821](https://doi.org/10.1109/tnet.2022.3187821)|
|4|HUST 华中科技大学 (中)|48.28|15|[10.1109/tcc.2020.2989631](https://doi.org/10.1109/tcc.2020.2989631) · [10.1109/tcc.2020.2992548](https://doi.org/10.1109/tcc.2020.2992548) · [10.1109/tcc.2019.2926702](https://doi.org/10.1109/tcc.2019.2926702)|
|5|Xidian University 西安电子科技大学 (中)|42.71|33|[10.1155/2016/6812816](https://doi.org/10.1155/2016/6812816) · [10.4018/ijitwe.2019040105](https://doi.org/10.4018/ijitwe.2019040105) · [10.1109/tcc.2024.3488275](https://doi.org/10.1109/tcc.2024.3488275)|
|6|NJUPT 南京邮电大学 (中)|42.34|6|[10.1109/tr.2025.3612387](https://doi.org/10.1109/tr.2025.3612387) · [10.1109/tr.2025.3572117](https://doi.org/10.1109/tr.2025.3572117) · [10.1109/tc.2025.3547161](https://doi.org/10.1109/tc.2025.3547161)|
|7|NTU 南洋理工大学 (新)|37.79|8|[10.1145/3582577](https://doi.org/10.1145/3582577) · [10.1109/tsusc.2021.3132927](https://doi.org/10.1109/tsusc.2021.3132927) · [10.1109/tsc.2022.3157145](https://doi.org/10.1109/tsc.2022.3157145)|
|8|BUPT 北京邮电大学 (中)|37.39|40|[10.1109/cc.2017.8010962](https://doi.org/10.1109/cc.2017.8010962) · [10.1002/ett.4625](https://doi.org/10.1002/ett.4625) · [10.1587/transcom.2017ebp3177](https://doi.org/10.1587/transcom.2017ebp3177)|

### 13 工业软件与 EDA/CAD

用 EDA、逻辑综合与工程仿真三组专题，不能沿用普通软件系统榜。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 cav, dac, emsoft, iccad；专题检索 electronic design automation / logic synthesis / computer aided engineering，可识别署名 104/174 篇；基础样本权重 50%。复核专题或期刊文献共 427 篇；选刊 Computer-Aided Design of Integrated Circuits。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Peking University 北京大学 (中)|72.10|16|[10.1109/tcad.2021.3124762](https://doi.org/10.1109/tcad.2021.3124762) · [10.1109/tcad.2023.3287970](https://doi.org/10.1109/tcad.2023.3287970) · [10.1109/tcad.2022.3205552](https://doi.org/10.1109/tcad.2022.3205552)|
|2|SJTU 上海交通大学 (中)|58.99|8|[10.1109/tcad.2023.3251696](https://doi.org/10.1109/tcad.2023.3251696) · [10.1109/tcad.2022.3181541](https://doi.org/10.1109/tcad.2022.3181541) · [10.1109/tcad.2024.3373592](https://doi.org/10.1109/tcad.2024.3373592)|
|3|Tsinghua 清华大学 (中)|53.21|22|[10.1109/tcad.2021.3081405](https://doi.org/10.1109/tcad.2021.3081405) · [10.1109/tcad.2016.2618866](https://doi.org/10.1109/tcad.2016.2618866) · [10.1109/tcad.2023.3251696](https://doi.org/10.1109/tcad.2023.3251696)|
|4|TUM 慕尼黑工业大学 (德)|42.27|9|[10.1109/tcad.2021.3100296](https://doi.org/10.1109/tcad.2021.3100296) · [10.1109/tcad.2024.3513262](https://doi.org/10.1109/tcad.2024.3513262) · [10.1109/tcad.2021.3103832](https://doi.org/10.1109/tcad.2021.3103832)|
|5|Michigan 密歇根大学 (美)|41.01|4|[10.1109/tcad.2018.2857279](https://doi.org/10.1109/tcad.2018.2857279) · [10.1109/tcad.2018.2858464](https://doi.org/10.1109/tcad.2018.2858464) · [10.1109/tcad.2022.3197971](https://doi.org/10.1109/tcad.2022.3197971)|
|6|中国台湾 · NTU Taiwan 台湾大学|39.49|5|[10.1109/tcad.2018.2857260](https://doi.org/10.1109/tcad.2018.2857260) · [10.1109/tcad.2022.3155069](https://doi.org/10.1109/tcad.2022.3155069) · [10.1109/tcad.2022.3197513](https://doi.org/10.1109/tcad.2022.3197513)|
|7|Duke 杜克大学 (美)|37.61|8|[10.1109/tcad.2022.3149977](https://doi.org/10.1109/tcad.2022.3149977) · [10.1109/tcad.2022.3190771](https://doi.org/10.1109/tcad.2022.3190771) · [10.1109/tcad.2021.3102007](https://doi.org/10.1109/tcad.2021.3102007)|
|8|Georgia Tech 佐治亚理工学院 (美)|37.60|7|[10.1109/tcad.2022.3185540](https://doi.org/10.1109/tcad.2022.3185540) · [10.1109/tcad.2018.2858358](https://doi.org/10.1109/tcad.2018.2858358) · [10.1109/tcad.2014.2329472](https://doi.org/10.1109/tcad.2014.2329472)|

### 14 高性能计算与超算

高性能计算与超算并查；并行分布期刊只有标题与专题有关时才作验证。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 hpca, hpdc, ics, isca, micro, sc；专题检索 high performance computing / supercomputing，可识别署名 167/275 篇；基础样本权重 50%。复核专题或期刊文献共 218 篇；选刊 Parallel and Distributed Systems。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|UIUC 伊利诺伊大学厄巴纳－香槟分校 (美)|61.49|3|[10.1145/2514641.2514652](https://doi.org/10.1145/2514641.2514652) · [10.1109/mcse.2024.3382583](https://doi.org/10.1109/mcse.2024.3382583) · [10.1155/2014/915921](https://doi.org/10.1155/2014/915921)|
|2|Georgia Tech 佐治亚理工学院 (美)|60.46|2|[10.1109/tcpmt.2025.3544105](https://doi.org/10.1109/tcpmt.2025.3544105) · [10.1515/mcma-2014-0017](https://doi.org/10.1515/mcma-2014-0017)|
|3|ORNL 橡树岭国家实验室 (美)|43.27|5|[10.1111/cgf.12930](https://doi.org/10.1111/cgf.12930) · [10.1109/mci.2025.3572325](https://doi.org/10.1109/mci.2025.3572325) · [10.1109/mcse.2024.3362586](https://doi.org/10.1109/mcse.2024.3362586)|
|4|Penn State 宾夕法尼亚州立大学 (美)|31.23|2|[10.1109/tcpmt.2025.3544105](https://doi.org/10.1109/tcpmt.2025.3544105) · [10.1063/5.0219990](https://doi.org/10.1063/5.0219990)|
|5|UChicago 芝加哥大学 (美)|27.16|2|[10.1093/bioinformatics/btu071](https://doi.org/10.1093/bioinformatics/btu071) · [10.1145/2425676.2425692](https://doi.org/10.1145/2425676.2425692)|
|6|Beihang 北京航空航天大学 (中)|22.59|3|[10.1155/2022/7150128](https://doi.org/10.1155/2022/7150128) · [10.1109/tap.2024.3387835](https://doi.org/10.1109/tap.2024.3387835) · [10.1109/tcsi.2022.3192165](https://doi.org/10.1109/tcsi.2022.3192165)|
|7|ANL 阿贡国家实验室 (美)|20.62|8|[10.1111/cgf.12930](https://doi.org/10.1111/cgf.12930) · [10.4204/eptcs.432.11](https://doi.org/10.4204/eptcs.432.11) · [10.1109/mcse.2023.3326436](https://doi.org/10.1109/mcse.2023.3326436)|
|8|Peking University 北京大学 (中)|19.07|2|[10.1080/13658816.2017.1390118](https://doi.org/10.1080/13658816.2017.1390118) · [10.1109/tcsi.2024.3506775](https://doi.org/10.1109/tcsi.2024.3506775)|

### 15 无线通信与 5G/6G

普通计算机网络不能代表移动通信。机构基础分改用 2016 年以前的本领域高引用论文题名检索，另外计入 2016–2025 年专题产出和引用。两个时期的检索分开进行。

计分：OpenAlex 1990-2015 领域题名基线（n=2879，作者机构分组）；实际主题式 "wireless communication" OR "mobile communication" OR "cellular network" OR "wireless network"；专题检索 wireless communication / 5G networks，可识别署名 281/494 篇；基础样本权重 50%。复核专题或期刊文献共 685 篇；选刊 Wireless Communications。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|BUPT 北京邮电大学 (中)|75.97|27|[10.1109/jsac.2022.3156632](https://doi.org/10.1109/jsac.2022.3156632) · [10.1109/twc.2021.3118225](https://doi.org/10.1109/twc.2021.3118225) · [10.1049/el.2016.0832](https://doi.org/10.1049/el.2016.0832)|
|2|Waterloo 滑铁卢大学 (加)|66.38|6|[10.1109/tnsm.2025.3584257](https://doi.org/10.1109/tnsm.2025.3584257) · [10.1109/twc.2020.3029143](https://doi.org/10.1109/twc.2020.3029143) · [10.1109/twc.2024.3497923](https://doi.org/10.1109/twc.2024.3497923)|
|3|HKUST 香港科技大学 (中)|54.63|7|[10.1109/twc.2022.3219840](https://doi.org/10.1109/twc.2022.3219840) · [10.1364/oe.550694](https://doi.org/10.1364/oe.550694) · [10.1109/jstsp.2025.3581478](https://doi.org/10.1109/jstsp.2025.3581478)|
|4|SJTU 上海交通大学 (中)|46.39|12|[10.1109/mnet.118.2200057](https://doi.org/10.1109/mnet.118.2200057) · [10.1109/mcom.011.2100195](https://doi.org/10.1109/mcom.011.2100195) · [10.1109/tnse.2023.3301879](https://doi.org/10.1109/tnse.2023.3301879)|
|5|Tsinghua 清华大学 (中)|42.10|16|[10.1109/twc.2024.3525087](https://doi.org/10.1109/twc.2024.3525087) · [10.1364/ol.419833](https://doi.org/10.1364/ol.419833) · [10.1109/twc.2024.3432918](https://doi.org/10.1109/twc.2024.3432918)|
|6|Zhejiang University 浙江大学 (中)|37.04|19|[10.23919/icn.2022.0005](https://doi.org/10.23919/icn.2022.0005) · [10.1109/mcom.011.2100195](https://doi.org/10.1109/mcom.011.2100195) · [10.1109/tap.2023.3255539](https://doi.org/10.1109/tap.2023.3255539)|
|7|Princeton 普林斯顿大学 (美)|36.80|7|[10.1109/twc.2025.3555212](https://doi.org/10.1109/twc.2025.3555212) · [10.1109/twc.2022.3192211](https://doi.org/10.1109/twc.2022.3192211) · [10.1109/twc.2022.3144992](https://doi.org/10.1109/twc.2022.3144992)|
|8|Xidian University 西安电子科技大学 (中)|34.46|18|[10.1049/el.2016.0832](https://doi.org/10.1049/el.2016.0832) · [10.1109/tifs.2022.3152353](https://doi.org/10.1109/tifs.2022.3152353) · [10.1109/twc.2023.3325042](https://doi.org/10.1109/twc.2023.3325042)|

### 16 网络安全与密码学

安全与密码学覆盖不同会议；基础分取会议折算成果，院系异名需与署名对应。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 ccs, crypto, eurocrypt, ndss, oakland, usenixsec；专题检索 cryptography / computer security，可识别署名 156/428 篇；基础样本权重 50%。复核专题或期刊文献共 845 篇；选刊 Dependable and Secure Computing。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|ETH 苏黎世联邦理工 (瑞士)|54.25|2|[10.1109/tdsc.2023.3288215](https://doi.org/10.1109/tdsc.2023.3288215) · [10.1007/s000170300008](https://doi.org/10.1007/s000170300008)|
|2|Tsinghua 清华大学 (中)|48.19|13|[10.1109/tdsc.2025.3598300](https://doi.org/10.1109/tdsc.2025.3598300) · [10.1109/tdsc.2021.3093711](https://doi.org/10.1109/tdsc.2021.3093711) · [10.1109/tdsc.2021.3079315](https://doi.org/10.1109/tdsc.2021.3079315)|
|3|Georgia Tech 佐治亚理工学院 (美)|46.04|2|[10.1109/tdsc.2021.3125270](https://doi.org/10.1109/tdsc.2021.3125270) · [10.1109/tdsc.2020.3037908](https://doi.org/10.1109/tdsc.2020.3037908)|
|4|TAU 特拉维夫大学 (以)|45.35|2|[10.1145/1568318.1568324](https://doi.org/10.1145/1568318.1568324) · [10.3390/photonics12030220](https://doi.org/10.3390/photonics12030220)|
|5|Zhejiang University 浙江大学 (中)|45.15|37|[10.1002/adfm.201601154](https://doi.org/10.1002/adfm.201601154) · [10.1063/5.0185502](https://doi.org/10.1063/5.0185502) · [10.1002/advs.202403043](https://doi.org/10.1002/advs.202403043)|
|6|UW 华盛顿大学 (美)|45.14|2|[10.1080/10586458.2017.1412371](https://doi.org/10.1080/10586458.2017.1412371) · [10.1145/2398356.2398377](https://doi.org/10.1145/2398356.2398377)|
|7|SJTU 上海交通大学 (中)|41.74|11|[10.1002/lpor.202200113](https://doi.org/10.1002/lpor.202200113) · [10.1364/oe.432944](https://doi.org/10.1364/oe.432944) · [10.1109/tdsc.2025.3598300](https://doi.org/10.1109/tdsc.2025.3598300)|
|8|TU Darmstadt 达姆施塔特工业大学 (德)|40.36|2|[10.62056/a63ziv7sf](https://doi.org/10.62056/a63ziv7sf) · [10.1515/itit-2016-0051](https://doi.org/10.1515/itit-2016-0051)|

### 17 芯片设计与集成电路

电子工程大类不等于芯片设计。机构基础分改用 2016 年以前的本领域高引用论文题名检索，另外计入 2016–2025 年专题产出和引用。两个时期的检索分开进行。

计分：OpenAlex 1980-2015 领域题名基线（n=1015，作者机构分组）；实际主题式 "integrated circuit" OR "CMOS circuit" OR "analog CMOS" OR "VLSI circuit" OR "chip design"；专题检索 integrated circuit design / CMOS circuit，可识别署名 144/268 篇；基础样本权重 50%。复核专题或期刊文献共 220 篇；选刊 Solid-State Circuits。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MIT 麻省理工学院 (美)|50.58|4|[10.1109/tqe.2023.3290593](https://doi.org/10.1109/tqe.2023.3290593) · [10.1109/jssc.2015.2471847](https://doi.org/10.1109/jssc.2015.2471847) · [10.1109/jssc.2022.3202814](https://doi.org/10.1109/jssc.2022.3202814)|
|2|UESTC 电子科技大学 (中)|40.41|3|[10.1109/jssc.2017.2727040](https://doi.org/10.1109/jssc.2017.2727040) · [10.1109/jssc.2019.2950188](https://doi.org/10.1109/jssc.2019.2950188) · [10.1109/jssc.2024.3358564](https://doi.org/10.1109/jssc.2024.3358564)|
|3|Georgia Tech 佐治亚理工学院 (美)|36.53|2|[10.1109/jssc.2022.3163197](https://doi.org/10.1109/jssc.2022.3163197) · [10.1109/jssc.2022.3141370](https://doi.org/10.1109/jssc.2022.3141370)|
|4|EPFL 洛桑联邦理工 (瑞士)|35.51|4|[10.1109/tqe.2023.3290593](https://doi.org/10.1109/tqe.2023.3290593) · [10.1109/jssc.2022.3204508](https://doi.org/10.1109/jssc.2022.3204508) · [10.1109/jssc.2022.3174605](https://doi.org/10.1109/jssc.2022.3174605)|
|5|Tianjin University 天津大学 (中)|34.30|2|[10.1109/jssc.2025.3545463](https://doi.org/10.1109/jssc.2025.3545463) · [10.1109/jssc.2022.3166636](https://doi.org/10.1109/jssc.2022.3166636)|
|6|SKKU 成均馆大学 (韩)|31.37|4|[10.1166/jnn.2020.18857](https://doi.org/10.1166/jnn.2020.18857) · [10.1109/jssc.2015.2470526](https://doi.org/10.1109/jssc.2015.2470526) · [10.1109/jssc.2022.3192903](https://doi.org/10.1109/jssc.2022.3192903)|
|7|HIT 哈尔滨工业大学 (中)|28.61|2|[10.4028/www.scientific.net/amr.317-319.1143](https://doi.org/10.4028/www.scientific.net/amr.317-319.1143) · [10.4028/www.scientific.net/kem.645-646.1308](https://doi.org/10.4028/www.scientific.net/kem.645-646.1308)|
|8|SEU 东南大学 (中)|26.96|4|[10.1109/jssc.2022.3188917](https://doi.org/10.1109/jssc.2022.3188917) · [10.1109/jssc.2022.3192043](https://doi.org/10.1109/jssc.2022.3192043) · [10.1109/jssc.2023.3339528](https://doi.org/10.1109/jssc.2023.3339528)|

### 18 光刻机与晶圆制造装备

EUV 与半导体设备专题着重光刻工艺，设备企业不进入高校院所榜。

计分：OpenAlex 1950–2024 · photolithography (T1(Elite+Top10%+>50), n=157)；专题检索 extreme ultraviolet lithography / semiconductor manufacturing equipment / EUV lithography / optical lithography / semiconductor lithography / photoresist lithography，可识别署名 256/451 篇；基础样本权重 50%。复核专题或期刊文献共 88 篇；选刊 Micro/Nanolithography。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Wisconsin–Madison 威斯康星大学麦迪逊 (美)|35.60|3|[10.1063/1.125005](https://doi.org/10.1063/1.125005) · [10.1116/1.2798724](https://doi.org/10.1116/1.2798724) · [10.1116/1.1523028](https://doi.org/10.1116/1.1523028)|
|2|PSI 保罗·谢勒研究所 (瑞士)|33.82|4|[10.1116/1.1849213](https://doi.org/10.1116/1.1849213) · [10.1116/1.1640402](https://doi.org/10.1116/1.1640402) · [10.1117/1.jmm.14.3.033507](https://doi.org/10.1117/1.jmm.14.3.033507)|
|3|UC Berkeley 加州大学伯克利分校 (美)|25.36|6|[10.1116/1.1319843](https://doi.org/10.1116/1.1319843) · [10.1116/1.589668](https://doi.org/10.1116/1.589668) · [10.1116/1.1523397](https://doi.org/10.1116/1.1523397)|
|4|Sandia 桑迪亚国家实验室 (美)|19.00|2|[10.1116/1.1520561](https://doi.org/10.1116/1.1520561) · [10.1116/1.588652](https://doi.org/10.1116/1.588652)|
|5|LBNL 劳伦斯伯克利实验室 (美)|17.78|16|[10.1116/1.1319843](https://doi.org/10.1116/1.1319843) · [10.1116/1.1523397](https://doi.org/10.1116/1.1523397) · [10.1116/1.589666](https://doi.org/10.1116/1.589666)|
|6|SKKU 成均馆大学 (韩)|12.51|2|[10.1039/d2na00488g](https://doi.org/10.1039/d2na00488g) · [10.1116/1.3534025](https://doi.org/10.1116/1.3534025)|
|7|LLNL 劳伦斯利弗莫尔实验室 (美)|10.00|11|[10.1063/1.1812826](https://doi.org/10.1063/1.1812826) · [10.1116/1.1523397](https://doi.org/10.1116/1.1523397) · [10.1116/1.1627810](https://doi.org/10.1116/1.1627810)|
|8|ASET 超先进电子技术开发机构 (日)|7.50|2|[10.1116/1.1319712](https://doi.org/10.1116/1.1319712) · [10.1116/1.1368671](https://doi.org/10.1116/1.1368671)|

### 19 先进封装与功率半导体

先进封装与功率器件分组检索，裸词 packaging 还须命中电子领域词，移除原混合高被引基础分。

计分：按本领域专题样本计分；专题检索 advanced packaging / chiplet / power semiconductor / power electronic devices，可识别署名 267/514 篇；基础样本权重 0%。复核专题或期刊文献共 477 篇；选刊 Components, Packaging and Manufacturing Technology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Xidian University 西安电子科技大学 (中)|86.24|20|[10.1109/tcpmt.2023.3343712](https://doi.org/10.1109/tcpmt.2023.3343712) · [10.1109/tcpmt.2022.3195768](https://doi.org/10.1109/tcpmt.2022.3195768) · [10.1109/tcpmt.2023.3299981](https://doi.org/10.1109/tcpmt.2023.3299981)|
|2|SJTU 上海交通大学 (中)|53.06|14|[10.1109/ted.2024.3404916](https://doi.org/10.1109/ted.2024.3404916) · [10.1109/tcpmt.2013.2258465](https://doi.org/10.1109/tcpmt.2013.2258465) · [10.1109/tcpmt.2021.3121540](https://doi.org/10.1109/tcpmt.2021.3121540)|
|3|Georgia Tech 佐治亚理工学院 (美)|50.72|30|[10.1109/ted.2024.3359934](https://doi.org/10.1109/ted.2024.3359934) · [10.1109/tcpmt.2010.2101910](https://doi.org/10.1109/tcpmt.2010.2101910) · [10.1109/tcpmt.2011.2166961](https://doi.org/10.1109/tcpmt.2011.2166961)|
|4|Tsinghua 清华大学 (中)|36.34|12|[10.1109/tcpmt.2023.3294477](https://doi.org/10.1109/tcpmt.2023.3294477) · [10.1109/tcpmt.2023.3290303](https://doi.org/10.1109/tcpmt.2023.3290303) · [10.1109/tcpmt.2020.3038430](https://doi.org/10.1109/tcpmt.2020.3038430)|
|5|Zhejiang University 浙江大学 (中)|33.14|11|[10.1109/tcpmt.2021.3121540](https://doi.org/10.1109/tcpmt.2021.3121540) · [10.1109/tcpmt.2017.2764926](https://doi.org/10.1109/tcpmt.2017.2764926) · [10.1109/tcpmt.2023.3290413](https://doi.org/10.1109/tcpmt.2023.3290413)|
|6|Hanyang University 汉阳大学 (韩)|32.26|3|[10.3390/app11052290](https://doi.org/10.3390/app11052290) · [10.1109/access.2024.3351744](https://doi.org/10.1109/access.2024.3351744) · [10.1109/tcpmt.2019.2898671](https://doi.org/10.1109/tcpmt.2019.2898671)|
|7|NCEPU 华北电力大学 (中)|31.85|6|[10.1109/tia.2023.3307659](https://doi.org/10.1109/tia.2023.3307659) · [10.1109/tcpmt.2022.3223957](https://doi.org/10.1109/tcpmt.2022.3223957) · [10.1109/tcpmt.2021.3058201](https://doi.org/10.1109/tcpmt.2021.3058201)|
|8|Peking University 北京大学 (中)|31.38|2|[10.1109/tcpmt.2021.3135558](https://doi.org/10.1109/tcpmt.2021.3135558) · [10.1109/tcpmt.2023.3242235](https://doi.org/10.1109/tcpmt.2023.3242235)|

### 20 显示技术与光电子

显示器件与 OLED 的论文证据不能延伸为显示面板出货量。

计分：OpenAlex 1950–2024 · displays (T1(Elite+Top10%+>50), n=647)；专题检索 display technology / organic light emitting diode，可识别署名 150/364 篇；基础样本权重 50%。复核专题或期刊文献共 244 篇；选刊 Display Technology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|中国台湾 · NTHU 台湾清华大学|66.08|7|[10.1109/tcsi.2025.3584951](https://doi.org/10.1109/tcsi.2025.3584951) · [10.1021/acsami.0c03711](https://doi.org/10.1021/acsami.0c03711) · [10.3390/nano15030199](https://doi.org/10.3390/nano15030199)|
|2|Tsinghua 清华大学 (中)|51.70|2|[10.1063/1.2171480](https://doi.org/10.1063/1.2171480) · [10.1021/ac060445r](https://doi.org/10.1021/ac060445r)|
|3|SCUT 华南理工大学 (中)|51.03|6|[10.1002/sdtp.16321](https://doi.org/10.1002/sdtp.16321) · [10.1021/acssuschemeng.5b01311](https://doi.org/10.1021/acssuschemeng.5b01311) · [10.3390/polym11020384](https://doi.org/10.3390/polym11020384)|
|4|Cambridge 剑桥大学 (英)|50.00|2|[10.1167/jov.24.2.13](https://doi.org/10.1167/jov.24.2.13) · [10.1109/jdt.2013.2278778](https://doi.org/10.1109/jdt.2013.2278778)|
|5|中国台湾 · NTU Taiwan 台湾大学|48.76|2|[10.1002/adma.201601675](https://doi.org/10.1002/adma.201601675) · [10.1109/jdt.2014.2340892](https://doi.org/10.1109/jdt.2014.2340892)|
|6|St Andrews 圣安德鲁斯大学 (英)|47.08|2|[10.1021/acs.orglett.3c00127](https://doi.org/10.1021/acs.orglett.3c00127) · [10.1021/acsphotonics.3c01610](https://doi.org/10.1021/acsphotonics.3c01610)|
|7|Jilin University 吉林大学 (中)|45.85|3|[10.1002/adfm.201902008](https://doi.org/10.1002/adfm.201902008) · [10.31635/ccschem.021.202000627](https://doi.org/10.31635/ccschem.021.202000627) · [10.1039/c8tc03566k](https://doi.org/10.1039/c8tc03566k)|
|8|Kyushu University 九州大学 (日)|43.42|8|[10.1063/1.3200947](https://doi.org/10.1063/1.3200947) · [10.1039/c3cc44179b](https://doi.org/10.1039/c3cc44179b) · [10.1380/jsssj.35.178](https://doi.org/10.1380/jsssj.35.178)|

### 21 传感器与微机电 MEMS

微机电系统与传感器均须有器件语境，制造企业不进入科研机构榜。

计分：OpenAlex 1950–2024 · sensors-mems (T2(GlobalTop1%+>50), n=246)；专题检索 microelectromechanical systems / MEMS sensors，可识别署名 283/429 篇；基础样本权重 50%。复核专题或期刊文献共 530 篇；选刊 Microelectromechanical Systems。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|SEU 东南大学 (中)|79.57|18|[10.3390/s17061426](https://doi.org/10.3390/s17061426) · [10.3390/mi9040154](https://doi.org/10.3390/mi9040154) · [10.3390/mi12121531](https://doi.org/10.3390/mi12121531)|
|2|Wuhan University 武汉大学 (中)|62.60|13|[10.3390/s20123397](https://doi.org/10.3390/s20123397) · [10.1109/jmems.2023.3263187](https://doi.org/10.1109/jmems.2023.3263187) · [10.1109/jmems.2022.3189202](https://doi.org/10.1109/jmems.2022.3189202)|
|3|North University of China 中北大学 (中)|44.11|3|[10.3390/mi12121531](https://doi.org/10.3390/mi12121531) · [10.3390/s150100274](https://doi.org/10.3390/s150100274) · [10.1063/1.4927333](https://doi.org/10.1063/1.4927333)|
|4|KTH 瑞典皇家理工 (瑞典)|42.00|3|[10.1109/jmems.2012.2190713](https://doi.org/10.1109/jmems.2012.2190713) · [10.1109/jmems.2024.3418580](https://doi.org/10.1109/jmems.2024.3418580) · [10.1109/jmems.2021.3069962](https://doi.org/10.1109/jmems.2021.3069962)|
|5|University of Twente 特温特大学 (荷)|39.34|4|[10.1109/jmems.2022.3149632](https://doi.org/10.1109/jmems.2022.3149632) · [10.3390/mi1020034](https://doi.org/10.3390/mi1020034) · [10.1098/rsif.2014.0573](https://doi.org/10.1098/rsif.2014.0573)|
|6|Stanford 斯坦福大学 (美)|39.00|6|[10.1109/jmems.2013.2283241](https://doi.org/10.1109/jmems.2013.2283241) · [10.1109/jmems.2013.2266859](https://doi.org/10.1109/jmems.2013.2266859) · [10.1109/jmems.2022.3152943](https://doi.org/10.1109/jmems.2022.3152943)|
|7|Tsinghua 清华大学 (中)|38.53|8|[10.1109/jmems.2021.3137928](https://doi.org/10.1109/jmems.2021.3137928) · [10.1109/jmems.2024.3369639](https://doi.org/10.1109/jmems.2024.3369639) · [10.1109/jmems.2023.3298958](https://doi.org/10.1109/jmems.2023.3298958)|
|8|Waterloo 滑铁卢大学 (加)|38.18|4|[10.1109/jmems.2022.3172920](https://doi.org/10.1109/jmems.2022.3172920) · [10.1049/iet-map:20070114](https://doi.org/10.1049/iet-map:20070114) · [10.1116/1.2356865](https://doi.org/10.1116/1.2356865)|

### 22 硅光子与光通信器件

只核硅光子与光互联，光波技术期刊还需通过题名筛选。

计分：按本领域专题样本计分；专题检索 silicon photonics / optical interconnect，可识别署名 200/278 篇；基础样本权重 0%。复核专题或期刊文献共 165 篇；选刊 Lightwave Technology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Southampton 南安普顿大学 (英)|83.22|3|[10.1126/sciadv.abg3500](https://doi.org/10.1126/sciadv.abg3500) · [10.1109/jlt.2024.3350079](https://doi.org/10.1109/jlt.2024.3350079) · [10.1109/jphot.2022.3170366](https://doi.org/10.1109/jphot.2022.3170366)|
|2|SJTU 上海交通大学 (中)|69.79|4|[10.1002/lpor.202200544](https://doi.org/10.1002/lpor.202200544) · [10.1364/oe.505892](https://doi.org/10.1364/oe.505892) · [10.1021/acsnano.5c13131](https://doi.org/10.1021/acsnano.5c13131)|
|3|Zhejiang University 浙江大学 (中)|64.44|4|[10.1109/jlt.2024.3525039](https://doi.org/10.1109/jlt.2024.3525039) · [10.1364/ol.577337](https://doi.org/10.1364/ol.577337) · [10.1002/lpor.202501982](https://doi.org/10.1002/lpor.202501982)|
|4|Ghent University 根特大学 (比)|62.67|7|[10.1002/lpor.202501357](https://doi.org/10.1002/lpor.202501357) · [10.1109/ted.2023.3346370](https://doi.org/10.1109/ted.2023.3346370) · [10.1364/ome.457589](https://doi.org/10.1364/ome.457589)|
|5|UCSB 加州大学圣塔芭芭拉 (美)|60.20|6|[10.1364/oe.492543](https://doi.org/10.1364/oe.492543) · [10.1109/jlt.2025.3555555](https://doi.org/10.1109/jlt.2025.3555555) · [10.3390/electronics10222734](https://doi.org/10.3390/electronics10222734)|
|6|AIST 日本产业技术综合研究所 (日)|43.45|8|[10.1109/jlt.2022.3205306](https://doi.org/10.1109/jlt.2022.3205306) · [10.1587/elex.15.20180532](https://doi.org/10.1587/elex.15.20180532) · [10.2184/lsj.51.10_629](https://doi.org/10.2184/lsj.51.10_629)|
|7|中国台湾 · NYCU 阳明交通大学|41.47|3|[10.1021/acsphotonics.5c01382](https://doi.org/10.1021/acsphotonics.5c01382) · [10.3390/s23062965](https://doi.org/10.3390/s23062965) · [10.3390/photonics10070759](https://doi.org/10.3390/photonics10070759)|
|8|NTU 南洋理工大学 (新)|39.44|2|[10.1364/prj.514999](https://doi.org/10.1364/prj.514999) · [10.1109/jphot.2022.3170366](https://doi.org/10.1109/jphot.2022.3170366)|

### 23 电子化学品与半导体材料

光刻胶与半导体材料分组核验，化工和纳米材料宽口径不作基础分。

计分：按本领域专题样本计分；专题检索 photoresist / semiconductor materials，可识别署名 298/489 篇；基础样本权重 0%。复核专题或期刊文献共 240 篇；选刊 Chemistry of Materials。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tohoku University 东北大学 (日)|64.81|10|[10.1541/ieejsmas.143.204](https://doi.org/10.1541/ieejsmas.143.204) · [10.1149/1.1838127](https://doi.org/10.1149/1.1838127) · [10.1541/ieejsmas.122.235](https://doi.org/10.1541/ieejsmas.122.235)|
|2|DUT 大连理工大学 (中)|62.61|4|[10.31635/ccschem.023.202303616](https://doi.org/10.31635/ccschem.023.202303616) · [10.1002/smo.20240043](https://doi.org/10.1002/smo.20240043) · [10.31635/ccschem.024.202303616](https://doi.org/10.31635/ccschem.024.202303616)|
|3|SNU 首尔国立大学 (韩)|55.59|3|[10.1021/acsami.4c05958](https://doi.org/10.1021/acsami.4c05958) · [10.1063/1.4989912](https://doi.org/10.1063/1.4989912) · [10.1002/bkcs.11576](https://doi.org/10.1002/bkcs.11576)|
|4|KU Leuven 鲁汶大学 (比)|55.15|5|[10.3390/polym11121923](https://doi.org/10.3390/polym11121923) · [10.1039/d1cp00065a](https://doi.org/10.1039/d1cp00065a) · [10.1021/acsami.5c09589](https://doi.org/10.1021/acsami.5c09589)|
|5|Université Grenoble Alpes 格勒诺布尔阿尔卑斯大学 (法)|53.75|2|[10.1155/2017/8548041](https://doi.org/10.1155/2017/8548041) · [10.1063/1.4865799](https://doi.org/10.1063/1.4865799)|
|6|Zhejiang University 浙江大学 (中)|46.84|2|[10.1021/acsami.2c08063](https://doi.org/10.1021/acsami.2c08063) · [10.1002/adom.201970028](https://doi.org/10.1002/adom.201970028)|
|7|UvA 阿姆斯特丹大学 (荷)|44.92|2|[10.2494/photopolymer.33.145](https://doi.org/10.2494/photopolymer.33.145) · [10.1021/acs.jpcc.5c06405](https://doi.org/10.1021/acs.jpcc.5c06405)|
|8|Peking University 北京大学 (中)|42.77|2|[10.1002/sdtp.17911](https://doi.org/10.1002/sdtp.17911) · [10.1002/sdtp.18668](https://doi.org/10.1002/sdtp.18668)|

### 24 射频微波与雷达工程

射频电路与雷达信号处理分别取样。机构基础分改用 2016 年以前的本领域高引用论文题名检索，另外计入 2016–2025 年专题产出和引用。两个时期的检索分开进行。

计分：OpenAlex 1980-2015 领域题名基线（n=636，作者机构分组）；实际主题式 "radar signal processing" OR "phased array radar" OR "microwave circuit" OR "radio frequency circuit" OR "synthetic aperture radar"；专题检索 radio frequency circuits / radar signal processing，可识别署名 87/133 篇；基础样本权重 50%。复核专题或期刊文献共 213 篇；选刊 Microwave Theory and Techniques。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Xidian University 西安电子科技大学 (中)|59.09|8|[10.1109/tmtt.2023.3253567](https://doi.org/10.1109/tmtt.2023.3253567) · [10.1109/tmtt.2023.3308390](https://doi.org/10.1109/tmtt.2023.3308390) · [10.1109/tmtt.2023.3259526](https://doi.org/10.1109/tmtt.2023.3259526)|
|2|NUDT 国防科技大学 (中)|41.88|2|[10.1109/tmtt.2023.3337646](https://doi.org/10.1109/tmtt.2023.3337646) · [10.1109/tmtt.2023.3305056](https://doi.org/10.1109/tmtt.2023.3305056)|
|3|NJUST 南京理工大学 (中)|41.15|4|[10.1109/tmtt.2023.3305187](https://doi.org/10.1109/tmtt.2023.3305187) · [10.1109/tmtt.2023.3330898](https://doi.org/10.1109/tmtt.2023.3330898) · [10.1109/tmtt.2022.3181129](https://doi.org/10.1109/tmtt.2022.3181129)|
|4|BIT 北京理工大学 (中)|33.78|2|[10.1109/tmtt.2022.3162867](https://doi.org/10.1109/tmtt.2022.3162867) · [10.1109/tmtt.2023.3275177](https://doi.org/10.1109/tmtt.2023.3275177)|
|5|UESTC 电子科技大学 (中)|30.14|16|[10.1109/tmtt.2021.3123615](https://doi.org/10.1109/tmtt.2021.3123615) · [10.1109/tmtt.2016.2544306](https://doi.org/10.1109/tmtt.2016.2544306) · [10.1109/tmtt.2021.3124254](https://doi.org/10.1109/tmtt.2021.3124254)|
|6|Waterloo 滑铁卢大学 (加)|23.57|3|[10.1109/tmtt.2022.3183130](https://doi.org/10.1109/tmtt.2022.3183130) · [10.1109/tmtt.2023.3267390](https://doi.org/10.1109/tmtt.2023.3267390) · [10.1109/tmtt.2022.3168312](https://doi.org/10.1109/tmtt.2022.3168312)|
|7|NUAA 南京航空航天大学 (中)|22.42|2|[10.1109/tmtt.2025.3532810](https://doi.org/10.1109/tmtt.2025.3532810) · [10.1109/tmtt.2025.3532330](https://doi.org/10.1109/tmtt.2025.3532330)|
|8|HIT 哈尔滨工业大学 (中)|21.28|4|[10.1109/tmtt.2024.3522571](https://doi.org/10.1109/tmtt.2024.3522571) · [10.1109/tmtt.2024.3400272](https://doi.org/10.1109/tmtt.2024.3400272) · [10.1109/tmtt.2022.3193696](https://doi.org/10.1109/tmtt.2022.3193696)|

### 25 工业机器人与具身智能

工业机器人和具身智能专题与机器人会议成果互补，研究量不代表装机量。

计分：CSRankings 2016–2026 缓存，按作者折算篇数之和；会议类别 icra, iros, rss；专题检索 industrial robots / embodied intelligence，可识别署名 183/322 篇；基础样本权重 50%。复核专题或期刊文献共 154 篇；选刊 Robotics。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|CMU 卡内基梅隆大学 (美)|64.10|2|[10.1109/mra.2024.3487326](https://doi.org/10.1109/mra.2024.3487326) · [10.1002/adfm.70818](https://doi.org/10.1002/adfm.70818)|
|2|Tsinghua 清华大学 (中)|49.27|2|[10.1080/14765284.2025.2499393](https://doi.org/10.1080/14765284.2025.2499393) · [10.1109/tim.2024.3403183](https://doi.org/10.1109/tim.2024.3403183)|
|3|UC Berkeley 加州大学伯克利分校 (美)|47.91|2|[10.1115/1.4027853](https://doi.org/10.1115/1.4027853) · [10.1115/1.4037265](https://doi.org/10.1115/1.4037265)|
|4|HUST 华中科技大学 (中)|42.69|2|[10.3390/fractalfract7020167](https://doi.org/10.3390/fractalfract7020167) · [10.1109/tmech.2023.3267980](https://doi.org/10.1109/tmech.2023.3267980)|
|5|Georgia Tech 佐治亚理工学院 (美)|39.94|2|[10.1063/5.0205415](https://doi.org/10.1063/5.0205415) · [10.1109/tim.2025.3540131](https://doi.org/10.1109/tim.2025.3540131)|
|6|SJTU 上海交通大学 (中)|31.87|6|[10.1109/tase.2024.3378383](https://doi.org/10.1109/tase.2024.3378383) · [10.1109/tro.2021.3127391](https://doi.org/10.1109/tro.2021.3127391) · [10.1063/1.5118000](https://doi.org/10.1063/1.5118000)|
|7|HIT 哈尔滨工业大学 (中)|29.16|2|[10.3390/act14080403](https://doi.org/10.3390/act14080403) · [10.1108/ir-02-2025-0052](https://doi.org/10.1108/ir-02-2025-0052)|
|8|Beihang 北京航空航天大学 (中)|28.92|2|[10.3390/app112210988](https://doi.org/10.3390/app112210988) · [10.3390/electronics12173718](https://doi.org/10.3390/electronics12173718)|

### 26 高端数控机床与精密加工

数控机床与精密加工独立取样，机床专业期刊补核，不再与工业自动化共榜。

计分：按本领域专题样本计分；专题检索 machine tool / precision machining，可识别署名 221/414 篇；基础样本权重 0%。复核专题或期刊文献共 281 篇；选刊 Machine Tools and Manufacture。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Jilin University 吉林大学 (中)|83.75|2|[10.1177/0954405416673109](https://doi.org/10.1177/0954405416673109) · [10.3390/app11031249](https://doi.org/10.3390/app11031249)|
|2|HIT 哈尔滨工业大学 (中)|67.62|26|[10.4028/www.scientific.net/amr.188.499](https://doi.org/10.4028/www.scientific.net/amr.188.499) · [10.4028/www.scientific.net/msf.800-801.798](https://doi.org/10.4028/www.scientific.net/msf.800-801.798) · [10.4028/www.scientific.net/amm.63-64.226](https://doi.org/10.4028/www.scientific.net/amm.63-64.226)|
|3|Tianjin University 天津大学 (中)|60.33|5|[10.1177/0954405415619871](https://doi.org/10.1177/0954405415619871) · [10.1177/1063293x20963313](https://doi.org/10.1177/1063293x20963313) · [10.1177/1687814017734475](https://doi.org/10.1177/1687814017734475)|
|4|CQU 重庆大学 (中)|53.50|6|[10.1049/icp.2022.3242](https://doi.org/10.1049/icp.2022.3242) · [10.3390/cosmetics7030067](https://doi.org/10.3390/cosmetics7030067) · [10.1109/tase.2023.3277835](https://doi.org/10.1109/tase.2023.3277835)|
|5|PolyU 香港理工大学 (中)|49.07|2|[10.1243/09544054jem614](https://doi.org/10.1243/09544054jem614) · [10.1177/0954408914544203](https://doi.org/10.1177/0954408914544203)|
|6|NWPU 西北工业大学 (中)|47.05|2|[10.1049/ell2.70100](https://doi.org/10.1049/ell2.70100) · [10.3390/mi16101169](https://doi.org/10.3390/mi16101169)|
|7|Kyoto University 京都大学 (日)|45.76|3|[10.1299/jsmelem.2017.9.006](https://doi.org/10.1299/jsmelem.2017.9.006) · [10.1299/jsmekansai.2021.96.3203](https://doi.org/10.1299/jsmekansai.2021.96.3203) · [10.1299/jsmekansai.2019.94.p052](https://doi.org/10.1299/jsmekansai.2019.94.p052)|
|8|GDUT 广东工业大学 (中)|44.09|2|[10.4028/www.scientific.net/amm.271-272.617](https://doi.org/10.4028/www.scientific.net/amm.271-272.617) · [10.4028/www.scientific.net/amr.542-543.245](https://doi.org/10.4028/www.scientific.net/amr.542-543.245)|

### 27 工业自动化与智能控制

工业自动化与过程控制分别检索；自动化理论期刊之外仍需明确应用语境。

计分：按本领域专题样本计分；专题检索 industrial automation / industrial process control / manufacturing automation / industrial control systems / programmable logic controller / industrial cyber physical systems，可识别署名 356/733 篇；基础样本权重 0%。复核专题或期刊文献共 201 篇；选刊 Automation Science and Engineering。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Cardiff 卡迪夫大学 (英)|87.61|4|[10.1016/j.jisa.2020.102717](https://doi.org/10.1016/j.jisa.2020.102717) · [10.1016/j.ijcip.2025.100762](https://doi.org/10.1016/j.ijcip.2025.100762) · [10.1016/j.cose.2025.104421](https://doi.org/10.1016/j.cose.2025.104421)|
|2|HIT 哈尔滨工业大学 (中)|77.39|13|[10.1109/jproc.2015.2497161](https://doi.org/10.1109/jproc.2015.2497161) · [10.1109/access.2018.2866403](https://doi.org/10.1109/access.2018.2866403) · [10.1016/j.eswa.2022.117671](https://doi.org/10.1016/j.eswa.2022.117671)|
|3|SJTU 上海交通大学 (中)|69.87|12|[10.1109/ticps.2024.3506872](https://doi.org/10.1109/ticps.2024.3506872) · [10.1109/tsipn.2023.3239695](https://doi.org/10.1109/tsipn.2023.3239695) · [10.1109/tetc.2014.2386615](https://doi.org/10.1109/tetc.2014.2386615)|
|4|SEU 东南大学 (中)|68.57|8|[10.26689/jard.v1i3.187](https://doi.org/10.26689/jard.v1i3.187) · [10.1109/tii.2025.3609080](https://doi.org/10.1109/tii.2025.3609080) · [10.3390/app13020731](https://doi.org/10.3390/app13020731)|
|5|Zhejiang University 浙江大学 (中)|68.43|18|[10.1049/gtd2.12785](https://doi.org/10.1049/gtd2.12785) · [10.1109/ticps.2024.3501275](https://doi.org/10.1109/ticps.2024.3501275) · [10.1109/jiot.2019.2931349](https://doi.org/10.1109/jiot.2019.2931349)|
|6|Northeastern University 东北大学 (中)|61.74|9|[10.1109/tie.2022.3186379](https://doi.org/10.1109/tie.2022.3186379) · [10.1360/ssi-2025-0108](https://doi.org/10.1360/ssi-2025-0108) · [10.1016/j.compind.2022.103748](https://doi.org/10.1016/j.compind.2022.103748)|
|7|SUTD 新加坡科技设计大学 (新)|56.88|9|[10.46586/tosc.v2021.i3.170-217](https://doi.org/10.46586/tosc.v2021.i3.170-217) · [10.1016/j.ijcip.2022.100516](https://doi.org/10.1016/j.ijcip.2022.100516) · [10.1016/j.cose.2020.101935](https://doi.org/10.1016/j.cose.2020.101935)|
|8|KSU 沙特国王大学 (沙)|53.97|5|[10.1109/jiot.2024.3390691](https://doi.org/10.1109/jiot.2024.3390691) · [10.1109/jsyst.2023.3347523](https://doi.org/10.1109/jsyst.2023.3347523) · [10.1016/j.asoc.2018.06.017](https://doi.org/10.1016/j.asoc.2018.06.017)|

### 28 增材制造与 3D 打印

增材制造和 3D 打印是近义查询，重复 DOI 只计一次。

计分：OpenAlex 1950–2024 · additive-mfg (T1(Elite+Top10%+>50), n=1129)；专题检索 additive manufacturing / 3D printing，可识别署名 271/495 篇；基础样本权重 50%。复核专题或期刊文献共 589 篇；选刊 Additive Manufacturing。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NTU 南洋理工大学 (新)|86.78|21|[10.1002/adfm.202003062](https://doi.org/10.1002/adfm.202003062) · [10.1002/admt.201800271](https://doi.org/10.1002/admt.201800271) · [10.1080/10408436.2018.1549977](https://doi.org/10.1080/10408436.2018.1549977)|
|2|LLNL 劳伦斯利弗莫尔实验室 (美)|72.43|5|[10.1126/sciadv.aao5496](https://doi.org/10.1126/sciadv.aao5496) · [10.1126/science.abm6459](https://doi.org/10.1126/science.abm6459) · [10.1039/d1py01723c](https://doi.org/10.1039/d1py01723c)|
|3|ORNL 橡树岭国家实验室 (美)|63.85|5|[10.1080/09506608.2021.1951580](https://doi.org/10.1080/09506608.2021.1951580) · [10.1002/adem.202570034](https://doi.org/10.1002/adem.202570034) · [10.1111/jace.16888](https://doi.org/10.1111/jace.16888)|
|4|Penn State 宾夕法尼亚州立大学 (美)|62.49|5|[10.1080/09506608.2019.1709354](https://doi.org/10.1080/09506608.2019.1709354) · [10.1002/smll.202402356](https://doi.org/10.1002/smll.202402356) · [10.1115/1.4037250](https://doi.org/10.1115/1.4037250)|
|5|HUST 华中科技大学 (中)|46.79|2|[10.1002/adma.201903855](https://doi.org/10.1002/adma.201903855) · [10.1002/adma.202570141](https://doi.org/10.1002/adma.202570141)|
|6|ETH 苏黎世联邦理工 (瑞士)|44.59|9|[10.1002/adma.201604211](https://doi.org/10.1002/adma.201604211) · [10.1002/smll.201905421](https://doi.org/10.1002/smll.201905421) · [10.1115/1.4044106](https://doi.org/10.1115/1.4044106)|
|7|NUS 新加坡国立大学 (新)|43.80|5|[10.1080/17452759.2022.2028343](https://doi.org/10.1080/17452759.2022.2028343) · [10.1021/acsenergylett.1c02553](https://doi.org/10.1021/acsenergylett.1c02553) · [10.1002/jbm.b.33961](https://doi.org/10.1002/jbm.b.33961)|
|8|KU Leuven 鲁汶大学 (比)|41.67|2|[10.1111/jiec.12629](https://doi.org/10.1111/jiec.12629) · [10.1039/c7cs00631d](https://doi.org/10.1039/c7cs00631d)|

### 29 航空发动机与燃气轮机

使用涡轮机械和燃气轮机专业刊物分期作为基础分，另核专题论文；火箭推进与一般热工不能替代航发。

计分：两本 ASME 专刊 1986–2025 高被引样本，各刊与三个时段等权，合作机构分摊；0889-504X 1986–2004: 299/500；0889-504X 2005–2015: 354/500；0889-504X 2016–2025: 376/500；0742-4795 1986–2004: 64/152；0742-4795 2005–2015: 77/132；0742-4795 2016–2025: 90/135；专题检索 gas turbine / aero engine，可识别署名 254/493 篇；基础样本权重 50%。复核专题或期刊文献共 539 篇；选刊 Turbomachinery。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Cambridge 剑桥大学 (英)|62.56|10|[10.2514/1.b36842](https://doi.org/10.2514/1.b36842) · [10.2514/1.j050105](https://doi.org/10.2514/1.j050105) · [10.2514/2.6192](https://doi.org/10.2514/2.6192)|
|2|Cranfield University 克兰菲尔德大学 (英)|42.88|13|[10.1115/1.4035332](https://doi.org/10.1115/1.4035332) · [10.1177/0957650920906273](https://doi.org/10.1177/0957650920906273) · [10.1177/0957650920932083](https://doi.org/10.1177/0957650920932083)|
|3|NUAA 南京航空航天大学 (中)|42.45|27|[10.1177/09576509211046488](https://doi.org/10.1177/09576509211046488) · [10.3390/en15155444](https://doi.org/10.3390/en15155444) · [10.1177/0020294019877514](https://doi.org/10.1177/0020294019877514)|
|4|NASA 格伦研究中心 (美)|38.82|6|[10.3390/aerospace6080087](https://doi.org/10.3390/aerospace6080087) · [10.2514/1.36777](https://doi.org/10.2514/1.36777) · [10.1115/1.4065886](https://doi.org/10.1115/1.4065886)|
|5|MIT 麻省理工学院 (美)|37.52|10|[10.1243/0954407971526272](https://doi.org/10.1243/0954407971526272) · [10.1115/1.2819633](https://doi.org/10.1115/1.2819633) · [10.1029/2000gl011447](https://doi.org/10.1029/2000gl011447)|
|6|Imperial 帝国理工学院 (英)|31.70|2|[10.22261/jgpps.s3ktgk](https://doi.org/10.22261/jgpps.s3ktgk) · [10.2514/1.j058312](https://doi.org/10.2514/1.j058312)|
|7|Beihang 北京航空航天大学 (中)|30.15|21|[10.3390/sym14050851](https://doi.org/10.3390/sym14050851) · [10.1115/1.4062561](https://doi.org/10.1115/1.4062561) · [10.3390/aerospace11070591](https://doi.org/10.3390/aerospace11070591)|
|8|Texas A&M 德州农工大学 (美)|28.51|12|[10.1115/1.4023826](https://doi.org/10.1115/1.4023826) · [10.1115/1.4031273](https://doi.org/10.1115/1.4031273) · [10.2514/1.19201](https://doi.org/10.2514/1.19201)|

### 30 机械工程与热力学装备

机械工程与热工覆盖面很宽，传热期刊的证据需对应本页专题。

计分：OpenAlex 1950–2024 · mechanical-thermal (T1(Elite+Top10%+>50), n=3898)；专题检索 thermal engineering / mechanical engineering，可识别署名 271/485 篇；基础样本权重 50%。复核专题或期刊文献共 431 篇；选刊 Heat and Mass Transfer。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Purdue 普渡大学 (美)|76.45|2|[10.1111/jfpe.70051](https://doi.org/10.1111/jfpe.70051) · [10.1039/d3ma00134b](https://doi.org/10.1039/d3ma00134b)|
|2|XJTU 西安交通大学 (中)|64.17|2|[10.1002/adma.202400911](https://doi.org/10.1002/adma.202400911) · [10.1039/d3ta04770a](https://doi.org/10.1039/d3ta04770a)|
|3|Zhejiang University 浙江大学 (中)|55.75|5|[10.1002/smll.202370186](https://doi.org/10.1002/smll.202370186) · [10.4028/www.scientific.net/amr.591-593.2199](https://doi.org/10.4028/www.scientific.net/amr.591-593.2199) · [10.4028/www.scientific.net/amr.591-593.2247](https://doi.org/10.4028/www.scientific.net/amr.591-593.2247)|
|4|Tsinghua 清华大学 (中)|52.60|7|[10.1021/jacs.1c08581](https://doi.org/10.1021/jacs.1c08581) · [10.1002/ange.202410881](https://doi.org/10.1002/ange.202410881) · [10.1002/admi.202270116](https://doi.org/10.1002/admi.202270116)|
|5|HUST 华中科技大学 (中)|47.02|2|[10.2989/16073614.2025.2459953](https://doi.org/10.2989/16073614.2025.2459953) · [10.1002/tee.22744](https://doi.org/10.1002/tee.22744)|
|6|SJTU 上海交通大学 (中)|46.33|5|[10.3390/nano15151148](https://doi.org/10.3390/nano15151148) · [10.1002/adem.202101678](https://doi.org/10.1002/adem.202101678) · [10.1039/d3ta03370h](https://doi.org/10.1039/d3ta03370h)|
|7|UTokyo 东京大学 (日)|46.25|9|[10.1299/jsmemecj.2016.k04100](https://doi.org/10.1299/jsmemecj.2016.k04100) · [10.1299/kikaib.76.764_642](https://doi.org/10.1299/kikaib.76.764_642) · [10.1299/kikaib.76.764_684](https://doi.org/10.1299/kikaib.76.764_684)|
|8|MIT 麻省理工学院 (美)|43.90|3|[10.1002/adma.202414031](https://doi.org/10.1002/adma.202414031) · [10.1002/adfm.201970245](https://doi.org/10.1002/adfm.201970245) · [10.1021/acsbiomaterials.8b01647](https://doi.org/10.1021/acsbiomaterials.8b01647)|

### 31 超级土木与现代基建

桥梁与结构工程作为土木研究切面，不等同于超级工程施工规模。

计分：OpenAlex 1950–2024 · civil-megastructures (T1(Elite+Top10%+>50), n=3706)；专题检索 structural engineering / bridge engineering，可识别署名 211/356 篇；基础样本权重 50%。复核专题或期刊文献共 257 篇；选刊 Engineering Structures。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|EPFL 洛桑联邦理工 (瑞士)|65.22|2|[10.1021/acsnano.4c17020](https://doi.org/10.1021/acsnano.4c17020) · [10.1002/aenm.201900284](https://doi.org/10.1002/aenm.201900284)|
|2|Tsinghua 清华大学 (中)|49.18|4|[10.1039/c6mh00027d](https://doi.org/10.1039/c6mh00027d) · [10.1021/acs.biomac.3c01021](https://doi.org/10.1021/acs.biomac.3c01021) · [10.1002/adma.202206994](https://doi.org/10.1002/adma.202206994)|
|3|Jilin University 吉林大学 (中)|42.62|2|[10.3390/biomimetics9040224](https://doi.org/10.3390/biomimetics9040224) · [10.1002/adom.202401732](https://doi.org/10.1002/adom.202401732)|
|4|ETH 苏黎世联邦理工 (瑞士)|39.43|2|[10.1126/science.abg9556](https://doi.org/10.1126/science.abg9556) · [10.2749/101686608784218798](https://doi.org/10.2749/101686608784218798)|
|5|PolyU 香港理工大学 (中)|31.59|2|[10.1039/c8ta02542h](https://doi.org/10.1039/c8ta02542h) · [10.1021/acsenergylett.5c00969](https://doi.org/10.1021/acsenergylett.5c00969)|
|6|Ghent University 根特大学 (比)|30.52|3|[10.3390/app11178009](https://doi.org/10.3390/app11178009) · [10.3390/jmse13091630](https://doi.org/10.3390/jmse13091630) · [10.3390/jcs8070265](https://doi.org/10.3390/jcs8070265)|
|7|SCUT 华南理工大学 (中)|27.69|5|[10.1021/accountsmr.0c00014](https://doi.org/10.1021/accountsmr.0c00014) · [10.1021/jacs.1c09575](https://doi.org/10.1021/jacs.1c09575) · [10.1039/c5sc04783h](https://doi.org/10.1039/c5sc04783h)|
|8|USTC 中国科学技术大学 (中)|26.67|3|[10.1021/acsnano.2c11339](https://doi.org/10.1021/acsnano.2c11339) · [10.3390/ma18225070](https://doi.org/10.3390/ma18225070) · [10.1002/adma.202206994](https://doi.org/10.1002/adma.202206994)|

### 32 现代采矿与深地资源

石油地质与硬岩采选不同。移除原混合基础分，采用采矿工程与选矿专题。

计分：按本领域专题样本计分；专题检索 mining engineering / mineral processing / froth flotation / ore processing / rock mass mining / mineral exploration，可识别署名 464/888 篇；基础样本权重 0%。复核专题或期刊文献共 361 篇；选刊 Minerals Engineering。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|CSU 中南大学 (中)|87.53|65|[10.3390/min16010041](https://doi.org/10.3390/min16010041) · [10.1016/j.cej.2022.137692](https://doi.org/10.1016/j.cej.2022.137692) · [10.1016/j.biortech.2018.12.106](https://doi.org/10.1016/j.biortech.2018.12.106)|
|2|CUMT 中国矿业大学 (中)|60.10|30|[10.1126/science.1224757](https://doi.org/10.1126/science.1224757) · [10.1016/j.mineng.2017.09.002](https://doi.org/10.1016/j.mineng.2017.09.002) · [10.1016/j.mineng.2022.107391](https://doi.org/10.1016/j.mineng.2022.107391)|
|3|HZDR 德累斯顿－罗森多夫亥姆霍兹中心 (德)|45.47|19|[10.3390/rs9010088](https://doi.org/10.3390/rs9010088) · [10.3390/rs11212500](https://doi.org/10.3390/rs11212500) · [10.1016/j.ijmst.2017.12.001](https://doi.org/10.1016/j.ijmst.2017.12.001)|
|4|McGill 麦吉尔大学 (加)|41.23|7|[10.1080/08827509508936954](https://doi.org/10.1080/08827509508936954) · [10.1016/j.mineng.2025.109534](https://doi.org/10.1016/j.mineng.2025.109534) · [10.1016/s0892-6875(00)00087-x](https://doi.org/10.1016/s0892-6875(00)00087-x)|
|5|Northeastern University 东北大学 (中)|39.98|25|[10.3390/microorganisms13112610](https://doi.org/10.3390/microorganisms13112610) · [10.1016/j.polymer.2018.12.023](https://doi.org/10.1016/j.polymer.2018.12.023) · [10.1016/j.powtec.2019.06.017](https://doi.org/10.1016/j.powtec.2019.06.017)|
|6|CUG Beijing 中国地质大学 (北京) (中)|38.65|27|[10.1111/1755-6724.14851](https://doi.org/10.1111/1755-6724.14851) · [10.1190/geo2019-0770.1](https://doi.org/10.1190/geo2019-0770.1) · [10.3390/min14121272](https://doi.org/10.3390/min14121272)|
|7|Jilin University 吉林大学 (中)|37.86|6|[10.3390/s25185774](https://doi.org/10.3390/s25185774) · [10.1016/j.colsurfa.2020.125337](https://doi.org/10.1016/j.colsurfa.2020.125337) · [10.1016/j.gexplo.2022.106958](https://doi.org/10.1016/j.gexplo.2022.106958)|
|8|KUST 昆明理工大学 (中)|37.60|4|[10.3390/min14030253](https://doi.org/10.3390/min14030253) · [10.4028/www.scientific.net/amm.525.765](https://doi.org/10.4028/www.scientific.net/amm.525.765) · [10.4028/www.scientific.net/amr.577.151](https://doi.org/10.4028/www.scientific.net/amr.577.151)|

### 33 航天发射与卫星互联网

运载火箭与卫星星座分别核验；企业发射次数不是院校论文指标。

计分：OpenAlex 1950–2024 · spaceflight (T2(GlobalTop1%+>50), n=489)；专题检索 launch vehicle / satellite constellation，可识别署名 248/398 篇；基础样本权重 50%。复核专题或期刊文献共 94 篇；选刊 Acta Astronautica。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|HIT 哈尔滨工业大学 (中)|86.10|5|[10.1155/2014/541627](https://doi.org/10.1155/2014/541627) · [10.4028/www.scientific.net/amr.625.84](https://doi.org/10.4028/www.scientific.net/amr.625.84) · [10.1002/oca.2546](https://doi.org/10.1002/oca.2546)|
|2|Beihang 北京航空航天大学 (中)|80.28|5|[10.1109/taes.2025.3569795](https://doi.org/10.1109/taes.2025.3569795) · [10.4028/www.scientific.net/amm.422.127](https://doi.org/10.4028/www.scientific.net/amm.422.127) · [10.4028/www.scientific.net/kem.467-469.962](https://doi.org/10.4028/www.scientific.net/kem.467-469.962)|
|3|JPL 喷气推进实验室 (美)|62.35|2|[10.3390/rs11182169](https://doi.org/10.3390/rs11182169) · [10.1175/bams-d-18-0337.1](https://doi.org/10.1175/bams-d-18-0337.1)|
|4|BIT 北京理工大学 (中)|59.55|2|[10.1109/taes.2025.3569795](https://doi.org/10.1109/taes.2025.3569795) · [10.1155/2016/6346742](https://doi.org/10.1155/2016/6346742)|
|5|Caltech 加州理工学院 (美)|44.79|2|[10.1175/bams-d-18-0337.1](https://doi.org/10.1175/bams-d-18-0337.1) · [10.2514/3.26808](https://doi.org/10.2514/3.26808)|
|6|NUDT 国防科技大学 (中)|35.71|3|[10.4028/www.scientific.net/amm.101-102.697](https://doi.org/10.4028/www.scientific.net/amm.101-102.697) · [10.3390/aerospace12030203](https://doi.org/10.3390/aerospace12030203) · [10.2322/tjsass.64.50](https://doi.org/10.2322/tjsass.64.50)|
|7|NUAA 南京航空航天大学 (中)|33.40|2|[10.4028/www.scientific.net/amm.668-669.406](https://doi.org/10.4028/www.scientific.net/amm.668-669.406) · [10.4028/www.scientific.net/amr.160-162.860](https://doi.org/10.4028/www.scientific.net/amr.160-162.860)|
|8|Michigan 密歇根大学 (美)|31.73|3|[10.1175/bams-d-18-0337.1](https://doi.org/10.1175/bams-d-18-0337.1) · [10.1089/space.2013.0027](https://doi.org/10.1089/space.2013.0027) · [10.2514/1.23843](https://doi.org/10.2514/1.23843)|

### 34 卫星导航与空间遥感

导航和遥感各有专题；单项遥感贡献不能单独证明卫星导航系统建设能力。

计分：OpenAlex 1950–2024 · gnss-remote-sensing (V5-T2(GlobalTop1%+>50), n=8249)；专题检索 satellite navigation / satellite remote sensing，可识别署名 302/490 篇；基础样本权重 50%。复核专题或期刊文献共 458 篇；选刊 Geoscience and Remote Sensing。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Wuhan University 武汉大学 (中)|75.27|22|[10.3390/s18113919](https://doi.org/10.3390/s18113919) · [10.3390/rs14143309](https://doi.org/10.3390/rs14143309) · [10.3390/rs14153552](https://doi.org/10.3390/rs14153552)|
|2|JPL 喷气推进实验室 (美)|64.01|6|[10.1175/bams-d-24-0050.1](https://doi.org/10.1175/bams-d-24-0050.1) · [10.5194/amt-18-1389-2025](https://doi.org/10.5194/amt-18-1389-2025) · [10.1029/2024wr038314](https://doi.org/10.1029/2024wr038314)|
|3|NASA 戈达德太空中心 (美)|62.08|4|[10.1175/bams-d-24-0050.1](https://doi.org/10.1175/bams-d-24-0050.1) · [10.1109/tgrs.2025.3584367](https://doi.org/10.1109/tgrs.2025.3584367) · [10.5194/amt-18-1389-2025](https://doi.org/10.5194/amt-18-1389-2025)|
|4|Caltech 加州理工学院 (美)|46.70|5|[10.1175/bams-d-24-0050.1](https://doi.org/10.1175/bams-d-24-0050.1) · [10.1029/2024wr038314](https://doi.org/10.1029/2024wr038314) · [10.1029/2022gl098987](https://doi.org/10.1029/2022gl098987)|
|5|NUDT 国防科技大学 (中)|40.04|13|[10.1002/sat.1382](https://doi.org/10.1002/sat.1382) · [10.1587/transcom.2015ebp3522](https://doi.org/10.1587/transcom.2015ebp3522) · [10.3390/rs14081801](https://doi.org/10.3390/rs14081801)|
|6|Maryland 马里兰大学 (美)|34.44|2|[10.1109/jstars.2022.3212647](https://doi.org/10.1109/jstars.2022.3212647) · [10.1002/2013gl057868](https://doi.org/10.1002/2013gl057868)|
|7|CU Boulder 科罗拉多大学博尔德 (美)|33.92|3|[10.3390/s23177648](https://doi.org/10.3390/s23177648) · [10.1029/2005jc003412](https://doi.org/10.1029/2005jc003412) · [10.2166/nh.2011.071](https://doi.org/10.2166/nh.2011.071)|
|8|CAS AIR 中科院空天信息院 (中)|31.62|10|[10.3390/electronics13061134](https://doi.org/10.3390/electronics13061134) · [10.3390/rs15051462](https://doi.org/10.3390/rs15051462) · [10.3390/electronics14081529](https://doi.org/10.3390/electronics14081529)|

### 35 大型民航客机与航空工程

飞机设计与气动研究覆盖航空工程而非航空发动机，通用航空期刊需核题名。

计分：OpenAlex 1950–2024 · aeronautics (T1(Elite+Top10%+>50), n=1846)；专题检索 aircraft design / aircraft aerodynamics，可识别署名 159/290 篇；基础样本权重 50%。复核专题或期刊文献共 265 篇；选刊 AIAA Journal。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NASA 兰利研究中心 (美)|75.15|6|[10.2514/1.c000228](https://doi.org/10.2514/1.c000228) · [10.3397/in_2023_0226](https://doi.org/10.3397/in_2023_0226) · [10.2514/1.c031511](https://doi.org/10.2514/1.c031511)|
|2|MIT 麻省理工学院 (美)|67.64|7|[10.2514/1.c033352](https://doi.org/10.2514/1.c033352) · [10.2514/1.j061411](https://doi.org/10.2514/1.j061411) · [10.2514/1.b38104](https://doi.org/10.2514/1.b38104)|
|3|Cambridge 剑桥大学 (英)|66.07|2|[10.2514/1.c032862](https://doi.org/10.2514/1.c032862) · [10.2514/1.c031283](https://doi.org/10.2514/1.c031283)|
|4|NASA 格伦研究中心 (美)|57.11|3|[10.2514/1.11113](https://doi.org/10.2514/1.11113) · [10.1145/353735.353739](https://doi.org/10.1145/353735.353739) · [10.2514/2.2556](https://doi.org/10.2514/2.2556)|
|5|Georgia Tech 佐治亚理工学院 (美)|55.81|6|[10.2514/1.c034661](https://doi.org/10.2514/1.c034661) · [10.2514/1.c000239](https://doi.org/10.2514/1.c000239) · [10.2514/1.20456](https://doi.org/10.2514/1.20456)|
|6|TU Delft 代尔夫特理工大学 (荷)|54.30|5|[10.2514/1.c035847](https://doi.org/10.2514/1.c035847) · [10.2514/1.c034009](https://doi.org/10.2514/1.c034009) · [10.1109/lra.2025.3563821](https://doi.org/10.1109/lra.2025.3563821)|
|7|Imperial 帝国理工学院 (英)|45.00|2|[10.1177/09544070221093182](https://doi.org/10.1177/09544070221093182) · [10.2514/1.c038291](https://doi.org/10.2514/1.c038291)|
|8|Southampton 南安普顿大学 (英)|41.62|5|[10.2514/1.c036559](https://doi.org/10.2514/1.c036559) · [10.1243/09544100jaero574](https://doi.org/10.1243/09544100jaero574) · [10.2514/1.c034466](https://doi.org/10.2514/1.c034466)|

### 36 无人机与低空飞行系统

无人机与城市空中交通独立建榜，不再用通用机器人研究替代。

计分：按本领域专题样本计分；专题检索 unmanned aerial vehicle / urban air mobility，可识别署名 236/465 篇；基础样本权重 0%。复核专题或期刊文献共 430 篇；选刊 Drones。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Georgia Tech 佐治亚理工学院 (美)|82.52|11|[10.2514/1.13987](https://doi.org/10.2514/1.13987) · [10.2514/1.4424](https://doi.org/10.2514/1.4424) · [10.2514/2.2993](https://doi.org/10.2514/2.2993)|
|2|NUAA 南京航空航天大学 (中)|72.95|5|[10.3390/aerospace9120829](https://doi.org/10.3390/aerospace9120829) · [10.3934/math.2023828](https://doi.org/10.3934/math.2023828) · [10.1002/dac.4789](https://doi.org/10.1002/dac.4789)|
|3|Beihang 北京航空航天大学 (中)|65.43|12|[10.1109/jas.2022.105410](https://doi.org/10.1109/jas.2022.105410) · [10.3390/aerospace10090779](https://doi.org/10.3390/aerospace10090779) · [10.1155/2021/9463606](https://doi.org/10.1155/2021/9463606)|
|4|NASA Ames 艾姆斯研究中心 (美)|65.37|5|[10.2514/1.4671](https://doi.org/10.2514/1.4671) · [10.2514/1.d0337](https://doi.org/10.2514/1.d0337) · [10.1115/1.4047468](https://doi.org/10.1115/1.4047468)|
|5|MIT 麻省理工学院 (美)|61.62|2|[10.2514/1.13162](https://doi.org/10.2514/1.13162) · [10.1177/0018720809347106](https://doi.org/10.1177/0018720809347106)|
|6|Tongji 同济大学 (中)|60.54|4|[10.1177/03611981211070549](https://doi.org/10.1177/03611981211070549) · [10.1002/dac.5334](https://doi.org/10.1002/dac.5334) · [10.3390/drones8070306](https://doi.org/10.3390/drones8070306)|
|7|Iowa State University 爱荷华州立大学 (美)|60.26|3|[10.2514/1.g002314](https://doi.org/10.2514/1.g002314) · [10.2514/1.36917](https://doi.org/10.2514/1.36917) · [10.1080/10298436.2025.2579646](https://doi.org/10.1080/10298436.2025.2579646)|
|8|Cranfield University 克兰菲尔德大学 (英)|59.83|4|[10.3390/aerospace11120980](https://doi.org/10.3390/aerospace11120980) · [10.3390/drones9090621](https://doi.org/10.3390/drones9090621) · [10.3390/drones9070508](https://doi.org/10.3390/drones9070508)|

### 37 新能源汽车与智能驾驶

电动汽车与自动驾驶分题核验，不以机动车销量排院校。

计分：OpenAlex 1950–2024 · ev-autonomous (T1(Elite+Top10%+>50), n=386)；专题检索 electric vehicles / autonomous driving，可识别署名 240/493 篇；基础样本权重 50%。复核专题或期刊文献共 589 篇；选刊 Vehicular Technology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tsinghua 清华大学 (中)|93.20|32|[10.1093/pnasnexus/pgad123](https://doi.org/10.1093/pnasnexus/pgad123) · [10.1109/tie.2025.3563719](https://doi.org/10.1109/tie.2025.3563719) · [10.1109/tiv.2022.3223131](https://doi.org/10.1109/tiv.2022.3223131)|
|2|Tongji 同济大学 (中)|49.69|9|[10.1155/2018/7284026](https://doi.org/10.1155/2018/7284026) · [10.3390/s21113931](https://doi.org/10.3390/s21113931) · [10.1109/tiv.2022.3167103](https://doi.org/10.1109/tiv.2022.3167103)|
|3|UCSD 加州大学圣迭戈 (美)|36.57|6|[10.1109/tcns.2016.2590259](https://doi.org/10.1109/tcns.2016.2590259) · [10.1109/tvt.2024.3508671](https://doi.org/10.1109/tvt.2024.3508671) · [10.1109/tvt.2023.3284757](https://doi.org/10.1109/tvt.2023.3284757)|
|4|Michigan 密歇根大学 (美)|36.52|3|[10.1111/jiec.13263](https://doi.org/10.1111/jiec.13263) · [10.1109/tie.2025.3563719](https://doi.org/10.1109/tie.2025.3563719) · [10.1177/03611981211035756](https://doi.org/10.1177/03611981211035756)|
|5|BIT 北京理工大学 (中)|36.21|11|[10.3390/en13133352](https://doi.org/10.3390/en13133352) · [10.1177/1687814017749665](https://doi.org/10.1177/1687814017749665) · [10.3390/machines11030347](https://doi.org/10.3390/machines11030347)|
|6|Waterloo 滑铁卢大学 (加)|34.54|9|[10.1002/cey2.29](https://doi.org/10.1002/cey2.29) · [10.1109/mie.2019.2913015](https://doi.org/10.1109/mie.2019.2913015) · [10.1080/00423114.2018.1552004](https://doi.org/10.1080/00423114.2018.1552004)|
|7|Chalmers 查尔姆斯理工大学 (瑞典)|32.16|3|[10.3390/act11120356](https://doi.org/10.3390/act11120356) · [10.1177/03611981251375006](https://doi.org/10.1177/03611981251375006) · [10.1109/tvt.2023.3240279](https://doi.org/10.1109/tvt.2023.3240279)|
|8|TUM 慕尼黑工业大学 (德)|32.03|7|[10.3390/wevj12010021](https://doi.org/10.3390/wevj12010021) · [10.3390/en13215812](https://doi.org/10.3390/en13215812) · [10.3390/wevj16020061](https://doi.org/10.3390/wevj16020061)|

### 38 高速铁路与轨道交通

高速铁路独立检索，车辆动力学论文需要命中高速铁路或高速列车词。

计分：按本领域专题样本计分；专题检索 high speed rail / high speed train，可识别署名 349/455 篇；基础样本权重 0%。复核专题或期刊文献共 478 篇；选刊 Vehicle System Dynamics。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|BJTU 北京交通大学 (中)|82.20|66|[10.3390/sym11040514](https://doi.org/10.3390/sym11040514) · [10.3390/su11072011](https://doi.org/10.3390/su11072011) · [10.3390/systems13050380](https://doi.org/10.3390/systems13050380)|
|2|SWJTU 西南交通大学 (中)|77.40|102|[10.1080/00423114.2024.2342533](https://doi.org/10.1080/00423114.2024.2342533) · [10.1080/00423114.2024.2305296](https://doi.org/10.1080/00423114.2024.2305296) · [10.1177/09544097241262395](https://doi.org/10.1177/09544097241262395)|
|3|CSU 中南大学 (中)|36.50|32|[10.1080/00423114.2021.1942507](https://doi.org/10.1080/00423114.2021.1942507) · [10.1080/10168664.2018.1456892](https://doi.org/10.1080/10168664.2018.1456892) · [10.1177/1687814016687196](https://doi.org/10.1177/1687814016687196)|
|4|CARS 中国铁道科学研究院 (中)|33.85|24|[10.3390/su14095718](https://doi.org/10.3390/su14095718) · [10.1061/jtepbs.0000678](https://doi.org/10.1061/jtepbs.0000678) · [10.1109/tim.2025.3645942](https://doi.org/10.1109/tim.2025.3645942)|
|5|Southampton 南安普顿大学 (英)|28.53|5|[10.1386/ac_00032_1](https://doi.org/10.1386/ac_00032_1) · [10.1121/10.0001566](https://doi.org/10.1121/10.0001566) · [10.3141/2597-12](https://doi.org/10.3141/2597-12)|
|6|CQU 重庆大学 (中)|28.24|9|[10.1177/03611981251384961](https://doi.org/10.1177/03611981251384961) · [10.1080/1331677x.2021.1974920](https://doi.org/10.1080/1331677x.2021.1974920) · [10.3390/ijerph17155307](https://doi.org/10.3390/ijerph17155307)|
|7|Zhejiang University 浙江大学 (中)|28.23|3|[10.1177/0361198119846475](https://doi.org/10.1177/0361198119846475) · [10.1177/1420326x241268085](https://doi.org/10.1177/1420326x241268085) · [10.1177/1461348417747178](https://doi.org/10.1177/1461348417747178)|
|8|University of Birmingham 伯明翰大学 (英)|27.78|5|[10.1177/0954409717734090](https://doi.org/10.1177/0954409717734090) · [10.1109/tits.2023.3317786](https://doi.org/10.1109/tits.2023.3317786) · [10.1177/0954409719868050](https://doi.org/10.1177/0954409719868050)|

### 39 现代造船与海洋工程

船舶水动力、船体阻力与海工结构分别取样，一般海洋科学不能直接替代。

计分：OpenAlex 2016–2025 · shipbuilding-marine (top1%, n=669)；专题检索 naval architecture / ship hydrodynamics / ship resistance / offshore structures / ship design / marine hydrodynamics / ship structural design / ship propulsion，可识别署名 427/740 篇；基础样本权重 50%。复核专题或期刊文献共 213 篇；选刊 Marine Structures。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Strathclyde 斯特拉斯克莱德大学 (英)|75.41|3|[10.3390/wind4020009](https://doi.org/10.3390/wind4020009) · [10.5957/jspd.2010.26.3.219](https://doi.org/10.5957/jspd.2010.26.3.219) · [10.5957/jsr.2010.54.2.120](https://doi.org/10.5957/jsr.2010.54.2.120)|
|2|DUT 大连理工大学 (中)|71.90|3|[10.3390/en18102573](https://doi.org/10.3390/en18102573) · [10.51400/2709-6998.1946](https://doi.org/10.51400/2709-6998.1946) · [10.4028/www.scientific.net/amr.314-316.2140](https://doi.org/10.4028/www.scientific.net/amr.314-316.2140)|
|3|SJTU 上海交通大学 (中)|68.72|33|[10.1002/qre.3518](https://doi.org/10.1002/qre.3518) · [10.1080/17445302.2025.2483315](https://doi.org/10.1080/17445302.2025.2483315) · [10.1115/1.2827060](https://doi.org/10.1115/1.2827060)|
|4|NTNU 挪威科技大学 (挪)|59.49|8|[10.1115/1.4035475](https://doi.org/10.1115/1.4035475) · [10.1515/eng-2022-0419](https://doi.org/10.1515/eng-2022-0419) · [10.1080/09377255.2018.1473236](https://doi.org/10.1080/09377255.2018.1473236)|
|5|WUT 武汉理工大学 (中)|54.96|29|[10.5957/jspd.04240011](https://doi.org/10.5957/jspd.04240011) · [10.3390/jmse11071274](https://doi.org/10.3390/jmse11071274) · [10.1109/jiot.2025.3587668](https://doi.org/10.1109/jiot.2025.3587668)|
|6|DMU 大连海事大学 (中)|53.16|11|[10.1287/trsc.2017.0808](https://doi.org/10.1287/trsc.2017.0808) · [10.1016/j.isatra.2014.08.008](https://doi.org/10.1016/j.isatra.2014.08.008) · [10.1016/j.oceaneng.2023.115656](https://doi.org/10.1016/j.oceaneng.2023.115656)|
|7|HEU 哈尔滨工程大学 (中)|53.13|11|[10.3390/machines10110998](https://doi.org/10.3390/machines10110998) · [10.3390/jmse11091723](https://doi.org/10.3390/jmse11091723) · [10.1080/17445302.2025.2481513](https://doi.org/10.1080/17445302.2025.2481513)|
|8|SMU 上海海事大学 (中)|48.43|7|[10.1049/icp.2024.0213](https://doi.org/10.1049/icp.2024.0213) · [10.5988/jime.39.913](https://doi.org/10.5988/jime.39.913) · [10.1016/j.oceaneng.2023.114415](https://doi.org/10.1016/j.oceaneng.2023.114415)|

### 40 深海探测与海洋科学

深海探索与环流分别取样；斯克里普斯海洋所与加州大学圣迭戈不重复占席。

计分：OpenAlex 1950–2024 · oceanography (T1(Elite+Top10%+>50), n=2700)；专题检索 deep sea exploration / ocean circulation，可识别署名 214/262 篇；基础样本权重 50%。复核专题或期刊文献共 147 篇；选刊 Deep Sea Research。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|WHOI 伍兹霍尔海洋所 (美)|90.90|4|[10.1121/10.0015139](https://doi.org/10.1121/10.0015139) · [10.1175/jpo-d-15-0207.1](https://doi.org/10.1175/jpo-d-15-0207.1) · [10.1093/icesjms/fsz079](https://doi.org/10.1093/icesjms/fsz079)|
|2|UW 华盛顿大学 (美)|69.51|6|[10.1175/jpo-d-15-0074.1](https://doi.org/10.1175/jpo-d-15-0074.1) · [10.1029/2022ms003370](https://doi.org/10.1029/2022ms003370) · [10.1029/2020ms002172](https://doi.org/10.1029/2020ms002172)|
|3|MIT 麻省理工学院 (美)|60.12|2|[10.1029/2020gl089137](https://doi.org/10.1029/2020gl089137) · [10.1175/jpo-d-15-0207.1](https://doi.org/10.1175/jpo-d-15-0207.1)|
|4|UCSD 加州大学圣迭戈 (美)|52.88|3|[10.1175/jpo-d-15-0074.1](https://doi.org/10.1175/jpo-d-15-0074.1) · [10.1029/2020gl089137](https://doi.org/10.1029/2020gl089137) · [10.1175/jcli-d-17-0761.1](https://doi.org/10.1175/jcli-d-17-0761.1)|
|5|Columbia 哥伦比亚大学 (美)|48.71|6|[10.1029/2023jc020738](https://doi.org/10.1029/2023jc020738) · [10.1002/2016jc012509](https://doi.org/10.1002/2016jc012509) · [10.1029/2018gl080187](https://doi.org/10.1029/2018gl080187)|
|6|Oregon State 俄勒冈州立大学 (美)|47.55|4|[10.1002/2015jc010860](https://doi.org/10.1002/2015jc010860) · [10.1002/joc.6080](https://doi.org/10.1002/joc.6080) · [10.1029/2019jc015724](https://doi.org/10.1029/2019jc015724)|
|7|University of Miami 迈阿密大学 (美)|36.17|4|[10.1029/2018gl078420](https://doi.org/10.1029/2018gl078420) · [10.1029/2020gl089908](https://doi.org/10.1029/2020gl089908) · [10.1175/jcli-d-20-0167.1](https://doi.org/10.1175/jcli-d-20-0167.1)|
|8|UH Mānoa 夏威夷大学马诺阿 (美)|34.97|2|[10.1029/2021jc018213](https://doi.org/10.1029/2021jc018213) · [10.1175/jpo-d-14-0171.1](https://doi.org/10.1175/jpo-d-14-0171.1)|

### 41 油气勘探与深水开采

石油工程与海洋钻井核验；石油大学名称相近，保留校区与主体差别。

计分：OpenAlex 2016–2025 · oil-gas (elite-journals-top10%, n=2446)；专题检索 petroleum engineering / offshore drilling / reservoir engineering / petroleum reservoir / offshore oil / drilling fluid，可识别署名 408/752 篇；基础样本权重 50%。复核专题或期刊文献共 686 篇；选刊 Petroleum Science and Engineering。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|CUP Beijing 中国石油大学 (北京) (中)|83.12|29|[10.1021/acs.energyfuels.7b02897](https://doi.org/10.1021/acs.energyfuels.7b02897) · [10.3390/pr12010216](https://doi.org/10.3390/pr12010216) · [10.3390/en11092428](https://doi.org/10.3390/en11092428)|
|2|CUP East China 中国石油大学 (华东) (中)|73.43|85|[10.3390/gels8060352](https://doi.org/10.3390/gels8060352) · [10.3390/ma18091920](https://doi.org/10.3390/ma18091920) · [10.3390/en17225552](https://doi.org/10.3390/en17225552)|
|3|SWPU 西南石油大学 (中)|46.51|62|[10.1021/acs.energyfuels.0c03256](https://doi.org/10.1021/acs.energyfuels.0c03256) · [10.1021/acs.energyfuels.4c04426](https://doi.org/10.1021/acs.energyfuels.4c04426) · [10.1080/12269328.2025.2566835](https://doi.org/10.1080/12269328.2025.2566835)|
|4|UT Austin 德州大学奥斯汀 (美)|43.17|14|[10.1111/sed.12300](https://doi.org/10.1111/sed.12300) · [10.1021/acsenvironau.2c00041](https://doi.org/10.1021/acsenvironau.2c00041) · [10.1080/17445302.2012.741808](https://doi.org/10.1080/17445302.2012.741808)|
|5|CUG 中国地质大学 (中)|39.12|46|[10.1306/07251614105](https://doi.org/10.1306/07251614105) · [10.3390/en11010042](https://doi.org/10.3390/en11010042) · [10.1111/1755-6724.13386](https://doi.org/10.1111/1755-6724.13386)|
|6|CUG Beijing 中国地质大学 (北京) (中)|31.80|57|[10.3390/w15101897](https://doi.org/10.3390/w15101897) · [10.3390/pr12010216](https://doi.org/10.3390/pr12010216) · [10.3390/gels8060352](https://doi.org/10.3390/gels8060352)|
|7|Yangtze 长江大学 (中)|29.58|14|[10.1111/sed.12300](https://doi.org/10.1111/sed.12300) · [10.1021/acsomega.2c04960](https://doi.org/10.1021/acsomega.2c04960) · [10.1021/acsomega.2c03895](https://doi.org/10.1021/acsomega.2c03895)|
|8|RIPED 中石油勘探开发研究院 (中)|26.84|26|[10.1111/sed.12300](https://doi.org/10.1111/sed.12300) · [10.3390/w15101897](https://doi.org/10.3390/w15101897) · [10.3390/en11092428](https://doi.org/10.3390/en11092428)|

### 42 动力电池与电化学储能

锂电与电化学储能分别取证；电源刊物不能等同于电池厂装机数据。

计分：OpenAlex 1950–2024 · batteries (T1(Elite+Top10%+>50), n=2947)；专题检索 lithium ion batteries / electrochemical energy storage，可识别署名 303/393 篇；基础样本权重 50%。复核专题或期刊文献共 425 篇；选刊 Power Sources。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|ANL 阿贡国家实验室 (美)|68.97|2|[10.1021/acs.nanolett.6b04551](https://doi.org/10.1021/acs.nanolett.6b04551) · [10.1021/acsenergylett.7b00119](https://doi.org/10.1021/acsenergylett.7b00119)|
|2|CSU 中南大学 (中)|64.20|6|[10.1039/d5mh00434a](https://doi.org/10.1039/d5mh00434a) · [10.1002/batt.201900030](https://doi.org/10.1002/batt.201900030) · [10.1039/c8ee03727b](https://doi.org/10.1039/c8ee03727b)|
|3|Hanyang University 汉阳大学 (韩)|60.62|7|[10.1021/acs.chemmater.7b05269](https://doi.org/10.1021/acs.chemmater.7b05269) · [10.1021/acsenergylett.6b00594](https://doi.org/10.1021/acsenergylett.6b00594) · [10.1021/acsenergylett.7b01027](https://doi.org/10.1021/acsenergylett.7b01027)|
|4|Zhejiang University 浙江大学 (中)|49.97|7|[10.1039/c9dt02986a](https://doi.org/10.1039/c9dt02986a) · [10.1126/sciadv.aap9252](https://doi.org/10.1126/sciadv.aap9252) · [10.1002/adma.201703614](https://doi.org/10.1002/adma.201703614)|
|5|NTU 南洋理工大学 (新)|49.38|10|[10.1088/0957-4484/27/36/365401](https://doi.org/10.1088/0957-4484/27/36/365401) · [10.1021/acssusresmgt.4c00003](https://doi.org/10.1021/acssusresmgt.4c00003) · [10.1126/sciadv.aap9252](https://doi.org/10.1126/sciadv.aap9252)|
|6|Fudan 复旦大学 (中)|47.45|14|[10.1039/d3cc00712j](https://doi.org/10.1039/d3cc00712j) · [10.1039/c7ra02603j](https://doi.org/10.1039/c7ra02603j) · [10.1039/c5ta02242h](https://doi.org/10.1039/c5ta02242h)|
|7|UT Austin 德州大学奥斯汀 (美)|45.95|11|[10.1021/acscentsci.7b00288](https://doi.org/10.1021/acscentsci.7b00288) · [10.1039/c6cs00875e](https://doi.org/10.1039/c6cs00875e) · [10.1021/acsmaterialslett.2c00590](https://doi.org/10.1021/acsmaterialslett.2c00590)|
|8|YZU 扬州大学 (中)|41.85|12|[10.1002/aenm.201602733](https://doi.org/10.1002/aenm.201602733) · [10.1002/smll.201703811](https://doi.org/10.1002/smll.201703811) · [10.1002/celc.201600563](https://doi.org/10.1002/celc.201600563)|

### 43 光伏与太阳能发电

光伏电池与太阳能发电验证研究机构，材料实验室的隶属关系须避免重复。

计分：OpenAlex 1950–2024 · solar-pv (T1(Elite+Top10%+>50), n=383)；专题检索 photovoltaic cells / solar power，可识别署名 249/487 篇；基础样本权重 50%。复核专题或期刊文献共 493 篇；选刊 Solar Energy Materials and Solar Cells。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|EPFL 洛桑联邦理工 (瑞士)|85.44|5|[10.1002/ente.201600308](https://doi.org/10.1002/ente.201600308) · [10.3390/en12152916](https://doi.org/10.3390/en12152916) · [10.1002/ente.202000092](https://doi.org/10.1002/ente.202000092)|
|2|中国台湾 · NTU Taiwan 台湾大学|54.78|6|[10.1021/acsami.7b05304](https://doi.org/10.1021/acsami.7b05304) · [10.1002/adma.202270011](https://doi.org/10.1002/adma.202270011) · [10.1021/acsami.2c01606](https://doi.org/10.1021/acsami.2c01606)|
|3|BNLMS 北京分子科学国家研究中心 (中)|51.22|18|[10.1002/adma.202102420](https://doi.org/10.1002/adma.202102420) · [10.1002/adfm.202400729](https://doi.org/10.1002/adfm.202400729) · [10.1002/anie.202403753](https://doi.org/10.1002/anie.202403753)|
|4|Korea University 高丽大学 (韩)|44.49|5|[10.1039/d1cc02706a](https://doi.org/10.1039/d1cc02706a) · [10.1021/acsami.0c17496](https://doi.org/10.1021/acsami.0c17496) · [10.1002/solr.202100007](https://doi.org/10.1002/solr.202100007)|
|5|NWPU 西北工业大学 (中)|41.82|2|[10.1002/adma.202403476](https://doi.org/10.1002/adma.202403476) · [10.1002/ange.202307225](https://doi.org/10.1002/ange.202307225)|
|6|OUC 中国海洋大学 (中)|40.83|4|[10.1021/acsaem.9b01176](https://doi.org/10.1021/acsaem.9b01176) · [10.1039/c7ta01994g](https://doi.org/10.1039/c7ta01994g) · [10.1021/acs.jpcc.5b09575](https://doi.org/10.1021/acs.jpcc.5b09575)|
|7|CAS IOP 中科院物理研究所 (中)|36.72|4|[10.1021/acs.jpcc.8b09722](https://doi.org/10.1021/acs.jpcc.8b09722) · [10.1002/adfm.201805177](https://doi.org/10.1002/adfm.201805177) · [10.1002/polb.24338](https://doi.org/10.1002/polb.24338)|
|8|KTH 瑞典皇家理工 (瑞典)|35.40|2|[10.1039/c6fd00206d](https://doi.org/10.1039/c6fd00206d) · [10.1021/acs.chemmater.6b03564](https://doi.org/10.1021/acs.chemmater.6b03564)|

### 44 风能与水力发电

风轮机与水电是两条路线；综合能源刊物只接纳与专题相符的题名。

计分：OpenAlex 1950–2024 · wind-hydro (T3(GlobalTop10%+>30), n=1538)；专题检索 wind turbines / hydropower，可识别署名 243/494 篇；基础样本权重 50%。复核专题或期刊文献共 768 篇；选刊 Renewable Energy。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|DTU 丹麦技术大学 (丹)|65.13|13|[10.3390/ma10111285](https://doi.org/10.3390/ma10111285) · [10.3390/en12040676](https://doi.org/10.3390/en12040676) · [10.3390/ma14051124](https://doi.org/10.3390/ma14051124)|
|2|NTNU 挪威科技大学 (挪)|50.90|12|[10.1115/1.4063618](https://doi.org/10.1115/1.4063618) · [10.1002/we.2120](https://doi.org/10.1002/we.2120) · [10.5194/wes-10-2903-2025](https://doi.org/10.5194/wes-10-2903-2025)|
|3|NREL 美国可再生能源实验室 (美)|44.40|5|[10.5194/wes-10-1269-2025](https://doi.org/10.5194/wes-10-1269-2025) · [10.5194/wes-9-1827-2024](https://doi.org/10.5194/wes-9-1827-2024) · [10.5194/wes-10-755-2025](https://doi.org/10.5194/wes-10-755-2025)|
|4|CU Boulder 科罗拉多大学博尔德 (美)|35.30|10|[10.3390/en10081210](https://doi.org/10.3390/en10081210) · [10.1109/mcs.2024.3432340](https://doi.org/10.1109/mcs.2024.3432340) · [10.3390/en18153969](https://doi.org/10.3390/en18153969)|
|5|TU Delft 代尔夫特理工大学 (荷)|33.06|6|[10.1680/jgeot.18.p.255](https://doi.org/10.1680/jgeot.18.p.255) · [10.1680/jgeot.18.p.277](https://doi.org/10.1680/jgeot.18.p.277) · [10.5194/wes-9-2283-2024](https://doi.org/10.5194/wes-9-2283-2024)|
|6|UTokyo 东京大学 (日)|29.06|10|[10.3390/su11072062](https://doi.org/10.3390/su11072062) · [10.1299/jsmemecjo.2005.2.0_259](https://doi.org/10.1299/jsmemecjo.2005.2.0_259) · [10.1002/eej.22358](https://doi.org/10.1002/eej.22358)|
|7|NCEPU 华北电力大学 (中)|27.79|9|[10.1049/icp.2022.1182](https://doi.org/10.1049/icp.2022.1182) · [10.1049/iet-rpg.2018.5399](https://doi.org/10.1049/iet-rpg.2018.5399) · [10.1002/ese3.770](https://doi.org/10.1002/ese3.770)|
|8|EPFL 洛桑联邦理工 (瑞士)|26.77|5|[10.3390/rs10050668](https://doi.org/10.3390/rs10050668) · [10.3390/w8080344](https://doi.org/10.3390/w8080344) · [10.3390/en12091637](https://doi.org/10.3390/en12091637)|

### 45 特高压与智能电网

特高压输电与智能电网分题核验，国家电网运营规模不参与机构排名。

计分：OpenAlex 2016–2025 · uhv-smart-grid (top1%, n=2845)；专题检索 ultra high voltage transmission / smart grid，可识别署名 134/278 篇；基础样本权重 50%。复核专题或期刊文献共 648 篇；选刊 Smart Grid。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Aalborg University 奥尔堡大学 (丹)|68.29|20|[10.3390/en15093028](https://doi.org/10.3390/en15093028) · [10.3390/en12112140](https://doi.org/10.3390/en12112140) · [10.1109/tsg.2014.2352342](https://doi.org/10.1109/tsg.2014.2352342)|
|2|CQU 重庆大学 (中)|52.47|11|[10.54254/2755-2721/2025.20146](https://doi.org/10.54254/2755-2721/2025.20146) · [10.1049/iet-net.2016.0003](https://doi.org/10.1049/iet-net.2016.0003) · [10.1109/access.2022.3228905](https://doi.org/10.1109/access.2022.3228905)|
|3|Zhejiang University 浙江大学 (中)|48.92|23|[10.1109/tsg.2024.3373008](https://doi.org/10.1109/tsg.2024.3373008) · [10.1109/tsg.2025.3608795](https://doi.org/10.1109/tsg.2025.3608795) · [10.3390/electronics11172659](https://doi.org/10.3390/electronics11172659)|
|4|Tsinghua 清华大学 (中)|35.17|47|[10.1109/tsg.2014.2352342](https://doi.org/10.1109/tsg.2014.2352342) · [10.1109/tsg.2022.3188598](https://doi.org/10.1109/tsg.2022.3188598) · [10.1109/tsg.2014.2317744](https://doi.org/10.1109/tsg.2014.2317744)|
|5|NTU 南洋理工大学 (新)|33.10|28|[10.1109/tsg.2022.3204796](https://doi.org/10.1109/tsg.2022.3204796) · [10.1002/batt.202200309](https://doi.org/10.1002/batt.202200309) · [10.1109/tsg.2022.3168267](https://doi.org/10.1109/tsg.2022.3168267)|
|6|NTNU 挪威科技大学 (挪)|32.89|3|[10.1109/tsg.2021.3133952](https://doi.org/10.1109/tsg.2021.3133952) · [10.1109/tsg.2019.2933790](https://doi.org/10.1109/tsg.2019.2933790) · [10.1109/tsg.2016.2544141](https://doi.org/10.1109/tsg.2016.2544141)|
|7|HUST 华中科技大学 (中)|32.28|11|[10.1109/tsg.2022.3204796](https://doi.org/10.1109/tsg.2022.3204796) · [10.1109/tsg.2021.3131959](https://doi.org/10.1109/tsg.2021.3131959) · [10.1109/tsg.2022.3181329](https://doi.org/10.1109/tsg.2022.3181329)|
|8|SKKU 成均馆大学 (韩)|30.68|3|[10.1109/tsg.2015.2429919](https://doi.org/10.1109/tsg.2015.2429919) · [10.1109/tsg.2011.2158563](https://doi.org/10.1109/tsg.2011.2158563) · [10.1109/tsg.2023.3317096](https://doi.org/10.1109/tsg.2023.3317096)|

### 46 先进核裂变与小型堆 SMR

核反应堆与小型模块堆分别搜索；反应堆论文并非都属于 SMR。

计分：OpenAlex 1950–2024 · nuclear-fission (T2(GlobalTop1%+>50), n=676)；专题检索 nuclear reactor / small modular reactor，可识别署名 231/415 篇；基础样本权重 50%。复核专题或期刊文献共 280 篇；选刊 Nuclear Engineering and Design。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|ORNL 橡树岭国家实验室 (美)|77.81|6|[10.3390/met15060634](https://doi.org/10.3390/met15060634) · [10.1080/00295639.2023.2242753](https://doi.org/10.1080/00295639.2023.2242753) · [10.1080/00295450.2023.2243802](https://doi.org/10.1080/00295450.2023.2243802)|
|2|INL 爱达荷国家实验室 (美)|56.95|6|[10.1063/1.5119361](https://doi.org/10.1063/1.5119361) · [10.1080/00295450.2021.1879582](https://doi.org/10.1080/00295450.2021.1879582) · [10.1080/00295639.2023.2252637](https://doi.org/10.1080/00295639.2023.2252637)|
|3|ANL 阿贡国家实验室 (美)|54.89|6|[10.1080/00295450.2018.1490124](https://doi.org/10.1080/00295450.2018.1490124) · [10.1098/rsta.2013.0381](https://doi.org/10.1098/rsta.2013.0381) · [10.13182/nse07-a2672](https://doi.org/10.13182/nse07-a2672)|
|4|LANL 洛斯阿拉莫斯实验室 (美)|51.95|2|[10.1080/00295639.2024.2413787](https://doi.org/10.1080/00295639.2024.2413787) · [10.1080/00295450.2019.1590073](https://doi.org/10.1080/00295450.2019.1590073)|
|5|Tsinghua 清华大学 (中)|51.74|8|[10.1093/icc/dtaf013](https://doi.org/10.1093/icc/dtaf013) · [10.1080/00223131.2024.2307430](https://doi.org/10.1080/00223131.2024.2307430) · [10.1299/jsmeicone.2023.30.1286](https://doi.org/10.1299/jsmeicone.2023.30.1286)|
|6|JAEA 日本原子能机构 (日)|51.55|2|[10.1002/eer2.35](https://doi.org/10.1002/eer2.35) · [10.1080/00223131.2025.2486798](https://doi.org/10.1080/00223131.2025.2486798)|
|7|XJTU 西安交通大学 (中)|40.09|2|[10.1002/er.3715](https://doi.org/10.1002/er.3715) · [10.1115/1.4045242](https://doi.org/10.1115/1.4045242)|
|8|Politecnico di Milano 米兰理工大学 (意)|38.85|3|[10.1080/00295450.2018.1540745](https://doi.org/10.1080/00295450.2018.1540745) · [10.1115/1.4064745](https://doi.org/10.1115/1.4064745) · [10.32866/001c.37211](https://doi.org/10.32866/001c.37211)|

### 47 可控核聚变

磁约束与惯性约束论文分别取样，国家实验室与挂牌设施区别处理。

计分：OpenAlex 1950–2024 · nuclear-fusion (T1(Elite+Top10%+>50), n=173)；专题检索 magnetic confinement fusion / inertial confinement fusion，可识别署名 214/259 篇；基础样本权重 50%。复核专题或期刊文献共 76 篇；选刊 Nuclear Fusion。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|IPP 马普等离子体物理所 (德)|60.16|2|[10.1088/1741-4326/adcbc0](https://doi.org/10.1088/1741-4326/adcbc0) · [10.1088/1741-4326/ad6ea1](https://doi.org/10.1088/1741-4326/ad6ea1)|
|2|LLNL 劳伦斯利弗莫尔实验室 (美)|55.08|14|[10.1063/5.0101887](https://doi.org/10.1063/5.0101887) · [10.1063/1.5033459](https://doi.org/10.1063/1.5033459) · [10.1063/1.5025188](https://doi.org/10.1063/1.5025188)|
|3|LANL 洛斯阿拉莫斯实验室 (美)|46.79|10|[10.1063/5.0101887](https://doi.org/10.1063/5.0101887) · [10.1063/1.4956468](https://doi.org/10.1063/1.4956468) · [10.1063/5.0017931](https://doi.org/10.1063/5.0017931)|
|4|MIT 麻省理工学院 (美)|40.04|6|[10.1063/5.0099301](https://doi.org/10.1063/5.0099301) · [10.1063/1.5025188](https://doi.org/10.1063/1.5025188) · [10.1063/5.0128650](https://doi.org/10.1063/5.0128650)|
|5|ORNL 橡树岭国家实验室 (美)|37.17|2|[10.1088/1741-4326/ad33ee](https://doi.org/10.1088/1741-4326/ad33ee) · [10.13182/fst97-a19907](https://doi.org/10.13182/fst97-a19907)|
|6|Rochester 罗切斯特大学 (美)|33.82|17|[10.1103/krtw-bkc3](https://doi.org/10.1103/krtw-bkc3) · [10.1103/physreve.109.065207](https://doi.org/10.1103/physreve.109.065207) · [10.1063/5.0099301](https://doi.org/10.1063/5.0099301)|
|7|Sandia 桑迪亚国家实验室 (美)|18.90|4|[10.1063/5.0101823](https://doi.org/10.1063/5.0101823) · [10.1063/5.0064713](https://doi.org/10.1063/5.0064713) · [10.1063/5.0101655](https://doi.org/10.1063/5.0101655)|
|8|Imperial 帝国理工学院 (英)|12.81|2|[10.1098/rsta.2020.0022](https://doi.org/10.1098/rsta.2020.0022) · [10.1063/5.0101887](https://doi.org/10.1063/5.0101887)|

### 48 氢能、地热与长时储能

氢能、地热、长时储能三条路线并查；历史基础样本只含前两条。

计分：OpenAlex 1950–2024 · hydrogen (T1(Elite+Top10%+>50), n=1821) + geothermal (T1(Elite+Top10%+>50), n=105)；各主题按最高机构计数归一化后等权平均；专题检索 hydrogen energy / geothermal energy / long duration energy storage，可识别署名 256/492 篇；基础样本权重 50%。复核专题或期刊文献共 437 篇；选刊 Hydrogen Energy。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|LBNL 劳伦斯伯克利实验室 (美)|76.45|2|[10.1039/c4ee01019a](https://doi.org/10.1039/c4ee01019a) · [10.1021/acs.jpca.1c01041](https://doi.org/10.1021/acs.jpca.1c01041)|
|2|Penn State 宾夕法尼亚州立大学 (美)|50.88|6|[10.1021/ie020556q](https://doi.org/10.1021/ie020556q) · [10.1063/1.468656](https://doi.org/10.1063/1.468656) · [10.1063/1.4940730](https://doi.org/10.1063/1.4940730)|
|3|CAS DICP 中科院大连化物所 (中)|50.00|3|[10.31635/ccschem.020.202000230](https://doi.org/10.31635/ccschem.020.202000230) · [10.1021/acs.jpca.7b10637](https://doi.org/10.1021/acs.jpca.7b10637) · [10.1021/jacs.9b12117](https://doi.org/10.1021/jacs.9b12117)|
|4|Stanford 斯坦福大学 (美)|47.91|4|[10.1021/acs.chemmater.3c01985](https://doi.org/10.1021/acs.chemmater.3c01985) · [10.1002/aenm.201870016](https://doi.org/10.1002/aenm.201870016) · [10.1162/crcj_a_00019](https://doi.org/10.1162/crcj_a_00019)|
|5|University of Iceland 冰岛大学 (冰)|44.71|4|[10.1130/g47791.1](https://doi.org/10.1130/g47791.1) · [10.1002/aqc.2695](https://doi.org/10.1002/aqc.2695) · [10.3390/en15031029](https://doi.org/10.3390/en15031029)|
|6|Waterloo 滑铁卢大学 (加)|44.13|4|[10.3390/en17143466](https://doi.org/10.3390/en17143466) · [10.1021/ie302161n](https://doi.org/10.1021/ie302161n) · [10.3390/en18020240](https://doi.org/10.3390/en18020240)|
|7|Tianjin University 天津大学 (中)|41.16|6|[10.1039/d0nr09104a](https://doi.org/10.1039/d0nr09104a) · [10.1039/d3gc01003a](https://doi.org/10.1039/d3gc01003a) · [10.3390/en17071756](https://doi.org/10.3390/en17071756)|
|8|Tsinghua 清华大学 (中)|41.07|5|[10.1109/tia.2021.3117748](https://doi.org/10.1109/tia.2021.3117748) · [10.1002/anie.202510448](https://doi.org/10.1002/anie.202510448) · [10.3390/su16010147](https://doi.org/10.3390/su16010147)|

### 49 有机与无机基础化学

有机合成与无机化学双方向；有机化学专刊能证明其中一个子领域。

计分：OpenAlex 1950–2024 · organic-inorganic-chem (T1(Elite+Top10%+>50), n=46687)；专题检索 organic synthesis / inorganic chemistry，可识别署名 262/422 篇；基础样本权重 50%。复核专题或期刊文献共 653 篇；选刊 Organic Chemistry。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|UTokyo 东京大学 (日)|75.68|14|[10.1021/jo981810k](https://doi.org/10.1021/jo981810k) · [10.3390/10091023](https://doi.org/10.3390/10091023) · [10.1021/ar990006x](https://doi.org/10.1021/ar990006x)|
|2|MIT 麻省理工学院 (美)|67.82|16|[10.1126/science.aax1566](https://doi.org/10.1126/science.aax1566) · [10.1515/pac-2018-1208](https://doi.org/10.1515/pac-2018-1208) · [10.1021/jo991699y](https://doi.org/10.1021/jo991699y)|
|3|Kyoto University 京都大学 (日)|64.73|11|[10.1021/acs.chemrev.0c00301](https://doi.org/10.1021/acs.chemrev.0c00301) · [10.1021/acscatal.3c01504](https://doi.org/10.1021/acscatal.3c01504) · [10.1021/jo9906734](https://doi.org/10.1021/jo9906734)|
|4|UC Berkeley 加州大学伯克利分校 (美)|58.74|2|[10.1021/acsnano.6b03863](https://doi.org/10.1021/acsnano.6b03863) · [10.1021/jo982059i](https://doi.org/10.1021/jo982059i)|
|5|MPI-Kofo 马普煤炭研究所 (德)|55.10|4|[10.1021/jo9918504](https://doi.org/10.1021/jo9918504) · [10.1021/jo025962y](https://doi.org/10.1021/jo025962y) · [10.1021/jo0498866](https://doi.org/10.1021/jo0498866)|
|6|CAS SIOC 中科院上海有机所 (中)|53.71|10|[10.1002/ijch.202300085](https://doi.org/10.1002/ijch.202300085) · [10.31635/ccschem.021.202101451](https://doi.org/10.31635/ccschem.021.202101451) · [10.1515/pac-2025-0508](https://doi.org/10.1515/pac-2025-0508)|
|7|Stanford 斯坦福大学 (美)|52.46|2|[10.1021/jo0491004](https://doi.org/10.1021/jo0491004) · [10.1021/jo902369g](https://doi.org/10.1021/jo902369g)|
|8|Scripps Research 斯克里普斯研究所 (美)|50.00|9|[10.1039/c7cc06579e](https://doi.org/10.1039/c7cc06579e) · [10.1021/jo010635w](https://doi.org/10.1021/jo010635w) · [10.1021/jo1006812](https://doi.org/10.1021/jo1006812)|

### 50 分析与物理化学

分析化学与物理化学分别检索，仪器公司不参与本栏排名。

计分：OpenAlex 1950–2024 · analytical-physical-chem (T1(Elite+Top10%+>50), n=5433)；专题检索 analytical chemistry / physical chemistry，可识别署名 275/492 篇；基础样本权重 50%。复核专题或期刊文献共 680 篇；选刊 Analytical Chemistry。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Caltech 加州理工学院 (美)|56.86|3|[10.1021/ac0255330](https://doi.org/10.1021/ac0255330) · [10.1021/jo8001722](https://doi.org/10.1021/jo8001722) · [10.1021/ja0461771](https://doi.org/10.1021/ja0461771)|
|2|Northwestern 西北大学 (美)|50.00|2|[10.1021/ac0613582](https://doi.org/10.1021/ac0613582) · [10.1021/ac0006627](https://doi.org/10.1021/ac0006627)|
|3|UC Berkeley 加州大学伯克利分校 (美)|40.20|7|[10.1021/ac960718q](https://doi.org/10.1021/ac960718q) · [10.1021/ac971135z](https://doi.org/10.1021/ac971135z) · [10.1021/ac960799q](https://doi.org/10.1021/ac960799q)|
|4|UT Austin 德州大学奥斯汀 (美)|39.64|3|[10.1021/ac970551g](https://doi.org/10.1021/ac970551g) · [10.1021/acs.analchem.9b00807](https://doi.org/10.1021/acs.analchem.9b00807) · [10.1021/ac000199y](https://doi.org/10.1021/ac000199y)|
|5|Notre Dame 圣母大学 (美)|38.27|2|[10.1021/acs.jchemed.2c00395](https://doi.org/10.1021/acs.jchemed.2c00395) · [10.1021/acs.jchemed.3c00945](https://doi.org/10.1021/acs.jchemed.3c00945)|
|6|UCSD 加州大学圣迭戈 (美)|37.23|4|[10.1021/ac401573r](https://doi.org/10.1021/ac401573r) · [10.1021/ac504300n](https://doi.org/10.1021/ac504300n) · [10.1021/ac048788h](https://doi.org/10.1021/ac048788h)|
|7|Cambridge 剑桥大学 (英)|35.59|3|[10.1093/mnras/stae560](https://doi.org/10.1093/mnras/stae560) · [10.1042/bse0560011](https://doi.org/10.1042/bse0560011) · [10.1021/ac2010718](https://doi.org/10.1021/ac2010718)|
|8|Minnesota 明尼苏达大学 (美)|34.53|3|[10.1021/acs.jchemed.4c00854](https://doi.org/10.1021/acs.jchemed.4c00854) · [10.1021/acsphyschemau.4c00017](https://doi.org/10.1021/acsphyschemau.4c00017) · [10.1021/ac303636s](https://doi.org/10.1021/ac303636s)|

### 51 高分子与特种工程塑料

聚合物科学与工程热塑性塑料分别核验，不能用树脂产量代替学术成果。

计分：OpenAlex 1950–2024 · polymers (T1(Elite+Top10%+>50), n=736)；专题检索 polymer science / engineering thermoplastics / polymer composites / polymer processing / polymer blends / thermoplastic composites，可识别署名 621/1083 篇；基础样本权重 50%。复核专题或期刊文献共 1224 篇；选刊 Polymer。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Sichuan University 四川大学 (中)|66.47|43|[10.1002/pc.24031](https://doi.org/10.1002/pc.24031) · [10.1002/smtd.202200129](https://doi.org/10.1002/smtd.202200129) · [10.1002/marc.201700444](https://doi.org/10.1002/marc.201700444)|
|2|TU/e 埃因霍温理工大学 (荷)|65.12|7|[10.1021/acsami.0c10802](https://doi.org/10.1021/acsami.0c10802) · [10.1002/solr.201800018](https://doi.org/10.1002/solr.201800018) · [10.1021/acsami.4c10829](https://doi.org/10.1021/acsami.4c10829)|
|3|Linköping University 林雪平大学 (瑞典)|65.07|7|[10.1021/acsami.7b16297](https://doi.org/10.1021/acsami.7b16297) · [10.1038/s41467-020-15135-w](https://doi.org/10.1038/s41467-020-15135-w) · [10.1063/1.116129](https://doi.org/10.1063/1.116129)|
|4|Georgia Tech 佐治亚理工学院 (美)|63.39|44|[10.1021/acsami.7b02410](https://doi.org/10.1021/acsami.7b02410) · [10.1039/d0ta03617j](https://doi.org/10.1039/d0ta03617j) · [10.1021/acsmaterialslett.0c00348](https://doi.org/10.1021/acsmaterialslett.0c00348)|
|5|Stanford 斯坦福大学 (美)|62.58|16|[10.1021/acs.chemrev.7b00329](https://doi.org/10.1021/acs.chemrev.7b00329) · [10.1002/adma.201802661](https://doi.org/10.1002/adma.201802661) · [10.1021/acs.nanolett.7b00221](https://doi.org/10.1021/acs.nanolett.7b00221)|
|6|MIT 麻省理工学院 (美)|60.80|24|[10.1039/d1sm00272d](https://doi.org/10.1039/d1sm00272d) · [10.1063/1.113227](https://doi.org/10.1063/1.113227) · [10.1016/j.matt.2021.10.018](https://doi.org/10.1016/j.matt.2021.10.018)|
|7|Northwestern 西北大学 (美)|59.54|28|[10.1002/adfm.202205216](https://doi.org/10.1002/adfm.202205216) · [10.1021/acs.chemmater.3c03055](https://doi.org/10.1021/acs.chemmater.3c03055) · [10.1021/acs.macromol.3c02515](https://doi.org/10.1021/acs.macromol.3c02515)|
|8|Cornell 康奈尔大学 (美)|58.55|11|[10.1002/adma.201801127](https://doi.org/10.1002/adma.201801127) · [10.1351/pac-rec-12-03-12](https://doi.org/10.1351/pac-rec-12-03-12) · [10.1021/ma040080h](https://doi.org/10.1021/ma040080h)|

### 52 金属材料与现代冶金

物理冶金、高强钢与高温合金覆盖不同技术路线；钢企产量不进院校分。

计分：OpenAlex 1950–2024 · metallurgy (T1(Elite+Top10%+>50), n=2634)；专题检索 physical metallurgy / high strength steel / superalloys，可识别署名 263/497 篇；基础样本权重 50%。复核专题或期刊文献共 583 篇；选刊 Acta Materialia。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|CAS IMR 中科院金属研究所 (中)|58.28|10|[10.3390/met13101695](https://doi.org/10.3390/met13101695) · [10.3390/met8070563](https://doi.org/10.3390/met8070563) · [10.1080/02670836.2019.1590503](https://doi.org/10.1080/02670836.2019.1590503)|
|2|USTB 北京科技大学 (中)|54.41|16|[10.3390/buildings15060897](https://doi.org/10.3390/buildings15060897) · [10.1080/03019233.2020.1848305](https://doi.org/10.1080/03019233.2020.1848305) · [10.3390/met12010028](https://doi.org/10.3390/met12010028)|
|3|Tohoku University 东北大学 (日)|38.06|5|[10.5346/trbane.2017.9](https://doi.org/10.5346/trbane.2017.9) · [10.3390/cryst10020134](https://doi.org/10.3390/cryst10020134) · [10.1111/ffe.14013](https://doi.org/10.1111/ffe.14013)|
|4|NIMS 日本物质材料研究机构 (日)|34.83|9|[10.2355/isijisss.2024.0_65](https://doi.org/10.2355/isijisss.2024.0_65) · [10.5346/trbane.2017.9](https://doi.org/10.5346/trbane.2017.9) · [10.2355/isijinternational.isijint-2016-275](https://doi.org/10.2355/isijinternational.isijint-2016-275)|
|5|Cambridge 剑桥大学 (英)|34.15|7|[10.3390/met9060700](https://doi.org/10.3390/met9060700) · [10.3390/met11081244](https://doi.org/10.3390/met11081244) · [10.4028/www.scientific.net/msf.546-549.1187](https://doi.org/10.4028/www.scientific.net/msf.546-549.1187)|
|6|ORNL 橡树岭国家实验室 (美)|33.08|7|[10.1080/13621718.2016.1143708](https://doi.org/10.1080/13621718.2016.1143708) · [10.3390/met14010070](https://doi.org/10.3390/met14010070) · [10.1093/mam/ozae044.655](https://doi.org/10.1093/mam/ozae044.655)|
|7|RWTH 亚琛工业大学 (德)|31.85|5|[10.4028/www.scientific.net/msf.879.1760](https://doi.org/10.4028/www.scientific.net/msf.879.1760) · [10.3390/ma13051121](https://doi.org/10.3390/ma13051121) · [10.3390/ma12050789](https://doi.org/10.3390/ma12050789)|
|8|Oxford 牛津大学 (英)|31.21|2|[10.3390/met7030071](https://doi.org/10.3390/met7030071) · [10.4028/www.scientific.net/msf.941.1035](https://doi.org/10.4028/www.scientific.net/msf.941.1035)|

### 53 先进陶瓷与特种玻璃

先进陶瓷、氮化硅、特种玻璃与微晶玻璃均取样；期刊更偏陶瓷方向。

计分：OpenAlex 2016–2025 · ceramics-glass (elite-journals-top10%, n=5785)；专题检索 advanced ceramics / specialty glass / glass ceramics / silicon nitride ceramics，可识别署名 158/293 篇；基础样本权重 50%。复核专题或期刊文献共 247 篇；选刊 European Ceramic Society。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|USTB 北京科技大学 (中)|59.77|6|[10.1111/ijac.13921](https://doi.org/10.1111/ijac.13921) · [10.4028/www.scientific.net/amr.105-106.597](https://doi.org/10.4028/www.scientific.net/amr.105-106.597) · [10.4028/www.scientific.net/amr.1065-1069.1784](https://doi.org/10.4028/www.scientific.net/amr.1065-1069.1784)|
|2|XJTU 西安交通大学 (中)|53.93|3|[10.4028/www.scientific.net/msf.620-622.575](https://doi.org/10.4028/www.scientific.net/msf.620-622.575) · [10.4028/www.scientific.net/kem.280-283.1639](https://doi.org/10.4028/www.scientific.net/kem.280-283.1639) · [10.4028/www.scientific.net/kem.280-283.1651](https://doi.org/10.4028/www.scientific.net/kem.280-283.1651)|
|3|Tsinghua 清华大学 (中)|52.30|4|[10.3390/ma18071403](https://doi.org/10.3390/ma18071403) · [10.1063/1.5093609](https://doi.org/10.1063/1.5093609) · [10.4028/www.scientific.net/kem.280-283.1639](https://doi.org/10.4028/www.scientific.net/kem.280-283.1639)|
|4|HIT 哈尔滨工业大学 (中)|52.11|6|[10.4028/www.scientific.net/kem.368-372.1088](https://doi.org/10.4028/www.scientific.net/kem.368-372.1088) · [10.4028/www.scientific.net/kem.353-358.469](https://doi.org/10.4028/www.scientific.net/kem.353-358.469) · [10.4028/www.scientific.net/amm.226-228.2014](https://doi.org/10.4028/www.scientific.net/amm.226-228.2014)|
|5|NWPU 西北工业大学 (中)|50.00|4|[10.4028/www.scientific.net/kem.336-338.307](https://doi.org/10.4028/www.scientific.net/kem.336-338.307) · [10.1111/j.1551-2916.2011.04930.x](https://doi.org/10.1111/j.1551-2916.2011.04930.x) · [10.4028/www.scientific.net/amr.194-196.2225](https://doi.org/10.4028/www.scientific.net/amr.194-196.2225)|
|6|NIMS 日本物质材料研究机构 (日)|45.06|8|[10.4028/www.scientific.net/kem.352.189](https://doi.org/10.4028/www.scientific.net/kem.352.189) · [10.1299/jsmemp.2007.15.317](https://doi.org/10.1299/jsmemp.2007.15.317) · [10.2109/jcersj.114.880](https://doi.org/10.2109/jcersj.114.880)|
|7|AIST 日本产业技术综合研究所 (日)|43.54|10|[10.3390/ma15103614](https://doi.org/10.3390/ma15103614) · [10.2186/jpr.jpr_d_24_00134](https://doi.org/10.2186/jpr.jpr_d_24_00134) · [10.1246/bcsj.20180011](https://doi.org/10.1246/bcsj.20180011)|
|8|CSU 中南大学 (中)|43.24|2|[10.1039/c6tc04973g](https://doi.org/10.1039/c6tc04973g) · [10.1039/d1dt03154f](https://doi.org/10.1039/d1dt03154f)|

### 54 纳米科技与超材料

纳米材料与超材料均检索，不能把所有纳米论文当成超材料贡献。

计分：OpenAlex 1950–2024 · nanotech (T1(Elite+Top10%+>50), n=2599)；专题检索 nanomaterials / metamaterials，可识别署名 357/497 篇；基础样本权重 50%。复核专题或期刊文献共 1272 篇；选刊 Nanotechnology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NTU 南洋理工大学 (新)|74.49|37|[10.1021/acs.chemrev.6b00558](https://doi.org/10.1021/acs.chemrev.6b00558) · [10.1021/acs.chemrev.7b00727](https://doi.org/10.1021/acs.chemrev.7b00727) · [10.1002/adfm.201801983](https://doi.org/10.1002/adfm.201801983)|
|2|Tsinghua 清华大学 (中)|72.56|33|[10.1021/acsnano.8b06511](https://doi.org/10.1021/acsnano.8b06511) · [10.1039/c9ee02049g](https://doi.org/10.1039/c9ee02049g) · [10.1002/adma.201800426](https://doi.org/10.1002/adma.201800426)|
|3|UC Berkeley 加州大学伯克利分校 (美)|62.02|4|[10.1515/nanoph-2018-0167](https://doi.org/10.1515/nanoph-2018-0167) · [10.1021/acsphotonics.7b01551](https://doi.org/10.1021/acsphotonics.7b01551) · [10.1126/science.aam8566](https://doi.org/10.1126/science.aam8566)|
|4|Zhejiang University 浙江大学 (中)|61.52|24|[10.1039/c9nr01833f](https://doi.org/10.1039/c9nr01833f) · [10.1039/c6cs00218h](https://doi.org/10.1039/c6cs00218h) · [10.1002/adfm.201606243](https://doi.org/10.1002/adfm.201606243)|
|5|LBNL 劳伦斯伯克利实验室 (美)|60.10|2|[10.1088/2040-8986/aa7a1f](https://doi.org/10.1088/2040-8986/aa7a1f) · [10.1126/science.aam8566](https://doi.org/10.1126/science.aam8566)|
|6|CAS IOP 中科院物理研究所 (中)|59.98|18|[10.1080/21663831.2022.2029779](https://doi.org/10.1080/21663831.2022.2029779) · [10.1021/jacs.0c04981](https://doi.org/10.1021/jacs.0c04981) · [10.1155/2019/3013594](https://doi.org/10.1155/2019/3013594)|
|7|Penn State 宾夕法尼亚州立大学 (美)|57.96|7|[10.1021/acsnano.8b06511](https://doi.org/10.1021/acsnano.8b06511) · [10.1002/cnma.201600177](https://doi.org/10.1002/cnma.201600177) · [10.1002/adfm.201704990](https://doi.org/10.1002/adfm.201704990)|
|8|UTokyo 东京大学 (日)|57.17|9|[10.1021/acsnano.8b06511](https://doi.org/10.1021/acsnano.8b06511) · [10.1246/bcsj.20170043](https://doi.org/10.1246/bcsj.20170043) · [10.1080/14686996.2024.2315013](https://doi.org/10.1080/14686996.2024.2315013)|

### 55 关键矿产与稀土冶炼

旧主题包含稀土和锕系化合物。基础分改按稀土选冶、提取、分离、浸出、回收等关键词检索，专题份额另用 DOI 记录。两种来源的年份相交，可能包含相同文献。

计分：OpenAlex 1995-2025 领域题名基线（n=4079，作者机构分组）；实际主题式 "rare earth" AND (extraction OR separation OR leaching OR flotation OR recovery OR recycling OR metallurgy OR hydrometallurgy)；专题检索 rare earth separation / rare earth metallurgy / rare earth extraction / rare earth recovery / rare earth processing / rare earth flotation，可识别署名 277/431 篇；基础样本权重 50%。复核专题或期刊文献共 95 篇；选刊 Rare Earths。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|CSU 中南大学 (中)|92.55|5|[10.1016/j.mineng.2014.09.008](https://doi.org/10.1016/j.mineng.2014.09.008) · [10.1007/s11837-019-03732-0](https://doi.org/10.1007/s11837-019-03732-0) · [10.1016/j.seppur.2018.09.020](https://doi.org/10.1016/j.seppur.2018.09.020)|
|2|Northeastern University 东北大学 (中)|66.83|2|[10.3390/met7060195](https://doi.org/10.3390/met7060195) · [10.1515/gps-2016-0031](https://doi.org/10.1515/gps-2016-0031)|
|3|ORNL 橡树岭国家实验室 (美)|61.21|5|[10.1002/adem.202270047](https://doi.org/10.1002/adem.202270047) · [10.1002/adem.202200390](https://doi.org/10.1002/adem.202200390) · [10.1021/acs.est.9b05695](https://doi.org/10.1021/acs.est.9b05695)|
|4|Kentucky 肯塔基大学 (美)|55.06|3|[10.3390/min13030327](https://doi.org/10.3390/min13030327) · [10.1039/d4va00164h](https://doi.org/10.1039/d4va00164h) · [10.1016/j.mineng.2022.107610](https://doi.org/10.1016/j.mineng.2022.107610)|
|5|USTC 中国科学技术大学 (中)|46.18|2|[10.1039/d2qi01261h](https://doi.org/10.1039/d2qi01261h) · [10.1073/pnas.2423217122](https://doi.org/10.1073/pnas.2423217122)|
|6|INL 爱达荷国家实验室 (美)|45.86|4|[10.1002/adem.202270047](https://doi.org/10.1002/adem.202270047) · [10.1002/adem.202200390](https://doi.org/10.1002/adem.202200390) · [10.1021/acs.iecr.6b00554](https://doi.org/10.1021/acs.iecr.6b00554)|
|7|Toronto 多伦多大学 (加)|42.06|3|[10.1021/acssuschemeng.4c04103](https://doi.org/10.1021/acssuschemeng.4c04103) · [10.3390/min10060532](https://doi.org/10.3390/min10060532) · [10.1180/minmag.2016.080.051](https://doi.org/10.1180/minmag.2016.080.051)|
|8|RWTH 亚琛工业大学 (德)|32.66|3|[10.3390/met12101615](https://doi.org/10.3390/met12101615) · [10.1002/jctb.5289](https://doi.org/10.1002/jctb.5289) · [10.3390/met8040267](https://doi.org/10.3390/met8040267)|

### 56 石油化工与工业催化

化学工程和工业催化均取样，防止同名理工院校的地址串入。

计分：OpenAlex 1950–2024 · chem-engineering (T1(Elite+Top10%+>50), n=3010)；专题检索 chemical engineering / industrial catalysis，可识别署名 172/266 篇；基础样本权重 50%。复核专题或期刊文献共 263 篇；选刊 Chemical Engineering Science。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MIT 麻省理工学院 (美)|59.84|5|[10.1002/aic.15189](https://doi.org/10.1002/aic.15189) · [10.1021/nn1005478](https://doi.org/10.1021/nn1005478) · [10.1021/bc800345q](https://doi.org/10.1021/bc800345q)|
|2|UC Berkeley 加州大学伯克利分校 (美)|56.13|4|[10.1146/annurev.cellbio.17.1.1](https://doi.org/10.1146/annurev.cellbio.17.1.1) · [10.1021/ie1004916](https://doi.org/10.1021/ie1004916) · [10.1126/science.276.5315.1125](https://doi.org/10.1126/science.276.5315.1125)|
|3|CAS DICP 中科院大连化物所 (中)|47.78|2|[10.1039/d3cc04914k](https://doi.org/10.1039/d3cc04914k) · [10.1039/c5cc04590h](https://doi.org/10.1039/c5cc04590h)|
|4|Polytechnique Montréal 蒙特利尔理工学院 (加)|44.60|8|[10.1002/cjce.23632](https://doi.org/10.1002/cjce.23632) · [10.1002/cjce.24520](https://doi.org/10.1002/cjce.24520) · [10.1002/cjce.23480](https://doi.org/10.1002/cjce.23480)|
|5|LBNL 劳伦斯伯克利实验室 (美)|42.80|3|[10.34133/2020/6375171](https://doi.org/10.34133/2020/6375171) · [10.1146/annurev.cellbio.17.1.1](https://doi.org/10.1146/annurev.cellbio.17.1.1) · [10.1126/science.276.5315.1125](https://doi.org/10.1126/science.276.5315.1125)|
|6|Tianjin University 天津大学 (中)|42.07|5|[10.1021/jacs.1c07678](https://doi.org/10.1021/jacs.1c07678) · [10.1039/d5cc03564c](https://doi.org/10.1039/d5cc03564c) · [10.1039/d5sc90214b](https://doi.org/10.1039/d5sc90214b)|
|7|Tsinghua 清华大学 (中)|41.51|5|[10.1021/accountsmr.4c00243](https://doi.org/10.1021/accountsmr.4c00243) · [10.1126/sciadv.aay1430](https://doi.org/10.1126/sciadv.aay1430) · [10.1039/d0ee00450b](https://doi.org/10.1039/d0ee00450b)|
|8|University of Delaware 特拉华大学 (美)|41.45|2|[10.1021/acs.jcim.1c00637](https://doi.org/10.1021/acs.jcim.1c00637) · [10.1002/aic.17206](https://doi.org/10.1002/aic.17206)|

### 57 基因编辑与合成生物学

遗传与生化子学科大于基因编辑范围。改按编辑与合成生物学专题计分。

计分：按本领域专题样本计分；专题检索 gene editing / synthetic biology，可识别署名 312/489 篇；基础样本权重 0%。复核专题或期刊文献共 890 篇；选刊 ACS Synthetic Biology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|University of Edinburgh 爱丁堡大学 (英)|85.79|13|[10.3390/biology7010021](https://doi.org/10.3390/biology7010021) · [10.1111/raq.12866](https://doi.org/10.1111/raq.12866) · [10.1042/bst20160006](https://doi.org/10.1042/bst20160006)|
|2|Imperial 帝国理工学院 (英)|83.40|25|[10.1089/ten.tea.2019.0026](https://doi.org/10.1089/ten.tea.2019.0026) · [10.1002/bit.26473](https://doi.org/10.1002/bit.26473) · [10.1021/acssynbio.4c00615](https://doi.org/10.1021/acssynbio.4c00615)|
|3|Oxford 牛津大学 (英)|81.32|8|[10.1002/cbic.202000838](https://doi.org/10.1002/cbic.202000838) · [10.1080/15265161.2024.2361889](https://doi.org/10.1080/15265161.2024.2361889) · [10.1080/15476286.2021.1874161](https://doi.org/10.1080/15476286.2021.1874161)|
|4|Stanford 斯坦福大学 (美)|61.12|12|[10.1039/c9sc03639c](https://doi.org/10.1039/c9sc03639c) · [10.2217/pme-2018-0155](https://doi.org/10.2217/pme-2018-0155) · [10.5858/arpa.2022-0410-cp](https://doi.org/10.5858/arpa.2022-0410-cp)|
|5|UCL 伦敦大学学院 (英)|52.34|6|[10.1056/nejmoa2412309](https://doi.org/10.1056/nejmoa2412309) · [10.1093/ckj/sfaf246](https://doi.org/10.1093/ckj/sfaf246) · [10.1097/01.hs9.0000843824.89658.85](https://doi.org/10.1097/01.hs9.0000843824.89658.85)|
|6|Penn 宾夕法尼亚大学 (美)|48.61|5|[10.1056/nejmoa2504747](https://doi.org/10.1056/nejmoa2504747) · [10.2217/pme-2018-0155](https://doi.org/10.2217/pme-2018-0155) · [10.1165/rcmb.2016-0301ps](https://doi.org/10.1165/rcmb.2016-0301ps)|
|7|University of Bristol 布里斯托大学 (英)|47.92|10|[10.1242/dmm.049874](https://doi.org/10.1242/dmm.049874) · [10.1515/jib-2020-0045](https://doi.org/10.1515/jib-2020-0045) · [10.1515/jib-2017-0074](https://doi.org/10.1515/jib-2017-0074)|
|8|University of Manchester 曼彻斯特大学 (英)|47.69|10|[10.1080/15265161.2024.2361905](https://doi.org/10.1080/15265161.2024.2361905) · [10.3390/microorganisms9051079](https://doi.org/10.3390/microorganisms9051079) · [10.1093/synbio/ysab001](https://doi.org/10.1093/synbio/ysab001)|

### 58 生物制药与创新疫苗

药学大类不足以代表疫苗或生物药。改按生物药与疫苗专题计分，并核 NIH 下属单位。

计分：按本领域专题样本计分；专题检索 biopharmaceuticals / vaccine development，可识别署名 219/449 篇；基础样本权重 0%。复核专题或期刊文献共 286 篇；选刊 Vaccine。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|University of Copenhagen 哥本哈根大学 (丹)|67.38|7|[10.1080/14760584.2017.1322512](https://doi.org/10.1080/14760584.2017.1322512) · [10.1080/14760584.2018.1455505](https://doi.org/10.1080/14760584.2018.1455505) · [10.1080/14760584.2017.1276833](https://doi.org/10.1080/14760584.2017.1276833)|
|2|NIH 美国国立卫生研究院 (美)|62.99|6|[10.1126/science.aai9137](https://doi.org/10.1126/science.aai9137) · [10.1080/14760584.2024.2369583](https://doi.org/10.1080/14760584.2024.2369583) · [10.3390/vaccines8020153](https://doi.org/10.3390/vaccines8020153)|
|3|Fudan 复旦大学 (中)|59.22|4|[10.1111/resp.12052](https://doi.org/10.1111/resp.12052) · [10.1097/jbr.0000000000000063](https://doi.org/10.1097/jbr.0000000000000063) · [10.1097/cp9.0000000000000119](https://doi.org/10.1097/cp9.0000000000000119)|
|4|CDC 美国疾控中心 (美)|52.67|2|[10.3390/v14081684](https://doi.org/10.3390/v14081684) · [10.3390/vaccines12020157](https://doi.org/10.3390/vaccines12020157)|
|5|UQ 昆士兰大学 (澳)|52.02|2|[10.7774/cevr.2024.13.3.202](https://doi.org/10.7774/cevr.2024.13.3.202) · [10.1002/advs.202100985](https://doi.org/10.1002/advs.202100985)|
|6|UW 华盛顿大学 (美)|51.32|4|[10.1002/mc.23190](https://doi.org/10.1002/mc.23190) · [10.1126/scitranslmed.aaf0685](https://doi.org/10.1126/scitranslmed.aaf0685) · [10.1111/nyas.14975](https://doi.org/10.1111/nyas.14975)|
|7|Penn 宾夕法尼亚大学 (美)|50.41|7|[10.1128/cvi.00268-17](https://doi.org/10.1128/cvi.00268-17) · [10.1128/msystems.00927-22](https://doi.org/10.1128/msystems.00927-22) · [10.1177/20420986221116452](https://doi.org/10.1177/20420986221116452)|
|8|MIT 麻省理工学院 (美)|49.97|2|[10.1111/nyas.14975](https://doi.org/10.1111/nyas.14975) · [10.1126/science.1232910](https://doi.org/10.1126/science.1232910)|

### 59 AI 制药与生物信息学

生信方法和计算药物发现为两条证据路径，通用 AI 成果不能直接跨用。

计分：OpenAlex 1950–2024 · bioinformatics (T1(Elite+Top10%+>50), n=995)；专题检索 drug discovery machine learning / bioinformatics，可识别署名 215/360 篇；基础样本权重 50%。复核专题或期刊文献共 853 篇；选刊 Bioinformatics。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Toronto 多伦多大学 (加)|78.10|4|[10.1681/asn.2016091018](https://doi.org/10.1681/asn.2016091018) · [10.1093/bib/bbaf294](https://doi.org/10.1093/bib/bbaf294) · [10.1093/bioinformatics/btv557](https://doi.org/10.1093/bioinformatics/btv557)|
|2|EMBL-EBI 欧洲生信所 (英)|63.92|21|[10.1093/nar/gkab929](https://doi.org/10.1093/nar/gkab929) · [10.1093/nar/gkad1003](https://doi.org/10.1093/nar/gkad1003) · [10.1093/bib/bby077](https://doi.org/10.1093/bib/bby077)|
|3|Harvard 哈佛大学 (美)|50.00|7|[10.7717/peerj.5175](https://doi.org/10.7717/peerj.5175) · [10.1111/nan.12753](https://doi.org/10.1111/nan.12753) · [10.1093/bioinformatics/btq166](https://doi.org/10.1093/bioinformatics/btq166)|
|4|Cambridge 剑桥大学 (英)|43.25|21|[10.1002/humu.22974](https://doi.org/10.1002/humu.22974) · [10.1128/jcm.00466-19](https://doi.org/10.1128/jcm.00466-19) · [10.1093/bib/bby109](https://doi.org/10.1093/bib/bby109)|
|5|UESTC 电子科技大学 (中)|42.56|9|[10.1093/bioinformatics/btx302](https://doi.org/10.1093/bioinformatics/btx302) · [10.1093/bioinformatics/bty155](https://doi.org/10.1093/bioinformatics/bty155) · [10.12659/msm.912801](https://doi.org/10.12659/msm.912801)|
|6|UCSD 加州大学圣迭戈 (美)|41.97|12|[10.1093/nar/gkac1003](https://doi.org/10.1093/nar/gkac1003) · [10.1002/pro.3923](https://doi.org/10.1002/pro.3923) · [10.1021/acs.jproteome.6b00417](https://doi.org/10.1021/acs.jproteome.6b00417)|
|7|Stanford 斯坦福大学 (美)|40.65|6|[10.1093/bioadv/vbad001](https://doi.org/10.1093/bioadv/vbad001) · [10.1097/ppo.0000000000000308](https://doi.org/10.1097/ppo.0000000000000308) · [10.1093/bioinformatics/bth349](https://doi.org/10.1093/bioinformatics/bth349)|
|8|NIH 美国国立卫生研究院 (美)|37.40|10|[10.1073/pnas.2518071122](https://doi.org/10.1073/pnas.2518071122) · [10.1093/bioinformatics/btz956](https://doi.org/10.1093/bioinformatics/btz956) · [10.1093/bioinformatics/btm254](https://doi.org/10.1093/bioinformatics/btm254)|

### 60 肿瘤学与精准治疗

肿瘤治疗与精准肿瘤学分别取证，美国国立癌症研究所与 NIH 不重复占席。

计分：OpenAlex 1950–2024 · oncology (T1(Elite+Top10%+>50), n=6979)；专题检索 precision oncology / cancer therapy，可识别署名 302/493 篇；基础样本权重 50%。复核专题或期刊文献共 917 篇；选刊 Clinical Cancer Research。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|MD 安德森癌症中心 (美)|62.43|33|[10.1200/jco.2017.35.15_suppl.2582](https://doi.org/10.1200/jco.2017.35.15_suppl.2582) · [10.1158/1535-7163.mct-17-1107](https://doi.org/10.1158/1535-7163.mct-17-1107) · [10.1158/1078-0432.ccr-21-0254](https://doi.org/10.1158/1078-0432.ccr-21-0254)|
|2|Harvard 哈佛大学 (美)|59.59|4|[10.4161/biom.24278](https://doi.org/10.4161/biom.24278) · [10.4049/jimmunol.190.supp.126.1](https://doi.org/10.4049/jimmunol.190.supp.126.1) · [10.1634/stemcells.2006-0136](https://doi.org/10.1634/stemcells.2006-0136)|
|3|Dana-Farber 丹娜-法伯癌症研究所 (美)|58.25|35|[10.1200/jco.2024.42.16_suppl.10020](https://doi.org/10.1200/jco.2024.42.16_suppl.10020) · [10.1200/jco.2021.39.15_suppl.3014](https://doi.org/10.1200/jco.2021.39.15_suppl.3014) · [10.1001/jamanetworkopen.2021.33205](https://doi.org/10.1001/jamanetworkopen.2021.33205)|
|4|MSKCC 斯隆凯特琳癌症中心 (美)|56.70|34|[10.1002/jmri.26518](https://doi.org/10.1002/jmri.26518) · [10.1158/2159-8290.cd-21-1331](https://doi.org/10.1158/2159-8290.cd-21-1331) · [10.1158/1538-7445.am2025-1066](https://doi.org/10.1158/1538-7445.am2025-1066)|
|5|NIH 美国国立卫生研究院 (美)|42.56|8|[10.1055/s-0040-1701983](https://doi.org/10.1055/s-0040-1701983) · [10.1039/c8cs00618k](https://doi.org/10.1039/c8cs00618k) · [10.1039/c6cs00271d](https://doi.org/10.1039/c6cs00271d)|
|6|Penn 宾夕法尼亚大学 (美)|37.59|18|[10.1002/jmri.26518](https://doi.org/10.1002/jmri.26518) · [10.1200/go-24-00416](https://doi.org/10.1200/go-24-00416) · [10.1093/neuonc/noaa045](https://doi.org/10.1093/neuonc/noaa045)|
|7|UCSF 加州大学旧金山 (美)|37.55|9|[10.1002/jmri.26518](https://doi.org/10.1002/jmri.26518) · [10.53876/001c.94047](https://doi.org/10.53876/001c.94047) · [10.1002/cnr2.1867](https://doi.org/10.1002/cnr2.1867)|
|8|Mayo 梅奥诊所 (美)|36.37|14|[10.1089/omi.2023.0173](https://doi.org/10.1089/omi.2023.0173) · [10.1200/op.21.00847](https://doi.org/10.1200/op.21.00847) · [10.1136/jitc-2023-006793](https://doi.org/10.1136/jitc-2023-006793)|

### 61 免疫学与传染病防控

免疫学与传染病分开检索，核查 NIH 总部、NCI 与 NIAID 的隶属关系。

计分：OpenAlex 1950–2024 · immunology-id (T1(Elite+Top10%+>50), n=18724)；专题检索 immunology / infectious disease，可识别署名 277/494 篇；基础样本权重 50%。复核专题或期刊文献共 1043 篇；选刊 European Journal of Immunology。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NIH 美国国立卫生研究院 (美)|67.06|24|[10.1126/sciimmunol.aav0492](https://doi.org/10.1126/sciimmunol.aav0492) · [10.1098/rspb.2015.2309](https://doi.org/10.1098/rspb.2015.2309) · [10.1093/infdis/jiac370](https://doi.org/10.1093/infdis/jiac370)|
|2|Harvard 哈佛大学 (美)|61.11|3|[10.1002/advs.202301357](https://doi.org/10.1002/advs.202301357) · [10.1056/evidra2300271](https://doi.org/10.1056/evidra2300271) · [10.1073/pnas.2504265122](https://doi.org/10.1073/pnas.2504265122)|
|3|Stanford 斯坦福大学 (美)|59.12|9|[10.1111/all.13132](https://doi.org/10.1111/all.13132) · [10.1111/all.14462](https://doi.org/10.1111/all.14462) · [10.1093/jamiaopen/ooab058](https://doi.org/10.1093/jamiaopen/ooab058)|
|4|Oxford 牛津大学 (英)|43.49|13|[10.1146/annurev-immunol-042617-053055](https://doi.org/10.1146/annurev-immunol-042617-053055) · [10.1002/mds.27446](https://doi.org/10.1002/mds.27446) · [10.1093/oxfimm/iqaa005](https://doi.org/10.1093/oxfimm/iqaa005)|
|5|UW 华盛顿大学 (美)|36.94|18|[10.1146/annurev-immunol-102119-073227](https://doi.org/10.1146/annurev-immunol-102119-073227) · [10.1148/radiol.240100](https://doi.org/10.1148/radiol.240100) · [10.1089/act.2021.29335.hzw](https://doi.org/10.1089/act.2021.29335.hzw)|
|6|Yale 耶鲁大学 (美)|36.53|9|[10.1146/annurev-immunol-090122-042631](https://doi.org/10.1146/annurev-immunol-090122-042631) · [10.1093/ilar/ilab010](https://doi.org/10.1093/ilar/ilab010) · [10.4049/jimmunol.202.supp.130.26](https://doi.org/10.4049/jimmunol.202.supp.130.26)|
|7|UCSF 加州大学旧金山 (美)|32.74|6|[10.1146/annurev-immunol-051116-052302](https://doi.org/10.1146/annurev-immunol-051116-052302) · [10.3390/v13112286](https://doi.org/10.3390/v13112286) · [10.1093/cid/ciw118](https://doi.org/10.1093/cid/ciw118)|
|8|MGH 麻省总医院 (美)|29.60|7|[10.1146/annurev-immunol-042617-053035](https://doi.org/10.1146/annurev-immunol-042617-053035) · [10.1002/advs.202301357](https://doi.org/10.1002/advs.202301357) · [10.1002/art.40168](https://doi.org/10.1002/art.40168)|

### 62 神经科学与脑科学

神经环路和神经科学属于本领域，不能直接与基因编辑榜共享结果。

计分：OpenAlex 1950–2024 · neuroscience (T1(Elite+Top10%+>50), n=20356)；专题检索 neuroscience / neural circuits，可识别署名 309/491 篇；基础样本权重 50%。复核专题或期刊文献共 558 篇；选刊 Neuroscience。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Harvard 哈佛大学 (美)|71.43|4|[10.1073/pnas.1706281114](https://doi.org/10.1073/pnas.1706281114) · [10.1111/mbe.12306](https://doi.org/10.1111/mbe.12306) · [10.1080/21507740.2025.2451999](https://doi.org/10.1080/21507740.2025.2451999)|
|2|Stanford 斯坦福大学 (美)|54.80|16|[10.7554/elife.71774](https://doi.org/10.7554/elife.71774) · [10.7554/elife.38471](https://doi.org/10.7554/elife.38471) · [10.1073/pnas.2006515117](https://doi.org/10.1073/pnas.2006515117)|
|3|Vanderbilt 范德堡大学 (美)|45.26|8|[10.1177/1094428118804657](https://doi.org/10.1177/1094428118804657) · [10.1021/acschemneuro.1c00382](https://doi.org/10.1021/acschemneuro.1c00382) · [10.1021/acschemneuro.0c00441](https://doi.org/10.1021/acschemneuro.0c00441)|
|4|Columbia 哥伦比亚大学 (美)|40.79|8|[10.1001/jamapsychiatry.2017.4685](https://doi.org/10.1001/jamapsychiatry.2017.4685) · [10.1001/jamapsychiatry.2016.3325](https://doi.org/10.1001/jamapsychiatry.2016.3325) · [10.1073/pnas.1617024114](https://doi.org/10.1073/pnas.1617024114)|
|5|MIT 麻省理工学院 (美)|40.58|8|[10.1146/annurev-neuro-070918-050258](https://doi.org/10.1146/annurev-neuro-070918-050258) · [10.1073/pnas.1704663114](https://doi.org/10.1073/pnas.1704663114) · [10.7554/elife.38471](https://doi.org/10.7554/elife.38471)|
|6|UCSF 加州大学旧金山 (美)|39.72|9|[10.1016/j.jalz.2018.02.021](https://doi.org/10.1016/j.jalz.2018.02.021) · [10.1097/ana.0000000000000686](https://doi.org/10.1097/ana.0000000000000686) · [10.1080/0142159x.2016.1248925](https://doi.org/10.1080/0142159x.2016.1248925)|
|7|UCSD 加州大学圣迭戈 (美)|39.56|16|[10.3390/brainsci7080095](https://doi.org/10.3390/brainsci7080095) · [10.1146/annurev-neuro-061010-113720](https://doi.org/10.1146/annurev-neuro-061010-113720) · [10.1002/cpe.3283](https://doi.org/10.1002/cpe.3283)|
|8|Cambridge 剑桥大学 (英)|38.08|15|[10.1162/jocn_a_01146](https://doi.org/10.1162/jocn_a_01146) · [10.1073/pnas.2006515117](https://doi.org/10.1073/pnas.2006515117) · [10.3390/ph17050612](https://doi.org/10.3390/ph17050612)|

### 63 脑机接口与神经工程

脑机接口与神经工程分别检索；不能以整个人机交互学科当作脑机样本。

计分：OpenAlex 1950–2024 · bci-hci (T2(GlobalTop1%+>50), n=799)；专题检索 brain computer interface / neural engineering，可识别署名 233/405 篇；基础样本权重 50%。复核专题或期刊文献共 588 篇；选刊 Neural Engineering。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|NTU 南洋理工大学 (新)|63.37|4|[10.1088/1741-2560/12/6/066019](https://doi.org/10.1088/1741-2560/12/6/066019) · [10.1088/1741-2560/12/1/016018](https://doi.org/10.1088/1741-2560/12/1/016018) · [10.1088/1741-2552/aadeed](https://doi.org/10.1088/1741-2552/aadeed)|
|2|UCSD 加州大学圣迭戈 (美)|63.16|3|[10.1080/2326263x.2019.1697163](https://doi.org/10.1080/2326263x.2019.1697163) · [10.1088/1741-2560/12/4/043002](https://doi.org/10.1088/1741-2560/12/4/043002) · [10.1088/1741-2552/aa7a25](https://doi.org/10.1088/1741-2552/aa7a25)|
|3|NUS 新加坡国立大学 (新)|60.04|2|[10.3390/polym8020054](https://doi.org/10.3390/polym8020054) · [10.1088/1741-2552/aa6089](https://doi.org/10.1088/1741-2552/aa6089)|
|4|Tsinghua 清华大学 (中)|58.57|7|[10.34133/2022/9830457](https://doi.org/10.34133/2022/9830457) · [10.1088/1741-2560/12/4/046008](https://doi.org/10.1088/1741-2560/12/4/046008) · [10.1088/1741-2552/aaf594](https://doi.org/10.1088/1741-2552/aaf594)|
|5|University of Pittsburgh 匹兹堡大学 (美)|52.05|11|[10.1126/science.abd0380](https://doi.org/10.1126/science.abd0380) · [10.1080/2326263x.2022.2066853](https://doi.org/10.1080/2326263x.2022.2066853) · [10.1080/2326263x.2019.1697163](https://doi.org/10.1080/2326263x.2019.1697163)|
|6|TU Graz 格拉茨工业大学 (奥)|51.55|4|[10.1080/2326263x.2019.1697163](https://doi.org/10.1080/2326263x.2019.1697163) · [10.1088/1741-2552/aba6f7](https://doi.org/10.1088/1741-2552/aba6f7) · [10.1088/1741-2560/12/1/014001](https://doi.org/10.1088/1741-2560/12/1/014001)|
|7|KSU 沙特国王大学 (沙)|50.08|3|[10.1109/access.2024.3421264](https://doi.org/10.1109/access.2024.3421264) · [10.1155/2020/6689134](https://doi.org/10.1155/2020/6689134) · [10.1080/15376494.2024.2434190](https://doi.org/10.1080/15376494.2024.2434190)|
|8|MGH 麻省总医院 (美)|49.22|11|[10.7554/elife.18554](https://doi.org/10.7554/elife.18554) · [10.1212/wnl.98.18_supplement.3743](https://doi.org/10.1212/wnl.98.18_supplement.3743) · [10.1212/wnl.0000000000206244](https://doi.org/10.1212/wnl.0000000000206244)|

### 64 医学影像与高端医疗器械

医学影像与器械研究分别检索，医疗器械公司不作为院校。

计分：OpenAlex 1950–2024 · medtech-imaging (T1(Elite+Top10%+>50), n=947)；专题检索 medical imaging / medical devices，可识别署名 245/498 篇；基础样本权重 50%。复核专题或期刊文献共 886 篇；选刊 Medical Imaging。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Harvard 哈佛大学 (美)|71.88|8|[10.1111/1468-0009.12481](https://doi.org/10.1111/1468-0009.12481) · [10.1001/jamahealthforum.2025.3351](https://doi.org/10.1001/jamahealthforum.2025.3351) · [10.3390/pr4040035](https://doi.org/10.3390/pr4040035)|
|2|Stanford 斯坦福大学 (美)|51.12|14|[10.1109/jbhi.2022.3185956](https://doi.org/10.1109/jbhi.2022.3185956) · [10.1002/advs.202303491](https://doi.org/10.1002/advs.202303491) · [10.1001/jamahealthforum.2025.3351](https://doi.org/10.1001/jamahealthforum.2025.3351)|
|3|MIT 麻省理工学院 (美)|43.50|3|[10.1126/sciadv.adq0305](https://doi.org/10.1126/sciadv.adq0305) · [10.1073/pnas.2418938122](https://doi.org/10.1073/pnas.2418938122) · [10.1109/tmi.2023.3236216](https://doi.org/10.1109/tmi.2023.3236216)|
|4|Monash 莫纳什大学 (澳)|41.23|3|[10.1109/tmi.2022.3141425](https://doi.org/10.1109/tmi.2022.3141425) · [10.1109/tmi.2025.3556310](https://doi.org/10.1109/tmi.2025.3556310) · [10.1109/tmi.2022.3163232](https://doi.org/10.1109/tmi.2022.3163232)|
|5|NIH 美国国立卫生研究院 (美)|37.57|4|[10.1148/ryai.230560](https://doi.org/10.1148/ryai.230560) · [10.1259/bjr.20180310](https://doi.org/10.1259/bjr.20180310) · [10.1109/tmi.2021.3139999](https://doi.org/10.1109/tmi.2021.3139999)|
|6|MGH 麻省总医院 (美)|35.24|11|[10.1109/jbhi.2022.3185956](https://doi.org/10.1109/jbhi.2022.3185956) · [10.1109/tmi.2017.2715284](https://doi.org/10.1109/tmi.2017.2715284) · [10.1109/tmi.2011.2158349](https://doi.org/10.1109/tmi.2011.2158349)|
|7|Michigan 密歇根大学 (美)|35.19|6|[10.1111/pace.13102](https://doi.org/10.1111/pace.13102) · [10.1109/tmi.2022.3187141](https://doi.org/10.1109/tmi.2022.3187141) · [10.1109/tmi.2022.3161875](https://doi.org/10.1109/tmi.2022.3161875)|
|8|UCSF 加州大学旧金山 (美)|33.30|6|[10.1001/jama.2019.11456](https://doi.org/10.1001/jama.2019.11456) · [10.1093/jamia/ocad055](https://doi.org/10.1093/jamia/ocad055) · [10.1001/jamanetworkopen.2021.29681](https://doi.org/10.1001/jamanetworkopen.2021.29681)|

### 65 大气科学与气候变化

气候变化与天气预报分题，气象局与大学研究组均可能作为独立机构。

计分：OpenAlex 1950–2024 · climate-meteorology (T1(Elite+Top10%+>50), n=3781)；专题检索 climate change / weather forecasting，可识别署名 267/494 篇；基础样本权重 50%。复核专题或期刊文献共 945 篇；选刊 Climate。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Columbia 哥伦比亚大学 (美)|66.24|42|[10.1073/pnas.1607171113](https://doi.org/10.1073/pnas.1607171113) · [10.1146/annurev-publhealth-012420-105026](https://doi.org/10.1146/annurev-publhealth-012420-105026) · [10.1175/bams-d-18-0194.1](https://doi.org/10.1175/bams-d-18-0194.1)|
|2|CU Boulder 科罗拉多大学博尔德 (美)|63.35|30|[10.1146/annurev-publhealth-012420-105026](https://doi.org/10.1146/annurev-publhealth-012420-105026) · [10.1145/3485128](https://doi.org/10.1145/3485128) · [10.1029/2019ef001210](https://doi.org/10.1029/2019ef001210)|
|3|UW 华盛顿大学 (美)|55.34|58|[10.1146/annurev-publhealth-012420-105026](https://doi.org/10.1146/annurev-publhealth-012420-105026) · [10.1126/science.aaw6974](https://doi.org/10.1126/science.aaw6974) · [10.1002/2016rg000550](https://doi.org/10.1002/2016rg000550)|
|4|NOAA 美国海洋大气局 (美)|50.81|15|[10.1126/science.aai9214](https://doi.org/10.1126/science.aai9214) · [10.1073/pnas.1900194116](https://doi.org/10.1073/pnas.1900194116) · [10.1126/science.aac7125](https://doi.org/10.1126/science.aac7125)|
|5|NCAR 美国大气研究中心 (美)|50.13|3|[10.1175/bams-d-24-0044.1](https://doi.org/10.1175/bams-d-24-0044.1) · [10.1175/jcli-d-23-0250.1](https://doi.org/10.1175/jcli-d-23-0250.1) · [10.1029/2025ms004967](https://doi.org/10.1029/2025ms004967)|
|6|Met Office 英国气象局 (英)|44.00|29|[10.1029/2020rg000726](https://doi.org/10.1029/2020rg000726) · [10.1029/2019rg000660](https://doi.org/10.1029/2019rg000660) · [10.1126/science.aaf7271](https://doi.org/10.1126/science.aaf7271)|
|7|Caltech 加州理工学院 (美)|42.20|6|[10.1080/16742834.2019.1568816](https://doi.org/10.1080/16742834.2019.1568816) · [10.1029/2021sw002993](https://doi.org/10.1029/2021sw002993) · [10.1175/2010jcli3718.1](https://doi.org/10.1175/2010jcli3718.1)|
|8|OU 俄克拉何马大学 (美)|40.68|10|[10.1080/17524032.2020.1799836](https://doi.org/10.1080/17524032.2020.1799836) · [10.1175/bams-d-19-0298.1](https://doi.org/10.1175/bams-d-19-0298.1) · [10.1175/waf-d-18-0024.1](https://doi.org/10.1175/waf-d-18-0024.1)|

### 66 地质、地震与地球深部

地震学与地球内部研究分别检索；区分学校与下属地球观测站。

计分：OpenAlex 1950–2024 · geology-seismology (T1(Elite+Top10%+>50), n=4797)；专题检索 seismology / earth interior，可识别署名 155/215 篇；基础样本权重 50%。复核专题或期刊文献共 415 篇；选刊 Geophysical Journal International。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Caltech 加州理工学院 (美)|69.16|17|[10.1126/sciadv.adf3738](https://doi.org/10.1126/sciadv.adf3738) · [10.1093/gji/ggt180](https://doi.org/10.1093/gji/ggt180) · [10.1093/gji/ggy359](https://doi.org/10.1093/gji/ggy359)|
|2|Stanford 斯坦福大学 (美)|57.51|5|[10.1093/gji/ggy423](https://doi.org/10.1093/gji/ggy423) · [10.1093/gji/ggac355](https://doi.org/10.1093/gji/ggac355) · [10.1111/j.1365-246x.2005.02636.x](https://doi.org/10.1111/j.1365-246x.2005.02636.x)|
|3|UTokyo 东京大学 (日)|53.89|4|[10.1093/gji/ggaa308](https://doi.org/10.1093/gji/ggaa308) · [10.1093/gji/ggab368](https://doi.org/10.1093/gji/ggab368) · [10.1093/gji/ggaa238](https://doi.org/10.1093/gji/ggaa238)|
|4|INGV 意大利国家地球物理与火山学研究所 (意)|53.83|14|[10.1093/gji/ggaa233](https://doi.org/10.1093/gji/ggaa233) · [10.1093/gji/ggz541](https://doi.org/10.1093/gji/ggz541) · [10.1093/gji/ggaa075](https://doi.org/10.1093/gji/ggaa075)|
|5|UCSD 加州大学圣迭戈 (美)|46.54|6|[10.1111/j.1365-246x.2005.02636.x](https://doi.org/10.1111/j.1365-246x.2005.02636.x) · [10.1093/gji/ggz069](https://doi.org/10.1093/gji/ggz069) · [10.1093/gji/ggx540](https://doi.org/10.1093/gji/ggx540)|
|6|Australian National University 澳大利亚国立大学 (澳)|46.46|11|[10.1046/j.1365-246x.1999.00876.x](https://doi.org/10.1046/j.1365-246x.1999.00876.x) · [10.1046/j.1365-246x.1999.00900.x](https://doi.org/10.1046/j.1365-246x.1999.00900.x) · [10.1111/j.1365-246x.1995.tb06841.x](https://doi.org/10.1111/j.1365-246x.1995.tb06841.x)|
|7|ETH 苏黎世联邦理工 (瑞士)|42.70|19|[10.1111/j.1365-246x.2006.03155.x](https://doi.org/10.1111/j.1365-246x.2006.03155.x) · [10.1093/gji/ggy469](https://doi.org/10.1093/gji/ggy469) · [10.1093/gji/ggy496](https://doi.org/10.1093/gji/ggy496)|
|8|Carnegie Science 卡内基科学研究所 (美)|38.62|2|[10.1093/nsr/nwab009](https://doi.org/10.1093/nsr/nwab009) · [10.1093/gji/ggz051](https://doi.org/10.1093/gji/ggz051)|

### 67 极地科学与水资源工程

极地与水资源分别取样，水资源期刊只证明后一支方向。

计分：OpenAlex 1950–2024 · polar-science (T1(Elite+Top10%+>50), n=889) + water-resources (V5-T2(GlobalTop1%+>50), n=9044)；各主题按最高机构计数归一化后等权平均；专题检索 polar science / water resources，可识别署名 111/285 篇；基础样本权重 50%。复核专题或期刊文献共 664 篇；选刊 Water Resources Research。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Tsinghua 清华大学 (中)|63.22|19|[10.3390/su11133735](https://doi.org/10.3390/su11133735) · [10.2166/wh.2016.132](https://doi.org/10.2166/wh.2016.132) · [10.1029/2024ef005565](https://doi.org/10.1029/2024ef005565)|
|2|Arizona 亚利桑那大学 (美)|60.64|26|[10.3390/w8080350](https://doi.org/10.3390/w8080350) · [10.1029/2002wr001642](https://doi.org/10.1029/2002wr001642) · [10.1029/2020wr028091](https://doi.org/10.1029/2020wr028091)|
|3|Utrecht University 乌得勒支大学 (荷)|60.63|11|[10.1080/07900627.2019.1566055](https://doi.org/10.1080/07900627.2019.1566055) · [10.1029/2024ef005565](https://doi.org/10.1029/2024ef005565) · [10.1029/2006wr005653](https://doi.org/10.1029/2006wr005653)|
|4|UW 华盛顿大学 (美)|56.62|8|[10.1029/2010wr010090](https://doi.org/10.1029/2010wr010090) · [10.1029/2018wr023903](https://doi.org/10.1029/2018wr023903) · [10.1002/2015wr017198](https://doi.org/10.1002/2015wr017198)|
|5|ETH 苏黎世联邦理工 (瑞士)|56.51|10|[10.1002/2015wr017534](https://doi.org/10.1002/2015wr017534) · [10.1002/2017wr021431](https://doi.org/10.1002/2017wr021431) · [10.1029/2008wr006912](https://doi.org/10.1029/2008wr006912)|
|6|Hunan University 湖南大学 (中)|50.00|3|[10.4028/www.scientific.net/amm.321-324.775](https://doi.org/10.4028/www.scientific.net/amm.321-324.775) · [10.3390/w15203630](https://doi.org/10.3390/w15203630) · [10.3390/w17213153](https://doi.org/10.3390/w17213153)|
|7|CU Boulder 科罗拉多大学博尔德 (美)|48.94|14|[10.1029/2005wr004387](https://doi.org/10.1029/2005wr004387) · [10.1029/2007wr006735](https://doi.org/10.1029/2007wr006735) · [10.1029/2018wr023903](https://doi.org/10.1029/2018wr023903)|
|8|HIT 哈尔滨工业大学 (中)|47.81|5|[10.4028/www.scientific.net/amr.518-523.918](https://doi.org/10.4028/www.scientific.net/amr.518-523.918) · [10.1039/c6ta00969g](https://doi.org/10.1039/c6ta00969g) · [10.4028/www.scientific.net/amr.179-180.1272](https://doi.org/10.4028/www.scientific.net/amr.179-180.1272)|

### 68 碳捕集与环境工程

碳捕集与环境工程分别检索；同名环境工程研究所须结合地区核对。

计分：OpenAlex 1950–2024 · env-carbon (T1(Elite+Top10%+>50), n=2026)；专题检索 carbon capture / environmental engineering，可识别署名 286/494 篇；基础样本权重 50%。复核专题或期刊文献共 371 篇；选刊 Environmental Science。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|ETH 苏黎世联邦理工 (瑞士)|72.33|5|[10.1021/acs.est.1c03263](https://doi.org/10.1021/acs.est.1c03263) · [10.1039/d4cs00923a](https://doi.org/10.1039/d4cs00923a) · [10.1002/adma.202412555](https://doi.org/10.1002/adma.202412555)|
|2|Stanford 斯坦福大学 (美)|72.16|16|[10.1287/mnsc.1100.1268](https://doi.org/10.1287/mnsc.1100.1268) · [10.1146/annurev-environ-032112-095222](https://doi.org/10.1146/annurev-environ-032112-095222) · [10.1146/annurev-chembioeng-060713-040100](https://doi.org/10.1146/annurev-chembioeng-060713-040100)|
|3|Michigan 密歇根大学 (美)|64.29|2|[10.1115/1.4040193](https://doi.org/10.1115/1.4040193) · [10.1021/acsestwater.0c00197](https://doi.org/10.1021/acsestwater.0c00197)|
|4|PNNL 太平洋西北国家实验室 (美)|62.04|11|[10.1080/01621459.2016.1190279](https://doi.org/10.1080/01621459.2016.1190279) · [10.1002/cssc.202101350](https://doi.org/10.1002/cssc.202101350) · [10.1002/ghg.1422](https://doi.org/10.1002/ghg.1422)|
|5|ASU 亚利桑那州立大学 (美)|58.23|5|[10.1021/jacs.6b10806](https://doi.org/10.1021/jacs.6b10806) · [10.1002/marc.202401073](https://doi.org/10.1002/marc.202401073) · [10.1021/acsapm.3c02850](https://doi.org/10.1021/acsapm.3c02850)|
|6|MIT 麻省理工学院 (美)|54.74|2|[10.1021/acsenergylett.5c00452](https://doi.org/10.1021/acsenergylett.5c00452) · [10.1021/jacs.1c10656](https://doi.org/10.1021/jacs.1c10656)|
|7|CMU 卡内基梅隆大学 (美)|51.71|4|[10.1021/acs.iecr.5c00695](https://doi.org/10.1021/acs.iecr.5c00695) · [10.1021/acs.iecr.4c02991](https://doi.org/10.1021/acs.iecr.4c02991) · [10.1073/pnas.1719695115](https://doi.org/10.1073/pnas.1719695115)|
|8|Penn State 宾夕法尼亚州立大学 (美)|50.00|5|[10.1021/acs.energyfuels.4c00138](https://doi.org/10.1021/acs.energyfuels.4c00138) · [10.1021/am502712a](https://doi.org/10.1021/am502712a) · [10.38126/jspg270106](https://doi.org/10.38126/jspg270106)|

### 69 作物育种与农业生物

育种与作物科学分别取样，区分农业科学院与农业大学。

计分：OpenAlex 1950–2024 · crop-science (T1(Elite+Top10%+>50), n=891)；专题检索 plant breeding / crop science，可识别署名 115/281 篇；基础样本权重 50%。复核专题或期刊文献共 543 篇；选刊 Crop Science。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Wageningen 瓦赫宁根大学 (荷)|57.94|3|[10.3390/agronomy11061163](https://doi.org/10.3390/agronomy11061163) · [10.1177/00307270241277219](https://doi.org/10.1177/00307270241277219) · [10.3390/plants12040779](https://doi.org/10.3390/plants12040779)|
|2|CAAS 中国农业科学院 (中)|46.15|7|[10.1093/genetics/iyae161](https://doi.org/10.1093/genetics/iyae161) · [10.1111/jipb.13603](https://doi.org/10.1111/jipb.13603) · [10.1080/23802359.2018.1561225](https://doi.org/10.1080/23802359.2018.1561225)|
|3|SLU 瑞典农业科学大学 (瑞典)|43.12|4|[10.3390/d9030027](https://doi.org/10.3390/d9030027) · [10.3390/crops4040046](https://doi.org/10.3390/crops4040046) · [10.1080/21645698.2021.1921544](https://doi.org/10.1080/21645698.2021.1921544)|
|4|UWA 西澳大学 (澳)|43.04|4|[10.2135/cropsci2003.1457](https://doi.org/10.2135/cropsci2003.1457) · [10.1111/pbr.12026](https://doi.org/10.1111/pbr.12026) · [10.1071/ar05088](https://doi.org/10.1071/ar05088)|
|5|University of Guelph 圭尔夫大学 (加)|41.49|3|[10.2135/cropsci2000.403597x](https://doi.org/10.2135/cropsci2000.403597x) · [10.2135/cropsci1999.3961597x](https://doi.org/10.2135/cropsci1999.3961597x) · [10.2135/cropsci2007.04.0010ipbs](https://doi.org/10.2135/cropsci2007.04.0010ipbs)|
|6|Iowa State University 爱荷华州立大学 (美)|36.40|6|[10.1002/agj2.70170](https://doi.org/10.1002/agj2.70170) · [10.1002/csc2.20189](https://doi.org/10.1002/csc2.20189) · [10.2135/cropsci1999.3961622x](https://doi.org/10.2135/cropsci1999.3961622x)|
|7|Cornell 康奈尔大学 (美)|34.20|5|[10.1002/ppj2.20012](https://doi.org/10.1002/ppj2.20012) · [10.1111/gcb.16552](https://doi.org/10.1111/gcb.16552) · [10.2135/cropsci2005.0437](https://doi.org/10.2135/cropsci2005.0437)|
|8|Florida 佛罗里达大学 (美)|33.74|2|[10.1002/csc2.20935](https://doi.org/10.1002/csc2.20935) · [10.2135/cropsci2007.04.0013ipbs](https://doi.org/10.2135/cropsci2007.04.0013ipbs)|

### 70 精准农业与智慧农机

精准农业与农业机器人分别取证，不以农机企业规模评价院校。

计分：OpenAlex 1950–2024 · precision-agri (T1(Elite+Top10%+>50), n=112)；专题检索 precision agriculture / agricultural robotics，可识别署名 112/279 篇；基础样本权重 50%。复核专题或期刊文献共 261 篇；选刊 Precision Agriculture。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Wageningen 瓦赫宁根大学 (荷)|69.59|2|[10.3390/land13111758](https://doi.org/10.3390/land13111758) · [10.3390/su9101863](https://doi.org/10.3390/su9101863)|
|2|Florida 佛罗里达大学 (美)|63.62|3|[10.13005/ojc/410437](https://doi.org/10.13005/ojc/410437) · [10.3390/agronomy11101951](https://doi.org/10.3390/agronomy11101951) · [10.1080/22797254.2019.1655997](https://doi.org/10.1080/22797254.2019.1655997)|
|3|Purdue 普渡大学 (美)|55.64|2|[10.3390/agriculture13010163](https://doi.org/10.3390/agriculture13010163) · [10.1080/22797254.2019.1655997](https://doi.org/10.1080/22797254.2019.1655997)|
|4|University of Bonn 波恩大学 (德)|51.07|3|[10.1094/pdis-03-15-0340-fe](https://doi.org/10.1094/pdis-03-15-0340-fe) · [10.1002/jpln.201800670](https://doi.org/10.1002/jpln.201800670) · [10.1002/jpln.202100031](https://doi.org/10.1002/jpln.202100031)|
|5|CAU 中国农业大学 (中)|41.15|3|[10.3390/agriculture15060582](https://doi.org/10.3390/agriculture15060582) · [10.3390/plants14040499](https://doi.org/10.3390/plants14040499) · [10.4028/www.scientific.net/amm.543-547.1567](https://doi.org/10.4028/www.scientific.net/amm.543-547.1567)|
|6|University of Guelph 圭尔夫大学 (加)|39.90|2|[10.3390/app11167518](https://doi.org/10.3390/app11167518) · [10.3390/agronomy8050078](https://doi.org/10.3390/agronomy8050078)|
|7|PoliTO 都灵理工大学 (意)|39.10|2|[10.3390/machines10050321](https://doi.org/10.3390/machines10050321) · [10.3390/s20092530](https://doi.org/10.3390/s20092530)|
|8|CNR 意大利国家研究委员会 (意)|25.15|3|[10.3390/rs15071917](https://doi.org/10.3390/rs15071917) · [10.3390/rs13061219](https://doi.org/10.3390/rs13061219) · [10.3390/s20092530](https://doi.org/10.3390/s20092530)|

### 71 现代畜牧与水产养殖

畜牧育种和水产养殖分别检索，水产期刊只验证其中一支。

计分：OpenAlex 1950–2024 · livestock-animal (V5-T2(GlobalTop1%+>50), n=10493) + aquaculture (T1(Elite+Top10%+>50), n=3273)；各主题按最高机构计数归一化后等权平均；专题检索 animal breeding / aquaculture，可识别署名 160/338 篇；基础样本权重 50%。复核专题或期刊文献共 483 篇；选刊 Aquaculture。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Florida 佛罗里达大学 (美)|71.85|11|[10.1080/23308249.2019.1678111](https://doi.org/10.1080/23308249.2019.1678111) · [10.1111/raq.12465](https://doi.org/10.1111/raq.12465) · [10.1080/23308249.2020.1782342](https://doi.org/10.1080/23308249.2020.1782342)|
|2|USDA-ARS 美国农业研究局 (美)|63.16|4|[10.1093/tas/txab181](https://doi.org/10.1093/tas/txab181) · [10.1111/jwas.12714](https://doi.org/10.1111/jwas.12714) · [10.1111/raq.12365](https://doi.org/10.1111/raq.12365)|
|3|Wageningen 瓦赫宁根大学 (荷)|62.05|5|[10.1093/femsec/fix161](https://doi.org/10.1093/femsec/fix161) · [10.1111/raq.12804](https://doi.org/10.1111/raq.12804) · [10.1080/13657305.2024.2301996](https://doi.org/10.1080/13657305.2024.2301996)|
|4|Stirling 斯特灵大学 (英)|61.03|18|[10.1111/jwas.12714](https://doi.org/10.1111/jwas.12714) · [10.1002/naaq.10067](https://doi.org/10.1002/naaq.10067) · [10.1111/raq.12347](https://doi.org/10.1111/raq.12347)|
|5|Cornell 康奈尔大学 (美)|55.50|2|[10.1111/raq.12535](https://doi.org/10.1111/raq.12535) · [10.1093/af/vfae011](https://doi.org/10.1093/af/vfae011)|
|6|OUC 中国海洋大学 (中)|51.82|6|[10.1021/acs.est.9b03340](https://doi.org/10.1021/acs.est.9b03340) · [10.1111/raq.12183](https://doi.org/10.1111/raq.12183) · [10.1002/ppp3.10190](https://doi.org/10.1002/ppp3.10190)|
|7|CAU 中国农业大学 (中)|51.05|8|[10.1111/raq.12270](https://doi.org/10.1111/raq.12270) · [10.1111/raq.12388](https://doi.org/10.1111/raq.12388) · [10.1111/raq.13001](https://doi.org/10.1111/raq.13001)|
|8|Texas A&M 德州农工大学 (美)|48.02|4|[10.1093/af/vfae014](https://doi.org/10.1093/af/vfae014) · [10.3390/su17115084](https://doi.org/10.3390/su17115084) · [10.1021/acssuschemeng.0c06375](https://doi.org/10.1021/acssuschemeng.0c06375)|

### 72 食品工程与生物制造

食品工程和食品生物技术分别取样，论文指标不等于食品加工产能。

计分：OpenAlex 1950–2024 · food-science (T1(Elite+Top10%+>50), n=4898)；专题检索 food engineering / food biotechnology / food processing / food preservation / food fermentation / food drying，可识别署名 484/1032 篇；基础样本权重 50%。复核专题或期刊文献共 575 篇；选刊 Food Engineering。

|名次|机构|综合分|另取署名文献数|示例 DOI|
|---:|---|---:|---:|---|
|1|Jiangnan University 江南大学 (中)|92.41|7|[10.3390/foods14142485](https://doi.org/10.3390/foods14142485) · [10.1111/jtxs.12700](https://doi.org/10.1111/jtxs.12700) · [10.1111/1541-4337.12545](https://doi.org/10.1111/1541-4337.12545)|
|2|CAU 中国农业大学 (中)|50.19|22|[10.1111/1541-4337.12745](https://doi.org/10.1111/1541-4337.12745) · [10.1080/87559129.2025.2609584](https://doi.org/10.1080/87559129.2025.2609584) · [10.1111/1541-4337.12978](https://doi.org/10.1111/1541-4337.12978)|
|3|CAAS 中国农业科学院 (中)|47.03|21|[10.5458/jag.jag.jag-2016_017](https://doi.org/10.5458/jag.jag.jag-2016_017) · [10.1080/03067319.2024.2331019](https://doi.org/10.1080/03067319.2024.2331019) · [10.1080/10408398.2020.1825925](https://doi.org/10.1080/10408398.2020.1825925)|
|4|Jiangsu University 江苏大学 (中)|41.68|14|[10.3390/foods12214027](https://doi.org/10.3390/foods12214027) · [10.3390/foods14132360](https://doi.org/10.3390/foods14132360) · [10.3390/foods14132168](https://doi.org/10.3390/foods14132168)|
|5|UMass Amherst 马萨诸塞大学阿默斯特 (美)|40.73|7|[10.1111/1541-4337.12880](https://doi.org/10.1111/1541-4337.12880) · [10.1080/10408398.2021.1881435](https://doi.org/10.1080/10408398.2021.1881435) · [10.1016/j.fbp.2013.01.003](https://doi.org/10.1016/j.fbp.2013.01.003)|
|6|SCUT 华南理工大学 (中)|36.92|22|[10.3390/foods10061430](https://doi.org/10.3390/foods10061430) · [10.1007/s11947-014-1326-6](https://doi.org/10.1007/s11947-014-1326-6) · [10.1016/j.tifs.2021.02.041](https://doi.org/10.1016/j.tifs.2021.02.041)|
|7|BTBU 北京工商大学 (中)|36.05|13|[10.1080/10408398.2020.1825925](https://doi.org/10.1080/10408398.2020.1825925) · [10.3390/foods14193405](https://doi.org/10.3390/foods14193405) · [10.4028/www.scientific.net/amm.437.941](https://doi.org/10.4028/www.scientific.net/amm.437.941)|
|8|NEAU 东北农业大学 (中)|32.35|3|[10.1016/j.fbio.2024.105444](https://doi.org/10.1016/j.fbio.2024.105444) · [10.1016/j.ijbiomac.2025.143674](https://doi.org/10.1016/j.ijbiomac.2025.143674) · [10.1016/j.fm.2024.104534](https://doi.org/10.1016/j.fm.2024.104534)|
