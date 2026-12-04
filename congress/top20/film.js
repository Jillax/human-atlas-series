"use strict";

const { axes, candidates, topCount = 25, normBase, normRing = 68.5, sampleSize, gradeBands } = window.FILM_DATA;
const ranked = candidates.slice(0, topCount);
const stage = document.getElementById("stage");
const partyNames = { d: "民主党", r: "共和党", x: "跨党派" };
const partyLong = { d: "民主党", r: "共和党", x: "民主党 × 共和党" };
const query = new URLSearchParams(location.search);
const controls = document.getElementById("viewer-controls");
const sceneSelect = document.getElementById("viewer-scenes");
const prevButton = document.getElementById("viewer-prev");
const nextButton = document.getElementById("viewer-next");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

const num = (v) => String(v).padStart(2, "0");
const clamp01 = (v) => Math.max(0, Math.min(1, v));
const easeOutCubic = (x) => { const t = clamp01(x); return 1 - (1 - t) ** 3; };
const easeOutQuint = (x) => { const t = clamp01(x); return 1 - (1 - t) ** 5; };
const easeOutExpo = (x) => { const t = clamp01(x); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); };
const easeOutBack = (x, c1 = 1.7) => {
  const t = clamp01(x);
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};
const span = (t, start, dur) => clamp01((t - start) / dur);

