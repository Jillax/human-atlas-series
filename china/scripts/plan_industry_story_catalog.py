"""Content taxonomy for the third film: regional strengths and industry chains.

This is an editorial candidate catalog, not a claim that all statistics have
been obtained. It leaves the current rendered 60-page data untouched.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / 'scripts/parts'

# Chapters are narrative groupings, not statistical industry divisions.
# One row identifies a distinct map topic; measurements and locations are
# chosen for that topic rather than forced into a common revenue denominator.
CHAPTERS = [
 ('01', '粮食种植与特色农业', '哪些地方承担粮食供给，哪些地方形成特色作物优势？',
  '稻米;小麦;玉米;大豆;薯类与杂粮;蔬菜;水果;茶叶种植与初制;棉花;油料作物（不含单列的大豆）;糖料作物;花卉苗木;种子生产与制种;设施农业',
  '以作物生产地为主；种子研发、制种与设施种植各用对应指标，茶叶深加工另归食品章。'),
 ('02', '畜牧水产与林竹资源', '牧场、渔场和森林资源怎样形成不同地方的产业底座？',
  '生猪养殖;肉牛养殖;奶牛与生鲜乳;养羊业;肉禽与蛋禽;海洋捕捞;淡水捕捞;海水养殖;淡水养殖;林木培育与木材采运;竹资源与竹材采运;林下经济',
  '养殖和采运看资源与生产地；肉乳水产加工、木竹制品分别进入下游章节。'),
 ('03', '能源供给与电力版图', '能源在哪里生产，电力怎样支撑全国生产生活？',
  '煤炭开采与洗选;原油开采;常规天然气开采;页岩气与煤层气;火力发电;水力发电;核电运营;陆上风电;海上风电;光伏发电;生物质与其他发电;跨区域电力输送;储能电站运营',
  '开采、发电、输送和储能运营分别统计；不拿发电量表示设备制造实力。'),
 ('04', '战略矿产与金属工业', '资源所在地与冶炼加工基地如何分工？',
  '铁矿采选;铜矿采选;铝土矿采选;铅锌矿采选;锂资源开发;稀土资源开发;钨钼锑等战略矿产;黄金等贵金属矿采选;普通钢铁冶炼;特钢与不锈钢;铜冶炼与铜加工;电解铝与铝加工;铅锌冶炼;镍钴等有色冶炼;稀土冶炼分离与功能材料',
  '同一金属按矿山、冶炼和加工看区位差异；总览和细分不重复计入排名。'),
 ('05', '石化化工与高性能材料', '大宗原料怎样进入精细化工和高性能材料链条？',
  '原油炼化;焦化与煤化工;基础石化原料;基础化学原料;化肥;农药;涂料油墨与胶黏剂;美妆与个人护理品制造;洗涤与清洁用品制造;合成树脂与工程塑料;合成橡胶;橡胶与塑料制品;高性能膜材料;碳纤维与复合材料;电子化学品',
  '新材料必须落到具体产品；锂电专用材料归新能源章，避免一份业务跨章重复。'),
 ('06', '建材造纸与基础加工', '哪些基础材料和加工集群托住建筑与制造业？',
  '水泥与熟料;建筑平板玻璃;建筑陶瓷;特种陶瓷;玻璃纤维;耐火材料;石墨与碳素材料;木材加工与人造板;竹木制品;纸浆与造纸;纸制品与纸包装;包装印刷',
  '光伏玻璃归新能源制造；家具归家居；纸制包装和印刷按加工环节分别观察。'),
 ('07', '新能源装备与电池产业链', '新能源产业链的材料、部件和整机分别集中在哪里？',
  '光伏硅料;光伏硅片;光伏电池片;光伏组件;逆变器;光伏玻璃与辅材;风电整机;风电关键零部件;动力电池;储能电池;正负极材料;电解液与隔膜;氢能装备与燃料电池',
  '制造看工厂与相关产品业务；新能源整车归汽车章，电站运营归能源章。'),
 ('08', '工业装备与精密制造', '中国的生产工具、关键设备和精密制造能力分布在哪里？',
  '金属切削机床;金属成形机床;工业机器人本体;机器人关键零部件;工业自动化与产线集成;工程机械;矿山与冶金装备;农业机械;泵阀与压缩机;轴承传动与紧固件;电梯与起重输送设备;发电机组与重型燃机;核电装备;输变电与特高压装备;激光器与激光设备;增材制造设备;工业仪器与分析检测设备;工业传感器',
  '关键部件、本体、集成服务可分别成图；半导体设备和医疗器械归各自产业链章。'),
 ('09', '汽车与地面交通装备', '整车、零部件与轨道装备形成了怎样的制造网络？',
  '燃油乘用车;新能源汽车整车;商用汽车;汽车传统零部件;智能驾驶硬件与车载系统;轮胎;铁路机车;高速动车组;城市轨道车辆;轨道交通关键配套;摩托车;自行车与电动自行车',
  '汽车总量可作章内总览，不与新能源子项重复排名；电池主制造链归新能源章。'),
 ('10', '空天海洋与无人装备', '船舶、飞机、航天器与无人装备背后有哪些区域分工？',
  '船舶制造;船舶动力与配套;海洋工程装备;民用飞机制造;航空发动机;航空关键零部件;运载火箭与发射服务;卫星制造;卫星运营与遥感应用;北斗导航与位置服务;消费级无人机;工业级无人机;通用航空与新型低空飞行器;低空运营与行业应用',
  '制造与运营分别明示，军民用范围分别说明；低空运营另挂专题关联。'),
 ('11', '半导体与电子硬件', '从芯片到终端，哪些地区承担设计、制造、配套和装配？',
  '集成电路设计;晶圆制造;封装与测试;半导体设备;半导体材料;显示面板;光学与光电器件;印制电路板;电子元件;手机与智能终端;计算机与服务器制造;消费级智能穿戴;通信网络设备;光通信器件与设备',
  '按产业链组织而非照搬统计门类；设计与制造各有主归属，不用芯片块数概括全链。'),
 ('12', '软件算力与数字产业', '数字产业的设施、软件、平台和应用分别依托哪些地方？',
  '数据中心与算力设施;云计算与算力服务;基础软件;工业软件;企业应用软件;网络安全;信息技术服务;人工智能相关业务;电商平台;社交与内容平台;生活服务与出行平台',
  '数据中心标实际机房位置，服务与研发标业务归属；AI必须写清相关业务范围。'),
 ('13', '纺织鞋服与特色轻工', '哪些城市和县域依靠细分产品形成产业集群？',
  '棉纺织;毛麻丝纺织;涤纶锦纶等常规化纤;家纺;产业用纺织品;服装制造;针织与袜业;婚纱礼服;制鞋;皮革与箱包;拉链纽扣等服装辅料;玩具与潮玩;文具;乐器;眼镜;假发;伞具;珠宝首饰与工艺品;体育用品制造',
  '这一章专门容纳有地区辨识度的特色集群；细分产品有独立证据才制作份额图。'),
 ('14', '食品酒饮与地方风味', '农产品怎样转化为食品工业和地方品牌？',
  '粮油加工;制糖;肉类加工;乳制品加工;水产品加工;果蔬与特色食品加工;饲料;宠物食品;调味品;休闲与方便食品;预制食品;白酒;啤酒;葡萄酒与其他酒;饮料与包装饮用水;精制茶与茶产品;烟草制品',
  '原料产地与加工基地对照；风味品牌作为叙事，份额用明确产品或业务统计。'),
 ('15', '家电家居与日用消费', '日常用品背后的制造集群集中在哪里？',
  '空调;冰箱与冷柜;洗衣机;厨卫电器;小家电;照明与灯具;定制家具;软体与其他家具;卫浴与家居五金;宠物用品;日用杂品',
  '陶瓷卫浴等可按最终用途归本章，建材章不重复纳入同一业务；普通五金加工与家居五金区分。'),
 ('16', '生物医药与医疗健康', '药物、器械、研发服务和医疗资源如何形成产业集群？',
  '化学原料药;化学制剂;生物药与疫苗;中药材种植;中药饮片与中成药;医药研发与生产外包;医学影像设备;治疗与生命支持设备;医疗耗材;体外诊断;医疗服务集群',
  '药材、制药、器械和医疗服务分开；创新药是业务属性，不用全部化药收入代替。'),
 ('17', '交通物流与重大工程', '交通枢纽、物流网络和工程建设怎样把各地连接起来？',
  '港口集装箱运输;港口大宗货物运输;航运经营与海事服务;航空货运与机场枢纽;铁路货运与陆港;公路物流与多式联运;仓储与冷链;快递;房屋建筑;铁路道路与桥隧工程;水利港口与能源工程;建筑安装与装饰',
  '港口吞吐量、运输经营收入、建筑企业产值、项目所在地分开；基建不替代装备制造。'),
 ('18', '商贸金融与专业服务', '哪些地方组织商品、资金和专业服务的全国流动？',
  '专业批发市场与小商品贸易;大宗商品贸易;商超与连锁零售;跨境电商;免税零售;会展服务;银行与金融服务;证券基金与资产管理;保险;支付与金融科技;工业设计与工程设计;检验检测与认证;研发与技术转化服务;法律会计与管理咨询;人力资源与服务外包;广告营销与商务服务;房地产开发与物业服务',
  '只按具体服务活动组织；教育科研资源作为研发专题的支撑视角，不另列行政机构名录。'),
 ('19', '文旅传媒与数字内容', '自然文化资源、内容生产和消费服务形成了哪些地方优势？',
  '自然景区与度假旅游;历史文化旅游;旅行社与旅游组织服务;酒店与民宿;餐饮与地方餐饮品牌;文旅演艺;影视制作;电影院线;动漫与数字内容;数字游戏;新闻出版;体育赛事与休闲娱乐',
  '景区、住宿、餐饮、演艺和内容生产分别用对应指标；旅游总览不与分项相加。'),
 ('20', '环保循环与城市产业服务', '资源回收、污染治理和城市运行形成哪些专业化产业？',
  '环保装备制造;水处理与供水运营;固废与危废处理;再生金属加工;废塑料与废纸再生;动力电池回收利用;城市燃气与供热运营;园林与生态修复服务;家政与生活服务产业;宠物服务;养老照护服务',
  '将制造、治理运营和生活服务分别定义；电池回收不混入新电池制造产量。'),
]

# Existing -> new chapters. A multi-chapter mapping is an explicit split, not
# replication of the old share percentages into the proposed child topics.
MAPPING = {
 'grain-seeds':['01'], 'vegetables-fruits':['01'], 'livestock-dairy':['02','14'],
 'marine-fishery':['02','14'], 'tea-specialty':['01','14'], 'cotton-sugar-oil':['01'],
 'forestry-bamboo':['02','06'], 'coal-energy':['03','05'], 'oil-gas':['03','05'],
 'rare-earth-minerals':['04'], 'hydropower':['03'], 'solar-pv':['07'],
 'wind-power':['03','07'], 'nuclear-uhv':['03','08'], 'steel-special':['04'],
 'petrochem-fine':['05'], 'cement-glass':['06','07'], 'aluminum-copper':['04'],
 'lithium-battery':['07'], 'advanced-materials':['05'], 'rubber-tires':['05','09','15'],
 'paper-packaging':['06'], 'cnc-machine-tools':['08'], 'construction-machinery':['08'],
 'industrial-robotics':['08'], 'power-turbines':['08'], 'laser-additive':['08'],
 'instruments-sensors':['08'], 'agri-machinery':['08'], 'general-machinery':['08'],
 'nev-auto':['09'], 'auto-parts-adas':['09'], 'high-speed-rail':['09'],
 'shipbuilding-marine':['10'], 'aviation-c919':['10'], 'commercial-space':['10'],
 'uav-low-altitude':['10'], 'semiconductors':['11'], 'display-opto':['11'],
 'consumer-electronics':['11'], 'telecom-5g':['11'], 'compute-east-west':['12'],
 'ai-software':['12'], 'ecommerce-platforms':['12','18'], 'textile-apparel':['13'],
 'smart-appliances':['15'], 'furniture-home':['15'], 'smallgoods-toys':['13','15','18'],
 'food-beverages':['14'], 'baijiu-brewing':['14'], 'biopharma':['16'],
 'tcm-herbs':['16'], 'medical-devices':['16'], 'finance-capital':['18'],
 'ports-shipping':['17'], 'express-logistics':['17'], 'mega-infrastructure':['17'],
 'expo-dutyfree':['18'], 'culture-tourism':['19'], 'film-gaming':['19'],
}


def main():
    current=json.loads((ROOT/'web/data/full_60_data.json').read_text(encoding='utf-8'))
    assert set(MAPPING)=={f['slug'] for f in current['fields']}
    chapters=[]
    names=[]
    for code,title,question,topics,boundary in CHAPTERS:
        tracks=[]
        for i,name in enumerate(topics.split(';'),1):
            names.append(name)
            tracks.append({'id':f'{code}-{i:02d}','name':name,'data_status':'candidate_needs_topic_specific_audit'})
        chapters.append({'id':code,'name':title,'audience_question':question,
                         'boundary':boundary,'tracks':tracks})
    assert len(names)==len(set(names)), 'Duplicate primary track names'
    scheme={
      'name':'中国各产业版图分布图谱：区域优势与产业链分工目录 V3',
      'date':'2026-11-28','status':'内容分类候选方案；正式60页数据暂未切换',
      'purpose':'让观众看见各省、城市、产业集群与企业承担的产业分工，展示地方王牌产业、隐形冠军和完整产业网络。',
      'structure':['叙事板块','可独立成图的产业赛道','省域—城市集群—企业—产业链位置'],
      'chapter_count':len(chapters),'candidate_track_count':len(names),
      'count_note':'赛道数是本版清单的自然结果，不是目标上限；不能据此声称已取得全部数据。',
      'chapters':chapters,
      'editorial_rules':[
       '行业代码只作后台口径校验；展示目录按观众可理解的产业赛道组织。',
       '每个赛道说明全国分布、代表城市集群、关键企业及上下游位置；有证据再解释区位成因。',
       '能形成不同区域格局或承担不同链条环节的赛道可以单列；同义题、空泛概念不凑数。',
       '生产制造、设施运营、服务应用分别设置指标；已有母题份额不直接分配给新子题。',
       '跨主题可以关联同一赛道，但只保留一个主目录入口。',
       '总览、子项和不同指标不重复计入地区冠军数；有多地经营的企业不自动代表注册地生产。',
       '地方特色产业有独立指标就成图；仅有个别案例时可做集群插页，不编造全国占比。',
       '港澳台按相应赛道的实际产业纳入；可比数据不足时明示覆盖范围。',
      ],
      'cross_chapter_links':[
       {'theme':'低空产业','tracks':'无人机与飞行器制造、通信导航、运营应用'},
       {'theme':'海洋产业','tracks':'海水养殖、海洋捕捞、海上风电、船舶海工、港口航运'},
       {'theme':'智能制造','tracks':'工业软件、机器人、数控机床、传感器、工业自动化'},
       {'theme':'半导体全链','tracks':'设计、制造、封测、设备、材料及下游应用'},
       {'theme':'银发与健康','tracks':'药械、医疗服务、养老照护及相关消费'},
       {'theme':'绿色循环','tracks':'新能源、节能设备、污染治理、回收再生'},
      ],
      'old_60_mapping':[{'slug':f['slug'],'name':f['name_zh'],'new_chapter_ids':MAPPING[f['slug']]} for f in current['fields']],
      'retired_scheme':'classification_scheme_v2.json：统计目录方案已撤回，不作为本片展示分类',
    }
    out=PARTS/'classification_scheme_v3_story.json'
    out.write_text(json.dumps(scheme,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    old=PARTS/'classification_scheme_v2.json'
    if old.exists():
        d=json.loads(old.read_text(encoding='utf-8'))
        d['status']='已撤回：不符合第三部视频立意；不得作为本片展示目录'
        d['replacement']='classification_scheme_v3_story.json'
        old.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('chapters',len(chapters),'candidate tracks',len(names),'existing entries mapped',len(MAPPING))
    for c in chapters:print(c['id'],c['name'],len(c['tracks']))
    print(out)


if __name__=='__main__':
    main()
