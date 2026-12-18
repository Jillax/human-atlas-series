(async function () {
  'use strict';

  const stage = document.querySelector('#stage');
  const response = await fetch('./en-copy.json');
  if (!response.ok) throw new Error('English atlas copy is unavailable');
  const copy = await response.json();
  const han = /[\u3400-\u9fff]/;
  const compact = (s) => s.trim().replace(/\s+/g, ' ');
  const region = {
    美: 'US', 中: 'CN', 日: 'JP', 英: 'UK', 德: 'DE', 瑞士: 'CH', 法: 'FR', 荷: 'NL', 加: 'CA', 韩: 'KR',
    澳: 'AU', 意: 'IT', 新: 'SG', 比: 'BE', 瑞典: 'SE', 丹: 'DK', 挪: 'NO', 欧: 'EU', 西: 'ES', 奥: 'AT',
    以: 'IL', 俄: 'RU', 芬: 'FI', 中台: 'CN–TW', 全球: 'Global', 沙: 'SA', 巴: 'BR', 卢: 'LU', 苏: 'USSR',
    新西: 'NZ', 克罗地亚: 'HR', 希: 'GR', 多国: 'Intl.', 爱: 'IE', 台: 'TW', 港: 'HK', 印: 'IN', 挪威: 'NO',
    美国: 'US', 中国: 'China', 中国台湾: 'Taiwan, China', 英国: 'UK', 苏联: 'USSR', 韩国: 'South Korea',
    欧盟: 'EU', 瑞: 'CH', 阿: 'AR', 乌: 'UA', 墨: 'MX', 朝: 'KP', 南非: 'ZA', 冰: 'IS', 葡: 'PT', 印度: 'India',
  };
  const units = {
    篇: 'papers', 件: 'filings', 位: 'people', 架: 'aircraft', 座: 'units', 次: 'times', 颗: 'units', '颗+': '+',
    种: 'species', '种+': 'species+', '亿种+': '×100M species+', '万年+': '×10k years+',
    万台: '×10k units', 亿美元: '×$100M', '亿吨/年': '×100M t/yr', 万公里: '×10k km', 万亿美元: 'US$T',
    亿蛋白: '×100M proteins', 百万桶: 'M barrels', 万辆: '×10k vehicles', 亿人: '×100M people',
    亿亩次: '×100M mu-treatments', 万个: '×10k', 亿吨: '×100M t', 万吨: '×10k t', 万CGT: '×10k CGT', 公里: 'km', 'Mt/年': 'Mt/yr', 分: 'pts',
  };
  const labels = {
    '人类文明现代科技的全球版图': 'The Global Tech Atlas',
    '数理基石与宇宙': 'Math, Physics & Astronomy', '算力与数字智能': 'Computing & Digital Intelligence',
    '半导体与光电子': 'Semiconductors & Photonics', '先进制造与重工': 'Manufacturing & Heavy Industry',
    '空天探索与交通': 'Aerospace & Transport', '能源体系与电网': 'Energy & Power Grids',
    '新材料与大化工': 'Materials & Chemistry', '生命科学与医学': 'Life Sciences & Medicine', '地球家园与农牧': 'Earth & Agriculture',
    美国引领: 'US leads', 中国领跑: 'China leads', 日本领跑: 'Japan leads',
    多极制衡: 'Multipolar', '多极·灯塔': 'Multipolar + specialist', 中美双雄: 'US–China leaders',
    '现代科技史关键坐标 · 理论与现实改变': 'Milestones · Research & real-world impact',
    '大洲实力分布': 'Continental shares', '综合占比': 'Share', '综合实力梯队': 'Strength tiers',
    '双轨综合实力构成': 'Combined strength by region', 'Top 5 + 其他': 'Top 5 + others', '其他国家/地区': 'Other regions',
    '综合实力 Top 1': 'Overall leader', '75年科学底盘': 'Research sample', '1950–2024 顶刊顶会': 'Top venues · 1950–2024',
    '前三格局集中度': 'Top 3 share', '细分专利动能': 'Sector patents', '国际专利动能': 'International patents',
    '量子专利动能': 'Quantum patents', '最高荣誉标尺': 'Top research award', '菲尔兹奖历史得主总数': 'Fields Medalists to date',
    '75年理论 Top 3': 'Research top 3', '产业现实 Top 3': 'Industry top 3',
    '双轨剪刀差对照 · 现代史理论 vs 细分产业现实': 'Research vs. industry',
    '按综合实力排序': 'Ranked by strength', '1950–2026 · 按综合实力排序': '1950–2026 · Ranked',
    '基础科学主导 · 100% 现代史科研': 'Science only · 100% research',
    '科研×产业双轨 · 50 / 50': 'Research × industry · 50 / 50',
    '工程产业主导 · 科研30% × 产业现实70%': 'Industry weighted · Research 30% × Industry 70%',
    '地图仅绘现存国界 · 苏联(50–91)计入环状图': 'Current borders shown · USSR (1950–91) included in ring chart',
    '横跨': 'From', '人类现代科技文明史，覆盖': 'the atlas charts modern technology across',
    '9 大核心板块 × 72 个硬核领域': '9 sectors × 72 fields',
    '融合': 'It combines', '篇经时间检验的现代史顶刊底盘与': 'research records from leading venues with',
    '72 领域权威产业市占 / 细分实绩数据': 'market shares and industry data for 72 fields',
    '以「基础科学 · 双轨均衡 · 工程产业」三档权重还原真实的多极世界。': 'The atlas uses three weighting schemes: science-led, balanced, and industry-led.',
    '双轨实力量化口径：': 'Two-track scoring:', '现代科学史底盘（1950–2024）': 'Research foundation (1950–2024)',
    '锚定全球顶级期刊/顶会与诺奖级突破，反映谁写下了理论公理；②': 'tracks major discoveries through leading journals, conferences, and Nobel-level breakthroughs; ②',
    '细分产业主导力（2025）': 'Industry leadership (2025)',
    '锚定各领域权威市占率、装机/出货规模及细分专利（SEMI、IEA、WSTS、UIC、Clarkson、WIPO 专题等），反映谁真正改变了人类现实。':
      'tracks market share, installed capacity, shipments, and sector patents using data from SEMI, IEA, WSTS, UIC, Clarkson, WIPO, and others.',
    '底图星图：': 'Map of research hubs:', '全球最具影响力的前 600 所顶尖科研重镇实测经纬度坐标。': 'Locations of 600 leading research institutions.',
    '现代史科学底盘：OpenAlex 1950–2024 顶刊顶会 · 现实产业层：SEMI / IEA / WSTS / WIPO 等 72 领域权威口径':
      'Research: OpenAlex journals and conferences, 1950–2024 · Industry: SEMI / IEA / WSTS / WIPO and sector sources across 72 fields',
    '底图投影：Natural Earth · 架构：V4.0 人类现代科技史双轨实力模型': 'Natural Earth projection · V4.0 dual-track scoring model',
    '人类现代科技史 · 72 领域全景总表': 'Modern Technology · All 72 Fields',
    '9 大核心板块 × 72 硬核领域 · 1950–2026 现代史科学底盘 × 全实算权威产业现实双轨综合实力':
      '9 sectors × 72 fields · Modern research and industry performance, 1950–2026',
    '双轨 Top 1 分布：': 'Field leaders:',
    '现代科技综合实力总榜 · 72 领域积分排名': 'Overall Technology Ranking · 72 Fields',
    '72 个核心领域等权累计折算（每领域 1% = 1 分，全球总分池 7,200 分）· 前 20 名 · 苏联按历史实体单列':
      'Top 20 across 72 equally weighted fields · 1% field share = 1 point · 7,200 points in total · USSR shown separately',
    '计分规则 · SCORING': 'SCORING RULE', '· 72 领域总分池': '· 72-field pool',
    名次: 'Rank', '国家 / 地区': 'Country / region', 相对实力: 'Relative strength', 综合总分: 'Total points', 平均份额: 'Avg. share',
    '各领域按综合份额计分 · ★ 表示位列领域第一的次数 · 苏联按历史实体单列':
      'Points are based on combined field shares · ★ Counts fields led · USSR is a separate historical entity',
    '制作说明与致谢': 'Methodology & Credits',
    '客观还原多极世界，仅供参考': 'Reading the results',
    '向开放知识与创作者社区致敬': 'Data, imagery & music',
    '现代科学史 × 产业现实双轨模型': 'Research and industry scoring',
  };

  function regionList(text) {
    const parts = text.split('/');
    return parts.every((part) => region[part]) ? parts.map((part) => region[part]).join('/') : null;
  }

  function translation(node) {
    const raw = node.nodeValue;
    const key = compact(raw);
    if (!han.test(key)) {
      if (key === '。' || key === '，') node.nodeValue = key === '。' ? '.' : '. ';
      return;
    }
    const element = node.parentElement;
    if (!element) return;
    const prefix = raw.match(/^\s*/)[0];
    const suffix = raw.match(/\s*$/)[0];
    let english;
    if (element.matches('.m-name')) english = copy.__fieldNames[key];
    if (element.matches('.kpi-unit,.rk-unit')) english = units[key];
    if (element.closest('.beacon-cc,.tw-mark')) english = regionList(key);
    if (element.matches('.m-val,.dt-top-ind') || element.closest('.dt-items')) {
      const match = key.match(/^(\S+)\s+([\d.]+%)$/);
      if (match) english = (region[match[1]] || copy[match[1]] || copy[key]?.split(/\s+[\d.]+%/)[0]) + ' ' + match[2];
    }
    if (element.matches('.field-domain-pill') && key.endsWith(' ★')) english = labels[key.slice(0, -2)] + ' ★';
    if (key.startsWith('摄影：')) english = 'Image: ' + key.slice(3);
    if (key.startsWith('主力国家(≥2%)')) english = key.replace('主力国家(≥2%)', 'Regions ≥2%:').replace(' 席', '');
    if (key.startsWith('Top 1 · ')) english = 'Top 1 · ' + (region[key.slice(8)] || copy[key.slice(8)]);
    if (element.tagName === 'OPTION') {
      const match = key.match(/^([\d]+ · )(.*?)( ★)?$/);
      if (match) english = match[1] + (labels[match[2]] || copy[match[2]] || ({
        片头总览: 'Introduction', 全领域总表: 'Field overview', 各国综合实力总榜: 'Overall ranking', 片尾说明: 'Methodology & credits',
      })[match[2]]) + (match[3] || '');
    }
    english ||= labels[key] || (element.matches('.rk-cname,.pie-cname,.kpi-sub-flag') ? region[key] : null) || copy[key];
    if (key.startsWith('▶ ')) english = '▶ Autoplay';
    if (key.startsWith('⏸ ')) english = '⏸ Pause (15s)';
    if (key === 'END OF ATLAS · 《人类文明现代科技的全球版图 (1950–2026)》 · 1920×1080 Broadcast Master') {
      english = 'END OF ATLAS · The Global Tech Atlas (1950–2026) · 1920×1080 Master';
    }
    if (element.closest('.milestone-row') && !labels[key]) {
      const match = key.match(/(?:（([^）]+)）|\(([^)]+)\))$/);
      const country = match && regionList(match[1] || match[2]);
      if (english && country) english = english.replace(/\s*\([^)]*\)\.?$/, '').replace(/\.$/, '') + ' (' + country + ')';
    }
    if (english && element.closest('.narrative-text,.milestone-row')) {
      english = english.replace(/[‘’]/g, "'").replace(/[“”]/g, '"');
    }
    if (english && english !== key) node.nodeValue = prefix + english.replace(/^：/, ': ') + suffix;
  }

  function localize(root) {
    if (root.nodeType === Node.TEXT_NODE) return translation(root);
    if (root.nodeType !== Node.ELEMENT_NODE || root instanceof SVGElement) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) translation(node);
  }

  const canvas = document.createElement('canvas').getContext('2d');
  function textWidth(element) {
    const style = getComputedStyle(element);
    canvas.font = style.fontWeight + ' ' + style.fontSize + ' ' + style.fontFamily;
    return canvas.measureText(element.textContent.trim()).width + Math.max(0, parseFloat(style.letterSpacing) || 0) * element.textContent.trim().length;
  }

  function fitLine(element, width, minSize) {
    if (!element || width < 1) return;
    const size = parseFloat(getComputedStyle(element).fontSize);
    const required = textWidth(element);
    if (required <= width) return;
    element.style.fontSize = Math.max(minSize, Math.floor(10 * size * width / required) / 10) + 'px';
  }

  function fitSlide() {
    const field = stage.querySelector('.field-screen');
    if (!field) {
      const epilogue = stage.querySelector('.outro-kicker');
      if (epilogue) epilogue.textContent = 'EPILOGUE';
      for (const name of stage.querySelectorAll('.m-name')) {
        if (name.scrollHeight > 34) name.style.fontSize = '11px';
      }
      return;
    }
    const title = field.querySelector('.field-name-zh');
    const subtitle = field.querySelector('.field-name-en');
    title.textContent = subtitle.textContent;
    subtitle.remove();
    const available = field.querySelector('.field-titles').clientWidth;
    fitLine(title, available - 3, 26);

    for (const element of field.querySelectorAll('.kpi-label,.kpi-sub,.beacon-heading > span:first-child,.patent-meta')) {
      fitLine(element, element.clientWidth - 2, 8.5);
    }
    for (const row of field.querySelectorAll('.beacon-row')) {
      const name = row.querySelector('.beacon-name');
      const note = row.querySelector('.beacon-role,.beacon-fact');
      const fixed = [...row.children].filter((el) => el !== name && el !== note).reduce((n, el) => n + el.offsetWidth, 0);
      const width = row.clientWidth - fixed - 7 * (row.children.length - 1) - 5;
      if (note) {
        const nameWidth = Math.min(Math.max(98, textWidth(name) + 5), width * .58);
        const noteWidth = width - nameWidth;
        note.style.width = noteWidth + 'px';
        note.style.maxWidth = 'none';
        fitLine(note, noteWidth - 2, 8);
        fitLine(name, nameWidth - 2, 9);
      } else fitLine(name, width - 2, 9);
    }
    const narrative = field.querySelector('.narrative-text');
    let narrativeSize = 14;
    while (narrative.offsetHeight > 149 && narrativeSize > 12) {
      narrativeSize -= .25;
      narrative.style.fontSize = narrativeSize + 'px';
    }
    const panel = field.querySelector('.milestones-box');
    const rows = [...panel.querySelectorAll('.milestone-row')];
    let size = 13.6;
    const heading = panel.querySelector('.milestones-title');
    const availableHeight = panel.clientHeight - heading.offsetHeight - 21 - rows.length;
    while (rows.reduce((height, row) => height + row.offsetHeight, 0) > availableHeight && size > 10.4) {
      size -= .35;
      for (const row of rows) row.style.fontSize = size + 'px';
    }
  }

  const observer = new MutationObserver((mutations) => {
    let newSlide = false;
    for (const mutation of mutations) {
      if (mutation.target === stage && mutation.addedNodes.length) newSlide = true;
      if (mutation.type === 'characterData') translation(mutation.target);
      for (const node of mutation.addedNodes) localize(node);
    }
    if (newSlide) fitSlide();
  });
  observer.observe(stage, { childList: true, subtree: true, characterData: true });
  observer.observe(document.querySelector('#preview-hud'), { childList: true, subtree: true, characterData: true });
  const app = document.createElement('script');
  app.src = './app.js';
  document.body.append(app);
})().catch((error) => {
  document.querySelector('#stage').dataset.error = error.message;
  console.error(error);
});