const escapeText = (value) => String(value).replace(/[&<>"']/g, (ch) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[ch]));

function gradeClass(grade) {
  if (grade === "S+") return "grade-sp";
  if (grade === "S") return "grade-s";
  if (grade === "A+") return "grade-ap";
  if (grade === "A") return "grade-a";
  if (grade === "A-") return "grade-am";
  if (grade.startsWith("B")) return "grade-b";
  if (grade.startsWith("C")) return "grade-c";
  return "grade-d";
}

function gradeColorVar(grade) {
  if (grade === "S+") return "var(--g-sp)";
  if (grade === "S") return "var(--g-s)";
  if (grade === "A+") return "var(--g-ap)";
  if (grade === "A") return "var(--g-a)";
  if (grade === "A-") return "var(--g-am)";
  if (grade.startsWith("B")) return "var(--g-b)";
  if (grade.startsWith("C")) return "var(--g-c)";
  return "var(--g-d)";
}

const scenes = [
  ...ranked.slice().reverse().map((row) => ({
    kind: "card",
    row,
    title: `第 ${row.rank} 名 · ${row.name}（${row.grade}）`,
    seconds: 25,
  })),
  { kind: "summary", title: "综合实力总榜", seconds: 17 },
  { kind: "method", title: "八维制度锚定与 SABCD 评级口径", seconds: 17 },
  { kind: "end", title: "资料来源与榜单边界", seconds: 12 },
];

let sceneIndex = 0;
let animation = 0;

// Dominant Hero Radar Geometry (viewBox 920x716, center 460x358, radius 282)
const CX = 460;
const CY = 358;
const RADIUS = 282;
const RING_ANCHORS = [
  { r: 25, label: "C" },
  { r: 44, label: "B" },
  { r: 68, label: "A" },
  { r: 88, label: "S" },
  { r: 100, label: "S+" },
];

function point(axis, level100) {
  const angle = (axis - 2) * Math.PI / 4;
  const r = RADIUS * (level100 / 100);
  return [CX + r * Math.cos(angle), CY + r * Math.sin(angle)];
}

function polygon(levels) {
  return levels.map((val, i) => point(i, val).map((c) => c.toFixed(1)).join(",")).join(" ");
}

function radarSvg(row) {
  const rings = RING_ANCHORS.map(({ r }) =>
    `<polygon class="plot-ring${r === 100 ? " outer" : ""}" points="${polygon(Array(8).fill(r))}"/>`
  ).join("");

  const spokes = axes.map((_, i) => {
    const [x, y] = point(i, 100);
    return `<line class="spoke" x1="${CX}" y1="${CY}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}"/>`;
  }).join("");

  const ticks = RING_ANCHORS.map(({ r, label }) => {
    const [, y] = point(0, r);
    return `<text class="radar-tick" x="${CX + 9}" y="${(y + 15).toFixed(1)}">${label}</text>`;
  }).join("");

  const labels = axes.map((axis, i) => {
    const grade = row.grades[i];
    const rank = row.axis_ranks[i];
    const color = gradeColorVar(grade);
    const [vx, vy] = point(i, 100);
    if (i === 0) {
      return `<g class="radar-label-group" data-radar-lbl="${i}">
        <text class="radar-axis-name" text-anchor="middle" x="${CX}" y="${(vy - 28).toFixed(1)}">${axis.name} <tspan class="radar-axis-grade" fill="${color}" dx="6">${grade}</tspan></text>
      </g>`;
    }
    if (i === 4) {
      return `<g class="radar-label-group" data-radar-lbl="${i}">
        <text class="radar-axis-name" text-anchor="middle" x="${CX}" y="${(vy + 46).toFixed(1)}">${axis.name} <tspan class="radar-axis-grade" fill="${color}" dx="6">${grade}</tspan></text>
      </g>`;
    }
    const isRight = i < 4;
    const anchor = isRight ? "start" : "end";
    const dx = isRight ? 26 : -26;
    const dy = (i === 1 || i === 7) ? -14 : (i === 3 || i === 5) ? 14 : -4;
    const lx = vx + dx;
    const ly = vy + dy;
    const rankTag = rank <= 3 ? ` · #${rank}` : "";
    return `<g class="radar-label-group" data-radar-lbl="${i}">
      <text class="radar-axis-name" text-anchor="${anchor}" x="${lx.toFixed(1)}" y="${ly.toFixed(1)}">${axis.name}</text>
      <text text-anchor="${anchor}" x="${lx.toFixed(1)}" y="${(ly + 31).toFixed(1)}"><tspan class="radar-axis-grade" fill="${color}">${grade}</tspan><tspan class="radar-axis-rank">${rankTag}</tspan></text>
    </g>`;
  }).join("");

  return `<figure class="chart-col">
    <div class="radar-wrap">
      <svg class="radar" viewBox="0 0 920 716" role="img" aria-label="八维等级雷达图">
        <defs>
          <radialGradient id="radarFillGrad" cx="50%" cy="50%" r="55%">
            <stop offset="0%" stop-color="var(--accent)" stop-opacity="0.06"/>
            <stop offset="100%" stop-color="var(--accent)" stop-opacity="0.30"/>
          </radialGradient>
          <filter id="radarGlow" x="-22%" y="-22%" width="144%" height="144%">
            <feGaussianBlur stdDeviation="4.2" result="blur"/>
            <feMerge>
              <feMergeNode in="blur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>
        <g class="radar-grid-group">
          <circle class="radar-outer-halo" cx="${CX}" cy="${CY}" r="${RADIUS + 14}"/>
          <polygon class="radar-ambient" points="${polygon(Array(8).fill(100))}"/>
          ${rings}
          ${spokes}
          ${ticks}
        </g>
        <polygon class="radar-norm" points="${polygon(Array(8).fill(normRing))}"/>
        <polygon class="radar-pulse" points="${polygon(Array(8).fill(16))}"/>
        <polygon class="radar-pulse-2" points="${polygon(Array(8).fill(16))}"/>
        <polygon class="radar-profile" points="${polygon(row.levels)}"/>
        ${row.levels.map((val, i) => {
          const [x, y] = point(i, val);
          return `<circle class="radar-halo" data-halo="${i}" r="12" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}"/>
            <circle class="radar-point" data-dot="${i}" r="5.6" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}"/>`;
        }).join("")}
        ${labels}
      </svg>
    </div>
    <figcaption class="chart-legend">
      <span><i class="solid"></i>本团分项等级（S+ 顶格）</span>
      <span><i class="dashed"></i>实质制度基准线（70.0 · A- / B+）</span>
    </figcaption>
  </figure>`;
}

let currentBgmLabel = "House of Cards (Main Title Theme) · Jeff Beal";

function bgmBadgeHtml() {
  return `<div class="bgm-now" data-bgm-now>
    <div class="bgm-row">
      <span class="bgm-icon" aria-hidden="true">♪</span>
      <span class="bgm-tag">BGM</span>
      <span class="bgm-name" data-bgm-name>${escapeText(currentBgmLabel)}</span>
    </div>
    <div class="bgm-progress-track" data-bgm-track aria-hidden="true">
      <div class="bgm-progress-fill" data-bgm-fill></div>
    </div>
  </div>`;
}

function setBgmLabel(label) {
  if (!label) return;
  currentBgmLabel = label;
  const el = stage.querySelector("[data-bgm-name]");
  if (el) el.textContent = label;
}

function mast(title, subtitle, rightHtml = "") {
  const rightSlot = rightHtml || `<div class="mast-right mast-right-bgm-only">${bgmBadgeHtml()}</div>`;
  return `<header class="mast">
    <div class="mast-left">
      <p class="topmark">美国国会党团 · 综合实力 Top ${topCount}</p>
      <div class="mast-title-row">
        <h1>${escapeText(title)}</h1>
        <p class="english">${escapeText(subtitle)}</p>
      </div>
    </div>
    ${rightSlot}
  </header>`;
}

function footer(row = null) {
  const rightText = row
    ? `<span class="formula-note">议会政治学制度锚定评分 · 分项等级 D- 至 S+ · 实质基准70.0</span>`
    : `<span>国会历史档案 · <b>${num(sceneIndex + 1)}</b> / ${scenes.length}</span>`;
  return `<footer class="foot">
    <span>综合实力评估 · 1949—2026 · 美国众议院党团 Top ${topCount}</span>
    ${rightText}
  </footer>`;
}

function card(row) {
  const gCls = gradeClass(row.grade);
  const rightMeta = `<div class="mast-right">
    <div class="mast-right-top">
      <div class="party-badge">
        <span class="party-pill">${partyLong[row.party]}</span>
        <span class="party-period">${escapeText(row.period)}</span>
      </div>
      <div class="tier-stamp-wrap ${gCls}">
        <span class="tier-stamp-ring" aria-hidden="true"></span>
        <div class="tier-stamp ${gCls}">${row.grade}</div>
      </div>
    </div>
    ${bgmBadgeHtml()}
  </div>`;

  const dots = axes.map((_, i) => `<i data-norm-dot="${i}" class="${row.scores[i] >= normBase ? "hit" : ""}"></i>`).join("");

  const rowsHtml = axes.map((axis, i) => {
    const g = row.grades[i];
    const tVal = row.scores[i];
    const lvl = row.levels[i];
    const rnk = row.axis_ranks[i];
    return `<div class="stat-row" data-stat-row="${i}">
      <span class="stat-name">${axis.name}</span>
      <span class="grade-chip ${gradeClass(g)}">${g}</span>
      <span class="stat-t" data-stat-t="${i}">${tVal.toFixed(1)}</span>
      <span class="stat-rank${rnk <= 3 ? " top3" : ""}">#${rnk}</span>
      <span class="stat-weight">${axis.weight}%</span>
      <span class="stat-microbar"><b style="width:${lvl}%"></b></span>
    </div>`;
  }).join("");

  const renderSeatBar = (d, r) => {
    const tot = d + r;
    if (!tot) return `<div class="seat-bar" aria-hidden="true"></div>`;
    const dp = (d / tot * 100).toFixed(1);
    const rp = (r / tot * 100).toFixed(1);
    return `<div class="seat-bar${d > 0 && r > 0 ? " both" : ""}" aria-hidden="true">
      ${d > 0 ? `<span class="bar-d" style="width:${dp}%"></span>` : ""}
      ${r > 0 ? `<span class="bar-r" style="width:${rp}%"></span>` : ""}
    </div>`;
  };
  const latestDisplay = row.latest_seats > 0
    ? `<strong>${row.latest_seats}</strong><small>/ 435</small>`
    : `<strong class="dissolved">已解散</strong>`;

  const starsHtml = [1, 2, 3, 4, 5].map((n, i) => {
    const state = row.stars >= n ? "full" : row.stars >= n - 0.5 ? "half" : "empty";
    const gradId = `starHalf_${row.id}_${i}`;
    const fill = state === "full" ? "var(--g-sp)" : state === "half" ? `url(#${gradId})` : "rgba(156, 176, 208, 0.16)";
    const stroke = state === "empty" ? "rgba(156, 176, 208, 0.34)" : "var(--g-sp)";
    return `<svg class="star-svg ${state}" data-star="${i}" viewBox="0 0 24 24" aria-hidden="true">
      ${state === "half" ? `<defs><linearGradient id="${gradId}" x1="0" x2="1" y1="0" y2="0"><stop offset="50%" stop-color="var(--g-sp)"/><stop offset="50%" stop-color="rgba(156, 176, 208, 0.16)"/></linearGradient></defs>` : ""}
      <path d="M12 2.2l2.92 5.92 6.53.95-4.72 4.6 1.11 6.5L12 17.1l-5.84 3.07 1.11-6.5-4.72-4.6 6.53-.95L12 2.2z" fill="${fill}" stroke="${stroke}" stroke-width="1.2" stroke-linejoin="round"/>
    </svg>`;
  }).join("");

  const is120 = (row.latest_note || "").includes("120");
  const seatPanelInner = row.is_peak_now
    ? `<div class="seat-solo">
          <div class="seat-solo-head">
            <span class="meta-section-title">${is120 ? "巅峰与当前同届" : "巅峰与最近同届"}</span>
            <span class="peak-badge">${escapeText(row.peak_note)}</span>
          </div>
          <div class="seat-solo-main">
            <div class="seat-total">
              <strong>${row.peak_seats}</strong><small>/ 435</small>
            </div>
            <div class="seat-share">占众院<strong>${(row.peak_seats / 4.35).toFixed(1)}%</strong></div>
          </div>
          <div class="seat-mini-split">
            <span class="split-d"><i></i>民主党<b>${row.peak_dem}</b></span>
            <span class="split-r"><b>${row.peak_rep}</b>共和党<i></i></span>
          </div>
          ${renderSeatBar(row.peak_dem, row.peak_rep)}
          <div class="chair-strip">
            <span class="chair-label">现任主席</span>
            <span class="chair-name">${escapeText(row.current_chair || "")}</span>
          </div>
        </div>`
    : `<div class="seat-duo">
          <div class="seat-box">
            <div class="seat-box-head">
              <span class="meta-section-title">巅峰时期席位</span>
              <span class="seat-note">${escapeText(row.peak_note)}</span>
            </div>
            <div class="seat-total">
              <strong>${row.peak_seats}</strong><small>/ 435</small>
              <span class="seat-pct">${(row.peak_seats / 4.35).toFixed(1)}%</span>
            </div>
            <div class="seat-mini-split">
              <span class="split-d"><i></i>民主党<b>${row.peak_dem}</b></span>
              <span class="split-r"><b>${row.peak_rep}</b>共和党<i></i></span>
            </div>
            ${renderSeatBar(row.peak_dem, row.peak_rep)}
            <div class="seat-chair">
              <span class="chair-label">巅峰主席</span>
              <span class="chair-name">${escapeText(row.peak_chair || "")}</span>
            </div>
          </div>
          <div class="seat-box">
            <div class="seat-box-head">
              <span class="meta-section-title">${is120 ? "当前一届席位" : "最近一届席位"}</span>
              <span class="seat-note">${escapeText(row.latest_note)}</span>
            </div>
            <div class="seat-total">
              ${latestDisplay}
              ${row.latest_seats > 0 ? `<span class="seat-pct">${(row.latest_seats / 4.35).toFixed(1)}%</span>` : ""}
            </div>
            <div class="seat-mini-split">
              <span class="split-d"><i></i>民主党<b>${row.latest_dem}</b></span>
              <span class="split-r"><b>${row.latest_rep}</b>共和党<i></i></span>
            </div>
            ${renderSeatBar(row.latest_dem, row.latest_rep)}
            <div class="seat-chair">
              <span class="chair-label">现任主席</span>
              <span class="chair-name${row.latest_seats === 0 ? " is-gone" : ""}">${escapeText(row.current_chair || "")}</span>
            </div>
          </div>
        </div>`;

  return `<div class="cut-flash" aria-hidden="true"></div>
  <div class="scene">
    ${mast(row.name, row.english, rightMeta)}
    <main class="frame">
      <aside class="index-col">
        <div class="kpi-grid" data-move="0.04">
          <div>
            <p class="kpi-label">榜单排名</p>
            <div class="rank-val">${row.rank}<small>/ ${topCount}</small></div>
          </div>
          <div>
            <p class="kpi-label">综合制度评分</p>
            <div class="score-val"><span data-score>${row.score.toFixed(1)}</span><small>/ 100</small></div>
          </div>
        </div>
        <div class="norm-bar-row" data-move="0.08">
          <span>达到实质基准<strong>${row.above_norm}</strong>/8维</span>
          <span class="norm-dots" aria-hidden="true">${dots}</span>
        </div>
        <div class="breakdown">
          <div class="breakdown-head" data-move="0.10">
            <h2>分项明细</h2>
            <span>基准70.0 · 榜内位次</span>
          </div>
          <div class="tbl-cols" data-move="0.12">
            <span>评分维度</span><span>等级</span><span>评分</span><span>位次</span><span>权重</span>
          </div>
          ${rowsHtml}
        </div>
      </aside>

      ${radarSvg(row)}

      <article class="dossier-col">
        <div class="seat-panel${row.is_peak_now ? " is-peak-now" : ""}" data-meta-card="0">
          ${seatPanelInner}
        </div>
        <div class="commentary">
          <p class="meta-section-title" data-move="0.26">党团评析</p>
          <h2 data-move="0.30">${escapeText(row.hook)}</h2>
          <div class="copy">
            ${row.intro.map((p, idx) => `<p data-move="${(0.35 + idx * 0.08).toFixed(2)}">${escapeText(p)}</p>`).join("")}
          </div>
          <div class="impact-strip" data-move="0.54">
            <span class="impact-label">综合影响力</span>
            <span class="star-row" aria-label="综合影响力 ${row.stars} 星">${starsHtml}</span>
            <strong class="impact-num">${row.stars.toFixed(1)}<small> / 5</small></strong>
          </div>
        </div>
      </article>
    </main>
    ${footer(row)}
  </div>`;
}

