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

  const pendingQuantReview = new Set(data.pending_quant_review || []);
  const missingMapColor = "#1b1f24";

  function sourceLabel(field, compact = false) {
    if (field.source_status === "unverified_estimate") return "待核验估计";
    if (field.share_basis === "listed_company_sample_revenue") return compact ? "营收样本" : "上市公司营收样本";
    if (field.source_status === "representative_official") return compact ? "代表指标" : "官方或行业代表指标";
    return "统计指标";
  }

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

  function binIndex(val, bins) {
    if (!val || val <= 0) return -1;
    for (let i = 0; i < bins.length; i++) {
      if (val <= bins[i][1]) return i;
    }
    return bins.length - 1;
  }

  function footerHTML(label) {
    return `
      <div class="footer-bar">
        <span>${label}</span>
        <span>底图：自然资源部标准中国分省国界（含完整藏南/阿克赛钦/台湾省/南海十段线）· 数据：官方统计、行业协会、上市年报及营收月报；各页口径分别标注</span>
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
            本图谱选取 <strong>${data.meta.sectors.length} 大板块 × ${data.catalog.length} 个专题</strong>。<br/>
            从省级指标、产业链分工、特色集群和代表企业，看各地各自做什么。
          </div>
          <div class="intro-sectors-strip">${sectorPillsHTML}</div>
        </div>
        <div class="intro-callout">
          <b>底图亮点：</b>标记图谱选录的产业城市和集群。
        </div>
        ${footerHTML("《中国各产业版图分布图谱》 · 片头总览")}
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
    const fmtBinPct = (value) => (value / 100).toLocaleString("zh-CN", { maximumFractionDigits: 2 }) + "%";
    const mapColor = (value) => ramp[binIndex(value, f.bins)] || missingMapColor;
    const sample = f.share_basis === "listed_company_sample_revenue";
    const pending = pendingQuantReview.has(f.slug);

    const renderBeaconItem = (item, idx) => {
      const m = item.match(/^(.+?)\s*\(([^)]+)\)$/);
      const name = m ? m[1].trim() : item;
      const provTag = m ? m[2].trim() : "";
      const delay = ((1.06 + idx * 0.032) * animScale).toFixed(2);
      return `
        <div class="beacon-row anim-beacon-row" style="animation-delay:${delay}s">
          <span class="beacon-name">${name}</span>
          ${provTag ? `<span class="beacon-cc">${provTag}</span>` : ""}
        </div>`;
    };

    const hubsHTML = (f.hubs || []).slice(0, 8).map(renderBeaconItem).join("");
    const giantsHTML = (f.giants || []).slice(0, 8).map(renderBeaconItem).join("");

    const cs = data.regional_roles?.[f.slug] || f.chain_summary || {};
    const chainBoxHTML = `
      <div class="dual-track-box">
        <div class="patent-top-row">
          <span class="patent-title">区域分工</span>
        </div>
        <div class="dual-track-row">
          <span class="dt-label">${cs.row1_label || "核心高地"}</span>
          <div class="dt-items tabular">${(cs.row1_items || []).map((t) => `<span>${t}</span>`).join("")}</div>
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
          <span class="mc-sub">${f.share_basis === "listed_company_sample_revenue" ? "样本营收占比" : "指标占比"}</span>
        </div>
        <div class="mc-rows">
          ${regRows
            .map((r, idx) => {
              const pctW = r.val > 0 ? Math.max(2, (r.val / regMax) * 100) : 0;
              const isEmpty = r.val === 0;
              const delay = ((0.54 + idx * 0.04) * animScale).toFixed(2);
              return `
                <div class="mc-row${isEmpty ? " is-empty" : ""}">
                  <span class="mc-name">${r.name}</span>
                  <div class="mc-track">
                    <div class="cont-fill" style="width:${pctW.toFixed(1)}%;animation-delay:${delay}s"></div>
                  </div>
                  <span class="mc-val">${isEmpty ? "—" : r.val.toFixed(1) + "%"}</span>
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
              <div class="kpi-label">${f.share_basis === "listed_company_sample_revenue" ? "样本首位地区" : "指标首位地区"}</div>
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
              <div class="kpi-label">${f.share_basis === "listed_company_sample_revenue" ? "样本前三地占比" : "前三地指标占比"}</div>
              <div class="kpi-value" id="kpi-top3">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub">占比达到 3% 的地区 · ${f.kpis.major_players} 个</div>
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
                <div class="milestones-title">产业发展里程碑</div>
                <div class="milestones-list">
                  ${(f.milestones || [])
                    .map(
                      (m, idx) => `
                      <div class="milestone-row anim-milestone" style="animation-delay:${((0.42 + idx * 0.045) * animScale).toFixed(2)}s">
                        <span class="ms-year">${m.year}年</span>
                        <span>${m.text.trim().replace(/[。！？.!?]+$/, "")}。</span>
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
              <div class="map-scope${pending ? " is-pending" : ""}">
                <div class="map-scope-heading">
                  <strong>${sourceLabel(f)}</strong>
                  ${pending ? '<span class="map-review">数据待复核</span>' : ""}
                </div>
                <div>${sample ? "按企业注册地或经营总部归集" : "采用本页标注的统计口径"} · 地图列出 ${Object.keys(f.provinces).length} 地</div>
              </div>
              ${regionOverlayHTML}
              <div class="scs-inset" id="scs-inset"><span class="scs-inset-label">南海诸岛</span></div>
              <div class="map-meta-bar">
                <div class="map-formula-note">
                  <span class="formula-pill">统计口径</span>
                  <span title="${(f.source_ref || "").replace(/"/g, "&quot;")}">${f.metric_label}</span>
                </div>
                <div class="legend-bins tabular">
                  <span class="bin-item"><span class="bin-swatch bin-missing" style="background:${missingMapColor}"></span>${sample ? "未见样本" : "无正值记录"}</span>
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
                  <span>${f.share_basis === "listed_company_sample_revenue" ? "样本营收地区构成" : "省级指标占比构成"}</span>
                  <span class="sub-note">按本页口径</span>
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
                      <span>特色产业集群</span>
                      <span class="beacon-hint">城市或基地</span>
                    </div>
                    <div class="beacon-list">${hubsHTML}</div>
                  </div>
                  <div class="beacon-col giants">
                    <div class="beacon-heading">
                      <span>代表企业与机构</span>
                      <span class="beacon-hint">专题选录</span>
                    </div>
                    <div class="beacon-list">${giantsHTML}</div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        ${footerHTML(`专题 ${f.index} · ${f.domain_zh} · ${f.name_zh}`)}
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
        return mapColor(val);
      })
      .attr("stroke", (d) => (String(d.id) === top1Adcode ? "rgba(255, 255, 255, 0.65)" : "#0c0e11"))
      .attr("stroke-width", (d) => (String(d.id) === top1Adcode ? 1.6 : 0.9));

    // Render standard South China Sea Inset Box with synchronized province fill
    renderSCSInset("#scs-inset", (d) => {
      const val = f.provinces[String(d.id)] || 0;
      return mapColor(val);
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
        name: sample ? "其他样本地区" : "其余份额",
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
        .text(`首位 · ${top1.name}`);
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
            <div class="summary-title">中国各产业版图 · ${data.catalog.length} 个产业专题</div>
            <div class="summary-rule"></div>
            <div class="summary-sub">各页列出本页指标或样本占比居首的地区</div>
          </div>
          <div class="summary-leaders-bar anim-patent tabular">
            <span style="color:var(--text-muted);font-size:13px;">各地区居首页数</span>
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
                                 <div class="m-top${pendingQuantReview.has(item.slug) ? " is-pending" : ""}">${sourceLabel(live, true)}${pendingQuantReview.has(item.slug) ? " · 待复核" : ""}</div>`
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

        ${footerHTML("《中国各产业版图分布图谱》 · 专题总览")}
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
          <div class="outro-sub">《中国各产业版图分布图谱》 · ${data.meta.sectors.length} 大板块 × ${data.catalog.length} 个专题</div>
        </div>

        <div class="outro-cards">
          <div class="outro-card anim-milestone" style="animation-delay:${(0.12 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">01 · 产业分类体系</div>
            <div class="outro-card-title">沿产业链看区域分工</div>
            <ul class="outro-list">
              <li>专题跨农业、工业和服务业，按产业链和区域分工组织。</li>
              <li>每页按同一顺序呈现产业历程、地区指标、区域分工、集群与企业。</li>
            </ul>
          </div>
          <div class="outro-card anim-milestone" style="animation-delay:${(0.24 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">02 · 统计口径与来源</div>
            <div class="outro-card-title">统计指标、代表指标与营收样本</div>
            <ul class="outro-list">
              <li>各页分别采用<b>官方统计、行业协会、上市公司年报及营收月报</b>，代表指标与样本营收均明示口径。</li>
              <li>营收样本按企业注册地或总部归集，占比以本页样本总营收为分母。右下角列出区域分工及代表主体。</li>
            </ul>
          </div>
          <div class="outro-card anim-milestone" style="animation-delay:${(0.36 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">03 · 地图合规与渲染</div>
            <div class="outro-card-title">底图、图例与数据状态</div>
            <ul class="outro-list">
              <li>采用自然资源部标准中国分省国界，完整呈现<b>藏南、阿克赛钦、台湾省与南海十段线</b>。</li>
              <li>地图与图例使用同一档位。灰色地区无正值记录或未见样本。${pendingQuantReview.size ? `当前 ${pendingQuantReview.size} 个专题标为待复核。` : ""}</li>
            </ul>
          </div>
        </div>

        <div class="outro-quote-box anim-patent">
          <div class="outro-quote">山河千里，各有其功；六十业态，共筑大国脊梁。</div>
          <div class="outro-cta">感谢观看 · 欢迎在评论区聊聊你家乡的王牌产业与隐形冠军！</div>
        </div>

        ${footerHTML("《中国各产业版图分布图谱》 · 数据口径与制作说明")}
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
