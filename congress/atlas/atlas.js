"use strict";

const data = window.CAUCUS_ATLAS;
const groups = new Map(data.caucuses.map((row) => [row.id, row]));
const measures = new Map(data.metrics.map((metric) => [metric.id, metric]));
const param = new URLSearchParams(location.search);
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const workspace = document.querySelector("#workspace");
const film = document.querySelector("#film");
const filmFrame = document.querySelector("#film-frame");
const formatNumber = new Intl.NumberFormat("zh-CN");
const navigation = ["profile", "compare", "ranks", "method"];
const blockLabels = { D: "民主党为主", R: "共和党为主", B: "两党各达 20%" };
const sourceLabels = { official: "党团官方名册", secondary: "第三方公开名册" };
const colors = ["#ffbb9c", "#a3c5ff"];
const state = {
  view: "profile",
  a: groups.get(param.get("caucus"))?.id ?? data.caucuses[0].id,
  b: groups.has("psc") ? "psc" : data.caucuses[1].id,
  metric: "size",
  rank: "size",
  search: "",
  filter: "",
  median: true,
};
if (state.a === state.b) state.b = data.caucuses.find((row) => row.id !== state.a).id;

const esc = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[char]));
const fmt = (value) => formatNumber.format(value);
const split = (value) => value == null ? "—" : value.toFixed(1);
const rawNumber = (value, metric) => value == null ? "—" : (
  metric.id === "size" || metric.id === "committees" ? fmt(value) : value.toFixed(metric.id === "states" ? 1 : 2)
);
const rawLabel = (value, metric) => value == null ? "—" : (
  `${rawNumber(value, metric)}${metric.unit === "%" ? "%" : " " + metric.unit}`
);
const link = (label, href) => `<a href="${esc(href)}" target="_blank" rel="noreferrer">${esc(label)} ↗</a>`;

function setRoute() {
  const page = location.hash.slice(1);
  state.view = navigation.includes(page) ? page : "profile";
  render();
}

function statusStrip() {
  document.querySelector("#status").innerHTML = `
    <span><strong>${fmt(data.caucuses.length)}</strong>个党团样本</span>
    <span><strong>${fmt(data.metrics.length)}</strong>个定量维度</span>
    <span><strong>${fmt(data.window.contested)}</strong>场争议表决</span>
    <span>表决档案 ${data.window.from} — ${data.window.through}</span>`;
}

function selectGroup(id) {
  if (!groups.has(id)) return;
  const before = [groups.get(state.a), state.view === "compare" ? groups.get(state.b) : null];
  if (state.view === "compare" && id === state.b) state.b = state.a;
  state.a = id;
  if (state.view === "profile" || state.view === "compare") {
    populateDirectory();
    populateDetail(before);
  } else {
    location.hash = "profile";
  }
}

function workingGroups() {
  return [groups.get(state.a), state.view === "compare" ? groups.get(state.b) : null];
}

function directory() {
  return `<aside class="directory" aria-label="党团目录">
    <div class="directory-head">
      <h3>${state.view === "compare" ? "选择党团 A" : "党团名录"}</h3>
      <div class="filters">
        <input type="search" id="caucus-search" placeholder="按中英文名称搜索" aria-label="搜索党团" value="${esc(state.search)}">
        <select id="caucus-filter" aria-label="筛选党团">
          ${[
            ["", "全部样本"], ["official", "仅官方党团名册"], ["D", "民主党为主"],
            ["R", "共和党为主"], ["B", "两党各达 20%"],
          ].map(([value, text]) => `<option value="${value}"${value === state.filter ? " selected" : ""}>${text}</option>`).join("")}
        </select>
      </div>
    </div>
    <div id="directory-list" class="directory-list"></div>
  </aside>`;
}

