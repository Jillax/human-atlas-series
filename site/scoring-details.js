const fmt = new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 4 });
const region = new Intl.DisplayNames(["zh-CN"], { type: "region" });
const number = value => value == null ? "—" : fmt.format(value);
const percent = value => value == null ? "—" : `${number(value)}%`;
const rate = value => percent(value == null ? null : value * 100);
const country = code => code === "SU" ? "苏联" : `${region.of(code)}（${code}）`;
const byValue = (a, b) => b[1] - a[1];
const scores = ["1950–79", "1980–99", "2000–19", "2020–26"];
const recentLabels = { output: "折算产出", top10: "前 10% 高影响产出", frontier: "前沿会刊产出",
  quality: "引用质量", transfer: "合作 / 转化", keyword: "关键词检索", topic: "主题检索", venue: "指定会刊" };

function node(tag, content, className) {
  const item = document.createElement(tag);
  if (content instanceof Node) item.append(content);
  else if (content != null) item.textContent = content;
  if (className) item.className = className;
  return item;
}

function link(label, url) {
  const anchor = node("a", label);
  anchor.href = url;
  return anchor;
}

function source(text) {
  const fragment = document.createDocumentFragment();
  for (const part of (text || "—").split(/(https?:\/\/[^\s，。；、）)]+)/g)) {
    fragment.append(/^https?:\/\//.test(part) ? link(part, part) : part);
  }
  return fragment;
}

function section(content, title, notes) {
  const block = node("div", null, "score-block");
  block.append(node("h5", title));
  if (notes) block.append(node("p", notes));
  content.append(block);
  return block;
}

function table(host, caption, headers, rows) {
  if (!rows.length) return;
  const wrapper = node("div", null, "table-frame");
  wrapper.tabIndex = 0;
  wrapper.setAttribute("aria-label", caption);
  const element = node("table");
  element.append(node("caption", caption));
  const head = element.createTHead().insertRow();
  for (const label of headers) {
    const cell = node("th", label);
    cell.scope = "col";
    head.append(cell);
  }
  const body = element.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) row.append(node("td", value ?? "—"));
  }
  wrapper.append(element);
  host.append(wrapper);
}

function deferred(title, render, id) {
  const detail = node("details", node("summary", title), "score-detail");
  if (id) detail.id = id;
  detail.addEventListener("toggle", () => {
    if (detail.open && detail.childElementCount === 1) {
      const content = node("div", null, "detail-body");
      render(content);
      detail.append(content);
    }
  });
  return detail;
}

function placement(panel, title, rows, render) {
  const host = document.getElementById(panel);
  let titleNode = node("h3", title);
  titleNode.id = panel + "-title";
  host.setAttribute("aria-labelledby", titleNode.id);
  const label = node("label", "搜索名称、分类或编号");
  const search = node("input");
  search.type = "search";
  search.placeholder = "输入关键词";
  label.append(search);
  const status = node("p", null, "score-status");
  status.setAttribute("role", "status");
  const tools = node("div", null, "score-tools");
  tools.append(label, status);
  const contents = node("div", null, "score-list");
  for (const row of rows) {
    const detail = deferred(row.label, content => render(content, row.value), panel + "-" + row.id);
    contents.append(detail);
    row.element = detail;
  }
  search.addEventListener("input", () => {
    const query = search.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const row of rows) {
      const match = query.every(term => row.label.toLowerCase().includes(term));
      row.element.hidden = !match;
      if (match) count++;
    }
    status.textContent = `显示 ${count} / ${rows.length} 条`;
  });
  status.textContent = `共 ${rows.length} 条`;
  host.replaceChildren(titleNode, tools, contents);
}

function fieldRow(field) {
  return { id: field.slug, label: `${field.index} · ${field.name_zh} · ${field.domain_zh}`, value: field };
}

function showTop(host, field) {
  table(host, "图谱发布值", ["国家或地区", "综合份额"],
    field.top5.map(row => [row.name_zh, percent(row.share)]));
}