function cover() {
  const wmRings = [30, 55, 80, 100].map((v) => {
    const pts = Array.from({ length: 8 }, (_, i) => {
      const a = (i - 2) * Math.PI / 4;
      const r = 230 * (v / 100);
      return `${(270 + r * Math.cos(a)).toFixed(1)},${(270 + r * Math.sin(a)).toFixed(1)}`;
    }).join(" ");
    return `<polygon fill="none" stroke="#deb97e" stroke-width="${v === 100 ? 1.5 : 1}" stroke-opacity="${v === 100 ? 0.55 : 0.3}" points="${pts}"/>`;
  }).join("");
  const wmSpokes = Array.from({ length: 8 }, (_, i) => {
    const a = (i - 2) * Math.PI / 4;
    return `<line x1="270" y1="270" x2="${(270 + 230 * Math.cos(a)).toFixed(1)}" y2="${(270 + 230 * Math.sin(a)).toFixed(1)}" stroke="#deb97e" stroke-opacity="0.24"/>`;
  }).join("");

  return `<div class="cut-flash" aria-hidden="true"></div>
  <section class="cover">
    <div class="photo"></div>
    <svg class="cover-watermark" viewBox="0 0 540 540" aria-hidden="true">${wmRings}${wmSpokes}</svg>
    <div class="cover-copy">
      <p class="topmark" data-move="0.03">美国国会 · 跨届量化档案评测</p>
      <h1 data-move="0.10">党团综合实力</h1>
      <div class="big" data-move="0.18">
        <strong>TOP ${topCount}</strong>
        <span>八维等级雷达 · SABCD 评级</span>
      </div>
      <div class="cover-rule"></div>
      <p class="date" data-move="0.28">1949—2026 · 议会政治学八维制度锚定 · 从第${topCount}名倒数至第1名</p>
      <div class="chips" data-move="0.38">
        <span>绝对制度标尺0–100</span>
        <span>分项等级 D- 至 S+</span>
        <span>实质基准70.0</span>
      </div>
    </div>
    <span class="credit">United States Capitol West Front · Architect of the Capitol</span>
    ${footer()}
  </section>`;
}

