(async function () {
  const stage = document.getElementById("stage");
  const hud = document.getElementById("preview-hud");
  const slideSelect = document.getElementById("slide-select");
  const slideCounter = document.getElementById("slide-counter");
  const btnPrev = document.getElementById("btn-prev");
  const btnNext = document.getElementById("btn-next");
  const btnPlay = document.getElementById("btn-play");
  const btnHide = document.getElementById("btn-hide");

  const params = new URLSearchParams(window.location.search);
  const isExport = params.get("export") === "1";
  const slideDurSec = parseFloat(params.get("dur") || "25") || 25;
  const animScale = parseFloat(params.get("animscale") || "1") || 1;
  stage.style.setProperty("--anim-scale", String(animScale));
  if (isExport) hud.classList.add("hidden");

  function animateCounter(el, target, isFloat, suffixHTML = "", durationMs = 850, decimals = 1) {
    if (!el) return;
    const scaledDur = durationMs * animScale;
    const start = performance.now();
    function tick(now) {
      const t = Math.min(1, (now - start) / scaledDur);
      const eased = 1 - Math.pow(1 - t, 3);
      const val = target * eased;
      const txt = isFloat ? val.toFixed(decimals) : Math.round(val).toLocaleString("en-US");
      el.innerHTML = txt + suffixHTML;
      if (t < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  function fitStage() {
    if (isExport) {
      stage.style.transform = "none";
      return;
    }
    const scale = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    stage.style.transform = `scale(${scale})`;
  }
  window.addEventListener("resize", fitStage);
  fitStage();

  async function loadDataset() {
    for (const p of ["./data/full_60_data.json", "./data/full_56_data.json", "./data/mvp_data.json"]) {
      try {
        const r = await fetch(p, { cache: "no-store" });
        if (r.ok) return await r.json();
      } catch (_) {}
    }
    throw new Error("No dataset found");
  }

  const [data, chinaMap] = await Promise.all([
    loadDataset(),
    fetch("./vendor/china-provinces-standard.json").then((r) => r.json()),
  ]);

  const provinceFeatures = chinaMap.provinces || [];
  const nineDashFeatures = chinaMap.nine_dash || [];
  const sectorColorMap = new Map((data.meta.sectors || []).map((s) => [s.name, s.color]));

  const slides = [
    { type: "intro", label: "00 · 片头总览" },
    ...data.fields.map((f) => ({
      type: "field",
      field: f,
      label: `${f.index} · ${f.name_zh}${f.is_gold ? " ★" : ""}`,
    })),
    { type: "summary", label: `${String(data.fields.length + 1).padStart(2, "0")} · 全产业总表 (${data.catalog.length})` },
    { type: "outro", label: `${String(data.fields.length + 2).padStart(2, "0")} · 制作说明` },
  ];

  slideSelect.innerHTML = slides
    .map((s, i) => `<option value="${i}">${s.label}</option>`)
    .join("");
  slideSelect.addEventListener("change", () => goTo(parseInt(slideSelect.value, 10)));

  let current = Math.max(0, Math.min(slides.length - 1, parseInt(params.get("slide") || "0", 10) || 0));
  let playTimer = null;

  function makeAccentRamp(accentHex, steps) {
    const base = d3.hsl(accentHex);
    const arr = [];
    for (let i = 0; i < steps; i++) {
      const t = steps === 1 ? 1 : i / (steps - 1);
      const c = d3.hsl(
        base.h,
        Math.min(0.95, 0.28 + 0.62 * Math.pow(t, 0.75)),
        0.16 + 0.56 * Math.pow(t, 0.92)
      );
      arr.push(c.formatHex());
    }
    return arr;
  }

  function provMapColor(accentHex, val, maxVal) {
    if (!val || val <= 0 || !maxVal) return "#1b1f24";
    const ratio = Math.min(1, val / maxVal);
    const t = Math.pow(ratio, 0.54);
    const base = d3.hsl(accentHex);
    return d3
      .hsl(base.h, Math.min(0.95, 0.28 + 0.64 * Math.pow(t, 0.75)), 0.16 + 0.56 * t)
      .formatHex();
  }

  function binIndex(val, bins) {
    if (!val || val <= 0) return -1;
    for (let i = 0; i < bins.length; i++) {
      if (val <= bins[i][1]) return i;
    }
    return bins.length - 1;
  }

  function footerHTML() {
    return `
      <div class="footer-bar">
        <span></span>
        <span>底图：自然资源部标准中国分省国界（含完整藏南/阿克赛钦/台湾省/南海十段线）· 口径：国家统计局 / 工信部 / 行业协会 (2024–2025)</span>
      </div>`;
  }

  // Standard Albers projection tuned for China mainland + islands
  function makeChinaProjection(width, height, padLeft = 24, padRight = 24, padTop = 18, padBottom = 18) {
    const proj = d3.geoMercator();
    // Fit using all 34 provincial features (excluding 100000_JD which extends far south)
    proj.fitExtent(
      [
        [padLeft, padTop],
        [width - padRight, height - padBottom],
      ],
      { type: "FeatureCollection", features: provinceFeatures }
    );
    return proj;
  }

  function renderSCSInset(containerSelector, fillFn) {
    const box = d3.select(containerSelector);
    const w = 108;
    const h = 122;
    const svg = box
      .append("svg")
      .attr("width", w)
      .attr("height", h)
      .attr("viewBox", `0 0 ${w} ${h}`);

    const proj = d3
      .geoMercator()
      .center([114.2, 13.5])
      .scale(245)
      .translate([w / 2, h / 2 + 4]);
    const path = d3.geoPath(proj);

    svg
      .append("g")
      .selectAll("path")
      .data(provinceFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", (d) => (fillFn ? fillFn(d) : "#1d2228"))
      .attr("stroke", "#0c0e11")
      .attr("stroke-width", 0.55);

    if (nineDashFeatures.length) {
      svg
        .append("g")
        .selectAll("path")
        .data(nineDashFeatures)
        .join("path")
        .attr("d", path)
        .attr("fill", "none")
        .attr("stroke", "rgba(226, 232, 240, 0.85)")
        .attr("stroke-width", 1.15);
    }
  }

  // ==================== RENDER INTRO ====================
  function renderIntro() {
    stage.style.setProperty("--accent", "#f0b94b");
    const sectorPillsHTML = (data.meta.sectors || [])
      .map(
        (s) =>
          `<span class="intro-sector-pill"><span class="intro-sector-dot" style="background:${s.color}"></span>${s.name}</span>`
      )
      .join("");

    stage.innerHTML = `
      <div class="intro-screen">
        <div class="intro-map-wrap" id="intro-map"></div>
        <div class="intro-header anim-header">
          <div class="intro-title">中国各产业版图分布图谱</div>
          <div class="gold-rule"></div>
          <div class="intro-funnel tabular">
            立足国民经济三次产业全门类，划分 <strong>8 大核心产业板块 × ${data.catalog.length} 个细分赛道</strong>。<br/>
            全景透视全国 <strong>34 个省级行政区</strong> 的产能份额、七大地理区格局、核心产业之都与龙头企业矩阵。
          </div>
          <div class="intro-sectors-strip">${sectorPillsHTML}</div>
        </div>
        <div class="intro-callout">
          <b>为什么做这张图谱：</b>中国是全球唯一拥有联合国产业分类中全部工业门类的国家。不同省份在自然禀赋、港口区位与产业集群演化下，形成了高度专业化的全国分工网络。<br/>
          <b>底图星光：</b>全国 50+ 核心工业重镇与产业之都实测经纬度坐标，覆盖 8 大板块 × ${data.catalog.length} 门类全景。
        </div>
        ${footerHTML("《中国各产业版图分布图谱》 · 8 大板块「一族一色」视觉体系")}
      </div>`;

    const width = 1920;
    const height = 1080;
    const svg = d3
      .select("#intro-map")
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .attr("viewBox", `0 0 ${width} ${height}`);

    const defs = svg.append("defs");
    const glow = defs.append("radialGradient").attr("id", "inst-glow");
    glow.append("stop").attr("offset", "0%").attr("stop-color", "#ffd26a").attr("stop-opacity", 0.95);
    glow.append("stop").attr("offset", "38%").attr("stop-color", "#f0a830").attr("stop-opacity", 0.42);
    glow.append("stop").attr("offset", "100%").attr("stop-color", "#f0a830").attr("stop-opacity", 0);

    // Position China map toward the right-center so it balances the left-side title cleanly
    const projection = d3.geoMercator().fitExtent(
      [
        [560, 72],
        [width - 90, height - 76],
      ],
      { type: "FeatureCollection", features: provinceFeatures }
    );
    const path = d3.geoPath(projection);

    svg
      .append("g")
      .selectAll("path")
      .data(provinceFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", "#171b20")
      .attr("stroke", "#2b323b")
      .attr("stroke-width", 0.9);

    if (nineDashFeatures.length) {
      svg
        .append("g")
        .selectAll("path")
        .data(nineDashFeatures)
        .join("path")
        .attr("d", path)
        .attr("fill", "none")
        .attr("stroke", "#64748b")
        .attr("stroke-width", 1.1);
    }

    const maxW = d3.max(data.intro_points, (d) => d.w) || 100;
    const rScale = d3.scaleSqrt().domain([0, maxW]).range([5, 24]);
    const gPts = svg.append("g").style("mix-blend-mode", "screen");

    gPts
      .selectAll("circle.halo")
      .data(data.intro_points)
      .join("circle")
      .attr("class", "intro-star-halo")
      .style("animation-delay", (_, i) => `${((i * 29) % 24) * 0.14}s`)
      .attr("cx", (d) => (projection([d.lon, d.lat]) || [-999])[0])
      .attr("cy", (d) => (projection([d.lon, d.lat]) || [0, -999])[1])
      .attr("r", (d) => rScale(d.w))
      .attr("fill", "url(#inst-glow)");

    gPts
      .selectAll("circle.core")
      .data(data.intro_points)
      .join("circle")
      .attr("cx", (d) => (projection([d.lon, d.lat]) || [-999])[0])
      .attr("cy", (d) => (projection([d.lon, d.lat]) || [0, -999])[1])
      .attr("r", (d) => Math.max(1.8, rScale(d.w) * 0.16))
      .attr("fill", "#fff3cc")
      .attr("fill-opacity", 0.95);
  }

  // ==================== RENDER INDUSTRY DASHBOARD ====================
  function renderField(f) {
    stage.style.setProperty("--accent", f.accent);
    stage.style.setProperty("--slide-dur", `${slideDurSec}s`);

    const ramp = makeAccentRamp(f.accent, f.bins.length);
    const fmtBinPct = (v) => {
      const p = v / 100;
      return p < 1 ? `${p.toFixed(1)}%` : `${Math.round(p)}%`;
    };

    const renderBeaconItem = (item, idx) => {
      const m = item.match(/^(.+?)\s*\(([^)]+)\)$/);
      const name = m ? m[1].trim() : item;
      const provTag = m ? m[2].trim() : "";
      const rank = idx + 1;
      const topCls = rank <= 3 ? " top-tier" : "";
      const delay = ((1.06 + idx * 0.032) * animScale).toFixed(2);
      return `
        <div class="beacon-row anim-beacon-row${topCls}" style="animation-delay:${delay}s">
          <span class="beacon-rank tabular">${rank}</span>
          <span class="beacon-name">${name}</span>
          ${provTag ? `<span class="beacon-cc">${provTag}</span>` : ""}
        </div>`;
    };

    const hubsHTML = (f.hubs || []).slice(0, 8).map(renderBeaconItem).join("");
    const giantsHTML = (f.giants || []).slice(0, 8).map(renderBeaconItem).join("");

    const cs = f.chain_summary || {};
    const chainBoxHTML = `
      <div class="dual-track-box">
        <div class="patent-top-row">
          <span class="patent-title">${cs.title || "全国产业链分工与区域格局"}</span>
          <span class="patent-meta tabular">${cs.meta || ""}</span>
        </div>
        <div class="dual-track-row">
          <span class="dt-label">${cs.row1_label || "核心高地"}</span>
          <div class="dt-items tabular">${(cs.row1_items || []).map((t, i) => (i === 0 ? `<strong>${t}</strong>` : `<span>${t}</span>`)).join("")}</div>
        </div>
        <div class="dual-track-row">
          <span class="dt-label ind">${cs.row2_label || "协同亮点"}</span>
          <div class="dt-items tabular">${(cs.row2_items || []).map((t) => `<span>${t}</span>`).join("")}</div>
        </div>
      </div>`;

    const REGION_NAMES = ["华东", "华南", "华北", "华中", "西南", "西北", "东北"];
    const regMap = f.regions || {};
    const regRows = REGION_NAMES.map((name) => ({ name, val: Number(regMap[name] || 0) }))
      .sort((a, b) => b.val - a.val);
    const regMax = Math.max(1, ...regRows.map((r) => r.val));

    const regionOverlayHTML = `
      <div class="map-region-overlay anim-region-overlay tabular">
        <div class="mc-header">
          <span>七大地理区分布</span>
          <span class="mc-sub">全国占比</span>
        </div>
        <div class="mc-rows">
          ${regRows
            .map((r, idx) => {
              const pctW = r.val > 0 ? Math.max(2, (r.val / regMax) * 100) : 0;
              const isEmpty = r.val < 0.05;
              const delay = ((0.54 + idx * 0.04) * animScale).toFixed(2);
              return `
                <div class="mc-row${isEmpty ? " is-empty" : ""}">
                  <span class="mc-name">${r.name}</span>
                  <div class="mc-track">
                    <div class="cont-fill" style="width:${pctW.toFixed(1)}%;animation-delay:${delay}s"></div>
                  </div>
                  <span class="mc-val">${r.val.toFixed(1)}%</span>
                </div>`;
            })
            .join("")}
        </div>
      </div>`;

    const scaleKpi = f.kpis.scale_kpi;
    const globalKpi = f.kpis.global_kpi;

    stage.innerHTML = `
      <div class="field-screen">
        <header class="field-header anim-header">
          <div class="field-identity">
            <div class="title-accent-bar"></div>
            <div class="field-index tabular">${f.index}</div>
            <div class="field-titles">
              <div class="field-name-row">
                <h1 class="field-name-zh">${f.name_zh}</h1>
              </div>
              <div class="field-sub-row">
                <span class="field-name-en">${f.name_en}</span>
                <span class="field-domain-pill">${f.domain_zh}${f.is_gold ? " ★" : ""}</span>
                <span class="pattern-badge">${f.pattern_label}</span>
              </div>
            </div>
          </div>
          <div class="kpi-strip tabular">
            <div class="kpi-block">
              <div class="kpi-label">全国第一省</div>
              <div class="kpi-value primary" id="kpi-topshare">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub"><span class="prov-badge">${f.kpis.top_prov_short}</span>${f.kpis.top_prov_zh}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">${scaleKpi.label}</div>
              <div class="kpi-value" id="kpi-scale">0</div>
              <div class="kpi-sub">${scaleKpi.sub}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">${globalKpi.label}</div>
              <div class="kpi-value" id="kpi-global">0</div>
              <div class="kpi-sub">${globalKpi.sub}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">前三省集中度 CR3</div>
              <div class="kpi-value" id="kpi-top3">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub">主力省份(≥3%) ${f.kpis.major_players} 席</div>
            </div>
          </div>
        </header>

        <div class="field-grid">
          <aside class="left-col">
            <div class="plate-frame anim-photo-frame">
              ${
                f.photo && f.photo.file
                  ? `<img class="plate-photo" src="${f.photo.file}" alt="${f.name_zh}" />${f.image_caption ? `<div class="plate-caption">${f.image_caption}</div>` : ""}`
                  : `${window.renderIndustryPlate(f.image_motif, f.accent)}<div class="plate-caption">${f.image_caption}</div>`
              }
            </div>

            <div class="bio-section">
              <p class="narrative-text anim-narrative">${f.narrative}</p>
              <div class="milestones-box anim-milestones-box tabular">
                <div class="milestones-title">中国产业发展关键坐标 · 从起步到领跑</div>
                <div class="milestones-list">
                  ${(f.milestones || [])
                    .map(
                      (m, idx) => `
                      <div class="milestone-row anim-milestone" style="animation-delay:${((0.42 + idx * 0.045) * animScale).toFixed(2)}s">
                        <span class="ms-year">${m.year}</span>
                        <span>${m.text}</span>
                      </div>`
                    )
                    .join("")}
                </div>
              </div>
            </div>
          </aside>

          <section class="right-col">
            <div class="map-panel anim-map-panel">
              <div class="choropleth-wrap" id="field-map"></div>
              ${regionOverlayHTML}
              <div class="scs-inset" id="scs-inset"><span class="scs-inset-label">南海诸岛</span></div>
              <div class="map-meta-bar">
                <div class="map-formula-note">
                  <span class="formula-pill">统计口径</span>
                  <span title="${(f.source_ref || "").replace(/"/g, "&quot;")}">${f.metric_label}</span>
                </div>
                <div class="legend-bins tabular">
                  <span class="legend-title">省级份额梯队</span>
                  <div class="bin-items">
                    ${f.bins
                      .map(
                        (b, idx) => `
                        <span class="bin-item">
                          <span class="bin-swatch" style="background:${ramp[idx]}"></span>
                          ${fmtBinPct(b[0])}–${fmtBinPct(b[1])}
                        </span>`
                      )
                      .join("")}
                  </div>
                </div>
              </div>
            </div>

            <div class="bottom-split">
              <div class="pie-section anim-pie-section">
                <div class="section-heading">
                  <span>省级实力格局构成</span>
                  <span class="sub-note">Top 5 + 其他省区</span>
                </div>
                <div class="pie-body">
                  <div id="field-pie" class="anim-pie" style="width:152px;height:152px;flex-shrink:0;"></div>
                  <div class="pie-legend tabular" id="pie-legend"></div>
                </div>
              </div>

              <div class="right-bottom-stack">
                <div class="anim-patent">${chainBoxHTML}</div>

                <div class="beacons-grid anim-hubs">
                  <div class="beacon-col">
                    <div class="beacon-heading">
                      <span>核心产业之都 · 特色集群</span>
                      <span class="beacon-rank-hint">代表城市</span>
                    </div>
                    <div class="beacon-list">${hubsHTML}</div>
                  </div>
                  <div class="beacon-col giants">
                    <div class="beacon-heading">
                      <span>龙头企业 · 国之重器</span>
                      <span class="beacon-rank-hint">标杆主体</span>
                    </div>
                    <div class="beacon-list">${giantsHTML}</div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        ${footerHTML(`第 ${f.index} 期 · ${f.domain_zh} · ${f.name_zh}`)}
      </div>`;

    // KPI roll-up animations
    animateCounter(document.getElementById("kpi-topshare"), f.kpis.top_prov_share, true, '<span class="kpi-unit">%</span>', 850, 1);
    animateCounter(
      document.getElementById("kpi-scale"),
      scaleKpi.value,
      Boolean(scaleKpi.is_float),
      `<span class="kpi-unit">${scaleKpi.unit}</span>`,
      850,
      scaleKpi.decimals || 1
    );
    animateCounter(
      document.getElementById("kpi-global"),
      globalKpi.value,
      Boolean(globalKpi.is_float),
      `<span class="kpi-unit">${globalKpi.unit}</span>`,
      800,
      globalKpi.decimals || 1
    );
    animateCounter(document.getElementById("kpi-top3"), f.kpis.top3_share, true, '<span class="kpi-unit">%</span>', 750, 1);

    // Main China Choropleth Map
    const mapBox = document.getElementById("field-map");
    const mw = 1320;
    const mh = 560;
    const svgMap = d3
      .select(mapBox)
      .append("svg")
      .attr("width", "100%")
      .attr("height", "100%")
      .attr("viewBox", `0 0 ${mw} ${mh}`)
      .attr("preserveAspectRatio", "xMidYMid meet");

    const proj = makeChinaProjection(mw, mh, 310, 14, -22, -16);
    const path = d3.geoPath(proj);

    // Subtle cartographic graticule
    svgMap
      .append("path")
      .datum(d3.geoGraticule().step([10, 10])())
      .attr("d", path)
      .attr("fill", "none")
      .attr("stroke", "rgba(255, 255, 255, 0.032)")
      .attr("stroke-width", 0.6);

    const maxProvVal = Math.max(1, ...Object.values(f.provinces || {}));
    const top1Adcode = window.CODE_TO_ADCODE[f.kpis.top_prov_code] || "";

    svgMap
      .append("g")
      .selectAll("path")
      .data(provinceFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", "#1a1e24")
      .attr("stroke", "#0c0e11")
      .attr("stroke-width", 0.9)
      .transition()
      .delay((d) => {
        const val = f.provinces[String(d.id)] || 0;
        const b = binIndex(val, f.bins);
        return b >= 0 ? (200 + b * 115) * animScale : 0;
      })
      .duration(520 * animScale)
      .ease(d3.easeCubicOut)
      .attr("fill", (d) => {
        const val = f.provinces[String(d.id)] || 0;
        return provMapColor(f.accent, val, maxProvVal);
      })
      .attr("stroke", (d) => (String(d.id) === top1Adcode ? "rgba(255, 255, 255, 0.65)" : "#0c0e11"))
      .attr("stroke-width", (d) => (String(d.id) === top1Adcode ? 1.6 : 0.9));

    // Render standard South China Sea Inset Box with synchronized province fill
    renderSCSInset("#scs-inset", (d) => {
      const val = f.provinces[String(d.id)] || 0;
      return provMapColor(f.accent, val, maxProvVal);
    });

    // Donut Chart (Top 5 Provinces + Others) with Hue-Collision-Free High-Contrast Palette
    const DISTINCT_SLOTS = ["#38BDF8", "#FB923C", "#34D399", "#F43F5E", "#C084FC", "#FACC15", "#2DD4BF", "#F472B6"];
    const hueDist = (c1, c2) => {
      const h1 = d3.hsl(c1).h || 0;
      const h2 = d3.hsl(c2).h || 0;
      const diff = Math.abs(h1 - h2) % 360;
      return diff > 180 ? 360 - diff : diff;
    };
    const assignedColors = [];
    const pickDistinctColor = (preferred) => {
      if (preferred && assignedColors.every((c) => hueDist(preferred, c) >= 48)) {
        assignedColors.push(preferred);
        return preferred;
      }
      // Pick the candidate slot with maximum minimum hue distance from all assigned colors
      let best = DISTINCT_SLOTS[0];
      let bestScore = -1;
      for (const cand of DISTINCT_SLOTS) {
        const minD = assignedColors.length ? Math.min(...assignedColors.map((c) => hueDist(cand, c))) : 360;
        if (minD > bestScore) {
          bestScore = minD;
          best = cand;
        }
      }
      assignedColors.push(best);
      return best;
    };

    const pieData = f.top5.map((x) => {
      const meta = window.CHINA_PROVINCES[x.adcode] || {};
      return {
        code: x.code,
        short: x.short_zh,
        name: x.name_zh,
        share: x.share,
        color: pickDistinctColor(meta.color),
        muted: false,
      };
    });
    if (f.others && f.others.share > 0) {
      pieData.push({
        code: null,
        short: "余",
        name: "其他省区",
        share: f.others.share,
        color: "#2b313a",
        muted: true,
      });
    }

    const pieSize = 152;
    const outerR = 73;
    const innerR = 40;
    const svgPieRoot = d3
      .select("#field-pie")
      .append("svg")
      .attr("width", pieSize)
      .attr("height", pieSize)
      .attr("viewBox", `0 0 ${pieSize} ${pieSize}`);

    const pieGen = d3.pie().value((d) => d.share).sort(null).padAngle(0.022);
    const arcGen = d3.arc().innerRadius(innerR).outerRadius(outerR).cornerRadius(3);
    const labelArc = d3.arc().innerRadius((innerR + outerR) / 2).outerRadius((innerR + outerR) / 2);
    const arcs = pieGen(pieData);
    const svgPie = svgPieRoot.append("g").attr("transform", `translate(${pieSize / 2}, ${pieSize / 2})`);

    svgPie
      .selectAll("path.slice")
      .data(arcs)
      .join("path")
      .attr("class", "slice")
      .attr("fill", (d) => d.data.color)
      .attr("stroke", "#0d0f10")
      .attr("stroke-width", 1.2)
      .transition()
      .delay(740 * animScale)
      .duration(700 * animScale)
      .ease(d3.easeCubicOut)
      .attrTween("d", (d) => {
        const interp = d3.interpolate({ startAngle: 0, endAngle: 0 }, { startAngle: d.startAngle, endAngle: d.endAngle });
        return (t) => arcGen(interp(t));
      });

    // Direct province short-name labels on wide arcs (>= 7%) for instant readability
    svgPie
      .selectAll("text.arc-label")
      .data(arcs.filter((d) => !d.data.muted && d.data.share >= 7.0))
      .join("text")
      .attr("class", "arc-label")
      .attr("transform", (d) => `translate(${labelArc.centroid(d)})`)
      .attr("text-anchor", "middle")
      .attr("dominant-baseline", "central")
      .attr("fill", "#0b0d10")
      .attr("font-size", "12px")
      .attr("font-weight", "800")
      .attr("opacity", 0)
      .text((d) => d.data.short)
      .transition()
      .delay(1120 * animScale)
      .duration(360 * animScale)
      .attr("opacity", 0.92);

    // Centerpiece: Top-1 Province Short Badge + Share
    const top1 = pieData[0];
    if (top1) {
      const centerG = svgPie.append("g").attr("opacity", 0);
      centerG.transition().delay(900 * animScale).duration(420 * animScale).attr("opacity", 1);

      centerG
        .append("circle")
        .attr("cx", 0)
        .attr("cy", -14)
        .attr("r", 13)
        .attr("fill", top1.color)
        .attr("fill-opacity", 0.25)
        .attr("stroke", top1.color)
        .attr("stroke-width", 1.5);

      centerG
        .append("text")
        .attr("y", -9.5)
        .attr("text-anchor", "middle")
        .attr("fill", "#ffffff")
        .attr("font-size", "13px")
        .attr("font-weight", "800")
        .text(top1.short);

      centerG
        .append("text")
        .attr("y", 14)
        .attr("text-anchor", "middle")
        .attr("fill", "#ffffff")
        .attr("font-size", "15.5px")
        .attr("font-weight", "700")
        .style("font-variant-numeric", "tabular-nums")
        .text(`${top1.share.toFixed(1)}%`);

      centerG
        .append("text")
        .attr("y", 28)
        .attr("text-anchor", "middle")
        .attr("fill", "#9aa3b0")
        .attr("font-size", "10.5px")
        .text(`Top 1 · ${top1.name}`);
    }

    const pieLegendEl = document.getElementById("pie-legend");
    pieLegendEl.innerHTML = pieData
      .map((d, idx) => {
        const delay = ((0.78 + idx * 0.065) * animScale).toFixed(2);
        const badge = !d.muted
          ? `<span class="prov-badge-sm" style="background:${d.color}28;border-color:${d.color};color:#ffffff">${d.short}</span>`
          : "";
        return `
        <div class="pie-leg-row anim-pie-row" style="animation-delay:${delay}s">
          <span class="pie-dot" style="background:${d.color}"></span>
          <span class="pie-cname ${d.muted ? "muted" : ""}">${badge}${d.name}</span>
          <span class="pie-pct" id="pie-pct-${idx}">0.0%</span>
        </div>`;
      })
      .join("");

    pieData.forEach((d, idx) => {
      const pctEl = pieLegendEl.querySelector(`#pie-pct-${idx}`);
      setTimeout(() => {
        if (pctEl && pctEl.isConnected) animateCounter(pctEl, d.share, true, "%", 460, 1);
      }, (780 + idx * 65) * animScale);
    });
  }

  // ==================== RENDER 48-INDUSTRY MASTER DIRECTORY ====================
  function renderSummary() {
    stage.style.setProperty("--accent", "#f0b94b");
    const liveByIdx = new Map(data.fields.map((f) => [f.index, f]));
    const items = data.catalog.map((item) => ({ ...item, live: liveByIdx.get(item.idx) }));

    const numCols = items.length >= 58 ? 5 : 4;
    const cols = [];
    const perCol = Math.ceil(items.length / numCols);
    for (let c = 0; c < numCols; c++) cols.push(items.slice(c * perCol, (c + 1) * perCol));

    const leadersBarHTML = (data.meta.leader_summary || [])
      .map((x, i) => `<span class="sl-item"><span class="prov-badge-sm">${x.short_zh}</span>${x.name_zh} <span class="sl-cnt" id="sl-cnt-${i}">0</span></span>`)
      .join('<span style="color:var(--border-subtle)">|</span>');

    stage.innerHTML = `
      <div class="summary-screen">
        <div class="summary-header anim-header">
          <div>
            <div class="summary-title">中国各产业版图 · ${data.catalog.length} 门类全景总表</div>
            <div class="summary-rule"></div>
            <div class="summary-sub">8 大核心产业板块 × ${data.catalog.length} 个国民经济重点门类 · 34 省级行政区权威统计全景分布</div>
          </div>
          <div class="summary-leaders-bar anim-patent tabular">
            <span style="color:var(--text-muted);font-size:13px;">全国 Top 1 领跑省：</span>
            ${leadersBarHTML}
          </div>
        </div>

        <div class="matrix-grid tabular">
          ${cols
            .map(
              (col, colIdx) => `
              <div class="matrix-col">
                ${col
                  .map((item, rowIdx) => {
                    const live = item.live;
                    const color = sectorColorMap.get(item.sector) || "#5b9cf6";
                    const delay = ((0.12 + colIdx * 0.08 + rowIdx * 0.025) * animScale).toFixed(2);
                    return `
                      <div class="matrix-cell anim-matrix-cell ${live ? "is-live" : ""}" style="--cell-accent:${color};animation-delay:${delay}s">
                        <div class="matrix-left">
                          <span class="m-idx">${item.idx}</span>
                          <span class="m-name ${item.gold ? "gold" : ""}">${item.zh}</span>
                        </div>
                        <div class="matrix-right">
                          ${
                            live
                              ? `<div class="m-val">${live.kpis.top_prov_zh} ${live.kpis.top_prov_share.toFixed(1)}%</div>
                                 <div class="m-top">${live.pattern_label}</div>`
                              : `<div class="m-val pending">待扩充</div>`
                          }
                        </div>
                      </div>`;
                  })
                  .join("")}
              </div>`
            )
            .join("")}
        </div>

        ${footerHTML("《中国各产业版图分布图谱》 · 国民经济全门类架构预览")}
      </div>`;

    (data.meta.leader_summary || []).forEach((x, i) => {
      const el = document.getElementById(`sl-cnt-${i}`);
      if (el) animateCounter(el, x.count, false, "", 800);
    });
  }

  // ==================== RENDER OUTRO ====================
  function renderOutro() {
    stage.style.setProperty("--accent", "#f0b94b");
    stage.innerHTML = `
      <div class="outro-screen">
        <div class="outro-header anim-header">
          <div class="outro-kicker">EPILOGUE · METHODOLOGY &amp; CREDITS</div>
          <div class="outro-title">数据口径与制作说明</div>
          <div class="outro-rule"></div>
          <div class="outro-sub">《中国各产业版图分布图谱》 · 8 大板块 × ${data.catalog.length} 个核心产业 · 34 省级行政区</div>
        </div>

        <div class="outro-cards">
          <div class="outro-card anim-milestone" style="animation-delay:${(0.12 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">01 · 产业分类体系</div>
            <div class="outro-card-title">覆盖国民经济三次产业全门类</div>
            <ul class="outro-list">
              <li>参照<b>《国民经济行业分类》</b>与工信部 41 工业大类，梳理为 8 大板块 × ${data.catalog.length} 核心产业。</li>
              <li>每大板块采用<b>「一族一色」</b>专属色调，保持长视频视觉记忆连贯。</li>
            </ul>
          </div>
          <div class="outro-card anim-milestone" style="animation-delay:${(0.24 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">02 · 统计口径与来源</div>
            <div class="outro-card-title">省级份额 × 产业之都 × 龙头企业</div>
            <ul class="outro-list">
              <li>主图数据锚定<b>国家统计局、工信部、中汽协、国家能源局</b>等 2024–2025 权威口径。</li>
              <li>右侧集中呈现<b>核心产业之都</b>与<b>龙头企业</b>，还原从省域到城市的真实分工。</li>
            </ul>
          </div>
          <div class="outro-card anim-milestone" style="animation-delay:${(0.36 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">03 · 地图合规与渲染</div>
            <div class="outro-card-title">国家标准底图 × 1080p 无损压制</div>
            <ul class="outro-list">
              <li>采用自然资源部标准中国分省国界，完整呈现<b>藏南、阿克赛钦、台湾省与南海十段线</b>。</li>
              <li>支持逐帧无损 PNG 采样 + FFmpeg CRF-14 压制与音乐节拍卡点。</li>
            </ul>
          </div>
        </div>

        <div class="outro-quote-box anim-patent">
          <div class="outro-quote">山河千里，各有其功；六十业态，共筑大国脊梁。</div>
          <div class="outro-cta">感谢观看 · 欢迎在评论区聊聊你家乡的王牌产业与隐形冠军！</div>
        </div>

        ${footerHTML("《中国各产业版图分布图谱》 · 数据可视化纪录片自动生产引擎")}
      </div>`;
  }

  function renderCurrent() {
    const s = slides[current];
    slideSelect.value = String(current);
    slideCounter.textContent = `${current + 1} / ${slides.length}`;
    if (s.type === "intro") renderIntro();
    else if (s.type === "field") renderField(s.field);
    else if (s.type === "summary") renderSummary();
    else renderOutro();
  }

  function goTo(idx) {
    current = (idx + slides.length) % slides.length;
    renderCurrent();
  }

  btnPrev.addEventListener("click", () => goTo(current - 1));
  btnNext.addEventListener("click", () => goTo(current + 1));
  btnHide.addEventListener("click", () => hud.classList.toggle("hidden"));
  btnPlay.addEventListener("click", () => {
    if (playTimer) {
      clearTimeout(playTimer);
      playTimer = null;
      btnPlay.classList.remove("active");
      btnPlay.textContent = "▶ 自动播放";
    } else {
      btnPlay.classList.add("active");
      btnPlay.textContent = "⏸ 暂停";
      const scheduleNext = () => {
        const s = slides[current];
        const ms = s.type === "intro" ? 7000 : s.type === "outro" ? 16000 : 25000;
        playTimer = setTimeout(() => {
          goTo(current + 1);
          if (playTimer) scheduleNext();
        }, ms);
      };
      scheduleNext();
    }
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight" || e.key === "PageDown") goTo(current + 1);
    else if (e.key === "ArrowLeft" || e.key === "PageUp") goTo(current - 1);
    else if (e.key.toLowerCase() === "h") hud.classList.toggle("hidden");
    else if (e.key === " ") {
      e.preventDefault();
      btnPlay.click();
    }
  });

  renderCurrent();
})();