function populateDirectory() {
  const list = document.querySelector("#directory-list");
  const scroll = list.scrollTop;
  const query = state.search.trim().toLowerCase();
  const found = data.caucuses.filter((row) =>
    (!state.filter || row.bloc === state.filter || row.quality === state.filter)
    && (row.name + " " + row.english).toLowerCase().includes(query)
  );
  list.innerHTML = found.map((row) => `<button data-group="${row.id}" aria-pressed="${row.id === state.a}">
    <span><strong>${esc(row.name)}</strong><small>${blockLabels[row.bloc]} · ${row.quality === "official" ? "官方" : "第三方"}</small></span>
    <span class="member-number" title="众议院有表决权成员数">${fmt(row.metrics.size.raw)}</span>
  </button>`).join("") || `<p class="no-match">没有符合条件的党团。</p>`;
  list.scrollTop = scroll;
}

function renderProfile() {
  const compare = state.view === "compare";
  return `<div class="workspace-heading">
    <div><h2>${compare ? "双团对照" : "党团八维画像"}</h2><p>${compare ? "在同一套分位刻度上比较两个党团。" : "从名录选择党团，点击维度查看原值与证据。"}</p></div>
    ${compare
      ? '<button class="outline" data-action="preset">对照示例</button>'
      : '<a class="outline" href="#compare">双团对照 →</a>'}
  </div>
  <div class="explorer">
    ${directory()}
    <section class="radar-card" aria-label="雷达图">
      <div class="radar-header"></div><figure class="radar-figure"></figure><div class="chart-meta"></div>
    </section>
    <aside class="inspector" aria-label="维度明细">
      <div class="inspector-head"><h3>分项与证据</h3>${compare ? '<span>分位 <b>A</b> / <b>B</b></span>' : '<span>样本分位</span>'}</div>
      <div class="metrics-list"></div><div class="evidence" aria-live="polite"></div>
    </aside>
  </div>`;
}

function compareSelect(id, row, other, label) {
  return `<label>${label}<select id="${id}">
    ${data.caucuses.map((candidate) => `<option value="${candidate.id}"${candidate === row ? " selected" : ""}${candidate === other ? " disabled" : ""}>${esc(candidate.name)}</option>`).join("")}
  </select></label>`;
}

function legend(a, b, showMedian) {
  return `<div class="chart-legend">
    <span><i></i>${b ? esc(a.name) : "当前党团"}</span>
    ${b ? `<span class="secondary"><i></i>${esc(b.name)}</span>` : ""}
    <span class="median"${showMedian ? "" : " hidden"}><i></i>各轴样本中位</span>
  </div>`;
}

function populateDetail(before = null) {
  const [a, b] = workingGroups();
  document.querySelector(".radar-header").innerHTML = b
    ? `<div class="compare-selectors">${compareSelect("group-a", a, b, "党团 A")}${compareSelect("group-b", b, a, "党团 B")}</div>`
    : `<h3>${esc(a.name)}</h3><p lang="en" class="english">${esc(a.english)}</p><p class="roster-tag">${blockLabels[a.bloc]} · ${sourceLabels[a.quality]}</p>`;
  document.querySelector(".chart-meta").innerHTML = `${legend(a, b, state.median)}<label><input id="median-check" type="checkbox"${state.median ? " checked" : ""}> 样本基线</label>`;
  const figure = document.querySelector(".radar-figure");
  figure.innerHTML = radarMarkup(a, b, state.metric, state.median);
  animateRadar(figure, a, b, before);
  renderEvidence();
}