function method() {
  return `<div class="cut-flash" aria-hidden="true"></div>
  <div class="scene">
    ${mast("综合实力如何计算", "Criterion-Referenced Congressional Studies Model · SABCD")}
    <main class="method-layout">
      <div class="method-left">
        ${axes.map((axis, i) => `<article class="method-axis" data-method-card="${i}">
          <div class="method-axis-head"><h2>${axis.name}</h2><strong>${axis.weight}%</strong></div>
          <p>${axis.definition}</p>
        </article>`).join("")}
      </div>
      <div class="method-right" data-move="0.12">
        <div class="method-block">
          <h2>制度锚定与三支柱权重</h2>
          <p>依据国会研究文献设三层权重：核心权力产出（立法/议程/制衡58%）、制度资源底座（供给/嵌入/席位30%）、存续与结盟乘数（存续/结盟12%）。</p>
          <div class="formula-box">
            <span>综合分 = Σ (维度分 × 权重)</span>
            <small>58% · 30% · 12% · 基准70.0</small>
          </div>
        </div>
        <div class="method-block">
          <h2>SABCD 离散等级阶梯</h2>
          <p>70.0为实质制度影响力基准线（A- / B+ 分界）；雷达图按等级分档落位，S+ 顶至最外圈，每降一档等距内收。</p>
          <div class="grade-spectrum">
            ${gradeBands.map((b, i) => `<div class="spec-cell ${gradeClass(b.grade)}" data-spec="${i}">
              <b>${b.grade}</b><small>${b.min > 0 ? `≥${b.min}` : "<30"}</small>
            </div>`).join("")}
          </div>
        </div>
        <div class="method-block">
          <h2>党派色与席位口径</h2>
          <p>蓝色标记民主党，红色标记共和党，紫色标记跨党组织；席位构成锚定美国众议院435正式表决席位。</p>
        </div>
      </div>
    </main>
    ${footer()}
  </div>`;
}

