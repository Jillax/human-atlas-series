// Standard metadata for China's 34 provincial-level administrative divisions
// Keyed by official 6-digit GB/T 2260 adcode (matching Aliyun DataV 100000_full.json)
window.CHINA_PROVINCES = {
  "110000": { code: "BJ", short: "京", name: "北京", full: "北京市", region: "华北", color: "#4A90E2" },
  "120000": { code: "TJ", short: "津", name: "天津", full: "天津市", region: "华北", color: "#5FA8D3" },
  "130000": { code: "HE", short: "冀", name: "河北", full: "河北省", region: "华北", color: "#64748B" },
  "140000": { code: "SX", short: "晋", name: "山西", full: "山西省", region: "华北", color: "#D97706" },
  "150000": { code: "NM", short: "蒙", name: "内蒙古", full: "内蒙古自治区", region: "华北", color: "#EAB308" },
  "210000": { code: "LN", short: "辽", name: "辽宁", full: "辽宁省", region: "东北", color: "#3B82F6" },
  "220000": { code: "JL", short: "吉", name: "吉林", full: "吉林省", region: "东北", color: "#6366F1" },
  "230000": { code: "HL", short: "黑", name: "黑龙江", full: "黑龙江省", region: "东北", color: "#22C55E" },
  "310000": { code: "SH", short: "沪", name: "上海", full: "上海市", region: "华东", color: "#A855F7" },
  "320000": { code: "JS", short: "苏", name: "江苏", full: "江苏省", region: "华东", color: "#38BDF8" },
  "330000": { code: "ZJ", short: "浙", name: "浙江", full: "浙江省", region: "华东", color: "#2DD4BF" },
  "340000": { code: "AH", short: "皖", name: "安徽", full: "安徽省", region: "华东", color: "#FB923C" },
  "350000": { code: "FJ", short: "闽", name: "福建", full: "福建省", region: "华东", color: "#14B8A6" },
  "360000": { code: "JX", short: "赣", name: "江西", full: "江西省", region: "华东", color: "#F59E0B" },
  "370000": { code: "SD", short: "鲁", name: "山东", full: "山东省", region: "华东", color: "#60A5FA" },
  "410000": { code: "HA", short: "豫", name: "河南", full: "河南省", region: "华中", color: "#FBBF24" },
  "420000": { code: "HB", short: "鄂", name: "湖北", full: "湖北省", region: "华中", color: "#818CF8" },
  "430000": { code: "HN", short: "湘", name: "湖南", full: "湖南省", region: "华中", color: "#F97316" },
  "440000": { code: "GD", short: "粤", name: "广东", full: "广东省", region: "华南", color: "#E05252" },
  "450000": { code: "GX", short: "桂", name: "广西", full: "广西壮族自治区", region: "华南", color: "#34D399" },
  "460000": { code: "HI", short: "琼", name: "海南", full: "海南省", region: "华南", color: "#06B6D4" },
  "500000": { code: "CQ", short: "渝", name: "重庆", full: "重庆市", region: "西南", color: "#FB7185" },
  "510000": { code: "SC", short: "川", name: "四川", full: "四川省", region: "西南", color: "#F43F5E" },
  "520000": { code: "GZ", short: "贵", name: "贵州", full: "贵州省", region: "西南", color: "#10B981" },
  "530000": { code: "YN", short: "云", name: "云南", full: "云南省", region: "西南", color: "#84CC16" },
  "540000": { code: "XZ", short: "藏", name: "西藏", full: "西藏自治区", region: "西南", color: "#94A3B8" },
  "610000": { code: "SN", short: "陕", name: "陕西", full: "陕西省", region: "西北", color: "#C084FC" },
  "620000": { code: "GS", short: "甘", name: "甘肃", full: "甘肃省", region: "西北", color: "#FDBA74" },
  "630000": { code: "QH", short: "青", name: "青海", full: "青海省", region: "西北", color: "#38BDF8" },
  "640000": { code: "NX", short: "宁", name: "宁夏", full: "宁夏回族自治区", region: "西北", color: "#A78BFA" },
  "650000": { code: "XJ", short: "新", name: "新疆", full: "新疆维吾尔自治区", region: "西北", color: "#FACC15" },
  "710000": { code: "TW", short: "台", name: "台湾", full: "台湾省", region: "华东", color: "#EC4899" },
  "810000": { code: "HK", short: "港", name: "香港", full: "香港特别行政区", region: "华南", color: "#F472B6" },
  "820000": { code: "MO", short: "澳", name: "澳门", full: "澳门特别行政区", region: "华南", color: "#2DD4BF" },
};

window.CODE_TO_ADCODE = {};
Object.entries(window.CHINA_PROVINCES).forEach(([adcode, meta]) => {
  window.CODE_TO_ADCODE[meta.code] = adcode;
});
