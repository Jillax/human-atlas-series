const AXES = [
  ["规模与跨院度", "规模"],
  ["核心机构渗透", "渗透"],
  ["组织运转力", "运转"],
  ["立法转化力", "立法"],
  ["投票凝聚力", "凝聚"],
  ["议程否决权", "否决"],
  ["筹款与选战力", "筹款"],
  ["舆论与联盟力", "舆论"],
];

const QUADS = [
  [0, 1, "建制盘"],
  [2, 3, "产出端"],
  [4, 5, "否决端"],
  [6, 7, "院外势"],
];

const DATA = JSON.parse(document.getElementById("deck-data").textContent);

function polar(index, radius, cx, cy) {
  const angle = -Math.PI / 2 + index * (Math.PI / 4);
  return [cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)];
}

function radiusFor(score, maxR) {
  return maxR * (0.16 + 0.84 * ((score - 1) / 4));
}

function pointsFor(scores, maxR, cx, cy) {
  const pts = [];
  scores.forEach((score, index) => {
    if (score == null) return;
    pts.push(polar(index, radiusFor(score, maxR), cx, cy));
  });
  return pts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
}

function arcPath(indexA, indexB, radius, cx, cy) {
  const [x1, y1] = polar(indexA, radius, cx, cy);
  const [x2, y2] = polar(indexB, radius, cx, cy);
  return `M ${x1.toFixed(1)} ${y1.toFixed(1)} A ${radius} ${radius} 0 0 1 ${x2.toFixed(1)} ${y2.toFixed(1)}`;
}

function radarSvg(series) {
  const cx = 470;
  const cy = 430;
  const maxR = 268;
  const rings = [1, 2, 3, 4, 5].map((score) => {
    const r = radiusFor(score, maxR);
    const pts = Array.from({ length: 8 }, (_, index) => polar(index, r, cx, cy));
    const points = pts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    return `<polygon class="grid${score === 5 ? " outer" : ""}" points="${points}"/>`;
  }).join("");

  const spokes = AXES.map((_, index) => {
    const [x, y] = polar(index, maxR, cx, cy);
    const gap = series.some((item) => item.scores[index] == null) && series.every((item) => item.scores[index] == null);
    return `<line class="spoke${gap ? " gap" : ""}" x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}"/>`;
  }).join("");

  const quads = QUADS.map(([a, b, label]) => {
    const mid = (a + b) / 2;
    const [lx, ly] = polar(mid, maxR + 78, cx, cy);
    return `<path class="quad" d="${arcPath(a, b, maxR + 22, cx, cy)}"/>
      <text class="quad-label" x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle" dominant-baseline="middle">${label}</text>`;
  }).join("");

  const labels = AXES.map((axis, index) => {
    const [x, y] = polar(index, maxR + 46, cx, cy);
    const anchor = index === 0 || index === 4 ? "middle" : index < 4 ? "start" : "end";
    const missing = series.length > 0 && series.every((item) => item.scores[index] == null);
    const name = missing ? `${axis[1]}·未计` : axis[1];
    return `<text class="axis-label${missing ? " miss-label" : ""}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="${anchor}" dominant-baseline="middle">${name}</text>`;
  }).join("");

  const shapes = series.map((item) => {
    const points = pointsFor(item.scores, maxR, cx, cy);
    return `<polygon class="area ${item.cls}" data-draw="1" points="${points}"/>`;
  }).join("");

  return `<svg class="radar" viewBox="0 0 940 860">${rings}${spokes}${quads}${shapes}${labels}</svg>`;
}

function scoreRows(scores) {
  return AXES.map((axis, index) => {
    const value = scores[index];
    const shown = value == null ? "未计" : Number(value).toFixed(1).replace(/\.0$/, "");
    return `<tr><td>${axis[0]}</td><td class="num${value == null ? " miss" : ""}">${shown}</td></tr>`;
  }).join("");
}

function meanScores(ids) {
  return AXES.map((_, index) => {
    const values = ids
      .map((id) => DATA.caucuses[id].scores[index])
      .filter((value) => value != null);
    if (!values.length) return null;
    return values.reduce((sum, value) => sum + value, 0) / values.length;
  });
}

function card(id) {
  const item = DATA.caucuses[id];
    const mean = meanScores(DATA.order);
  return `
    <div class="card">
      <div>
        <div class="kicker">${item.kicker}</div>
        <h2>${item.zh}</h2>
        <div class="en">${item.en}</div>
        <div class="identity">
          <span class="pill ${item.party_code}">${item.party}</span>
          <span class="mix">${item.party_mix}</span>
        </div>
        <p class="brief">${item.brief}</p>
        <div class="composite"><b>${item.composite.toFixed(1)}</b><span>综合指数 · 满分 5<br>${item.count}</span></div>
        <p class="reading">${item.line}</p>
        <table>
          <thead><tr><th>维度</th><th class="num">分数</th></tr></thead>
          <tbody>${scoreRows(item.scores)}</tbody>
        </table>
        <div class="tag">实线本团 · 虚线 Top 30 均值 · ${item.tag}</div>
      </div>
      ${radarSvg([
        { cls: "mean", scores: mean },
        { cls: "a", scores: item.scores },
      ])}
    </div>`;
}