function evidenceDetails(row, metric, abbreviated = false) {
  const item = row.metrics[metric.id];
  const extra = item.evidence;
  if (extra.reason) return `<p>${esc(extra.reason)}</p>`;
  switch (metric.id) {
    case "size":
      return `<p>${sourceLabels[row.quality]}列出 ${fmt(row.sourceCount)} 人，${fmt(row.matched)} 人能关联议员编号，${fmt(item.raw)} 人符合本页众议院口径。</p>`;
    case "states":
      return `<p>实际覆盖 ${extra.states} 州。${abbreviated ? "" : "成员最多的州为" + extra.top.slice(0, 3).map(([abbr, count]) => `${abbr} ${count} 人`).join("、") + "。"}</p>`;
    case "balance":
      return `<p>民主党 ${row.party.D} 人 · 共和党 ${row.party.R} 人${row.party.I ? " · 其他 " + row.party.I + " 人" : ""}</p>`;
    case "committees":
      return `<p>本团成员分布在 ${extra.committees} / ${data.committeeTotal} 个常设委员会。</p>
        ${abbreviated || !extra.seats.length ? "" : `<ul>${extra.seats.slice(0, 2).map((seat) => `<li>${esc(seat.committee)} · ${esc(seat.name)}（${seat.title === "Ranking Member" ? "少数党首席" : "主席"}）</li>`).join("")}</ul>`}`;
    case "turnout":
      return `<p>${fmt(extra.num)} 张赞反票 / ${fmt(extra.den)} 次在任可投机会。</p>`;
    case "agreement":
      return `<p>${fmt(extra.rolls)} 场至少有 5 名本团成员投赞反票的争议表决。</p>`;
    case "dissent":
      return `<p>${fmt(extra.num)} 票偏离本党多数 / ${fmt(extra.den)} 票可判定。</p>`;
    case "margin":
      return `<p>覆盖 ${fmt(extra.num)} / ${fmt(extra.den)} 场临界表决。</p>
      ${!extra.examples.length ? "" : `<ul>${extra.examples.slice(0, abbreviated ? 1 : 2).map((example) => `<li>${link(example.date + (example.bill ? " · " + example.bill : ""), example.url)} · 票差 ${example.gap}，团内净胜 ${example.winnerVotes - example.loserVotes} 票</li>`).join("")}</ul>`}`;
  }
}

function renderEvidence() {
  const [a, b] = workingGroups();
  document.querySelector(".metrics-list").innerHTML = data.metrics.map((metric) => `
    <button class="metric-row" data-metric="${metric.id}" aria-pressed="${metric.id === state.metric}">
      <span>${metric.name}</span><span>
        <strong title="党团 A 分位">${split(a.metrics[metric.id].score)}</strong>
        ${b ? `<strong class="b-score" title="党团 B 分位">${split(b.metrics[metric.id].score)}</strong>` : ""}
      </span>
    </button>`).join("");
  const metric = measures.get(state.metric);
  const values = [a, b].filter(Boolean).map((row, index) => {
    const item = row.metrics[metric.id];
    return `<div class="value-line"><span class="value${index ? " b-value" : ""}">${rawNumber(item.raw, metric)}${item.raw == null ? "" : `<small>${metric.unit}</small>`}</span>${b ? (index ? "B 原值" : "A 原值") : "原始值"}</div>
      ${evidenceDetails(row, metric, Boolean(b))}`;
  }).join("");
  const refs = metric.id === "committees"
    ? link("委员会席位", data.sources.assignments)
    : data.metrics.indexOf(metric) >= 4 ? link("Voteview 逐票口径", data.sources.votes) : "";
  document.querySelector(".evidence").innerHTML = `<h4>${metric.name}</h4><p>${metric.definition}</p>${values}
    <div class="evidence-links">${link(b ? "A 名册" : "党团名册", a.source)}${b ? link("B 名册", b.source) : ""}${refs}</div>`;
  document.querySelectorAll(".radar-card [data-axis]").forEach((axis) => {
    axis.classList.toggle("is-active", axis.dataset.axis === state.metric);
  });
}

function renderRanks() {
  const metric = measures.get(state.rank);
  const rows = data.caucuses.slice().sort((a, b) =>
    (b.metrics[metric.id].raw ?? -Infinity) - (a.metrics[metric.id].raw ?? -Infinity)
  );
  return `<div class="workspace-heading"><div><h2>分项榜</h2><p>按原始值降序。并列共享名次和分位。</p></div></div>
    <section class="rank-card">
      <div class="rank-axes" aria-label="选择排序维度">${data.metrics.map((item) =>
        `<button data-rank="${item.id}" aria-pressed="${item.id === metric.id}">${item.name}</button>`).join("")}</div>
      <p class="rank-definition">${metric.definition} · 有效样本 ${metric.sampleCount} 个</p>
      <div class="rank-table-wrap"><table class="rank-table">
        <thead><tr><th scope="col">名次</th><th scope="col">党团</th><th scope="col">原始值</th><th scope="col">样本分位</th><th scope="col">名册来源</th></tr></thead>
        <tbody>${rows.map((row) => {
          const item = row.metrics[metric.id];
          return `<tr><td>${item.rank ?? "—"}</td><td><button data-group="${row.id}">${esc(row.name)}</button></td>
            <td>${rawLabel(item.raw, metric)}</td><td><span class="score-bar"><i aria-hidden="true"><b style="width:${item.score ?? 0}%"></b></i>${split(item.score)}</span></td>
            <td>${sourceLabels[row.quality]}</td></tr>`;
        }).join("")}</tbody>
      </table></div>
    </section>`;
}