function showTech(content, f) {
  content.append(link("打开该领域图谱", `./tech/?slide=${Number(f.index)}`));
  const composite = section(content, "国家与地区份额",
    `科研 ${percent(f.weights.science)} · 产业 ${percent(f.weights.industry)}`);
  table(composite, "前五分项与发布值", ["国家或地区", "科研份额", "产业份额", "综合份额"],
    f.top5.map(r => [r.name_zh, percent(r.sci_share), percent(r.ind_share), percent(r.share)]));
  if (f.sovietFloor != null) composite.append(node("p", `苏联科研份额编辑下限 ${percent(f.sovietFloor)}。`));
  const scienceMass = f.science.reduce((sum, sample) => sum + Math.sqrt(sample.count || 0), 0);
  const science = section(content, "科研轨输入", "同一领域使用多组学术样本时，先各自归一，再按样本总量的平方根配比。");
  table(science, "OpenAlex 样本", ["专题标识", "检索层级", "样本篇数", "混合系数"],
    f.science.map(sample => [sample.name, sample.tier, number(sample.count),
      scienceMass ? rate(Math.sqrt(sample.count || 0) / scienceMass) : "—"]));
  for (const sample of f.science) {
    science.append(deferred(`查看 ${sample.name} 的国家分组`, panel => {
      table(panel, sample.name, ["国家或地区", "分组计数"],
        Object.entries(sample.groups).sort(byValue).map(([cc, n]) => [country(cc), number(n)]));
    }));
  }
  for (const sample of f.sovietInputs) {
    science.append(deferred(`查看 ${sample.name} 的苏联历史归集`, panel => {
      panel.append(node("p", `归集早期署名 ${number(sample.western_1950_1991_total)} 篇 · 补入旗舰期刊 ${number(sample.soviet_flagship_cited20)} 篇。`));
      table(panel, "后继地区扣除篇数", ["国家或地区", "篇数"],
        Object.entries(sample.western_1950_1991_by_cc || {}).sort(byValue).map(([key, value]) => [country(key), number(value)]));
    }));
  }
  const industry = section(content, "产业轨各计分项");
  if (!f.industry.length) industry.append(node("p", "本领域产业轨权重为 0%。"));
  for (const component of f.industry) {
    industry.append(deferred(`${rate(component.weight)} 产业轨 · ${rate(component.weight * f.weights.industry / 100)} 综合分 · ${component.name}`, panel => {
      panel.append(node("p", `计算分母 ${number(component.denominator)}${component.wipo ? ` · WIPO PCT 分类 ${component.wipo}` : ""}`));
      table(panel, "产业计分输入", ["国家或地区", "输入值", "输入份额", "归一及尾部分配前的产业轨贡献"],
        Object.entries(component.values).sort(byValue).map(([cc, value]) => {
          const share = 100 * value / component.denominator;
          return [country(cc), number(value), percent(share), number(share * component.weight)];
        }));
    }));
  }

  const hist = f.history;
  const schools = section(content, "高校历史榜 · 八席逐项得分",
    `去重记录 ${number(hist.matched)} 篇 · 关联高校 ${number(hist.linked)} 篇 · 达标候选 ${number(hist.eligible)} 所 · 2026 样本最晚 ${hist.last_2026 || "暂无记录"}`);
  const eraMass = hist.era_support.map((support, i) => support * [.25, .25, .30, .20][i]);
  const total = eraMass.reduce((a, b) => a + b, 0);
  table(schools, "跨年代权重", ["年代", "名义权重", "覆盖系数", "历史项内实际权重"],
    scores.map((name, i) => [name, rate([.25, .25, .30, .20][i]), rate(hist.era_support[i]),
      total ? rate(eraMass[i] / total) : "—"]));
  table(schools, "各分题链接高校的去重样本数", ["分题", ...hist.periods.map(r => `${r[0].slice(0,4)}–${r[1].slice(0,4)}`)],
    hist.branches.map((name, i) => [name, ...hist.coverage.map(era => number(era[i]))]));
  table(schools, "排除记录", ["原因", "未纳入条数"], Object.entries(hist.excluded));
  for (const r of hist.top8) {
    schools.append(deferred(`第 ${r.rank} 名 · ${r.en} ${r.zh} · ${number(r.score)} 分`, panel => {
      panel.append(node("p", `${r.papers} 篇 · 发表年份 ${r.years.join("、")} · 调权名次 ${r.variant_ranks.join("、")}`));
      table(panel, "四个年代分、近五年分和贡献", ["分项", "标准分", "综合权重", "贡献分"],
        [...r.era_scores.map((score, i) => [scores[i], number(score), rate(.90 * eraMass[i] / total),
          number(score * .90 * eraMass[i] / total)]),
        ["2021–2025 OpenAlex", number(r.recent_component), "10%", number(.10 * r.recent_component)]]);
      const sources = node("ul");
      sources.append(node("li", link("ROR 机构身份", r.ror)));
      for (const proof of r.proof) {
        const url = proof.doi ? `https://doi.org/${proof.doi}` :
          `https://explore.openaire.eu/search/result?pid=${encodeURIComponent(proof.id || proof.key)}`;
        sources.append(node("li", link(`${proof.date} · ${proof.title}`, url)));
      }
      panel.append(sources);
    }));
  }
  schools.append(deferred("展开 2021–2025 OpenAlex 综合指标配置", panel => {
    const r = f.recent;
    table(panel, "有效指标及权重", ["指标", "近五年子分权重", "对高校总分的名义权重"],
      Object.entries(r.score_weights).map(([key, weight]) => [recentLabels[key] || key, rate(weight), rate(.10 * weight)]));
    panel.append(node("p", "高影响产出通常为 80% 前 10% 折算发文 + 20% 全部折算发文，缺高影响样本时只用全部发文。前沿会刊采用近三年指定会刊，缺可用会刊时回退至近三年折算发文。"));
    panel.append(node("p", [r.venue_method, r.transfer_method].filter(Boolean).join(" · ")));
    table(panel, "采样框架权重", ["指标", "采样框", "权重"], Object.entries(r.frame_weights).flatMap(([key, frames]) =>
      Object.entries(frames || {}).map(([name, share]) => [recentLabels[key] || key, recentLabels[name] || name, rate(share)])));
    table(panel, "检索记录", ["采样框", "OpenAlex 筛选"], Object.entries(r.sources).map(([key, item]) =>
      [recentLabels[key] || key, item.filter || "见记录 JSON"]));
  }));
}