const SCENES = [
  {
    id: "title",
    html: () => `
      <div class="title-scene">
        <div>
          <div class="kicker">${DATA.meta.kicker}</div>
          <h1>国会党团<br>八维</h1>
          <p class="deck">${DATA.meta.deck}</p>
          <div class="title-names"><span>从第 30 名报到第 1 名 · 每张 20 秒</span></div>
        </div>
        <div class="title-radar">${radarSvg([])}</div>
      </div>`,
  },
  {
    id: "guide",
    html: () => `
      <div class="guide">
        <div>
          <div class="kicker">怎么读这张图</div>
          <h2>右建制，<br>左动员。</h2>
          <ul class="notes">
            <li><strong>从 12 点顺时针。</strong>前四轴在右，后四轴在左。</li>
            <li><strong>虚线是 Top 30 均值。</strong>实线是这一团。</li>
            <li><strong>红是共和党，蓝是民主党，绿是跨党派。</strong>旁边的人数来自公开名册。</li>
            <li><strong>立法轴写着「未计」。</strong>没有核到党团点名的法案号，不把它画成低分。</li>
            <li><strong>1 到 5 分，等权。</strong>综合指数是已有分数的平均。</li>
          </ul>
        </div>
        ${radarSvg([{ cls: "mean", scores: meanScores(DATA.order) }])}
      </div>`,
  },
  ...DATA.order.map((id) => ({ id: `card-${id}`, html: () => card(id) })),
  {
    id: "compare",
    html: () => `
      <div class="card compare">
        <div>
          <div class="kicker">对照 · 两团加均值</div>
          <h2>右边鼓，<br>还是左边尖。</h2>
          <div class="legend">
            <span><i class="swatch a"></i>${DATA.caucuses[DATA.compare.a].zh}<em class="pill ${DATA.caucuses[DATA.compare.a].party_code}">${DATA.caucuses[DATA.compare.a].party}</em></span>
            <span><i class="swatch b"></i>${DATA.caucuses[DATA.compare.b].zh}<em class="pill ${DATA.caucuses[DATA.compare.b].party_code}">${DATA.caucuses[DATA.compare.b].party}</em></span>
            <span><i class="swatch m"></i>Top 30 均值</span>
          </div>
          <p class="compare-copy">${DATA.compare.line}</p>
        </div>
        ${radarSvg([
          { cls: "mean", scores: meanScores(DATA.order) },
          { cls: "a", scores: DATA.caucuses[DATA.compare.a].scores },
          { cls: "b", scores: DATA.caucuses[DATA.compare.b].scores },
        ])}
      </div>`,
  },
  {
    id: "outro",
    html: () => `
      <div class="outro">
        <div class="kicker">${DATA.meta.outro_kicker}</div>
        <h2>${DATA.meta.outro_title}</h2>
        <ol>
          ${DATA.meta.outro.map((text, index) => `<li><span>${String(index + 1).padStart(2, "0")}</span> ${text}</li>`).join("")}
        </ol>
      </div>`,
  },
];

function foot(index) {
  return `<div class="foot"><span>国会党团八维 · Top 30</span><span>${String(index + 1).padStart(2, "0")} / ${String(SCENES.length).padStart(2, "0")}</span></div>`;
}

function show(index) {
  const scene = SCENES[index];
  const root = document.getElementById("stage");
  root.innerHTML = `
    <div class="progress" style="width:${((index + 1) / SCENES.length) * 100}%"></div>
    <div class="scene active">${scene.html()}</div>
    ${foot(index)}`;
  root.dataset.scene = scene.id;
  root.dataset.ready = "1";
  window.setProgress(1);
}

window.setProgress = function setProgress(progress) {
  document.querySelectorAll("[data-draw]").forEach((node) => {
    const length = node.getTotalLength ? node.getTotalLength() : 1200;
    node.style.strokeDasharray = `${length}`;
    node.style.strokeDashoffset = `${length * (1 - progress)}`;
    node.style.fillOpacity = String(0.15 + 0.85 * progress);
  });
};

window.renderScene = show;
window.SCENE_COUNT = SCENES.length;
show(0);

document.addEventListener("keydown", (event) => {
  const current = Number(new URLSearchParams(location.search).get("scene") || window.__scene || 0);
  if (event.key === "ArrowRight") location.search = `?scene=${Math.min(SCENES.length - 1, current + 1)}`;
  if (event.key === "ArrowLeft") location.search = `?scene=${Math.max(0, current - 1)}`;
});

const params = new URLSearchParams(location.search);
if (params.has("scene")) show(Number(params.get("scene")));