function renderMethod() {
  const official = data.caucuses.filter((row) => row.quality === "official").length;
  return `<div class="workspace-heading"><div><h2>方法与来源</h2><p>名册、分母和打分可逐项查验。</p></div></div>
    <div class="method-grid">
      <article class="method-block">
        <h3>八项指标</h3><dl>${data.metrics.map((metric) => `<div><dt>${metric.name} · ${metric.unit}</dt><dd>${metric.definition}</dd></div>`).join("")}</dl>
      </article>
      <article class="method-block">
        <h3>样本与分位</h3>
        <p>${data.snapshot} 归档批次，纳入 ${data.caucuses.length} 个党团。其中官方名册 ${official} 个，第三方公开名册 ${data.caucuses.length - official} 个。须至少匹配 65% 的名册人数，且至少匹配 5 名该批次在任、有正式表决权的众议员。</p>
        <p>分位 = 100 ×（严格低于该值的样本数 + 0.5 × 并列样本数）÷ 本轴有效样本数。每轴独立计算，零值参与排名。各轴含义不同，页面以单项榜呈现。</p>
        <p>投票以归档名册为分组回看，不能复原每次表决当天的党团成员。较高的同向、异议或临界票覆盖反映不同现象，临界票模拟也无法证明党团动员或实际决定了结果。</p>
        <details><summary>逐票筛选与最低样本</summary><p>逐票档案 ${fmt(data.window.allRolls)} 条，含 ${fmt(data.window.contested)} 场争议表决、${fmt(data.window.close)} 场临界表决。只用明确赞反，排除议长选举。争议表决至少有 300 张赞反票，且少数方至少占 20%。临界表决沿用 300 票门槛，只取一半门槛且差 1–10 票的表决。</p>
        <p>Voteview 关联须覆盖至少 80% 的党团成员。同向率至少 20 场合格表决，异议率至少 100 张可判断党内多数的票。</p></details>
        <details><summary>未进入样本的 ${data.excluded.length} 个党团</summary><ul>${data.excluded.map((row) => `<li>${link(row.name, row.source)} · ${esc(row.reason)}</li>`).join("")}</ul></details>
        <details open><summary>原始资料与数据</summary><ul>
          <li>${link("Voteview 议员逐票记录", data.sources.votes)} · ${link("表决元数据", data.sources.rollcalls)}</li>
          <li>${link("众院书记官表决档案", data.sources.clerk)} · ${link("常设委员会资料", data.sources.committees)}</li>
          <li>${link("议员与委员会数据集", data.sources.legislators)} · ${link("众院党团注册目录", data.sources.registry)}</li>
          <li><a href="data/atlas.json" id="data-download" download>下载本版八维数据 JSON ↓</a> · <a href="METHODOLOGY.md">完整方法与复算说明 ↗</a></li>
          <li>${link("封面照片 · Architect of the Capitol", data.sources.photo)}</li>
        </ul></details>
      </article>
    </div>`;
}

function render() {
  document.querySelectorAll("nav [data-view]").forEach((node) => {
    if (node.dataset.view === state.view) node.setAttribute("aria-current", "page");
    else node.removeAttribute("aria-current");
  });
  if (state.view === "method" || state.view === "ranks") {
    workspace.innerHTML = state.view === "method" ? renderMethod() : renderRanks();
    return;
  }
  workspace.innerHTML = renderProfile();
  populateDirectory();
  populateDetail();
}