function showHumanities(content, f) {
  content.append(link("打开该领域图谱", `./humanities/legacy_96.html?slide=${Number(f.index)}`));
  section(content, "领域配比", `学术著述 ${f.rates[0]}% · 综合影响 ${f.rates[1]}% · 学科建制 ${f.rates[2]}%。${f.source}`);
  showTop(content, f);
  const active = f.inputs.reduce((sum, row) => sum + row.weight, 0);
  for (const row of f.inputs) {
    content.append(deferred(`${row.name} · 合并系数 ${number(row.weight)}（归一后 ${rate(row.weight / active)}）`, panel => {
      const model = row.model;
      panel.append(node("p", `学术著述 ${rate(model.weights[0])} · 综合影响 ${rate(model.weights[1])} · 学科建制 ${rate(model.weights[2])}${row.count == null ? "" : ` · 文献量 ${number(row.count)}`}`));
      for (const [label, items, weight] of [
        ["学术著述", model.research, model.weights[0]],
        ["综合影响", model.impact, model.weights[1]],
        ["学科建制", model.institutions, model.weights[2]],
      ]) {
        table(panel, label, ["指标或来源", "支柱内部权重", "本子领域名义权重"],
          items.map(([name, ratio]) => [name, rate(ratio), rate(ratio * weight)]));
        if (!items.length) panel.append(node("p", `${label}暂无可用独立输入。`));
      }
      table(panel, "OpenAlex 著述样本内部权重", ["子样本", "有效权重", "样本量"],
        model.openalex.map(([name, weight, count]) => [name, rate(weight), number(count)]));
      table(panel, "QS 对应学科", ["学科", "匹配系数"], model.qsTopics.map(([name, value]) => [name, number(value)]));
      if (model.topicIds.length) panel.append(node("p", `OpenAlex 主题 ${model.topicIds.join("、")}`));
      if (model.sovietFloor != null) panel.append(node("p", `苏联研究份额编辑下限 ${percent(model.sovietFloor)}。`));
    }));
  }
}

