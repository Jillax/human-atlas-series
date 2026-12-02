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
  const explicitDur = params.get("dur") ? parseFloat(params.get("dur")) : null;
  const slideDurSec = explicitDur || 25;
  const animScale = parseFloat(params.get("animscale") || "1") || 1;
  stage.style.setProperty("--anim-scale", String(animScale));
  if (isExport) hud.classList.add("hidden");

  // Smooth ease-out counter roll-up for KPI big numbers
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
    const r = await fetch("./data/full_72_data.json", { cache: "no-store" });
    if (!r.ok) throw new Error("full_72_data.json missing");
    return await r.json();
  }

  const [data, worldStandard] = await Promise.all([
    loadDataset(),
    fetch("./vendor/world-cn-standard.json").then((r) => r.json()),
  ]);

  const worldFeatures = worldStandard.features;
  const nineDashFeatures = worldStandard.nine_dash || [];

  const partParam = params.get("part");
  if (partParam === "humanities" || partParam === "social_sciences") {
    data.fields = data.fields.filter((f) => {
      if (f.part_id) return f.part_id === partParam;
      const zh = f.part_zh || "";
      return partParam === "humanities" ? zh.includes("上篇") : zh.includes("下篇");
    });
  }
  const domainCount = new Set(data.fields.map((f) => f.domain_zh)).size;

  const slides = [
    { type: "intro", label: "00 · 片头总览" },
    ...data.fields.map((f) => ({
      type: "field",
      field: f,
      label: `${f.index} · ${f.name_zh}${f.is_gold ? " ★" : ""}`,
    })),
    { type: "summary", label: `${String(data.fields.length + 1).padStart(2, "0")} · 全领域总表 (${data.fields.length})` },
    { type: "ranking", label: `${String(data.fields.length + 2).padStart(2, "0")} · 综合实力总榜 (Top 20)` },
    { type: "outro", label: `${String(data.fields.length + 3).padStart(2, "0")} · 片尾说明` },
  ];

  // Populate dropdown selector once
  slideSelect.innerHTML = slides
    .map((s, i) => `<option value="${i}">${s.label}</option>`)
    .join("");
  slideSelect.addEventListener("change", () => goTo(parseInt(slideSelect.value, 10)));

  let current = Math.max(0, Math.min(slides.length - 1, parseInt(params.get("slide") || "0", 10) || 0));
  let playTimer = null;

  const fmtInt = (n) => (n == null ? "—" : Number(n).toLocaleString("en-US"));

  // No flag file is shipped for these. A short text mark is shown in every flag slot.
  const NO_FLAG_MARKS = {
    TW: "台", // 中国台湾
    HK: "港", // 中国香港
    MO: "澳", // 中国澳门
  };
  const NO_FLAG_CODES = new Set(Object.keys(NO_FLAG_MARKS));
  const TEXT_ONLY_LABELS = {
    "中台": "台", "中国台湾": "台", "台湾": "台",
    "中国香港": "港", "香港": "港",
    "中国澳门": "澳", "澳门": "澳",
  };
  const ZH_TO_CC = {
    "中国": "CN", "美国": "US", "日本": "JP", "韩国": "KR", "德国": "DE",
    "法国": "FR", "英国": "GB", "瑞士": "CH", "芬兰": "FI", "瑞典": "SE",
    "荷兰": "NL", "意大利": "IT", "加拿大": "CA", "澳大利亚": "AU", "印度": "IN",
    "巴西": "BR", "西班牙": "ES", "以色列": "IL", "新加坡": "SG", "丹麦": "DK",
    "挪威": "NO", "奥地利": "AT", "比利时": "BE", "俄罗斯": "RU", "苏联": "SU", "新西兰": "NZ",
    "欧洲": "EU", "欧盟": "EU",
    "哥伦比亚": "CO", "秘鲁": "PE", "保加利亚": "BG", "卢森堡": "LU", "菲律宾": "PH",
    "伊朗": "IR", "罗马尼亚": "RO", "爱沙尼亚": "EE",
    "阿根廷": "AR", "智利": "CL", "捷克": "CZ", "埃及": "EG", "希腊": "GR",
    "匈牙利": "HU", "印度尼西亚": "ID", "印尼": "ID", "爱尔兰": "IE", "冰岛": "IS",
    "肯尼亚": "KE", "墨西哥": "MX", "马来西亚": "MY", "尼日利亚": "NG", "波兰": "PL",
    "葡萄牙": "PT", "沙特阿拉伯": "SA", "沙特": "SA", "泰国": "TH", "土耳其": "TR",
    "乌克兰": "UA", "南非": "ZA", "巴勒斯坦": "PS", "巴勒": "PS",
  };

  const SHORT_ZH_TO_CC = {
    "美": "US", "中": "CN", "英": "GB", "德": "DE", "日": "JP", "法": "FR",
    "加": "CA", "意": "IT", "澳": "AU", "韩": "KR", "荷": "NL", "瑞士": "CH",
    "瑞典": "SE", "瑞": "SE", "芬": "FI", "印": "IN", "巴": "BR", "西": "ES", "以": "IL",
    "新": "SG", "丹": "DK", "挪": "NO", "奥": "AT", "比": "BE", "俄": "RU", "苏": "SU",
    "沙": "SA", "南非": "ZA", "冰": "IS", "智": "CL", "墨": "MX", "波": "PL",
    "捷": "CZ", "匈": "HU", "希": "GR", "葡": "PT", "爱": "IE", "土": "TR",
    "埃": "EG", "阿": "AR", "泰": "TH", "马": "MY", "乌": "UA", "欧": "EU",
    "哥": "CO", "秘": "PE", "保": "BG", "卢": "LU", "菲": "PH", "伊": "IR", "罗": "RO",
    "爱沙": "EE", "印尼": "ID", "肯": "KE", "尼": "NG", "纽": "NZ", "新西": "NZ",
  };

  function flagMark(label) {
    return `<span class="tw-mark" aria-hidden="true">${label}</span>`;
  }

  function beaconFlagsHTML(ccLabel, itemName = "") {
    if (!ccLabel) return "";
    const parts = ccLabel.split("/").map((s) => s.trim()).filter(Boolean);
    const icons = [];
    for (const p of parts) {
      if (TEXT_ONLY_LABELS[p]) {
        icons.push(flagMark(TEXT_ONLY_LABELS[p]));
        if (icons.length >= 2) break;
        continue;
      }
      let code = SHORT_ZH_TO_CC[p] || ZH_TO_CC[p];
      if (p === "新" && /Rocket Lab|蒂斯/i.test(itemName)) code = "NZ";
      if (p === "爱" && /塔尔图/i.test(itemName)) code = "EE";
      if (!code) continue;
      if (NO_FLAG_MARKS[code]) {
        icons.push(flagMark(NO_FLAG_MARKS[code]));
      } else {
        icons.push(`<img class="flag-icon-xs" src="./assets/flags/${code.toLowerCase()}.svg" alt="" onerror="this.style.display='none'" />`);
      }
      if (icons.length >= 2) break;
    }
    return icons.join("");
  }

  function flagImg(cc, small = false) {
    if (!cc) return "";
    const up = cc.toUpperCase();
    if (NO_FLAG_MARKS[up]) return flagMark(NO_FLAG_MARKS[up]);
    const cls = small ? "flag-icon-sm" : "flag-icon";
    return `<img class="${cls}" src="./assets/flags/${up.toLowerCase()}.svg" alt="" onerror="this.style.display='none'" />`;
  }

  // Museum Archival Dark luminance ramp (warm dark mineral tint -> velvet mid -> luminous jewel highlight)
  // Capped saturation prevents neon-sticker look while preserving strictly monotonic perceptual brightness.
  function makeAccentRamp(accentHex, steps) {
    const base = d3.hsl(accentHex);
    const arr = [];
    for (let i = 0; i < steps; i++) {
      const t = steps === 1 ? 1 : i / (steps - 1);
      const c = d3.hsl(
        base.h,
        Math.min(0.74, 0.24 + 0.48 * Math.pow(t, 0.78)),
        0.18 + 0.49 * Math.pow(t, 0.92)
      );
      arr.push(c.formatHex());
    }
    return arr;
  }

  // Continuous strictly-monotonic velvet-editorial fill for each country on warm obsidian map
  function countryMapColor(accentHex, val, maxVal) {
    if (!val || val <= 0 || !maxVal) return "#23201D";
    const ratio = Math.min(1, val / maxVal);
    const t = Math.pow(ratio, 0.54);
    const base = d3.hsl(accentHex);
    return d3
      .hsl(
        base.h,
        Math.min(0.76, 0.24 + 0.50 * Math.pow(t, 0.78)),
        0.18 + 0.49 * t
      )
      .formatHex();
  }

  // Refined museum-editorial national-signature jewel colors for Donut wedges & Ranking bars
  const COUNTRY_COLORS = {
    US: "#528DD4", CN: "#D65A54", GB: "#8576D9", DE: "#D9A343", JP: "#DE6E95",
    FR: "#49AEE0", CA: "#E078A9", IT: "#47B892", AU: "#E5B44D", KR: "#689CE6",
    NL: "#E08B52", CH: "#D95757", SE: "#DFBE4A", FI: "#8AB6E8", IN: "#DF9638",
    BR: "#4AB872", ES: "#E07A42", RU: "#868CE3", SU: "#A32A2A", IL: "#49AEE0", SG: "#DE5672",
    NO: "#6F78DC", DK: "#E3768A", AT: "#E89CA8", BE: "#D9B03C", NZ: "#47BFB4",
  };

  function binIndex(val, bins) {
    if (!val || val <= 0) return -1;
    for (let i = 0; i < bins.length; i++) {
      if (val <= bins[i][1]) return i;
    }
    return bins.length - 1;
  }

  function footerHTML(leftText) {
    return `
      <div class="footer-bar">
        <span>${leftText}</span>
        <span>《人类现代人文社科实力图谱 (1950–2026)》</span>
      </div>`;
  }

  // ==================== RENDER INTRO ====================
  function renderIntro() {
    stage.style.setProperty("--accent", "#E5B85C");
    stage.innerHTML = `
      <div class="intro-screen">
        <div class="intro-map-wrap" id="intro-map"></div>
        <div class="intro-header">
          <div class="intro-title">人类现代人文社科实力图谱</div>
          <div class="gold-rule"></div>
          <div class="intro-funnel tabular">
            横跨 <strong>${data.meta.window}</strong> 现代人文社科文明史，覆盖 <strong>${domainCount} 族 × ${data.fields.length} 个领域</strong>。<br/>
            参照 <strong>英国 REF 卓越研究框架与欧洲 ENRESSH 评估三支柱</strong>，融合 <strong>学术著述</strong>、<strong>综合影响</strong> 与 <strong>学科建制</strong>，<br/>
            以多源复合量化指数还原真实的多元人文社科世界。
          </div>
        </div>
        <div class="intro-callout">
          <b>100% 客观外部数据 · 统一学术生产国口径：</b>① <b>学术著述（Outputs）</b>采用 <b>OpenAlex × SCImago(Scopus) 双库交叉</b>（CWTS 核心源前 10%、顶级专著、非英语核心及全球前 1% 经典）；② <b>综合影响（Impact）</b>完全由 20+ 项国际最高奖项、14 项官方年报（UNESCO/WIPO/UNCTAD/Art Basel/WTO/GFCI/Thinkers50/IFPI/ICJ/ICC/RePEc/UTD）与 OpenAlex 全球前 1% 传世经典驱动；③ <b>学科建制（Environment）</b>综合全球 Top 50 大学与独立研究院所（60%）与 QS 2025（40%）。页面里程碑、重镇与名作仅作史料展示，不参与主观算分。<br/>
          <b>底图星图：</b>全球最具影响力的核心人文社科学术重镇与思想城市坐标。
        </div>
        ${footerHTML("底图投影：Natural Earth · 姊妹篇：人类现代人文社科实力图谱 (1950–2026)")}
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
    glow.append("stop").attr("offset", "0%").attr("stop-color", "#f7d58b").attr("stop-opacity", 0.92);
    glow.append("stop").attr("offset", "38%").attr("stop-color", "#e0a943").attr("stop-opacity", 0.42);
    glow.append("stop").attr("offset", "100%").attr("stop-color", "#e0a943").attr("stop-opacity", 0);

    const projection = d3.geoNaturalEarth1().fitExtent(
      [
        [70, 120],
        [width - 70, height - 80],
      ],
      { type: "FeatureCollection", features: worldFeatures }
    );
    const path = d3.geoPath(projection);

    svg
      .append("g")
      .selectAll("path")
      .data(worldFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", "#1c1a17")
      .attr("stroke", "#2e2a25")
      .attr("stroke-width", 0.7);

    if (nineDashFeatures.length) {
      svg
        .append("g")
        .selectAll("path")
        .data(nineDashFeatures)
        .join("path")
        .attr("d", path)
        .attr("fill", "#6e665c")
        .attr("stroke", "#82786c")
        .attr("stroke-width", 0.9);
    }

    const maxW = d3.max(data.intro_points, (d) => d.w) || 1;
    const rScale = d3.scaleSqrt().domain([0, maxW]).range([4, 26]);

    const gPts = svg.append("g").style("mix-blend-mode", "screen");
    gPts
      .selectAll("circle.halo")
      .data(data.intro_points)
      .join("circle")
      .attr("class", "intro-star-halo")
      .style("animation-delay", (_, i) => `${((i * 37) % 30) * 0.12}s`)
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
      .attr("r", (d) => Math.max(1.2, rScale(d.w) * 0.13))
      .attr("fill", "#fff2d1")
      .attr("fill-opacity", 0.9);
  }

  // ==================== RENDER FIELD DASHBOARD (V4.0 DUAL-TRACK) ====================
  function renderField(f) {
    stage.style.setProperty("--accent", f.accent);
    stage.style.setProperty("--slide-dur", `${slideDurSec}s`);

    const ramp = makeAccentRamp(f.accent, f.bins.length);

    const fmtBinPct = (v) => {
      const p = v / 100;
      return p < 1 ? `${p.toFixed(1)}%` : `${Math.round(p)}%`;
    };

    const isScienceOnly = f.track_type === "science";
    const sciTop3HTML = (f.science_top3 || [])
      .map(
        (x, idx) =>
          `<span>${flagImg(x.cc, true)}${idx === 0 ? `<strong>${x.name_zh} ${x.share.toFixed(1)}%</strong>` : `${x.name_zh} ${x.share.toFixed(1)}%`}</span>`
      )
      .join("");

    const indTop3HTML = (f.industry_top3 || [])
      .map(
        (x, idx) =>
          `<span>${flagImg(x.cc, true)}${idx === 0 ? `<span class="dt-top-ind">${x.name_zh} ${x.share.toFixed(1)}%</span>` : `${x.name_zh} ${x.share.toFixed(1)}%`}</span>`
      )
      .join("");

    const dualContrastHTML = `
        <div class="dual-track-box">
          <div class="patent-top-row">
            <span class="patent-title">学术著述 × 综合影响</span>
          </div>
          <div class="dual-track-row">
            <span class="dt-label">学术著述 Top 3</span>
            <div class="dt-items tabular">${sciTop3HTML}</div>
          </div>
          <div class="dual-track-row">
            <span class="dt-label ind">综合影响 Top 3</span>
            <div class="dt-items tabular">${indTop3HTML}</div>
          </div>
        </div>`;

    const renderBeaconItem = (item, idx) => {
      const raw = typeof item === "string" ? item : item.name;
      const m = raw.match(/^(.+?)\s*\(([^)]+)\)$/);
      const name = m ? m[1].trim() : raw;
      const cc = m ? m[2].trim() : "";
      const rank = idx + 1;
      const topCls = rank <= 3 ? " top-tier" : "";
      const delay = ((1.06 + idx * 0.032) * animScale).toFixed(2);
      const ccFlags = cc ? beaconFlagsHTML(cc, name) : "";
      return `
        <div class="beacon-row anim-beacon-row${topCls}" style="animation-delay:${delay}s">
          <span class="beacon-rank tabular">${rank}</span>
          <span class="beacon-name">${name}</span>
          ${cc ? `<span class="beacon-cc">${ccFlags}<span>${cc}</span></span>` : ""}
        </div>`;
    };

    const sciHubsList = (f.science_hubs || []).slice(0, 10);
    const giantsList = (f.industry_giants || []).slice(0, 10);
    const sciHubsHTML = sciHubsList.map(renderBeaconItem).join("");
    const giantsHTML = giantsList.map(renderBeaconItem).join("");

    const tlLabel = f.track_label || "";
    const milestonesHeading = tlLabel.includes("艺文创作型")
      ? "现代艺文编年 · 经典与浪潮演进"
      : tlLabel.includes("思想人文型")
      ? "现代人文编年 · 思想与典范演进"
      : tlLabel.includes("应用社科型")
      ? "现代社科编年 · 理论与实践演进"
      : "现代社科编年 · 理论与方法演进";

    const leftHeading =
      (f.beacon_titles && f.beacon_titles[0]) || "核心学派与学术重镇";
    const rightHeading =
      (f.beacon_titles && f.beacon_titles[1]) || "代表人物与传世名作";

    const realityKpi = f.kpis.reality_kpi || null;
    const hasWipoVol = !realityKpi && f.kpis.wipo_volume && f.kpis.wipo_volume > 0 && !isScienceOnly;
    const kpi3Label = realityKpi ? realityKpi.label : (hasWipoVol ? "国际专利动能" : "全球协作广度");
    const kpi3Sub = realityKpi
      ? realityKpi.sub
      : (hasWipoVol ? `${f.wipo_pct.year} · ${f.wipo_pct.wipo_name.split(" ")[0]}` : "1950–2025 参与国别");

    const CONTINENT_NAMES = ["北美", "欧洲", "亚洲", "大洋洲", "南美", "非洲"];
    const contMap = f.continents || {};
    const contRows = CONTINENT_NAMES.map((name) => ({
      name,
      val: Number(contMap[name] || 0),
    })).sort((a, b) => b.val - a.val);
    const contMax = Math.max(1, ...contRows.map((c) => c.val));
    const continentOverlayHTML = `
      <div class="map-continent-overlay anim-continent-overlay tabular">
        <div class="mc-header">
          <span>大洲实力分布</span>
          <span class="mc-sub">综合占比</span>
        </div>
        <div class="mc-rows">
          ${contRows
            .map((c, idx) => {
              const pctW = c.val > 0 ? Math.max(2, (c.val / contMax) * 100) : 0;
              const isEmpty = c.val < 0.05;
              const delay = ((0.56 + idx * 0.045) * animScale).toFixed(2);
              return `
                <div class="mc-row${isEmpty ? " is-empty" : ""}">
                  <span class="mc-name">${c.name}</span>
                  <div class="mc-track">
                    <div class="cont-fill mc-fill" style="width:${pctW.toFixed(1)}%;animation-delay:${delay}s"></div>
                  </div>
                  <span class="mc-val">${c.val.toFixed(1)}%</span>
                </div>`;
            })
            .join("")}
        </div>
      </div>`;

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
                <span class="pattern-badge p-${f.pattern_key || "multipolar"}">${f.pattern_label || "多极制衡"}</span>
              </div>
            </div>
          </div>
          <div class="kpi-strip tabular">
            <div class="kpi-block">
              <div class="kpi-label">综合影响力 Top 1</div>
              <div class="kpi-value primary" id="kpi-topshare">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub kpi-sub-flag">${flagImg(f.kpis.top_country_cc, true)}${f.kpis.top_country_zh}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">高被引文献底盘</div>
              <div class="kpi-value" id="kpi-total">0<span class="kpi-unit">篇</span></div>
              <div class="kpi-sub">OpenAlex CWTS核心源 Top 10%/1%</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">${kpi3Label}</div>
              <div class="kpi-value" id="kpi-third">0</div>
              <div class="kpi-sub">${kpi3Sub}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">前三格局集中度</div>
              <div class="kpi-value" id="kpi-top3">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub">主力国家(≥2%) ${f.kpis.major_players} 席</div>
            </div>
          </div>
        </header>

        <div class="field-grid">
          <aside class="left-col">
            <div class="plate-frame anim-photo-frame">
              ${
                f.photo && f.photo.file
                  ? `<img class="plate-photo" src="${f.photo.file}?v=20261202h" alt="${f.name_zh}" />`
                  : `${window.renderFieldIllustration(f.image_motif, f.accent)}<div class="plate-caption">${f.image_caption}</div>`
              }
            </div>

            <div class="bio-section">
              <p class="narrative-text anim-narrative">${f.narrative}</p>
              <div class="milestones-box anim-milestones-box tabular">
                <div class="milestones-title">${milestonesHeading}</div>
                ${(f.milestones || [])
                  .map(
                    (m, idx) => `
                    <div class="milestone-row anim-milestone" style="animation-delay:${((0.42 + idx * 0.04) * animScale).toFixed(2)}s">
                      <span class="ms-year">${m.year}</span>
                      <span>${m.text}</span>
                    </div>`
                  )
                  .join("")}
              </div>
            </div>
          </aside>

          <section class="right-col">
            <div class="map-panel anim-map-panel">
              <div class="choropleth-wrap" id="field-map"></div>
              ${continentOverlayHTML}
              <div class="map-meta-bar anim-map-meta">
                <div class="map-formula-note">
                  <span class="formula-pill">${f.track_label}</span>
                  ${f.has_soviet_in_top5 ? '<span class="map-hist-note">地图仅绘现存国界 · 苏联(50–91)计入环状图</span>' : ""}
                </div>
                <div class="legend-bins tabular">
                  <span class="legend-title">综合实力梯队</span>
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
                  <span>综合实力构成</span>
                  <span class="sub-note">Top 5 + 其他</span>
                </div>
                <div class="pie-body">
                  <div id="field-pie" class="anim-pie" style="width:146px;height:146px;flex-shrink:0;"></div>
                  <div class="pie-legend tabular" id="pie-legend"></div>
                </div>
              </div>

              <div class="right-bottom-stack">
                <div class="beacons-grid anim-hubs">
                  <div class="beacon-col">
                    <div class="beacon-heading">
                      <span>${leftHeading}</span>
                      <span class="beacon-rank-hint">按影响力排序</span>
                    </div>
                    <div class="beacon-list">${sciHubsHTML}</div>
                  </div>
                  <div class="beacon-col giants">
                    <div class="beacon-heading">
                      <span>${rightHeading}</span>
                      <span class="beacon-rank-hint">按影响力排序</span>
                    </div>
                    <div class="beacon-list">${giantsHTML}</div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>

        ${footerHTML(
          f.photo
            ? `摄影：${f.photo.artist} (${f.photo.license}, Wikimedia Commons)`
            : ""
        )}
      </div>`;

    // Trigger smooth KPI number roll-up
    animateCounter(document.getElementById("kpi-topshare"), f.kpis.top_country_share, true, '<span class="kpi-unit">%</span>', 850);
    animateCounter(document.getElementById("kpi-total"), f.kpis.cited15_works || f.kpis.total_works, false, '<span class="kpi-unit">篇</span>', 900);
    if (realityKpi) {
      animateCounter(
        document.getElementById("kpi-third"),
        realityKpi.value,
        Boolean(realityKpi.is_float),
        `<span class="kpi-unit">${realityKpi.unit}</span>`,
        800,
        realityKpi.decimals || 1
      );
    } else if (hasWipoVol) {
      animateCounter(document.getElementById("kpi-third"), f.kpis.wipo_volume, false, '<span class="kpi-unit">件</span>', 800);
    } else {
      animateCounter(document.getElementById("kpi-third"), f.kpis.country_count, false, '<span class="kpi-unit">国</span>', 750);
    }
    animateCounter(document.getElementById("kpi-top3"), f.kpis.top3_share, true, '<span class="kpi-unit">%</span>', 750);

    // Dominant Choropleth World Map with subtle graticule & Act-2 tiered wave illumination
    const mapBox = document.getElementById("field-map");
    const mw = 1346;
    const mh = 640;
    const svgMap = d3
      .select(mapBox)
      .append("svg")
      .attr("width", "100%")
      .attr("height", "100%")
      .attr("viewBox", `0 0 ${mw} ${mh}`)
      .attr("preserveAspectRatio", "xMidYMid meet");

    const proj = d3.geoNaturalEarth1().fitExtent(
      [
        [-22, -10],
        [mw + 22, mh + 14],
      ],
      { type: "FeatureCollection", features: worldFeatures }
    );
    const path = d3.geoPath(proj);

    // Subtle longitude/latitude graticule lines for cartographic depth
    svgMap
      .append("path")
      .datum(d3.geoGraticule10())
      .attr("d", path)
      .attr("fill", "none")
      .attr("stroke", "rgba(246, 240, 228, 0.04)")
      .attr("stroke-width", 0.6);

    const maxCountryVal = Math.max(1, ...Object.values(f.countries || {}));
    const top1CountryCc = f.kpis && f.kpis.top_country_cc ? f.kpis.top_country_cc.toUpperCase() : "";

    svgMap
      .append("g")
      .selectAll("path")
      .data(worldFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", "#23201D")
      .attr("stroke", "#11100E")
      .attr("stroke-width", 0.7)
      .transition()
      .delay((d) => {
        const numId = String(d.id).padStart(3, "0");
        const cc = window.ISO_NUM_TO_ALPHA2[numId];
        const val = cc ? f.countries[cc] || 0 : 0;
        const b = binIndex(val, f.bins);
        return b >= 0 ? (220 + b * 125) * animScale : 0;
      })
      .duration(540 * animScale)
      .ease(d3.easeCubicOut)
      .attr("fill", (d) => {
        const numId = String(d.id).padStart(3, "0");
        const cc = window.ISO_NUM_TO_ALPHA2[numId];
        const val = cc ? f.countries[cc] || 0 : 0;
        return countryMapColor(f.accent, val, maxCountryVal);
      })
      .attr("stroke", (d) => {
        const numId = String(d.id).padStart(3, "0");
        const cc = window.ISO_NUM_TO_ALPHA2[numId];
        return cc && cc === top1CountryCc ? "rgba(246, 242, 234, 0.48)" : "#11100E";
      })
      .attr("stroke-width", (d) => {
        const numId = String(d.id).padStart(3, "0");
        const cc = window.ISO_NUM_TO_ALPHA2[numId];
        return cc && cc === top1CountryCc ? 1.15 : 0.7;
      });

    if (nineDashFeatures.length) {
      svgMap
        .append("g")
        .selectAll("path")
        .data(nineDashFeatures)
        .join("path")
        .attr("d", path)
        .attr("fill", "rgba(216, 208, 195, 0.72)")
        .attr("stroke", "rgba(216, 208, 195, 0.72)")
        .attr("stroke-width", 1.1);
    }

    // Donut Chart with Centered Top-1 Circular Flag Badge + Act-4 Clockwise Arc Sweep
    const fallbackPalette = ["#528DD4", "#D65A54", "#45B69C", "#E5B85C", "#A784D6"];
    const pieData = [
      ...f.top5.map((x, idx) => ({
        cc: x.cc,
        name: x.name_zh,
        share: x.share,
        color: COUNTRY_COLORS[x.cc] || fallbackPalette[idx % fallbackPalette.length],
        muted: false,
      })),
    ];
    if (f.others && f.others.share > 0) {
      pieData.push({
        cc: null,
        name: "其他国家/地区",
        share: f.others.share,
        color: "#2b2723",
        muted: true,
      });
    }

    const pieSize = 146;
    const outerR = 70;
    const innerR = 41;
    const cx = pieSize / 2;
    const cy = pieSize / 2;

    const svgPieRoot = d3
      .select("#field-pie")
      .append("svg")
      .attr("width", pieSize)
      .attr("height", pieSize)
      .attr("viewBox", `0 0 ${pieSize} ${pieSize}`);

    const pieDefs = svgPieRoot.append("defs");

    const pieSheen = pieDefs.append("radialGradient").attr("id", "pie-sheen");
    pieSheen.append("stop").attr("offset", "55%").attr("stop-color", "#ffffff").attr("stop-opacity", "0.04");
    pieSheen.append("stop").attr("offset", "100%").attr("stop-color", "#000000").attr("stop-opacity", "0.28");

    // Subtle vintage diagonal hatch pattern for historical Soviet Union (1950-1991) wedge
    const suPat = pieDefs
      .append("pattern")
      .attr("id", "pie-su-hatch")
      .attr("patternUnits", "userSpaceOnUse")
      .attr("width", 6)
      .attr("height", 6)
      .attr("patternTransform", "rotate(45)");
    suPat.append("rect").attr("width", 6).attr("height", 6).attr("fill", "#A81C1C");
    suPat.append("line")
      .attr("x1", 0).attr("y1", 0).attr("x2", 0).attr("y2", 6)
      .attr("stroke", "rgba(255, 215, 0, 0.24)")
      .attr("stroke-width", 1.4);

    const pieGen = d3.pie().value((d) => d.share).sort(null).padAngle(0.016);
    const arcGen = d3.arc().innerRadius(innerR).outerRadius(outerR).cornerRadius(2.5);
    const arcs = pieGen(pieData);

    const svgPie = svgPieRoot.append("g").attr("transform", `translate(${cx}, ${cy})`);

    svgPie
      .selectAll("path.slice")
      .data(arcs)
      .join("path")
      .attr("class", "slice")
      .attr("fill", (d) => (d.data.cc === "SU" ? "url(#pie-su-hatch)" : d.data.color))
      .attr("stroke", (d) => (d.data.cc === "SU" ? "rgba(255, 215, 0, 0.45)" : "none"))
      .attr("stroke-width", (d) => (d.data.cc === "SU" ? 0.9 : 0))
      .transition()
      .delay(760 * animScale)
      .duration(720 * animScale)
      .ease(d3.easeCubicOut)
      .attrTween("d", (d) => {
        const interp = d3.interpolate(
          { startAngle: 0, endAngle: 0 },
          { startAngle: d.startAngle, endAngle: d.endAngle }
        );
        return (t) => arcGen(interp(t));
      });

    svgPie
      .append("path")
      .attr("d", d3.arc().innerRadius(innerR).outerRadius(outerR).startAngle(0).endAngle(Math.PI * 2)())
      .attr("fill", "url(#pie-sheen)")
      .style("pointer-events", "none");

    // Centerpiece: Top-1 circular flag badge + share
    const top1 = pieData[0];
    if (top1) {
      const top1Cc = top1.cc ? top1.cc.toUpperCase() : null;
      const hasTop1Flag = Boolean(top1Cc && !NO_FLAG_CODES.has(top1Cc));
      const centerG = svgPie.append("g").attr("opacity", 0);
      centerG.transition().delay(920 * animScale).duration(420 * animScale).ease(d3.easeCubicOut).attr("opacity", 1);

      if (hasTop1Flag) {
        const flagR = 13;
        const flagCy = -12;
        pieDefs
          .append("clipPath")
          .attr("id", "pie-center-flag-clip")
          .append("circle")
          .attr("cx", 0)
          .attr("cy", flagCy)
          .attr("r", flagR);

        centerG
          .append("image")
          .attr("href", `./assets/flags/${top1Cc.toLowerCase()}.svg`)
          .attr("x", -flagR * 1.4)
          .attr("y", flagCy - flagR)
          .attr("width", flagR * 2.8)
          .attr("height", flagR * 2)
          .attr("preserveAspectRatio", "xMidYMid slice")
          .attr("clip-path", "url(#pie-center-flag-clip)");

        centerG
          .append("circle")
          .attr("cx", 0)
          .attr("cy", flagCy)
          .attr("r", flagR)
          .attr("fill", "none")
          .attr("stroke", "rgba(246, 242, 234, 0.35)")
          .attr("stroke-width", 1.2);

        centerG
          .append("text")
          .attr("y", 15)
          .attr("text-anchor", "middle")
          .attr("fill", "#F6F2EA")
          .attr("font-size", "15px")
          .attr("font-weight", "700")
          .style("font-variant-numeric", "tabular-nums")
          .text(`${top1.share.toFixed(1)}%`);

        centerG
          .append("text")
          .attr("y", 28)
          .attr("text-anchor", "middle")
          .attr("fill", "#9C9488")
          .attr("font-size", "10.5px")
          .attr("font-weight", "500")
          .text(`Top 1 · ${top1.name}`);
      } else {
        const mark = NO_FLAG_MARKS[top1Cc];
        if (mark) {
          centerG.append("text")
            .attr("y", -14)
            .attr("text-anchor", "middle")
            .attr("fill", "#F6F2EA")
            .attr("font-size", "13px")
            .attr("font-weight", "700")
            .text(mark);
        }
        centerG
          .append("text")
          .attr("y", 4)
          .attr("text-anchor", "middle")
          .attr("fill", "#F6F2EA")
          .attr("font-size", "16.5px")
          .attr("font-weight", "700")
          .style("font-variant-numeric", "tabular-nums")
          .text(`${top1.share.toFixed(1)}%`);

        centerG
          .append("text")
          .attr("y", 20)
          .attr("text-anchor", "middle")
          .attr("fill", "#9C9488")
          .attr("font-size", "11px")
          .attr("font-weight", "500")
          .text(`Top 1 · ${top1.name}`);
      }
    }

    const pieLegendEl = document.getElementById("pie-legend");
    pieLegendEl.innerHTML = pieData
      .map((d, idx) => {
        const delay = ((0.80 + idx * 0.065) * animScale).toFixed(2);
        const eraTag = d.cc === "SU" ? '<span class="hist-era">50–91</span>' : "";
        return `
        <div class="pie-leg-row anim-pie-row" style="animation-delay:${delay}s">
          <span class="pie-dot${d.cc === "SU" ? " hist-dot" : ""}" style="background:${d.color}"></span>
          <span class="pie-cname ${d.muted ? "muted" : ""}">${flagImg(d.cc)}${d.name}${eraTag}</span>
          <span class="pie-pct" id="pie-pct-${idx}">0.0%</span>
        </div>`;
      })
      .join("");

    pieData.forEach((d, idx) => {
      const pctEl = pieLegendEl.querySelector(`#pie-pct-${idx}`);
      const delayMs = (800 + idx * 65) * animScale;
      setTimeout(() => {
        if (pctEl && pctEl.isConnected) {
          animateCounter(pctEl, d.share, true, "%", 480, 1);
        }
      }, delayMs);
    });
  }

  // ==================== RENDER OUTRO SUMMARY (V4.0 DUAL-TRACK) ====================
  function groupByDomain(list) {
    const order = [];
    const map = new Map();
    for (const f of list) {
      if (!map.has(f.domain_zh)) {
        map.set(f.domain_zh, []);
        order.push(f.domain_zh);
      }
      map.get(f.domain_zh).push(f);
    }
    return order.map((name) => ({
      name,
      color: map.get(name)[0].accent,
      items: map.get(name),
    }));
  }

  function renderSummary() {
    stage.style.setProperty("--accent", "#E5B85C");

    const patternColors = {
      "us-lead": "#6495DB",
      "cn-lead": "#D65A54",
      "us-cn": "#E5B85C",
      "east-asia": "#D96B7E",
      "multipolar": "#45B69C",
      "beacon": "#A784D6",
    };

    const top1Class = (cc) => {
      if (cc === "US") return "top-us";
      if (cc === "CN") return "top-cn";
      if (cc === "GB") return "top-gb";
      if (cc === "FR") return "top-fr";
      if (cc === "JP") return "top-jp";
      return "top-other";
    };

    const leaderCounts = new Map();
    for (const f of data.fields) {
      const cc = f.kpis.top_country_cc;
      const prev = leaderCounts.get(cc) || { cc, name_zh: f.kpis.top_country_zh, count: 0 };
      prev.count += 1;
      leaderCounts.set(cc, prev);
    }
    const leaderSummary = [...leaderCounts.values()].sort((a, b) => b.count - a.count);
    const leadersBarHTML = leaderSummary
      .map(
        (x, i) =>
          `<span class="sl-item ${top1Class(x.cc)}">${flagImg(x.cc, true)}${x.name_zh} <span class="sl-cnt" id="sl-cnt-${i}">0</span></span>`
      )
      .join('<span style="color:var(--border-subtle)">|</span>');

    // Mirror Video 1 (Tech) card matrix:
    //   96 fields -> 6 cols x 16 rows (cols-6 rows-16)
    //   60 fields -> 5 cols x 12 rows (default 5 cols)
    //   36 fields -> 4 cols x 9 rows  (cols-4)
    const total = data.fields.length;
    let colsCount = 6;
    if (total <= 36) colsCount = 4;
    else if (total <= 60) colsCount = 5;
    const perCol = Math.ceil(total / colsCount);
    const cols = [];
    for (let c = 0; c < colsCount; c++) {
      cols.push(data.fields.slice(c * perCol, (c + 1) * perCol));
    }
    const gridMod =
      colsCount === 6 && perCol > 12
        ? " cols-6 rows-16"
        : colsCount === 6
          ? " cols-6"
          : colsCount === 4
            ? " cols-4"
            : "";

    stage.innerHTML = `
      <div class="summary-screen">
        <div class="summary-header anim-header">
          <div>
            <div class="summary-title">人类现代人文社科史 · ${total} 领域全景总表</div>
            <div class="summary-rule"></div>
            <div class="summary-sub">${domainCount} 族 × ${total} 领域 · 1950–2026 参照英国 REF &amp; 欧洲 ENRESSH 三支柱：学术著述 × 综合影响 × 学科建制</div>
          </div>
          <div class="summary-leaders-bar anim-patent tabular">
            <span style="color:var(--text-muted);font-size:13px;">双轨 Top 1 分布：</span>
            ${leadersBarHTML}
          </div>
        </div>

        <div class="matrix-grid${gridMod} tabular">
          ${cols
            .map(
              (col, colIdx) => `
              <div class="matrix-col">
                ${col
                  .map((f, rowIdx) => {
                    const topCc = f.kpis.top_country_cc;
                    const cls = top1Class(topCc);
                    const pColor = patternColors[f.pattern_key] || "#6CE0A6";
                    const delay = ((0.12 + colIdx * 0.075 + rowIdx * 0.022) * animScale).toFixed(2);
                    return `
                      <div class="matrix-cell anim-matrix-cell ${cls}" style="animation-delay:${delay}s">
                        <div class="matrix-left">
                          <span class="m-idx">${f.index}</span>
                          <span class="m-name ${f.is_gold ? "gold" : ""}">${f.name_zh}</span>
                        </div>
                        <div class="matrix-right">
                          <div class="m-val">${flagImg(topCc, true)}${f.kpis.top_country_zh} ${f.kpis.top_country_share.toFixed(0)}%</div>
                          <div class="m-top"><span class="m-pattern-dot" style="background:${pColor}"></span>${f.pattern_label}</div>
                        </div>
                      </div>`;
                  })
                  .join("")}
              </div>`
            )
            .join("")}
        </div>

        ${footerHTML("《人类现代人文社科实力图谱 (1950–2026)》 · REF &amp; ENRESSH 三支柱：学术著述 × 综合影响 × 学科建制(≤12%)")}
      </div>`;

    // Roll up Top-1 country leader counts
    leaderSummary.forEach((x, i) => {
      const el = document.getElementById(`sl-cnt-${i}`);
      if (el) animateCounter(el, x.count, false, "", 850);
    });
  }

  // ==================== RENDER COUNTRY SCORE RANKING (TOP 20) ====================
  function renderRanking() {
    stage.style.setProperty("--accent", "#E5B85C");
    const rows = ((data.meta && data.meta.country_ranking) || []).slice(0, 20);
    const maxScore = rows.length ? Math.max(1, rows[0].score) : 1;
    const leftRows = rows.slice(0, 10);
    const rightRows = rows.slice(10, 20);

    const barColorFor = (r) => {
      if (r.rank === 1) return "#6495DB";
      if (r.rank === 2) return "#E5B85C";
      if (r.rank === 3) return "#D65A54";
      if (r.rank === 4) return "#4FB8C6";
      return COUNTRY_COLORS[r.cc] || "#8B847A";
    };

    const renderRow = (r, idx) => {
      const pctW = Math.max(3.5, (r.score / maxScore) * 100);
      const tierCls = r.rank <= 4 ? ` rank-tier-${r.rank}` : "";
      const delay = ((0.12 + idx * 0.038) * animScale).toFixed(2);
      const bColor = barColorFor(r);
      const top1Badge = r.top1_count > 0 ? `<span class="rk-crown">★${r.top1_count}</span>` : "";
      return `
        <div class="rank-row anim-matrix-cell${tierCls}" style="animation-delay:${delay}s">
          <div class="rank-bar-bg" style="width:${pctW.toFixed(1)}%"></div>
          <span class="rk-pos tabular">${r.rank}</span>
          <span class="rk-country">${flagImg(r.cc)}<span class="rk-cname">${r.name_zh}</span>${top1Badge}</span>
          <div class="rk-bar-track">
            <div class="rk-bar-fill" style="width:${pctW.toFixed(1)}%;background:linear-gradient(90deg, ${bColor}cc, ${bColor});box-shadow:0 0 12px ${bColor}66;"></div>
          </div>
          <span class="rk-score tabular" id="rk-sc-${r.rank}">0.0<span class="rk-unit">分</span></span>
          <span class="rk-share tabular">${r.avg_share.toFixed(1)}%</span>
        </div>`;
    };

    const colHeader = `
      <div class="rank-col-head">
        <span>名次</span>
        <span>国家 / 地区</span>
        <span>相对实力长条</span>
        <span class="rk-right">综合总分</span>
        <span class="rk-right">均占比</span>
      </div>`;

    const nFields = data.fields.length;
    const totalPool = (nFields * 100).toLocaleString("en-US");
    stage.innerHTML = `
      <div class="ranking-screen">
        <div class="ranking-header anim-header">
          <div>
            <div class="ranking-title">人文社科综合实力总榜 · ${nFields} 领域积分排名</div>
            <div class="summary-rule"></div>
            <div class="ranking-sub">${nFields} 个核心领域等权累计折算（每领域 1% = 1 分，全球总分池 ${totalPool} 分）· 前 20 名 · 中国含港澳</div>
          </div>
          <div class="ranking-rule-box tabular">
            <div class="rr-label">计分规则 · SCORING</div>
            <div class="rr-val">1.00% = <strong>1.0 分</strong> · ${nFields} 领域满分 <strong>${totalPool} 分</strong></div>
          </div>
        </div>

        <div class="ranking-cols">
          <div class="rank-col">
            ${colHeader}
            <div class="rank-list">${leftRows.map((r, i) => renderRow(r, i)).join("")}</div>
          </div>
          <div class="rank-col">
            ${colHeader}
            <div class="rank-list">${rightRows.map((r, i) => renderRow(r, i + 4)).join("")}</div>
          </div>
        </div>

        ${footerHTML("计分说明：单页占比直接折算为该领域得分（如某页占 50.0% 即计 50.0 分），72 领域累加排序 · 中国含港澳")}
      </div>`;

    rows.forEach((r, idx) => {
      const el = document.getElementById(`rk-sc-${r.rank}`);
      const delayMs = (160 + (idx % 10) * 38) * animScale;
      setTimeout(() => {
        if (el && el.isConnected) {
          animateCounter(el, r.score, true, '<span class="rk-unit">分</span>', 650, 1);
        }
      }, delayMs);
    });
  }

  // ==================== RENDER OUTRO CREDITS & NOTES ====================
  function renderOutro() {
    stage.style.setProperty("--accent", "#E5B85C");
    stage.innerHTML = `
      <div class="outro-screen">
        <div class="outro-header anim-header">
          <div class="outro-kicker">EPILOGUE · METHODOLOGY &amp; CREDITS</div>
          <div class="outro-title">制作说明与致谢</div>
          <div class="outro-rule"></div>
          <div class="outro-sub">《人类现代人文社科实力图谱 (1950–2026)》 · ${domainCount} 族 × ${data.fields.length} 领域 · 双轨版图</div>
        </div>

        <div class="outro-cards">
          <div class="outro-card anim-milestone" style="animation-delay:${(0.12 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">01 · REF × ENRESSH 三支柱量化模型</div>
            <div class="outro-card-title">学术著述 × 综合影响 × 学科建制</div>
            <ul class="outro-list">
              <li><b>学术著述（Outputs · 双库交叉 · 学术生产国口径）</b>：65% 取自 OpenAlex（CWTS 核心源前 10%、学术专著、非英语核心、全球前 1% 经典），35% 取自 SCImago/Scopus 1996–2024，严格按作者所属机构（学术生产国）统计。</li>
              <li><b>综合影响（Impact · 100% 外部客观指标）</b>：汇集 20+ 项国际最高奖项、14 项官方年报（UNESCO/WIPO/UNCTAD/Art Basel/WTO/GFCI/Thinkers50/IFPI/RePEc/UTD/ICJ/ICC）与 OpenAlex 全球前 1% 传世经典；页面里程碑/名作仅作展示，0% 主观算分。</li>
              <li><b>学科建制（Environment · 60% 机构实测 + 40% QS）</b>：综合全球 Top 50 大学与独立研究院所（含 CNRS/马普所/社科院）与 QS 2025 逐校原表；分<b>思想人文型</b>（38/50/12）、<b>艺文创作型</b>（25/65/10）、<b>基础社科型</b>（45/43/12）、<b>应用社科型</b>（35/53/12）四档。</li>
            </ul>
          </div>

          <div class="outro-card anim-milestone" style="animation-delay:${(0.22 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">02 · 统计边界与阅读说明</div>
            <div class="outro-card-title">尊重多元文明，非文明高低榜</div>
            <ul class="outro-list">
              <li><b>破除单一英语中心偏差与苏联历史校准</b>：针对非英语专著与冷战期俄语学派低估，切分 OpenAlex 1950–1991 苏联时期文献并校准国际大奖归属；「苏联 (50–91)」独立计入环状图与典范坐标，世界地图严守现存主权国界。</li>
              <li><b>重镇与大师双榜</b>：每页右下角同步呈现「核心学派与学术重镇」及「代表人物与传世名作」，帮助观众快速建立学科谱系坐标。</li>
              <li><b>视觉编码</b>：${domainCount} 族采用「一族一色」，地图严守国家标准国界与南海十段线规范。</li>
            </ul>
          </div>

          <div class="outro-card anim-milestone" style="animation-delay:${(0.32 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">03 · 开源影像与资料致谢</div>
            <div class="outro-card-title">向开放知识与创作者社区致敬</div>
            <ul class="outro-list">
              <li><b>学科史料与参考</b>：诺贝尔经济学/文学奖、普利兹克建筑奖、国际社会学/哲学/史学学会公开名录与权威学科史综述。</li>
              <li><b>实拍影像许可</b>：领域封面实拍图采用 Wikimedia Commons 开放许可（CC BY / CC BY-SA / Public Domain），并保留原作者署名。</li>
              <li><b>分类</b>：8 大文明板块 × 9 项 = ${data.fields.length} 个关键领域，涵盖哲学思想、历史考古、经济政法、社会心理与艺术媒介全谱系。</li>
            </ul>
          </div>
        </div>

        <div class="outro-quote-box anim-narrative">
          <div class="outro-quote">「科技决定人类能走多远，人文与社科决定人类走向何方。向七十五年来每一位探索意义、制度与美学的思想者与创作者致敬。」</div>
          <div class="outro-cta">感谢观看至最后 · 欢迎在评论区补充你心目中的经典学派、代表人物与传世名作</div>
        </div>

        ${footerHTML("END OF ATLAS · 《人类现代人文社科实力图谱 (1950–2026)》 · 1920×1080 Broadcast Master")}
      </div>`;
  }

  // ==================== NAVIGATION & HUD ====================
  let isPlaying = false;

  function getSlideDurationSec(s) {
    if (explicitDur && explicitDur > 0) return explicitDur;
    if (s.type === "intro") return 7;
    if (s.type === "outro") return 16;
    return 25;
  }

  function scheduleNextSlide() {
    if (playTimer) {
      clearTimeout(playTimer);
      playTimer = null;
    }
    if (!isPlaying) return;
    const durSec = getSlideDurationSec(slides[current]);
    btnPlay.textContent = `⏸ 暂停 (${durSec}s)`;
    playTimer = setTimeout(() => goTo(current + 1), durSec * 1000);
  }

  function goTo(idx) {
    current = (idx + slides.length) % slides.length;
    const s = slides[current];
    stage.style.setProperty("--slide-dur", `${getSlideDurationSec(s)}s`);
    if (s.type === "intro") renderIntro();
    else if (s.type === "field") renderField(s.field);
    else if (s.type === "summary") renderSummary();
    else if (s.type === "ranking") renderRanking();
    else renderOutro();
    slideSelect.value = String(current);
    slideCounter.textContent = `${current + 1} / ${slides.length}`;
    if (isPlaying) scheduleNextSlide();
  }

  btnPrev.addEventListener("click", () => goTo(current - 1));
  btnNext.addEventListener("click", () => goTo(current + 1));
  btnHide.addEventListener("click", () => hud.classList.toggle("hidden"));
  btnPlay.addEventListener("click", () => {
    if (isPlaying) {
      isPlaying = false;
      if (playTimer) {
        clearTimeout(playTimer);
        playTimer = null;
      }
      btnPlay.textContent = "▶ 自动播放";
      btnPlay.classList.remove("active");
    } else {
      isPlaying = true;
      btnPlay.classList.add("active");
      scheduleNextSlide();
    }
  });

  window.addEventListener("keydown", (e) => {
    if (e.target && e.target.tagName === "SELECT") return;
    if (e.key === "ArrowRight") goTo(current + 1);
    else if (e.key === "ArrowLeft") goTo(current - 1);
    else if (e.key === " ") {
      e.preventDefault();
      btnPlay.click();
    } else if (e.key.toLowerCase() === "h") {
      hud.classList.toggle("hidden");
    }
  });

  goTo(current);
})();