function summary() {
  const split = Math.ceil(ranked.length / 2);
  return `<div class="cut-flash" aria-hidden="true"></div>
  <div class="scene">
    ${mast("综合实力总榜", `Top ${topCount} Congressional Caucuses · 1949—2026`)}
    <main class="rank-cols">
      ${[ranked.slice(0, split), ranked.slice(split)].map((part, colIdx) => `<div class="rank-col">
        ${part.map((row, idx) => `<div class="result ${row.party}" data-sum-row="${colIdx * split + idx}">
          <span class="number">${num(row.rank)}</span>
          <span class="name">${escapeText(row.name)}</span>
          <span class="bloc">${partyNames[row.party]}</span>
          <span class="grade-chip ${gradeClass(row.grade)}">${row.grade}</span>
          <strong class="points">${row.score.toFixed(1)}</strong>
          <span class="result-bar"><b style="width:${row.level}%"></b></span>
        </div>`).join("")}
      </div>`).join("")}
    </main>
    ${footer()}
  </div>`;
}

function close() {
  return `<div class="cut-flash" aria-hidden="true"></div>
  <div class="scene">
    ${mast("资料来源与榜单边界", "Archival Sources, Academic References & Methodological Scope")}
    <main class="end-grid">
      <section class="end-card" data-move="0.06">
        <h2>美国国会与联邦官方原始档案</h2>
        <ul>
          <li><b>众议院历史、艺术与档案办公室</b>（history.house.gov）—— 历届议会史、女性与少数族裔党团口述及组织档案</li>
          <li><b>众议院行政委员会 CMO 登记库</b>（cha.house.gov）—— 第118–119届正式注册党团及公开成员名册归档</li>
          <li><b>美国国会图书馆手稿部</b>（loc.gov）—— 民主党研究小组（DSG）馆藏目录与1970年代众院规则改革手稿</li>
          <li><b>美国国会研究服务局</b>（CRS / EveryCRSReport）—— 立法服务组织（LSO）1995年改革史与党团制度专题报告</li>
          <li><b>美国政府出版局与众议院书记官</b>（govinfo.gov / clerk.house.gov）——《美国法令汇编》《国会记录》与唱名表决记录</li>
        </ul>
      </section>
      <section class="end-card" data-move="0.12">
        <h2>议会政治学核心参考文献</h2>
        <ul>
          <li><b>Cox &amp; McCubbins (2005)</b>, <em>Setting the Agenda</em> —— 议程塑造（20%）与多数党议程控制框架</li>
          <li><b>Volden &amp; Wiseman (2014)</b>, <em>Legislative Effectiveness in the U.S. Congress</em> —— 立法效力（22%）LES 实证标尺</li>
          <li><b>Tsebelis (2002)</b>, <em>Veto Players: How Political Institutions Work</em> —— 程序制衡（16%）否决者理论</li>
          <li><b>Hammond (1998)</b>, <em>Congressional Caucuses in National Policy Making</em> &amp; <b>Rubin (2017)</b>, <em>Building the Bloc</em> —— 政策供给与权力嵌入</li>
          <li><b>Polsby (1968)</b> 国会制度化理论 &amp; <b>Riker (1962)</b> 政治联盟理论 —— 组织存续（5%）与结盟能力（7%）基准</li>
        </ul>
      </section>
      <section class="end-card" data-move="0.18">
        <h2>独立研究机构与党团一手核验</h2>
        <ul>
          <li><b>皮尤研究中心（Pew Research Center）</b>—— 众议院自由党团（HFC）非公开核心成员与盟友规模追踪（118届49人基准）</li>
          <li><b>LegiStorm / Ballotpedia / 各党团官网</b> —— 第118–119届及2026中选后第120届候任主席、联席主席与成员数交叉核验</li>
          <li><b>党团政策文本与历史实录</b> —— RSC 年度替代预算、CBC 1986年反南非制裁推翻否决案、蓝狗 PAYGO 法案及 NEMW 财政净流入测算</li>
        </ul>
      </section>
      <section class="end-card" data-move="0.24">
        <h2>统计口径与榜单边界说明</h2>
        <ul>
          <li><b>统一众院435席口径</b> —— 跨两院党团（CBC、CHC、CAPAC、台湾连线等）均严格剔除参议员，确保横向可比。</li>
          <li><b>席位规模与届次边界</b> —— 按70%历史巅峰+30%最近届次（已解散按85%巅峰折算）锚定218席过半数；截至2026年12月第120届尚未正式开议，已官宣新高标明「120届候任」，其余统一采第119届归档。</li>
          <li><b>评估对象范围</b> —— 仅涵盖跨届运作的议员党团/联盟（CMO/LSO），不含两党正式党团大会与常设委员会；全部39个候选样本的原始评分与核验链接存档于 rankings.json。</li>
        </ul>
      </section>
    </main>
    ${footer()}
  </div>`;
}