function showAcademic(content, f) {
  content.append(link("打开该学术领域的地图", `./humanities/academic-atlas.html#${f.id}`),
    node("p", `题名匹配词 ${f.terms.split("|").join("、")}`),
    link("查看 OpenAlex 分组查询", f.source));
  table(content, "作者机构所在国家或地区的分组计数", ["国家或地区", "篇数"],
    Object.entries(f.countries).sort(byValue).map(([cc, count]) => [country(cc), number(count)]));
}

const denominators = {
  normalized_listed_provinces: "有记录省区指标值合计",
  sum_of_31_provinces: "31 个省区的指标值合计",
  listed_company_sample_revenue: "该专题入选企业及分部的合计营收",
  national_total: "对应指标的全国值",
  observed_reactor_total: "协会已列核电机组发电量合计",
};

function showChina(content, f, factors) {
  content.append(link("打开产业专题", `./china/?slide=${Number(f.index)}`));
  const rule = section(content, f.metric_label, f.pending ? "该专题列入待复核清单。" : null);
  rule.append(node("p", `分母口径：${denominators[f.share_basis] || f.share_basis}${f.denominator ? ` · ${number(f.denominator)} ${f.unit || ""}` : ""}`),
    node("p", source(f.source_ref)));
  if (f.metric_scope) rule.append(node("p", `覆盖范围：${f.metric_scope}`));
  if (f.scope_note) rule.append(node("p", f.scope_note));
  if (f.selection) rule.append(node("p", `样本筛选：${f.selection}`));
  if (f.unallocated_share) rule.append(node("p", `未分配份额：${percent(f.unallocated_share)}`));
  const provinceRows = Object.entries(f.provinceNames);
  table(content, "34 个省级地区在网页数据中的份额", ["地区", "记录原值", "网页份额"],
    provinceRows.map(([adcode, [name, code]]) => [name, number(f.raw?.[code]),
      adcode in f.provinces ? percent(f.provinces[adcode] / 100) : "无列值"]));
  if (f.composite_method?.weights) {
    const names = { crude_oil: "原油产量", natural_gas: "天然气产量", crude_refining: "原油加工量" };
    for (const [key, weight] of Object.entries(f.composite_method.weights)) {
      const factor = factors[key];
      if (!factor) continue;
      content.append(deferred(`${names[key]} · 等权 ${rate(weight)} · 全国量 ${number(factor.national_total)}`, panel => {
        if (factor.source_url) panel.append(link(`${factor.year} · ${factor.indicator_name}来源`, factor.source_url));
        table(panel, "油气分项原值与对指数的贡献", ["地区", "原值", "占全国", "贡献百分点"],
          provinceRows.map(([, [name, code]]) => {
            const value = factor.values[code];
            const share = value == null ? null : value / factor.national_total * 100;
            return [name, number(value), percent(share), share == null ? "—" : number(share * weight)];
          }));
      }));
    }
  }
  if (f.records.length) {
    const nameForCode = Object.fromEntries(Object.values(f.provinceNames).map(([name, code]) => [code, name]));
    content.append(deferred(`展开 ${f.records.length} 条营收计算输入`, panel => {
      table(panel, "上市公司及分部营收", ["代码", "企业", "归集地区", "原始营收", "原单位", "换算人民币元", "财年", "来源"],
        f.records.map(row => [row.code, row.name, nameForCode[row.province_code] || row.province_code,
          number(row.original_value), row.original_unit, number(row.revenue_cny), row.period,
          row.source_url ? link("数据来源", row.source_url) : "—"]));
    }));
  }
}

function showHistorical(content, row, model) {
  table(content, "逐轴得分、贡献和评分依据", ["维度", "原分", "档位", "权重", "贡献分", "依据"],
    model.axes.map((axis, i) => [axis.name, number(row.scores[i]), row.grades[i],
      percent(axis.weight), number(row.scores[i] * axis.weight / 100), row.evidence[i]]));
  content.append(node("p", `综合分 ${row.score} · ${row.grade} · 历史峰值 ${row.peak_seats} 席 · 最近届次 ${row.latest_seats} 席 · 折算 ${row.eff_seats} 席。`));
  const yearScore = Math.min(92, Math.max(50, 26 + 16.5 * Math.log2(Math.max(row.yearsActive, 4) / 2)));
  content.append(node("p", `组织存续输入：${row.yearsActive} 年 · 年限分 ${number(yearScore)} · 换届承继与组织制度化分 ${number(row.successionScore)}。`));
  const refs = node("ul");
  for (const ref of row.refs) refs.append(node("li", link(ref.name, ref.href)));
  content.append(refs);
}