const CX = 288;
const CY = 183;
const R = 136;

function position(axis, radius) {
  const angle = (axis - 2) * Math.PI / 4;
  return [CX + Math.cos(angle) * radius, CY + Math.sin(angle) * radius];
}

function points(values) {
  return values.map((value, axis) => value == null ? null : position(axis, R * value / 100));
}

function coordinates(vertex) {
  return vertex.map((value) => value.toFixed(2)).join(" ");
}

function pathFrom(vertices) {
  if (vertices.every(Boolean)) return "M " + vertices.map(coordinates).join(" L ") + " Z";
  return vertices.map((vertex, index) => {
    const next = vertices[(index + 1) % vertices.length];
    return vertex && next ? `M ${coordinates(vertex)} L ${coordinates(next)}` : "";
  }).join(" ");
}

function scoreVector(row) {
  return data.metrics.map((metric) => row ? row.metrics[metric.id].score : null);
}

function radarMarkup(a, b, active, median) {
  const rings = [25, 50, 75, 100].map((level) =>
    `<path class="radar-ring${level === 100 ? " radar-outer" : ""}" d="${pathFrom(points(Array(8).fill(level)))}"/>`
  ).join("");
  const axes = data.metrics.map((metric, axis) => {
    const [x, y] = position(axis, R);
    const [tx, ty] = position(axis, R + 15);
    const anchor = axis % 4 === 0 ? "middle" : axis < 4 ? "start" : "end";
    const labelY = axis === 0 ? ty - 12 : ty + 4;
    return `<g class="radar-axis${metric.id === active ? " is-active" : ""}" data-axis="${metric.id}">
      <line class="radar-spoke" x1="${CX}" y1="${CY}" x2="${x}" y2="${y}"/>
      <text class="radar-name" x="${tx}" y="${labelY}" text-anchor="${anchor}">${metric.short}</text>
      ${a && !b ? `<text class="radar-value" x="${tx}" y="${labelY + 16}" text-anchor="${anchor}">${split(a.metrics[metric.id].score)}</text>` : ""}
    </g>`;
  }).join("");
  const ticks = [25, 50, 75, 100].map((level) =>
    `<text class="radar-tick" x="${CX + 8}" y="${CY - level * R / 100 + 10}">${level}</text>`
  ).join("");
  const series = [a, b].filter(Boolean).map((row, index) => `<g data-series="${index}">
    <path class="radar-area" stroke="${colors[index]}" fill="${scoreVector(row).includes(null) ? "none" : colors[index]}"/>
    ${scoreVector(row).map((value) => `<circle class="radar-dot" r="3.8" fill="${colors[index]}"${value == null ? " hidden" : ""}/>`).join("")}
  </g>`).join("");
  return `<svg class="radar-svg" viewBox="0 0 576 367" role="img" aria-label="八轴雷达图，样本分位 0 至 100">
    ${rings}${axes}<path class="radar-baseline" d="${pathFrom(points(data.metrics.map((m) => m.median)))}"${median ? "" : " hidden"}/>
    ${series}${ticks}
  </svg>`;
}

function radarPainter(root, a, b, previous) {
  const layers = [a, b].filter(Boolean).map((row, index) => {
    const layer = root.querySelector(`[data-series="${index}"]`);
    const prior = previous?.[index];
    return {
      line: layer.querySelector("path"),
      dots: [...layer.querySelectorAll("circle")],
      newValues: scoreVector(row),
      oldValues: scoreVector(prior),
    };
  });
  return (progress) => {
    const ratio = 1 - (1 - Math.max(0, Math.min(1, progress))) ** 3;
    for (const layer of layers) {
      const vertices = points(layer.newValues.map((value, axis) => {
        const old = layer.oldValues[axis] ?? 0;
        return value == null ? null : old + (value - old) * ratio;
      }));
      layer.line.setAttribute("d", pathFrom(vertices));
      vertices.forEach((vertex, axis) => {
        if (vertex) {
          layer.dots[axis].setAttribute("cx", vertex[0]);
          layer.dots[axis].setAttribute("cy", vertex[1]);
        }
      });
    }
  };
}