function fitCopy() {
  const copy = stage.querySelector(".copy");
  const strip = stage.querySelector(".impact-strip");
  if (!copy || !strip) return;
  let size = 21.5;
  copy.style.fontSize = `${size}px`;
  while (size > 19) {
    const ps = copy.querySelectorAll("p");
    const last = ps[ps.length - 1];
    if (!last) break;
    const gap = strip.getBoundingClientRect().top - last.getBoundingClientRect().bottom;
    if (gap >= 12) break;
    size -= 0.5;
    copy.style.fontSize = `${size}px`;
  }
}

function renderScene(index, motion = false) {
  cancelAnimationFrame(animation);
  sceneIndex = Number.isInteger(index) ? Math.max(0, Math.min(index, scenes.length - 1)) : 0;
  const scene = scenes[sceneIndex];
  sceneSelect.value = String(sceneIndex);
  prevButton.disabled = sceneIndex === 0;
  nextButton.disabled = sceneIndex === scenes.length - 1;
  stage.className = scene.row?.party ?? "";
  stage.dataset.scene = scene.row?.id ?? scene.kind;
  stage.innerHTML = ({ cover, method, card: () => card(scene.row), summary, end: close })[scene.kind]();
  if (scene.kind === "card") fitCopy();
  stage.dataset.ready = "1";
  setProgress(motion && !reducedMotion.matches ? 0 : 1);
  if (!motion || reducedMotion.matches) return;
  const duration = scene.kind === "card" ? 1600 : 1400;
  const start = performance.now();
  function animate(now) {
    const p = (now - start) / duration;
    setProgress(p);
    if (p < 1) animation = requestAnimationFrame(animate);
  }
  animation = requestAnimationFrame(animate);
}

