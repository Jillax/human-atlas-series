"""Read-only review of production data; writes a separate proposed expansion.

Industry names below use the GB/T 4754 coverage framework. Topic leaves and
required measures are editorial proposals, not claims that data were acquired.
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'web/data/full_60_data.json'
AUDIT = ROOT / 'scripts/parts/codex_representative_audit_2024.json'
OUT = ROOT / 'scripts/parts/industry_coverage_review_20261128.json'
CANVAS = Path('C:/Users/25382/.cursor/projects/d-03/canvases/china-industry-coverage-review.canvas.tsx')

SOURCES = [
    ['国民经济行业分类及2019修改单', 'https://www.stats.gov.cn/sj/tjbz/gjtjbz/202302/t20230213_1902779.html'],
    ['国家统计局：20门类、97大类及分类说明', 'https://www.stats.gov.cn/zs/tjws/tjbz/202301/t20230101_1903769.html'],
    ['中国统计年鉴2025编者说明：数据年与地域口径', 'https://www.stats.gov.cn/sj/ndsj/2025/html/note.htm'],
    ['第五次经济普查：分区域单位和从业人员', 'https://www.stats.gov.cn/sj/zxfb/202412/t20241226_1957890.html'],
    ['工业统计范围与协会口径差异', 'https://www.stats.gov.cn/hd/cjwtjd/202302/t20230207_1902277.html'],
    ['工信部2024电子信息制造业运行情况', 'https://www.miit.gov.cn/jgsj/yxj/xxfb/art/2025/art_805e7edc1e5444e9b2008354600487aa.html'],
    ['香港政府统计处：四个主要行业增加值', 'https://www.censtatd.gov.hk/en/web_table.html?id=655-82101'],
    ['数字经济、战新产业等派生分类说明', 'https://www.stats.gov.cn/zs/flfg/tjf/202409/t20240910_1956373.html'],
]

# Each major group has suggested map topics. Parent/child topics are never
# additive championship votes. Codes are the coverage backbone, not a claim
# that every proposed leaf has a one-to-one four-digit statistical code.
TAXONOMY = [
 ('A', '农、林、牧、渔业', [
  ('01', '农业', '稻谷、小麦、玉米、大豆、薯类及杂粮、蔬菜、果用瓜、水果、棉花、油料、糖料、茶园与鲜叶、烟叶、花卉苗木、中药材种植、种子生产、设施种植'),
  ('02', '林业', '森林培育与经营、木材采运、竹材采运、林下经济与林产品'),
  ('03', '畜牧业', '生猪、肉牛、奶牛、羊、肉禽、蛋禽、其他特色养殖'),
  ('04', '渔业', '海洋捕捞、淡水捕捞、海水养殖、淡水养殖、水产苗种'),
  ('05', '农林牧渔专业及辅助性活动', '农业机械化服务、植保及农业托管、农林牧渔辅助服务'),
 ]),
 ('B', '采矿业', [
  ('06', '煤炭开采和洗选业', '原煤开采、煤炭洗选'),
  ('07', '石油和天然气开采业', '原油开采、常规天然气、页岩气及煤层气'),
  ('08', '黑色金属矿采选业', '铁矿、锰矿及铬矿'),
  ('09', '有色金属矿采选业', '铜矿、铝土矿、铅锌矿、镍钴矿、锂矿、稀土矿、钨钼矿、金银矿'),
  ('10', '非金属矿采选业', '石灰石及建筑石料、石英及硅质原料、磷矿、石墨、其他非金属矿'),
  ('11', '开采专业及辅助性活动', '油气勘探与油田服务、矿山勘探及开采服务'),
  ('12', '其他采矿业', '其他采矿活动及可单列细分'),
 ]),
 ('C', '制造业', [
  ('13', '农副食品加工业', '粮食加工、食用油加工、制糖、饲料、屠宰及肉类加工、水产品加工、果蔬加工'),
  ('14', '食品制造业', '乳制品、烘焙及休闲食品、方便及预制食品、调味品、其他食品'),
  ('15', '酒饮料和精制茶制造业', '白酒、啤酒、葡萄酒及其他酒、饮用水及软饮料、精制茶'),
  ('16', '烟草制品业', '卷烟及烟草制品'),
  ('17', '纺织业', '棉纺织、毛纺织、麻纺织、丝绸、化纤织造、产业用纺织品、针织及家纺'),
  ('18', '纺织服装服饰业', '服装制造、服饰制造'),
  ('19', '皮革毛皮羽毛及其制品和制鞋业', '制鞋、皮革及毛皮制品、羽绒制品、箱包'),
  ('20', '木材加工和木竹藤棕草制品业', '木材加工与人造板、竹木制品、木建筑构件'),
  ('21', '家具制造业', '木质及定制家具、金属及其他家具、软体家具'),
  ('22', '造纸和纸制品业', '纸浆、机制纸及纸板、纸制包装与生活用纸'),
  ('23', '印刷和记录媒介复制业', '包装印刷、出版物及其他印刷、记录媒介复制'),
  ('24', '文教工美体育和娱乐用品制造业', '文具及办公用品、玩具、珠宝及工艺品、乐器、体育及健身用品、游艺器材'),
  ('25', '石油煤炭及其他燃料加工业', '炼油、焦化、煤制燃料及其他燃料加工'),
  ('26', '化学原料和化学制品制造业', '基础化学原料、乙烯及石化原料、化肥、农药、涂料油墨及胶黏剂、合成树脂与合成橡胶、日用化学品、电子及其他专用化学品'),
  ('27', '医药制造业', '化学原料药、化学制剂、生物药及疫苗、中成药、中药饮片、医药辅料'),
  ('28', '化学纤维制造业', '涤纶、锦纶、粘胶及其他再生纤维、碳纤维及高性能纤维'),
  ('29', '橡胶和塑料制品业', '轮胎、其他橡胶制品、塑料包装与薄膜、塑料管材及其他塑料制品'),
  ('30', '非金属矿物制品业', '水泥及熟料、平板及光伏玻璃、建筑陶瓷、特种陶瓷、玻璃纤维、耐火材料、石墨及碳素制品、其他建材'),
  ('31', '黑色金属冶炼和压延加工业', '生铁及粗钢、普通钢材、特钢及不锈钢、铁合金'),
  ('32', '有色金属冶炼和压延加工业', '电解铝及铝加工、铜冶炼及加工、铅锌冶炼、镍钴锂冶炼及材料、稀土冶炼分离、贵金属及其他有色金属'),
  ('33', '金属制品业', '金属结构、金属工具及紧固件、金属包装、铸锻件及其他金属制品'),
  ('34', '通用设备制造业', '金属切削机床、金属成形机床、锅炉及原动设备、泵阀及压缩机、轴承及传动件、起重及输送设备、电梯、工业机器人相关通用设备'),
  ('35', '专用设备制造业', '矿山及冶金设备、工程机械、农业机械、纺织及印刷机械、食品及包装机械、化工及环保设备、半导体及电子专用设备、激光及增材设备、医疗器械及影像设备、其他专用设备'),
  ('36', '汽车制造业', '乘用车、商用车、新能源整车、传统汽车零部件、智能驾驶相关部件、汽车改装'),
  ('37', '铁路船舶航空航天和其他运输设备制造业', '铁路机车、动车组及城轨车辆、轨道装备配套、船舶制造、船舶配套及海工装备、民用飞机及航空发动机、航空配套、航天器及运载装备、无人机、自行车及摩托车'),
  ('38', '电气机械和器材制造业', '发电机及发电机组、风电设备、光伏电池组件及逆变器、输配电及电网设备、电线电缆、动力电池、储能电池、其他电池、家用电器、照明设备、电机及其他电气设备'),
  ('39', '计算机通信和其他电子设备制造业', '计算机及服务器、手机及智能终端、通信设备、集成电路制造与封测、新型显示面板、电子元件及印制电路板、光学光电器件、音视频及其他电子整机'),
  ('40', '仪器仪表制造业', '电工仪器仪表、工业自动化仪表、检测分析仪器、光学仪器、传感器相关仪器'),
  ('41', '其他制造业', '日用杂品及其他制造活动'),
  ('42', '废弃资源综合利用业', '废金属再生、废塑料及废纸再生、废电器及电池回收利用、其他资源综合利用'),
  ('43', '金属制品机械和设备修理业', '机械设备修理、运输设备修理、电气及电子设备修理'),
 ]),
 ('D', '电力热力燃气及水生产和供应业', [
  ('44', '电力热力生产和供应业', '火力发电、水力发电、核电、风电、光伏发电、生物质及其他发电、电网输配及售电、供热'),
  ('45', '燃气生产和供应业', '城市燃气、燃气输配及相关供应'),
  ('46', '水的生产和供应业', '自来水供应、污水处理及再生利用、海水淡化'),
 ]),
 ('E', '建筑业', [
  ('47', '房屋建筑业', '住宅及其他房屋建筑'),
  ('48', '土木工程建筑业', '铁路道路及桥隧工程、港口及水利工程、电力及其他土木工程'),
  ('49', '建筑安装业', '电气安装、管道及设备安装'),
  ('50', '建筑装饰装修和其他建筑业', '建筑装饰装修、其他建筑活动'),
 ]),
 ('F', '批发和零售业', [
  ('51', '批发业', '农产品及食品批发、工业品及原料批发、其他商品批发'),
  ('52', '零售业', '综合零售及商超、汽车及成品油零售、医药零售、免税零售、网上零售、其他专业零售'),
 ]),
 ('G', '交通运输仓储和邮政业', [
  ('53', '铁路运输业', '铁路客运、铁路货运'),
  ('54', '道路运输业', '道路客运及城市公交、道路货运'),
  ('55', '水上运输业', '港口相关经营、水运货运及航运服务、水上客运'),
  ('56', '航空运输业', '民航客运、航空货运及机场服务'),
  ('57', '管道运输业', '油气及其他管道运输'),
  ('58', '多式联运和运输代理业', '多式联运、货运代理及供应链服务'),
  ('59', '装卸搬运和仓储业', '综合仓储及装卸、冷链仓储及相关服务'),
  ('60', '邮政业', '邮政服务、快递服务'),
 ]),
 ('H', '住宿和餐饮业', [
  ('61', '住宿业', '酒店及其他住宿、民宿'),
  ('62', '餐饮业', '正餐及快餐、饮品及其他餐饮'),
 ]),
 ('I', '信息传输软件和信息技术服务业', [
  ('63', '电信广播电视和卫星传输服务', '电信运营、广播电视传输、卫星传输运营'),
  ('64', '互联网和相关服务', '数据中心及互联网数据服务、互联网平台经营、互联网信息服务'),
  ('65', '软件和信息技术服务业', '基础及工业软件、应用软件、信息技术服务、集成电路设计、网络安全、相关数字内容及技术服务'),
 ]),
 ('J', '金融业', [
  ('66', '货币金融服务', '银行存贷款及相关服务、其他货币金融服务'),
  ('67', '资本市场服务', '证券期货、基金及资本市场相关服务'),
  ('68', '保险业', '财产保险、人身保险及其他保险服务'),
  ('69', '其他金融业', '信托及其他金融活动'),
 ]),
 ('K', '房地产业', [('70', '房地产业', '房地产开发经营、物业管理、房地产租赁及中介服务')]),
 ('L', '租赁和商务服务业', [
  ('71', '租赁业', '机械设备及交通工具租赁、文体及日用品租赁'),
  ('72', '商务服务业', '总部及综合管理服务、法律会计及咨询、人力资源服务、广告服务、会议及展览服务、旅行社及相关服务、其他商务服务'),
 ]),
 ('M', '科学研究和技术服务业', [
  ('73', '研究和试验发展', '自然科学研究及试验发展、工程农业医学研究及试验发展、社会人文科学研究'),
  ('74', '专业技术服务业', '工程勘察及设计、检验检测及认证、测绘及地理信息、专业设计、其他专业技术服务'),
  ('75', '科技推广和应用服务业', '技术推广及成果转化、知识产权服务、创业空间及相关技术服务'),
 ]),
 ('N', '水利环境和公共设施管理业', [
  ('76', '水利管理业', '水资源及水利设施管理'),
  ('77', '生态保护和环境治理业', '生态保护、污染治理、固废危废及环境治理服务'),
  ('78', '公共设施管理业', '市政及园林管理、环境卫生及公共设施服务'),
  ('79', '土地管理业', '土地整治及土地管理服务'),
 ]),
 ('O', '居民服务修理和其他服务业', [
  ('80', '居民服务业', '家政及家庭服务、美容美发及其他居民服务'),
  ('81', '机动车电子产品和日用产品修理业', '汽车维修、电子及日用产品维修'),
  ('82', '其他服务业', '清洁及其他生活服务、宠物服务'),
 ]),
 ('P', '教育', [('83', '教育', '学前教育、基础教育、职业教育、高等教育、其他教育及教育辅助服务')]),
 ('Q', '卫生和社会工作', [
  ('84', '卫生', '医院医疗、基层医疗、公共卫生及其他卫生服务'),
  ('85', '社会工作', '养老及照护、其他社会工作'),
 ]),
 ('R', '文化体育和娱乐业', [
  ('86', '新闻和出版业', '新闻及出版、数字出版及相关业务'),
  ('87', '广播电视电影和录音制作业', '影视制作及发行、广播电视内容生产、电影院及放映、录音及相关制作'),
  ('88', '文化艺术业', '文艺创作及演出、文化场馆及相关服务'),
  ('89', '体育', '体育竞赛及场馆运营、体育健身服务'),
  ('90', '娱乐业', '游乐及休闲娱乐、其他文化娱乐服务'),
 ]),
 ('S', '公共管理社会保障和社会组织', [
  ('91', '中国共产党机关', '组织及人员分布（公共服务附篇）'),
  ('92', '国家机构', '公共管理及人员分布（公共服务附篇）'),
  ('93', '人民政协民主党派', '组织及人员分布（公共服务附篇）'),
  ('94', '社会保障', '社会保障经办及服务（公共服务附篇）'),
  ('95', '群众团体社会团体和其他成员组织', '社会组织及服务分布（公共服务附篇）'),
  ('96', '基层群众自治组织', '基层组织及服务分布（公共服务附篇）'),
 ]),
 ('T', '国际组织', [('97', '国际组织', '分类完整性附录；不设省级产业规模或冠军排名')]),
]

# slug: priority / requested additional observations / suggested split.
UPGRADES = {
 'grain-seeds': ('P1','稻谷、小麦、玉米、大豆等分省产量；种子生产销量、育种研发和制种面积另表','粮食分作物；种子生产与育种研发分开'),
 'vegetables-fruits': ('P1','蔬菜、水果分别保留产量；设施面积、设施产量及单位面积产出','蔬菜、水果、设施种植'),
 'livestock-dairy': ('P1','猪牛羊禽肉、禽蛋、生鲜奶分项产量；养殖与乳品加工分开','生猪、牛羊、禽肉、蛋禽、奶牛、乳品加工'),
 'marine-fishery': ('P1','海水淡水、捕捞养殖四分表；水产加工与远洋渔业另表','海洋捕捞、淡水捕捞、海水养殖、淡水养殖'),
 'tea-specialty': ('P1','种植面积鲜叶及干茶产量、精制茶加工营收；特色作物单列','茶叶种植、茶加工；其他经济作物独立'),
 'cotton-sugar-oil': ('P0','已有油料原值接入；补糖料分省产量，分别保留棉花产量','棉花、油料、糖料'),
 'forestry-bamboo': ('P1','木材竹材采伐、人造板、家具制造分别计量；林草全产业链产值核对交叉统计','林业经营、木竹加工、家具'),
 'coal-energy': ('P1','煤炭开采、洗选、焦化、煤制燃料及化工分项；规模以上与全口径区别','原煤、洗煤、焦化、煤化工'),
 'oil-gas': ('P0','原油、天然气、炼油分别保留全国分母；如保留等权指数增加权重敏感性','油气开采、原油加工；综合指数仅专题视图'),
 'rare-earth-minerals': ('P1','稀土钨锂矿山采选量与冶炼量；矿山和冶炼厂址及所属企业','稀土、锂、钨；各自区分矿山和冶炼'),
 'hydropower': ('P1','水电发电量、装机容量、利用小时；跨省送电量及流向','水电生产；输电流向独立专题'),
 'solar-pv': ('P1','多晶硅硅片电池组件逆变器分项产量及工厂所在地、投产时间','硅料、硅片、电池片、组件、逆变器'),
 'wind-power': ('P0','整机制造及关键部件产量、工厂地点；海陆装机发电量分开','风电设备、陆上风电、海上风电'),
 'nuclear-uhv': ('P0','核电完整机组及发电量；输变电设备营收产量和特高压线路另表','核电运营、核电装备、电网装备、特高压工程'),
 'steel-special': ('P1','铁钢材分项、特钢不锈钢产品量；粗钢不代表特钢能力','普通钢铁、特钢及不锈钢'),
 'petrochem-fine': ('P0','基础化工、化肥农药、专用化学品分省营收及主要实物产量','基础石化、基础化学品、精细及专用化工'),
 'cement-glass': ('P1','水泥与平板玻璃原值；补建筑陶瓷、玻纤等；取消强制均权合图','水泥、玻璃、陶瓷、其他建材'),
 'aluminum-copper': ('P1','电解铝铜冶炼产量与加工材产量；冶炼加工企业实际厂址','铜、铝及其他有色冶炼加工'),
 'lithium-battery': ('P1','电池产量、出货量及工厂地点；动力装车量、储能出货量分别统计','动力电池、储能电池、其他电池'),
 'advanced-materials': ('P1','材料细类及专用品产量营收、明确产品边界，剔除非相关业务','碳纤维、膜材、树脂等各归产品门类；新材料为标签'),
 'rubber-tires': ('P1','轮胎产量营收、其他橡胶和塑料制品营收分别计量','轮胎、其他橡胶、塑料制品'),
 'paper-packaging': ('P1','纸浆机制纸产量、纸制品及包装印刷营收','纸浆、造纸、纸制包装、包装印刷'),
 'cnc-machine-tools': ('P1','数控及非数控机床分别产量；金属成形与切削分开；高端设备另有标准','金属切削、金属成形；数控化为属性'),
 'construction-machinery': ('P1','工程机械产品量、矿山设备分部营收与制造基地','工程机械、矿山装备'),
 'industrial-robotics': ('P1','机器人本体产量、关键零部件营收、系统集成收入；安装使用地另表','机器人本体、关键部件、系统集成'),
 'power-turbines': ('P1','发电机组分类型产量、燃气轮机单列，区别电机与发电机组','发电装备、燃气轮机、电动机等'),
 'laser-additive': ('P1','激光器设备与金属非金属增材设备分部营收、实际制造地','激光器、激光设备、增材制造设备'),
 'instruments-sensors': ('P0','分析检测仪器、自动化仪表、传感器等分项营收或产量','电工仪表、分析检测仪器、工业仪表、传感器'),
 'agri-machinery': ('P1','拖拉机收获机械种植机械产品量；农机社会化服务另表','拖拉机、收获及种植机械、农机服务'),
 'general-machinery': ('P1','泵阀压缩机、轴承传动、电梯起重等分产品制造量营收','泵阀、压缩机、轴承传动、电梯及输送设备'),
 'nev-auto': ('P0','汽车总量与新能源汽车分项产量；乘用商用分别计量','汽车总览；乘用车、商用车、新能源子专题'),
 'auto-parts-adas': ('P1','传统零部件、智能驾驶部件及系统相关分部收入与制造地点','传统零部件、智能驾驶硬件及软件'),
 'high-speed-rail': ('P0','动车组城轨车辆产量与轨交设备相关营收；普通机车独立','机车、动车组、城轨车辆、关键配套'),
 'shipbuilding-marine': ('P1','造船完工量订单量口径统一；海工装备及船配设备分开','船舶、海工装备、船舶配套'),
 'aviation-c919': ('P0','民机航空发动机及配套相关分部收入与制造地；军品收入分开','民机整机、发动机、航空配套；军用业务明示'),
 'commercial-space': ('P0','运载器卫星制造卫星运营遥感服务分别收入；商业合同与军用分开','火箭、卫星制造、卫星运营、遥感应用'),
 'uav-low-altitude': ('P0','民用工业无人机消费无人机及低空运营规模；非上市龙头纳入','无人机制造、关键部件、低空运营；军民分开'),
 'semiconductors': ('P0','设计制造封测设备材料分别数据；历史分类、母子去重、台湾月报年报核对','芯片设计、晶圆制造、封测、设备、材料'),
 'display-opto': ('P1','面板按技术分项面积及产能、光学器件营收；台湾与内地分类桥接','显示面板、光学器件、其他光电'),
 'consumer-electronics': ('P1','智能手机微机单项；补穿戴音视频终端及相关产量','手机、计算机、穿戴及音视频终端'),
 'telecom-5g': ('P0','通信设备光通信网络设备分项收入；复核现有分省合计与工信部全国量差异','通信设备、光通信、电子信息制造总览分开'),
 'compute-east-west': ('P0','实际机房地点、投产IT负荷、统一标准机架、算力精度及利用率','数据中心实体设施、算力服务；软件硬件供应商分开'),
 'ai-software': ('P0','基础工业应用软件分项营收；AI相关业务有明确分部才计入；研发创新另表','基础软件、工业软件、应用软件、IT服务；AI横向标签'),
 'ecommerce-platforms': ('P0','交易额网上零售跨境电商进出口及平台自身营收分别计量、注明归属地','电子商务交易、平台经营、跨境电商分别专题'),
 'textile-apparel': ('P1','纱布化纤服装鞋箱包分项产量及营收','纺织、化纤、服装、鞋、箱包'),
 'smart-appliances': ('P1','主要家电单项产量及营收；智能功能比例有标准再单列','空调、冰箱、洗衣机、厨卫、其他家电'),
 'furniture-home': ('P1','家具制造与家居零售分开；定制软体及其他家具分项营收','家具制造、家居零售；定制家具子项'),
 'smallgoods-toys': ('P1','文具玩具日杂工艺品相关产品量与营收；批发市场交易额另表','文具、玩具、日杂、工艺品、小商品贸易'),
 'food-beverages': ('P1','食品加工饮料各细项营收产量；预制菜使用明确可复现定义','农副食品、食品、饮料；预制食品子项'),
 'baijiu-brewing': ('P1','白酒啤酒葡萄酒其他酒产量营收分别计量','白酒、啤酒、葡萄酒及其他酒'),
 'biopharma': ('P0','原料药化学制剂生物药分项收入；创新药研发费用管线审批另表','原料药、化学制剂、生物药；创新药为标签'),
 'tcm-herbs': ('P1','药材种植面积产量、中药饮片及中成药营收分别统计','中药材种植、饮片、中成药'),
 'medical-devices': ('P1','影像设备治疗设备耗材检测试剂分部营收；注册证存量按有效状态','医疗设备、耗材、体外诊断；注册与制造地点分开'),
 'finance-capital': ('P0','统一统计年与金融增加值范围，香港2023行更新同年；银行证券保险分别统计','银行、证券基金、保险、其他金融'),
 'ports-shipping': ('P1','统一基年、补港澳台可比吞吐量；港口业务与航运经营分开','港口、水运航运；吞吐量与经营收入分图'),
 'express-logistics': ('P0','补航空货邮道路铁路水运、仓储冷链等；寄件收件与总部归属区分','快递、航空货运、铁路道路水运、仓储及冷链'),
 'mega-infrastructure': ('P1','房建土木安装装修分项产值；企业注册地与项目施工地分开','房建、土木工程、安装、装饰装修'),
 'expo-dutyfree': ('P0','会展数量面积和会展相关营收、免税销售额分别统计；剔除混杂分部','会展服务、免税零售；普通商业零售另设'),
 'culture-tourism': ('P0','住宿餐饮旅行社景区演出收入及游客定义；居民与入境客、重复人次说明','住宿、餐饮、旅行社、景区、演艺；旅游为横向标签'),
 'film-gaming': ('P1','影视制作收入电影票房游戏收入及出版动漫数字内容分别计量','影视制作、院线票房、动漫、游戏及数字内容'),
}

METHODS = [
 ['地域与分母','每条观测保存31省或34地区范围、生产地/注册地/总部/消费地、全国分母与统计对象；缺值、结构性不适用、保密值、真零分别编码。'],
 ['时间与修订','主图统一基年，2023普查作为结构底稿、2024作为现有主图校准、2025作为可比更新候选；2026年内累计单列。数据年、发布年、取数日、修订版分别存储。'],
 ['总量与份额','保留原始金额、实物量及单位；先核分省之和与全国量。23项现为所列省份归一化，须确认是否完整；无法分配的差额单列，不强制填满100%。'],
 ['样本与总体','27项样本补历史注册地、2024行业分类、未上市和退市企业；区分观察值数量与企业数。样本营收总量只有在已知同口径行业总量时才计算覆盖率。'],
 ['母子与分部','按法人主体而非股票代码去重，处理A/H及母子公司重复，区分合并收入与细分业务收入；境外收入单列，制造地点另建厂区表。'],
 ['规模与能力','产量、产能、出货、营收、就业、研发分别作图。芯片块数不代表制程能力，发电量不代表设备制造，备案数与专利数不直接代表产业收入。'],
 ['可复核来源','为22项来源字段无直达URL的旧条目补表号页码、直接链接或本地原表路径；保存接口参数、原始响应、校验和及OCR复核记录。'],
 ['同口径比较','港澳台先建立行业、期间、币种、年报/月报、公司/分部范围的桥接表；无法统一时并列展示，保留明确的覆盖地区。'],
 ['多指标与指数','产量图与营收图分开；等权指数注明自设权重，并做替代权重、去除单项、样本增减敏感性检查。'],
 ['专业化与趋势','省际规模之外，可加同口径就业或增加值区位商、人口或企业规模标准化及3—5年趋势；不得用异量纲指标机械计算专业化。'],
 ['排名与叙述','分类增减会改变首位次数，不能据此直接排名综合实力；正文、配图说明、产业链说明、龙头榜、里程碑与全球位次都需独立出处。'],
 ['分类及发布状态','底层用行业代码、上下级与版本；展示分类可多级扩展，数字/绿色/海洋/低空/银发等作标签；候选选题、已找到数据、已核验、可上片四种状态分开。'],
]


def build():
    prod = json.loads(DATA.read_text(encoding='utf-8'))
    sample = json.loads(AUDIT.read_text(encoding='utf-8'))
    fields = prod['fields']
    assert set(UPGRADES) == {f['slug'] for f in fields}
    reviews = []
    for f in fields:
        priority, need, split = UPGRADES[f['slug']]
        item = dict(index=f['index'], slug=f['slug'], name=f['name_zh'], current_metric=f['metric_label'],
                    source_status=f['source_status'], current_source=f['source_ref'],
                    share_basis=f['share_basis'], observed_regions=len(f['provinces']),
                    priority=priority, needed_data=need, proposed_split=split,
                    direct_url_in_main_source=bool(re.search(r'https?://', f['source_ref'])))
        e = sample['entries'].get(f['slug'])
        if e and e['status'] == 'representative_listed_sample':
            rec = e['records']
            total = e['total_cny']
            item['sample_count'] = len(rec)
            item['largest_observation_share_pct'] = round(max(r['revenue_cny'] for r in rec)/total*100, 2)
            item['top3_observations_share_pct'] = round(sum(sorted((r['revenue_cny'] for r in rec),reverse=True)[:3])/total*100, 2)
            item['sample_warning'] = '公司合并或明示分部营收；现注册地及总部归集；未观测地区并非产业为零。'
        reviews.append(item)
    taxonomy = []
    for code, name, groups in TAXONOMY:
        majors = []
        for number, title, topics in groups:
            majors.append(dict(code=number, name=title, topics=topics.split('、')))
        taxonomy.append(dict(code=code, name=name, major_groups=majors,
                             scope='附篇：不纳入产业冠军数' if code in ['S','T'] else '主体覆盖检查',
                             topic_count=sum(len(g['topics']) for g in majors)))
    major_codes = [g['code'] for t in taxonomy for g in t['major_groups']]
    assert len(major_codes)==97 and len(set(major_codes))==97
    snapshot = dict(as_of='2026-11-28', review_type='方案审查；不修改现有正式目录或地图数据',
                    current_industries=len(fields), current_display_sectors=len(prod['meta']['sectors']),
                    source_status_counts=dict(collections.Counter(f['source_status'] for f in fields)),
                    normalized_listed_provinces_count=sum(f['share_basis']=='normalized_listed_provinces' for f in fields),
                    source_refs_without_direct_url=sum(not r['direct_url_in_main_source'] for r in reviews),
                    proposed_sections=len(taxonomy), proposed_major_groups=len(major_codes),
                    proposed_topic_candidates=sum(t['topic_count'] for t in taxonomy),
                    priority_counts=dict(collections.Counter(r['priority'] for r in reviews)))
    issues = [
      dict(title='通信页全国量待复核', evidence='本地通信设备页称2024电子信息制造业分省收入合计211433.7亿元（21.14337万亿元）；工信部同年规上电子信息制造业报告为16.19万亿元。', action='核实原表数据年、企业范围、表头单位及是否重复汇总。差异尚未定因，不能直接判定哪组数错误。', source=SOURCES[5][1]),
      dict(title='金融页混用统计年', evidence='本地金融页内地为2024年，香港为2023年，现有归一化分母混合两年。', action='换成同一年、同范围金融增加值，并核对汇率与行业桥接。香港2024官方统计已发布。', source=SOURCES[6][1]),
      dict(title='小样本不能代表完整行业', evidence='无人机页仅3个企业观察值，商业航天6个，会展零售7个，算力相关企业10个。', action='补未上市龙头、业务分部、实际基地及历史分类；或继续明示样本，不宣称行业全国份额。', source='本地 codex_representative_audit_2024.json'),
      dict(title='页脚与总表表述仍需审查', evidence='总表仍有“34省级行政区权威统计全景分布”，但各项地域覆盖和指标总体并不一致。', action='每页显示地区范围、基年、指标总体、样本标识；目录页说明不同指标不可横向合并排名。', source='本地 web/app.js'),
    ]
    result = dict(snapshot=snapshot, findings=issues, methods=METHODS, existing_industries=reviews,
                  proposed_taxonomy=taxonomy, sources=SOURCES,
                  taxonomy_notes=['97大类用于覆盖核对，不等于必须制作97张图；每大类可拆多个专题，也可因数据不足保留候选。',
                                  '候选专题是本次建议，尚未逐条完成4位代码映射或数据可得性核查，不能称已实现全面覆盖。',
                                  '集成电路设计归相关服务门类，芯片制造归制造业；半导体全链用跨行业专题关联。',
                                  '人工智能、数字经济、新材料、海洋经济、旅游、低空经济、氢能及银发经济作为横向标签；对应生产与服务活动仍有主行业归属。',
                                  '城市燃气、供水、教育医疗、居民服务及其他传统领域与新兴制造同样纳入覆盖检查。'])
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result


def canvas(result):
    # The managed canvas directory belongs to this workspace, verified by its
    # terminal records (cwd D:\03_工作项目\做视频). Embed the snapshot, no network.
    source = '''import {useState,useHostTheme,Stack,Row,Grid,H1,H2,H3,Text,Table,Button,Callout,CollapsibleSection,Link} from "cursor/canvas";
const data = __DATA__;
export default function Review(){
 const theme=useHostTheme();
 const [view,setView]=useState("review");
 const [query,setQuery]=useState("");
 const [onlyUrgent,setOnlyUrgent]=useState(false);
 const s=data.snapshot;
 const selected=data.existing_industries.filter(x=>(!onlyUrgent||x.priority==="P0")&&JSON.stringify(x).toLowerCase().includes(query.toLowerCase()));
 const inputStyle={background:theme.bg.editor,color:theme.text.primary,border:`1px solid ${theme.stroke.primary}`,padding:"7px 10px",borderRadius:4,minWidth:230};
 const terms=(...x:string[])=>x.join(" ").toLowerCase().includes(query.toLowerCase());
 return <Stack gap={18} style={{padding:24,maxWidth:1320,margin:"0 auto",color:theme.text.primary}}>
  <Stack gap={6}><H1>中国各产业图谱：数据严谨性与覆盖审查</H1><Text tone="secondary">2026-11-28 · 基于当前项目60项正式数据及逐企业凭据 · 本页为审查和分类建议，尚未更改正式目录。</Text></Stack>
  <Callout tone="warning" title="当前完成状态的准确含义">60项均有来源说明，其中27项是上市样本、5项是官方代表性子项，原有28项也需要复核标题与指标对应关系。可追溯不等于全口径、同年、同地域可比。</Callout>
  <Grid columns="repeat(auto-fit,minmax(190px,1fr))" gap={14}>
   {[["现有产业专题",s.current_industries],["上市营收样本专题",s.source_status_counts.representative_listed_sample],["所列省份归一化专题",s.normalized_listed_provinces_count],["来源字段缺直达URL",s.source_refs_without_direct_url]].map(([name,value])=><div key={String(name)} style={{borderTop:`1px solid ${theme.stroke.primary}`,paddingTop:10}}><H2>{String(value)}</H2><Text tone="secondary" size="small">{String(name)}</Text></div>)}
  </Grid>
  <Text size="small" tone="tertiary">上述数量由 web/data/full_60_data.json 及本地凭据计算。缺直达URL不表示原表不存在；归一化也不自动表示错误，需要核对原始分母。</Text>
  <Row gap={8} wrap>{[["review","60项逐条补强"],["taxonomy","扩展覆盖目录"],["methods","方法与来源"]].map(([key,label])=><Button key={key} variant={view===key?"primary":"secondary"} onClick={()=>setView(key)}>{label}</Button>)}</Row>
  {view!=="methods"&&<Row gap={12} wrap><input aria-label="搜索领域或指标" value={query} onChange={(e: {target: {value: string}})=>setQuery(e.target.value)} placeholder="搜索领域、指标或数据需求" style={inputStyle}/>{view==="review"&&<Button variant="ghost" onClick={()=>setOnlyUrgent(!onlyUrgent)}>{onlyUrgent?"显示全部优先级":"只看P0优先修正"}</Button>}</Row>}
  {view==="review"&&<Stack gap={16}>
   <H2>先修正可比性，再扩展新领域</H2>
   <Text>P0代表优先修正范围、年份或分母；P1代表深化和补足。排序属于本次审查判断，不是官方评级。</Text>
   {data.findings.map(f=><div key={f.title} style={{borderLeft:`2px solid ${theme.stroke.primary}`,paddingLeft:12}}><H3>{f.title}</H3><Text>{f.evidence}</Text><Text tone="secondary">建议：{f.action}</Text></div>)}
   <H2>现有专题：实际指标、补充数据与拆分方向</H2>
   <Text size="small" tone="secondary">共显示{selected.length}项。生产地、公司注册地与消费地必须分别标识；“所选样本”不得解释为整个行业。</Text>
   {selected.length>0&&<Table headers={["优先级 / 专题","当前实际指标","建议补充的数据","拆分方向"]} rows={selected.map(r=>[`${r.priority} · ${r.index} ${r.name}`,r.current_metric,r.needed_data,r.proposed_split])} striped/>}
  </Stack>}
  {view==="taxonomy"&&<Stack gap={14}>
   <H2>20门类、97大类：检查覆盖；专题继续向下扩展</H2>
   <Text>当前建议清单包含{s.proposed_topic_candidates}个候选专题位置（含总览、分项及附篇）。这是开放清单，不是目标数量，也不是已取得数据的数量。没有统一4位代码映射的专题仍需逐条校准。</Text>
   <Callout tone="info" title="主行业树 + 跨行业标签">每项生产或服务活动有主归属；AI、数字经济、新材料、海洋、旅游、低空、氢能、银发等通过标签关联。父专题与子专题不重复计入冠军数；公共管理与国际组织放附篇。</Callout>
   {data.proposed_taxonomy.map(t=>{
    const groups=t.major_groups.map(g=>({...g,visibleTopics:g.topics.filter(topic=>terms(t.name,g.name,topic))})).filter(g=>g.visibleTopics.length>0);
    if(!groups.length)return null;
    return <CollapsibleSection key={t.code} title={`${t.code} ${t.name}`} count={groups.length} defaultOpen={t.code==="A"} trailing={<Text size="small" tone="tertiary">{t.scope}</Text>}>
     <Table headers={["行业大类","候选专题（尚待核对数据可得性）"]} rows={groups.map(g=>[`${g.code} ${g.name}`,g.visibleTopics.join(" · ")])}/>
    </CollapsibleSection>;
   })}
  </Stack>}
  {view==="methods"&&<Stack gap={16}>
   <H2>每个专题需要的数据结构</H2>
   <Table headers={["检查项","补强要求"]} rows={data.methods}/>
   <H2>来源与核验边界</H2>
   <Text>当前项目文件是现状证据；官方网页用于核对分类和统计口径。候选细分为本次编辑建议，尚未逐条完成数据抓取。分类未覆盖的活动应保留候选条目，不能为了上图使用无关指标填充。</Text>
   <Stack gap={8}>{data.sources.map(([title,url])=><Link key={url} href={url}>{title}</Link>)}</Stack>
   <H2>推进顺序</H2>
   <Text>先定分类及指标字典 → 修正P0口径 → 补齐传统与服务领域 → 完善产业链和新兴专题 → 核验文案与来源 → 生成分板块视频。数据未达到可比标准的候选可保留在目录中，标记待采集。</Text>
  </Stack>}
 </Stack>;
}
'''
    CANVAS.write_text(source.replace('__DATA__',json.dumps(result,ensure_ascii=False)),encoding='utf-8')


if __name__ == '__main__':
    result=build()
    canvas(result)
    print(json.dumps(result['snapshot'],ensure_ascii=False))
    print(str(OUT))
    print(str(CANVAS))