function animateRadar(root, a, b, before = null) {
  const paint = radarPainter(root, a, b, before);
  if (reducedMotion.matches) {
    paint(1);
    return;
  }
  const chart = root.firstElementChild;
  const started = performance.now();
  paint(0);
  const frame = (time) => {
    if (root.firstElementChild !== chart || !chart.isConnected) return;
    const progress = (time - started) / 650;
    paint(progress);
    if (progress < 1) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

const compareA = groups.get("psc") ?? data.caucuses[0];
const compareB = groups.get("hfc") ?? data.caucuses.find((row) => row !== compareA);
const filmScenes = [
  { kind: "cover" },
  { kind: "guide", title: "如何读八维画像", notes: [
    ["成员与组织", "规模、州域、两党均衡与常设委员会领导席，来自名册与席位资料。"],
    ["表决与行为", "参投、同向、异议与临界票覆盖，来自第 119 届众议院逐票记录。"],
    ["0–100 样本分位", "越靠外表示原值在这个样本里越高。虚线是各轴分位的中位。"],
    ["原值随图展示", "分位差距可能来自很小的原值差。不同维度各自排序。"],
  ] },
  ...data.caucuses.slice().reverse().map((row) => ({ kind: "profile", a: row })),
  { kind: "compare", a: compareA, b: compareB },
  { kind: "outro", title: "样本与证据边界", notes: [
    ["公开名册", `收录 ${data.caucuses.length} 个有公开名册的党团。成员可同时属于多个党团。`],
    ["回溯观察", `用归档名册回看 ${data.window.from} 至 ${data.window.through} 的表决。`],
    ["临界票", "扣除本团全部赞反票是用于比较的假设，可回查具体唱名表决。"],
    ["资料来源", "Voteview、众院书记官、议员与委员会档案、各党团公开名册。"],
  ] },
];
let filmIndex = 0;
let timer = null;
let filmPaint = null;
let filmAnimation = 0;
let previousFocus = null;

function filmHeader(title, subtitle) {
  return `<header class="film-header"><div class="film-kicker">第 119 届众议院 · 国会党团图谱</div><h1>${esc(title)}</h1>${subtitle ? `<p class="english">${esc(subtitle)}</p>` : ""}</header>`;
}

function filmNotes(scene) {
  return `${filmHeader(scene.title)}<div class="film-notes">${scene.notes.map(([title, copy]) =>
    `<article><h2>${title}</h2><p>${copy}</p></article>`).join("")}</div>`;
}

function filmProfile(a, b) {
  const size = a.metrics.size.raw;
  const standout = data.metrics.filter((metric) => a.metrics[metric.id].score != null)
    .sort((left, right) => a.metrics[right.id].score - a.metrics[left.id].score)[0];
  const same = measures.get("agreement");
  const margin = measures.get("margin");
  const summary = b
    ? `<h2>同向与临界</h2>
      <p>${esc(a.name)}<br>同向 ${rawLabel(a.metrics.agreement.raw, same)} · 临界 ${rawLabel(a.metrics.margin.raw, margin)}</p>
      <p>${esc(b.name)}<br>同向 ${rawLabel(b.metrics.agreement.raw, same)} · 临界 ${rawLabel(b.metrics.margin.raw, margin)}</p>
      <p class="small">同向率来自党团内的逐票配对。临界覆盖按扣除本团净票测算。</p>`
    : `<h2>名册与构成</h2><strong class="hero-number">${fmt(size)}</strong><p class="small">有表决权众议员</p>
      <p>民主党 ${a.party.D} 人<br>共和党 ${a.party.R} 人${a.party.I ? `<br>其他 ${a.party.I} 人` : ""}</p>
      <p class="small">${sourceLabels[a.quality]} · ${blockLabels[a.bloc]}</p>
      <p>本团最高分位<br>${standout.name} · ${split(a.metrics[standout.id].score)}</p>`;
  return `${filmHeader(b ? "双团对照" : a.name, b ? `${a.name} × ${b.name}` : a.english)}
    <div class="film-body">
      <aside class="film-sidebar">${summary}</aside>
      <figure>${radarMarkup(a, b, null, true)}${legend(a, b, true)}</figure>
      <aside class="film-scores"><div class="film-score-head"><h2>八维分项</h2>
        <p>${b ? "A 分位 · B 分位" : "原值 · 样本分位"}</p></div>
        ${data.metrics.map((metric) => `<div><span>${metric.name}</span>
        ${b ? `<strong>${split(a.metrics[metric.id].score)}</strong><strong class="b-score">${split(b.metrics[metric.id].score)}</strong>`
          : `<small>${rawLabel(a.metrics[metric.id].raw, metric)}</small><strong>${split(a.metrics[metric.id].score)}</strong>`}</div>`).join("")}
      </aside>
    </div>`;
}

function renderFilm(index, animate = false) {
  const limit = filmScenes.length - 1;
  filmIndex = Number.isInteger(index) ? Math.min(limit, Math.max(0, index)) : 0;
  const scene = filmScenes[filmIndex];
  filmFrame.dataset.scene = scene.kind === "profile" ? scene.a.id : scene.kind;
  filmFrame.classList.toggle("film-cover", scene.kind === "cover");
  const cover = `<div class="film-cover-copy"><p class="film-kicker">第 119 届众议院</p><h1>国会党团图谱</h1>
    <p>${data.caucuses.length} 份公开名册 · 八项定量指标<br>从组织构成到实际表决</p></div>
    <p class="film-photo-credit">美国国会大厦西立面 · Architect of the Capitol</p>`;
  filmFrame.innerHTML = `<div class="film-content">${scene.kind === "cover" ? cover : scene.a ? filmProfile(scene.a, scene.b) : filmNotes(scene)}</div>
    <div class="film-footer"><span>党团图谱 · 第 119 届众议院</span><span>${String(filmIndex + 1).padStart(2, "0")} / ${filmScenes.length}</span></div>`;
  filmPaint = scene.a ? radarPainter(filmFrame, scene.a, scene.b) : null;
  cancelAnimationFrame(filmAnimation);
  if (filmPaint && animate && !reducedMotion.matches) {
    const start = performance.now();
    filmPaint(0);
    const frame = (time) => {
      const progress = (time - start) / 840;
      filmPaint(progress);
      if (progress < 1) filmAnimation = requestAnimationFrame(frame);
    };
    filmAnimation = requestAnimationFrame(frame);
  } else {
    filmPaint?.(1);
  }
  document.querySelector("#film-position").textContent = `${filmIndex + 1} / ${filmScenes.length}`;
  document.querySelector('[data-action="film-prev"]').disabled = filmIndex === 0;
  document.querySelector('[data-action="film-next"]').disabled = filmIndex === limit;
}

function fitFilm() {
  if (film.hidden) return;
  const parent = filmFrame.parentElement;
  filmFrame.style.zoom = Math.min(parent.clientWidth / 1920, parent.clientHeight / 1080);
}

function playFilm(play) {
  clearInterval(timer);
  timer = null;
  if (play) {
    if (filmIndex === filmScenes.length - 1) renderFilm(0, true);
    timer = setInterval(() => {
      renderFilm(filmIndex + 1, true);
      if (filmIndex === filmScenes.length - 1) playFilm(false);
    }, 8000);
  }
  document.querySelector('[data-action="film-play"]').textContent = play ? "暂停" : "播放";
}

function openFilm(index, exporting = false) {
  film.hidden = false;
  film.classList.toggle("export", exporting);
  previousFocus = document.activeElement;
  document.body.classList.add("presenting");
  document.querySelectorAll("body > :not(#film):not(script)").forEach((node) => { node.inert = true; });
  fitFilm();
  renderFilm(index, !exporting);
  if (!exporting) document.querySelector('[data-action="close-film"]').focus();
}

function closeFilm() {
  playFilm(false);
  cancelAnimationFrame(filmAnimation);
  film.hidden = true;
  document.body.classList.remove("presenting");
  document.querySelectorAll("body > :not(#film):not(script)").forEach((node) => { node.inert = false; });
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  previousFocus?.focus();
}

workspace.addEventListener("input", (event) => {
  if (event.target.id !== "caucus-search") return;
  state.search = event.target.value;
  populateDirectory();
});

workspace.addEventListener("change", (event) => {
  const { id, value, checked } = event.target;
  if (id === "caucus-filter") {
    state.filter = value;
    populateDirectory();
  } else if (id === "group-a" || id === "group-b") {
    const previous = workingGroups();
    if (id === "group-a") state.a = value;
    else state.b = value;
    populateDirectory();
    populateDetail(previous);
    document.getElementById(id).focus();
  } else if (id === "median-check") {
    state.median = checked;
    document.querySelector(".radar-card .radar-baseline").toggleAttribute("hidden", !checked);
    document.querySelector(".radar-card .chart-legend .median").hidden = !checked;
  }
});

document.addEventListener("click", (event) => {
  if (event.target.closest("#data-download")) {
    event.preventDefault();
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2) + "\n"], { type: "application/json" }));
    const download = document.createElement("a");
    download.href = url;
    download.download = "atlas.json";
    download.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    return;
  }
  const group = event.target.closest("[data-group]");
  const metric = event.target.closest("[data-metric], .radar-card [data-axis]");
  const rank = event.target.closest("[data-rank]");
  const action = event.target.closest("[data-action]")?.dataset.action;
  if (group) {
    selectGroup(group.dataset.group);
    document.querySelector(`.directory-list [data-group="${group.dataset.group}"]`)?.focus({ preventScroll: true });
  } else if (metric) {
    const focused = metric.dataset.metric;
    state.metric = focused ?? metric.dataset.axis;
    renderEvidence();
    if (focused) document.querySelector(`[data-metric="${focused}"]`).focus({ preventScroll: true });
  } else if (rank) {
    state.rank = rank.dataset.rank;
    render();
    document.querySelector(`[data-rank="${state.rank}"]`).focus({ preventScroll: true });
  } else if (action === "preset") {
    const previous = workingGroups();
    state.a = compareA.id;
    state.b = compareB.id;
    state.metric = "margin";
    populateDirectory();
    populateDetail(previous);
  } else if (action === "open-film") {
    openFilm(0);
  } else if (action === "close-film") {
    closeFilm();
  } else if (action === "film-play") {
    playFilm(timer == null);
  } else if (action === "film-prev" || action === "film-next") {
    renderFilm(filmIndex + (action === "film-prev" ? -1 : 1), true);
  } else if (action === "fullscreen") {
    const fullscreen = document.fullscreenElement ? document.exitFullscreen() : film.requestFullscreen();
    fullscreen.catch(() => {});
  }
});
window.addEventListener("hashchange", setRoute);
document.querySelector(".skip").addEventListener("click", (event) => {
  event.preventDefault();
  document.querySelector("#main").focus();
});
window.addEventListener("resize", fitFilm);
document.addEventListener("fullscreenchange", fitFilm);
document.addEventListener("keydown", (event) => {
  if (film.hidden || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === "Escape") closeFilm();
  if (["ArrowLeft", "ArrowRight"].includes(event.key)) {
    event.preventDefault();
    renderFilm(filmIndex + (event.key === "ArrowLeft" ? -1 : 1), true);
  }
  if (event.code === "Space" && event.target.tagName !== "BUTTON") {
    event.preventDefault();
    playFilm(timer == null);
  }
});

statusStrip();
setRoute();
if (param.get("present") === "1") openFilm(Number(param.get("scene") ?? 0), true);
if (!document.fullscreenEnabled) document.querySelector('[data-action="fullscreen"]').disabled = true;
window.SCENE_COUNT = filmScenes.length;
window.renderScene = (index) => {
  if (film.hidden) openFilm(index, true);
  else renderFilm(index);
};
window.setProgress = (progress) => {
  cancelAnimationFrame(filmAnimation);
  filmPaint?.(progress);
};