function setProgress(value) {
  const t = clamp01(value);

  // Gentle editorial pacing: no hard cut-flash
  stage.style.setProperty("--flash", "0");

  // Smooth masthead rule & title glide
  stage.style.setProperty("--rule-wipe", easeOutCubic(span(t, 0.02, 0.42)).toFixed(4));
  stage.style.setProperty("--mast-alpha", easeOutCubic(span(t, 0.02, 0.30)).toFixed(4));
  const titleR = easeOutCubic(span(t, 0.02, 0.34));
  const subR = easeOutCubic(span(t, 0.08, 0.34));
  stage.style.setProperty("--title-y", `${(14 * (1 - titleR)).toFixed(2)}px`);
  stage.style.setProperty("--title-alpha", titleR.toFixed(4));
  stage.style.setProperty("--sub-y", `${(10 * (1 - subR)).toFixed(2)}px`);
  stage.style.setProperty("--sub-alpha", subR.toFixed(4));

  // Generic [data-move] soft vertical glide
  for (const el of stage.querySelectorAll("[data-move]")) {
    const delay = Number(el.dataset.move) || 0;
    const r = easeOutCubic(span(t, delay, 0.36));
    el.style.setProperty("--enter", r.toFixed(4));
    el.style.setProperty("--shift", `${(12 * (1 - r)).toFixed(2)}px`);
  }

  const scene = scenes[sceneIndex];

  if (scene.kind === "cover") {
    const e = easeOutCubic(t);
    stage.style.setProperty("--zoom", (1.06 - 0.04 * e).toFixed(4));
    stage.style.setProperty("--wm-alpha", (0.20 * easeOutCubic(span(t, 0.06, 0.55))).toFixed(4));
    stage.style.setProperty("--wm-rot", `${(-8 + 8 * e).toFixed(2)}deg`);
    stage.style.setProperty("--wm-scale", (0.94 + 0.06 * e).toFixed(4));
    return;
  }

  if (scene.kind === "method") {
    stage.querySelectorAll("[data-method-card]").forEach((el) => {
      const i = Number(el.dataset.methodCard);
      const r = easeOutCubic(span(t, 0.05 + i * 0.04, 0.34));
      el.style.setProperty("--card-alpha", r.toFixed(4));
      el.style.setProperty("--card-shift", `${(12 * (1 - r)).toFixed(2)}px`);
    });
    stage.querySelectorAll("[data-spec]").forEach((el) => {
      const i = Number(el.dataset.spec);
      const r = easeOutCubic(span(t, 0.24 + i * 0.028, 0.28));
      el.style.setProperty("--spec-alpha", r.toFixed(4));
      el.style.setProperty("--spec-shift", `${(8 * (1 - r)).toFixed(2)}px`);
    });
    return;
  }

  if (scene.kind === "summary") {
    const split = Math.ceil(ranked.length / 2);
    stage.querySelectorAll("[data-sum-row]").forEach((el) => {
      const i = Number(el.dataset.sumRow);
      const rowInCol = i % split;
      const colDelay = i >= split ? 0.12 : 0.04;
      const r = easeOutCubic(span(t, colDelay + rowInCol * 0.032, 0.32));
      el.style.setProperty("--row-alpha", r.toFixed(4));
      el.style.setProperty("--row-shift", `${(-10 * (1 - r)).toFixed(2)}px`);
      el.style.setProperty("--bar-wipe", easeOutCubic(span(t, colDelay + 0.08 + rowInCol * 0.032, 0.38)).toFixed(4));
    });
    return;
  }

  if (!scene.row) return;
  const row = scene.row;

  // 1. Gentle Overall Grade Seal settle (no slam / no shockwave ring)
  const stampR = easeOutCubic(span(t, 0.08, 0.34));
  stage.style.setProperty("--stamp-scale", (1.10 - 0.10 * stampR).toFixed(4));
  stage.style.setProperty("--stamp-alpha", stampR.toFixed(4));
  stage.style.setProperty("--ring-alpha", "0");

  // Rank subtle glide
  const rankR = easeOutCubic(span(t, 0.04, 0.30));
  stage.style.setProperty("--rank-x", `${(-10 * (1 - rankR)).toFixed(2)}px`);

  // 2. Clean Radar Base Grid & Benchmark Fade
  stage.style.setProperty("--grid-alpha", easeOutCubic(span(t, 0.02, 0.28)).toFixed(4));
  stage.style.setProperty("--norm-alpha", easeOutCubic(span(t, 0.08, 0.28)).toFixed(4));

  // 3. Smooth, Synchronous Radar Expansion (zero overshoot, zero pull)
  const radarEased = easeOutCubic(span(t, 0.10, 0.44));
  const curLevels = row.levels.map((target) => target * radarEased);

  const profileEl = stage.querySelector(".radar-profile");
  if (profileEl) profileEl.setAttribute("points", polygon(curLevels));

  curLevels.forEach((val, i) => {
    const [x, y] = point(i, val);
    const dot = stage.querySelector(`[data-dot="${i}"]`);
    const halo = stage.querySelector(`[data-halo="${i}"]`);
    const lbl = stage.querySelector(`[data-radar-lbl="${i}"]`);
    const nodeA = easeOutCubic(span(t, 0.10, 0.28));
    if (dot) {
      dot.setAttribute("cx", x.toFixed(1));
      dot.setAttribute("cy", y.toFixed(1));
      dot.style.opacity = nodeA.toFixed(3);
    }
    if (halo) {
      halo.setAttribute("cx", x.toFixed(1));
      halo.setAttribute("cy", y.toFixed(1));
      halo.style.opacity = (nodeA * 0.7).toFixed(3);
    }
    if (lbl) {
      lbl.style.setProperty("--lbl-alpha", easeOutCubic(span(t, 0.14 + i * 0.012, 0.26)).toFixed(4));
    }
  });

  // 4. Single Subtle Soft Ripple (no harsh double shockwave)
  const pulse1 = stage.querySelector(".radar-pulse");
  if (pulse1) {
    const p1 = easeOutCubic(span(t, 0.24, 0.48));
    pulse1.setAttribute("points", polygon(Array(8).fill(20 + 84 * p1)));
    pulse1.style.opacity = (t < 0.99 ? 0.22 * Math.sin(p1 * Math.PI) : 0).toFixed(4);
  }
  const pulse2 = stage.querySelector(".radar-pulse-2");
  if (pulse2) pulse2.style.opacity = "0";

  // 5. Smooth Score Count-up & Benchmark Dots
  const scoreEl = stage.querySelector("[data-score]");
  if (scoreEl) {
    const countR = easeOutCubic(span(t, 0.08, 0.56));
    scoreEl.textContent = (row.score * countR).toFixed(1);
  }
  stage.querySelectorAll("[data-norm-dot]").forEach((dot) => {
    const i = Number(dot.dataset.normDot);
    const r = easeOutCubic(span(t, 0.16 + i * 0.03, 0.24));
    dot.style.setProperty("--dot-scale", (0.75 + 0.25 * r).toFixed(4));
    dot.style.setProperty("--dot-alpha", r.toFixed(4));
  });

  // 6. Gentle Breakdown Rows & Micro-bars
  stage.querySelectorAll("[data-stat-row]").forEach((el) => {
    const i = Number(el.dataset.statRow);
    const r = easeOutCubic(span(t, 0.12 + i * 0.032, 0.32));
    const barR = easeOutCubic(span(t, 0.18 + i * 0.032, 0.42));
    el.style.setProperty("--row-alpha", r.toFixed(4));
    el.style.setProperty("--row-shift", `${(-10 * (1 - r)).toFixed(2)}px`);
    el.style.setProperty("--bar-wipe", barR.toFixed(4));
    const tCell = el.querySelector(`[data-stat-t="${i}"]`);
    if (tCell) tCell.textContent = (row.scores[i] * barR).toFixed(1);
  });

  // 7. Gentle Seat Panel & Impact Stars Fade-In
  stage.querySelectorAll("[data-meta-card]").forEach((el) => {
    const i = Number(el.dataset.metaCard);
    const r = easeOutCubic(span(t, 0.16 + i * 0.06, 0.34));
    el.style.setProperty("--card-alpha", r.toFixed(4));
    el.style.setProperty("--card-shift", `${(10 * (1 - r)).toFixed(2)}px`);
    el.style.setProperty("--card-scale", (0.98 + 0.02 * r).toFixed(4));
  });
  stage.querySelectorAll("[data-star]").forEach((el) => {
    const i = Number(el.dataset.star);
    const r = easeOutCubic(span(t, 0.50 + i * 0.045, 0.26));
    el.style.setProperty("--star-scale", (0.8 + 0.2 * r).toFixed(4));
    el.style.setProperty("--star-alpha", r.toFixed(4));
  });
}