function showCaucus(content, row, model) {
  content.append(node("p", `归档名册 ${row.sourceCount} 人 · 对上正式众议员 ${row.matched} 人 · Voteview 关联 ${row.voteLinked} 人`));
  if (row.source) content.append(link("公开名册来源", row.source));
  table(content, "原值、分项位次、分位及样本证据", ["维度", "原值", "名次", "分位", "证据"],
    model.metrics.map(metric => {
      const item = row.metrics[metric.id];
      const e = item?.evidence || {};
      const evidence = e.num != null ? `${number(e.num)} / ${number(e.den)}` :
        e.rolls != null ? `${e.rolls} 场` : e.states != null ? `${e.states} 州` :
        e.seats ? `${e.seats.length} 个领导席` : "—";
      return [metric.name, item?.raw == null ? "缺测" : `${number(item.raw)} ${metric.unit}`,
        number(item?.rank), number(item?.score), evidence];
    }));
  const states = row.metrics.states?.evidence?.top || [];
  table(content, "归档州域证据", ["州", "成员"], states);
  const seats = row.metrics.committees?.evidence?.seats || [];
  table(content, "常设委员会领导席", ["委员会", "成员", "职务"], seats.map(e => [e.committee, e.name, e.title]));
  const examples = row.metrics.margin?.evidence?.examples || [];
  table(content, "临界表决例证", ["日期", "表决", "全场票差", "本团胜方票", "本团另一方票"],
    examples.map(e => [e.date, link(e.bill || e.name, e.url), e.gap, e.winnerVotes, e.loserVotes]));
}

function showCongressRules(history, current) {
  const historical = document.getElementById("historical-rules");
  table(historical, "历史榜八维定义", ["维度", "权重", "依据和判定"],
    history.axes.map(axis => [axis.name, percent(axis.weight), axis.definition]));
  table(historical, "SABCD 等级下限（含）", ["档位", "最低分", "雷达半径"],
    history.gradeBands.map(band => [band.grade, number(band.min), number(band.radius)]));
  const currentHost = document.getElementById("caucus-rules");
  table(currentHost, "第 119 届八轴的可用样本", ["维度", "单位", "有效党团", "雷达中位分位"],
    current.metrics.map(metric => [metric.name, metric.unit, metric.sampleCount, metric.median]));
}

async function start() {
  const response = await fetch("./scoring-details.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const records = await response.json();
  placement("tech-detail", "72 个科技领域 · 产业分项与高校分数", records.tech.map(fieldRow), showTech);
  placement("humanities-detail", "72 领域图谱 · 逐领域评分配置", records.humanities.map(fieldRow), showHumanities);
  placement("academic-detail", "153 领域学术地图 · 逐领域检索记录", records.academic.map(f => ({
    id: f.id, label: `${f.id} · ${f.name} · ${f.cluster} / ${f.group}`, value: f
  })), showAcademic);
  placement("china-detail", "60 个产业专题 · 指标、来源和省区份额", records.china.map(fieldRow),
    (content, f) => showChina(content, f, records.chinaFactors));
  showCongressRules(records.historical, records.caucuses);
  placement("historical-detail", "历史榜 · 各候选党团八维评分", records.historical.candidates.map(f => ({
    id: f.id, label: `第 ${f.rank} 名 · ${f.name} · ${f.score} 分`, value: f
  })), (content, f) => showHistorical(content, f, records.historical));
  placement("caucus-detail", "第 119 届 · 逐党团八项原值", records.caucuses.caucuses.map(f => ({
    id: f.id, label: `${f.name} · ${f.english}`, value: f
  })), (content, f) => showCaucus(content, f, records.caucuses));
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches("details.score-detail")) {
    target.open = true;
    target.scrollIntoView();
  }
}

start().catch(error => {
  console.error(error);
  for (const host of document.querySelectorAll("[data-score-panel]")) {
    host.replaceChildren(node("p", "计分明细未能加载。"), link("直接打开计分记录 JSON", "./scoring-details.json"));
  }
});