function fitStage() {
  const controlsHeight = controls.offsetHeight;
  document.body.style.paddingBottom = controlsHeight ? `${controlsHeight}px` : "";
  stage.style.zoom = Math.min(innerWidth / 1920, (innerHeight - controlsHeight) / 1080);
}

window.renderScene = renderScene;
window.setProgress = setProgress;
window.setBgmLabel = setBgmLabel;
window.FILM_SCENES = scenes.map(({ title, seconds, kind, row }) => ({ title, seconds, kind, id: row?.id }));

window.addEventListener("resize", fitStage);
window.addEventListener("keydown", (event) => {
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
  event.preventDefault();
  if (event.key === "Home") return renderScene(0, true);
  if (event.key === "End") return renderScene(scenes.length - 1, true);
  renderScene(sceneIndex + (event.key === "ArrowLeft" ? -1 : 1), true);
});

if (location.protocol !== "file:" && query.get("export") !== "1") {
  sceneSelect.replaceChildren(...scenes.map((scene, index) => new Option(scene.title, index)));
  sceneSelect.addEventListener("change", () => renderScene(Number(sceneSelect.value), true));
  prevButton.addEventListener("click", () => renderScene(sceneIndex - 1, true));
  nextButton.addEventListener("click", () => renderScene(sceneIndex + 1, true));
  controls.hidden = false;
}

fitStage();
renderScene(Number(query.get("scene") ?? 0));
