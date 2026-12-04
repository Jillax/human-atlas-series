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
  const slideDurSec = parseFloat(params.get("dur") || "15") || 15;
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

  // Prefer full 60-field dataset; fallback to MVP if still generating
  async function loadDataset() {
    try {
      const r = await fetch("./data/full_60_data.json", { cache: "no-store" });
      if (r.ok) return await r.json();
    } catch (_) {}
    return await fetch("./data/mvp_data.json", { cache: "no-store" }).then((r) => r.json());
  }

  const [data, worldStandard] = await Promise.all([
    loadDataset(),
    fetch("./vendor/world-cn-standard.json").then((r) => r.json()),
  ]);

  const worldFeatures = worldStandard.features;
  const nineDashFeatures = worldStandard.nine_dash || [];

  const slides = [
    { type: "intro", label: "00 · 片头总览" },
    ...data.fields.map((f) => ({
      type: "field",
      field: f,
      label: `${f.index} · ${f.name_zh}${f.is_gold ? " ★" : ""}`,
    })),
    { type: "summary", label: `${String(data.fields.length + 1).padStart(2, "0")} · 全领域总表` },
    ...(data.meta.country_ranking?.length ? [{ type: "ranking", label: `${String(data.fields.length + 2).padStart(2, "0")} · 各国综合实力总榜` }] : []),
    { type: "outro", label: `${String(data.fields.length + (data.meta.country_ranking?.length ? 3 : 2)).padStart(2, "0")} · 片尾说明` },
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
    "伊朗": "IR", "罗马尼亚": "RO", "爱沙尼亚": "EE", "克罗地亚": "HR",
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

  const BEACON_REGION_LABELS = {
    HK: "中", MO: "中", "港": "中", "香港": "中", "中国香港": "中", "中國香港": "中",
    "澳门": "中", "澳門": "中", "中国澳门": "中", "中國澳門": "中",
    HR: "克罗地亚",
  };

  function normalizeBeaconRegion(location) {
    return [...new Set(location.split("/").map((part) => {
      const label = part.trim();
      return BEACON_REGION_LABELS[label.toUpperCase()] ?? label;
    }))].join("/");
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
      let code = SHORT_ZH_TO_CC[p] || ZH_TO_CC[p] || (/^[A-Z]{2}$/.test(p) ? p : "");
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

  // Strictly monotonic perceptual luminance ramp (dark slate-tint -> rich mid -> vivid bright highlight)
  // Guarantees higher count ALWAYS looks strictly brighter & more vivid than lower count.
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

  // Continuous strictly-monotonic fill for each country on the map (prevents within-bin flatness)
  function countryMapColor(accentHex, val, maxVal) {
    if (!val || val <= 0 || !maxVal) return "#1b1f24";
    const ratio = Math.min(1, val / maxVal);
    const t = Math.pow(ratio, 0.52);
    const base = d3.hsl(accentHex);
    return d3
      .hsl(
        base.h,
        Math.min(0.95, 0.28 + 0.64 * Math.pow(t, 0.75)),
        0.16 + 0.56 * t
      )
      .formatHex();
  }

  // Distinct editorial national-signature colors for Donut wedges (paired with intact 4:3 SVG flags in legend)
  const COUNTRY_COLORS = {
    US: "#4A90E2", CN: "#E05252", GB: "#7C6CE6", DE: "#E6A832", JP: "#F06595",
    FR: "#38BDF8", CA: "#F472B6", IT: "#34D399", AU: "#FBBF24", KR: "#60A5FA",
    NL: "#FB923C", CH: "#EF4444", SE: "#FACC15", FI: "#93C5FD", IN: "#F59E0B",
    BR: "#22C55E", ES: "#F97316", RU: "#818CF8", SU: "#A81C1C", IL: "#38BDF8", SG: "#F43F5E",
    NO: "#6366F1", DK: "#FB7185", AT: "#FDA4AF", BE: "#EAB308", NZ: "#2DD4BF",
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
        <span>现代史科学底盘：OpenAlex 1950–2024 顶刊顶会 · 现实产业层：SEMI / IEA / WSTS / WIPO 等 ${data.fields.length} 领域权威口径</span>
      </div>`;
  }

  // ==================== RENDER INTRO ====================
  function renderIntro() {
    stage.style.setProperty("--accent", "#f0b94b");
    stage.innerHTML = `
      <div class="intro-screen">
        <div class="intro-map-wrap" id="intro-map"></div>
        <div class="intro-header">
          <div class="intro-title">人类文明现代科技的全球版图</div>
          <div class="gold-rule"></div>
          <div class="intro-funnel tabular">
            横跨 <strong>${data.meta.window}</strong> 人类现代科技文明史，覆盖 <strong>${(data.meta.domains || []).length || 9} 大核心板块 × ${data.fields.length} 个硬核领域</strong>。<br/>
            融合 <strong>${fmtInt(data.meta.global_total_works)}</strong> 篇经时间检验的现代史顶刊底盘与 <strong>${data.fields.length} 领域权威产业市占 / 细分实绩数据</strong>，<br/>
            以「基础科学 · 双轨均衡 · 工程产业」三档权重还原真实的多极世界。
          </div>
        </div>
        <div class="intro-callout">
          <b>双轨实力量化口径：</b>① <b>现代科学史底盘（1950–2024）</b>锚定全球顶级期刊/顶会与诺奖级突破，反映谁写下了理论公理；② <b>细分产业主导力（2025）</b>锚定各领域权威市占率、装机/出货规模及细分专利（SEMI、IEA、WSTS、UIC、Clarkson、WIPO 专题等），反映谁真正改变了人类现实。<br/>
          <b>底图星图：</b>全球最具影响力的前 600 所顶尖科研重镇实测经纬度坐标。
        </div>
        ${footerHTML("底图投影：Natural Earth · 架构：V4.0 人类现代科技史双轨实力模型")}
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
    glow.append("stop").attr("offset", "35%").attr("stop-color", "#f0a830").attr("stop-opacity", 0.45);
    glow.append("stop").attr("offset", "100%").attr("stop-color", "#f0a830").attr("stop-opacity", 0);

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
      .attr("fill", "#171a1e")
      .attr("stroke", "#272c33")
      .attr("stroke-width", 0.7);

    if (nineDashFeatures.length) {
      svg
        .append("g")
        .selectAll("path")
        .data(nineDashFeatures)
        .join("path")
        .attr("d", path)
        .attr("fill", "#475569")
        .attr("stroke", "#64748b")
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
      .attr("fill", "#fff3cc")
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

    const dualContrastHTML = isScienceOnly
      ? `
        <div class="dual-track-box">
          <div class="patent-top-row">
            <span class="patent-title">基础科学主导 · 75 年理论发现与大科学底座</span>
            <span class="patent-meta">${f.industry_source || "非专利主导赛道"}</span>
          </div>
          <div class="dual-track-row">
            <span class="dt-label">75年理论 Top 3</span>
            <div class="dt-items tabular">${sciTop3HTML}</div>
          </div>
        </div>`
      : `
        <div class="dual-track-box">
          <div class="patent-top-row">
            <span class="patent-title">双轨剪刀差对照 · 现代史理论 vs 细分产业现实</span>
            <span class="patent-meta tabular">${f.industry_source || ""}</span>
          </div>
          <div class="dual-track-row">
            <span class="dt-label">75年理论 Top 3</span>
            <div class="dt-items tabular">${sciTop3HTML}</div>
          </div>
          <div class="dual-track-row">
            <span class="dt-label ind">产业现实 Top 3</span>
            <div class="dt-items tabular">${indTop3HTML}</div>
          </div>
        </div>`;

    const renderBeaconItem = (ranks, facts, roles) => (item, idx) => {
      const raw = typeof item === "string" ? item : item.name;
      const m = raw.match(/^(.+?)\s*\(([^)]+)\)$/);
      const taiwanPrefix = raw.startsWith("中国台湾 · ");
      const taiwanInstitution = taiwanPrefix || /^(?:台|中台|台湾|中国台湾|TW)$/i.test(m?.[2]?.trim() || "") ||
        /(?:阳明交通大学|陽明交通大學|National Yang Ming Chiao Tung University|\bNYCU\b)/i.test(raw);
      const printedName = taiwanPrefix ? raw.slice("中国台湾 · ".length) : (m ? m[1].trim() : raw);
      const name = /^(?:阳明交通大学|陽明交通大學)$/.test(printedName) ? "NYCU 阳明交通大学" : printedName;
      const location = m ? m[2].trim() : "";
      const cc = taiwanInstitution ? "中国台湾" : normalizeBeaconRegion(location);
      const delay = ((1.06 + idx * 0.032) * animScale).toFixed(2);
      const ccFlags = cc ? beaconFlagsHTML(cc, name) : "";
      const badge = cc === "中国台湾"
        ? `<span class="beacon-cc" title="中国台湾">中台</span>`
        : cc ? `<span class="beacon-cc">${ccFlags}<span>${cc}</span></span>` : "";
      const rank = ranks?.[idx];
      const fact = facts?.[raw];
      const role = roles?.[raw];
      const topCls = rank && rank <= 3 ? " top" : "";
      return `
        <div class="beacon-row anim-beacon-row${topCls}" style="animation-delay:${delay}s">
          ${rank ? `<span class="beacon-idx tabular">${rank}</span>` : '<span class="beacon-dot"></span>'}
          <span class="beacon-name">${name}</span>
          ${fact ? `<a class="beacon-fact" href="${fact.url}" target="_blank" rel="noopener noreferrer" title="${fact.detail}">${role || fact.text}</a>`
            : role ? `<span class="beacon-role" title="${role}">${role}</span>` : ""}
          ${badge}
        </div>`;
    };

    const sciHubsList = (f.science_hubs || []).slice(0, 8);
    const giantsList = (f.industry_giants || []).slice(0, 8);
    const sciHubsHTML = sciHubsList.map(renderBeaconItem(f.science_ranking?.ranks)).join("") ||
      `<p>${f.science_ranking?.method || "暂无可核验的机构排名。"}</p>`;
    const giantsHTML = giantsList.map(renderBeaconItem(giantsList.map((_, index) => index + 1), f.industry_facts, f.industry_roles)).join("");

    const leftHeading = f.beacon_titles?.[0] || "学术研究重镇";
    const rightHeading =
      (f.beacon_titles && f.beacon_titles[1]) ||
      (isScienceOnly ? "大科学装置 · 标杆重镇" : "产业巨擘 · 核心企业与重器");

    const realityKpi = f.kpis.reality_kpi || null;
    const hasWipoVol = !realityKpi && f.kpis.wipo_volume && f.kpis.wipo_volume > 0 && !isScienceOnly;
    const kpi3Label = realityKpi ? realityKpi.label : (hasWipoVol ? "国际专利动能" : "全球协作广度");
    const kpi3Sub = realityKpi
      ? realityKpi.sub
      : (hasWipoVol ? `${f.wipo_pct.year} · ${f.wipo_pct.wipo_name.split(" ")[0]}` : "1950–2024 参与国别");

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
              <div class="kpi-label">综合实力 Top 1</div>
              <div class="kpi-value primary" id="kpi-topshare">0.0<span class="kpi-unit">%</span></div>
              <div class="kpi-sub kpi-sub-flag">${flagImg(f.kpis.top_country_cc, true)}${f.kpis.top_country_zh}</div>
            </div>
            <div class="kpi-block">
              <div class="kpi-label">75年科学底盘</div>
              <div class="kpi-value" id="kpi-total">0<span class="kpi-unit">篇</span></div>
              <div class="kpi-sub">1950–2024 顶刊顶会</div>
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
                  ? `<img class="plate-photo" src="${f.photo.file}" alt="${f.name_zh}" />`
                  : `${window.renderFieldIllustration(f.image_motif, f.accent)}<div class="plate-caption">${f.image_caption}</div>`
              }
            </div>

            <div class="bio-section">
              <p class="narrative-text anim-narrative">${f.narrative}</p>
              <div class="milestones-box anim-milestones-box tabular">
                <div class="milestones-title">现代科技史关键坐标 · 理论与现实改变</div>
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
                  <span>双轨综合实力构成</span>
                  <span class="sub-note">Top 5 + 其他</span>
                </div>
                <div class="pie-body">
                  <div id="field-pie" class="anim-pie" style="width:146px;height:146px;flex-shrink:0;"></div>
                  <div class="pie-legend tabular" id="pie-legend"></div>
                </div>
              </div>

              <div class="right-bottom-stack">
                <div class="anim-patent">${dualContrastHTML}</div>

                <div class="beacons-grid anim-hubs">
                  <div class="beacon-col">
                    <div class="beacon-heading">
                      <span>${leftHeading}</span>
                      <span class="beacon-rank-hint" title="${f.science_ranking?.method || ''}">${f.science_ranking?.hint || "按综合实力排序"}</span>
                    </div>
                    <div class="beacon-list">${sciHubsHTML}</div>
                  </div>
                  <div class="beacon-col giants">
                    <div class="beacon-heading">
                      <span>${rightHeading}</span>
                      <span class="beacon-rank-hint" title="本领域企业或项目的编辑排序，行内短语说明其技术专长或产业地位">按综合实力排序</span>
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
    animateCounter(document.getElementById("kpi-total"), f.kpis.total_works, false, '<span class="kpi-unit">篇</span>', 900);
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
    const mh = 614;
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
      .attr("stroke", "rgba(255, 255, 255, 0.036)")
      .attr("stroke-width", 0.6);

    const maxCountryVal = Math.max(1, ...Object.values(f.countries || {}));
    const top1CountryCc = f.kpis && f.kpis.top_country_cc ? f.kpis.top_country_cc.toUpperCase() : "";

    svgMap
      .append("g")
      .selectAll("path")
      .data(worldFeatures)
      .join("path")
      .attr("d", path)
      .attr("fill", "#1a1e24")
      .attr("stroke", "#0c0e11")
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
        return cc && cc === top1CountryCc ? "rgba(255, 255, 255, 0.45)" : "#0c0e11";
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
        .attr("fill", "rgba(203, 213, 225, 0.75)")
        .attr("stroke", "rgba(203, 213, 225, 0.75)")
        .attr("stroke-width", 1.1);
    }

    // Donut Chart with Centered Top-1 Circular Flag Badge + Act-4 Clockwise Arc Sweep
    const fallbackPalette = ["#58B9F0", "#E05252", "#6CE0A6", "#F0B94B", "#A67CE0"];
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
        color: "#262b33",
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
          .attr("stroke", "rgba(255,255,255,0.35)")
          .attr("stroke-width", 1.2);

        centerG
          .append("text")
          .attr("y", 15)
          .attr("text-anchor", "middle")
          .attr("fill", "#ffffff")
          .attr("font-size", "15px")
          .attr("font-weight", "700")
          .style("font-variant-numeric", "tabular-nums")
          .text(`${top1.share.toFixed(1)}%`);

        centerG
          .append("text")
          .attr("y", 28)
          .attr("text-anchor", "middle")
          .attr("fill", "#9aa3b0")
          .attr("font-size", "10.5px")
          .attr("font-weight", "500")
          .text(`Top 1 · ${top1.name}`);
      } else {
        const mark = NO_FLAG_MARKS[top1Cc];
        if (mark) {
          centerG.append("text")
            .attr("y", -14)
            .attr("text-anchor", "middle")
            .attr("fill", "#fff")
            .attr("font-size", "13px")
            .attr("font-weight", "700")
            .text(mark);
        }
        centerG
          .append("text")
          .attr("y", 4)
          .attr("text-anchor", "middle")
          .attr("fill", "#ffffff")
          .attr("font-size", "16.5px")
          .attr("font-weight", "700")
          .style("font-variant-numeric", "tabular-nums")
          .text(`${top1.share.toFixed(1)}%`);

        centerG
          .append("text")
          .attr("y", 20)
          .attr("text-anchor", "middle")
          .attr("fill", "#8b949e")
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
  function renderSummary() {
    stage.style.setProperty("--accent", "#f0b94b");
    const liveByIndex = new Map(data.fields.map((f) => [f.index, f]));

    const items = window.ALL_60_FIELDS.map((item) => {
      const live = liveByIndex.get(item.idx);
      return { ...item, live };
    });

    const colsCount = items.length > 60 ? 6 : 5;
    const perCol = Math.ceil(items.length / colsCount);
    const cols = [];
    for (let c = 0; c < colsCount; c++) {
      cols.push(items.slice(c * perCol, (c + 1) * perCol));
    }

    const patternColors = {
      "us-lead": "#4A90E2",
      "cn-lead": "#E05252",
      "us-cn": "#F0B94B",
      "east-asia": "#F06595",
      "multipolar": "#6CE0A6",
      "beacon": "#A67CE0",
    };

    const top1Class = (cc) => {
      if (cc === "US") return "top-us";
      if (cc === "CN") return "top-cn";
      if (cc === "JP") return "top-jp";
      return "top-other";
    };

    const leaderSummary = data.meta.leader_summary || [];
    const leadersBarHTML = leaderSummary
      .map(
        (x, i) =>
          `<span class="sl-item ${top1Class(x.cc)}">${flagImg(x.cc, true)}${x.name_zh} <span class="sl-cnt" id="sl-cnt-${i}">0</span></span>`
      )
      .join('<span style="color:var(--border-subtle)">|</span>');

    stage.innerHTML = `
      <div class="summary-screen">
        <div class="summary-header anim-header">
          <div>
            <div class="summary-title">人类现代科技史 · ${data.fields.length} 领域全景总表</div>
            <div class="summary-rule"></div>
            <div class="summary-sub">${(data.meta.domains || []).length || 9} 大核心板块 × ${data.fields.length} 硬核领域 · 1950–2026 现代史科学底盘 × 全实算权威产业现实双轨综合实力</div>
          </div>
          <div class="summary-leaders-bar anim-patent tabular">
            <span style="color:var(--text-muted);font-size:13px;">双轨 Top 1 分布：</span>
            ${leadersBarHTML}
          </div>
        </div>

        <div class="matrix-grid${colsCount === 6 ? " cols-6" : ""} tabular">
          ${cols
            .map(
              (col, colIdx) => `
              <div class="matrix-col">
                ${col
                  .map((item, rowIdx) => {
                    const live = item.live;
                    const topCc = live ? live.kpis.top_country_cc : "";
                    const cls = top1Class(topCc);
                    const pColor = live ? patternColors[live.pattern_key] || "#6CE0A6" : "#464d56";
                    const delay = ((0.14 + colIdx * 0.085 + rowIdx * 0.028) * animScale).toFixed(2);
                    return `
                      <div class="matrix-cell anim-matrix-cell ${cls}" style="animation-delay:${delay}s">
                        <div class="matrix-left">
                          <span class="m-idx">${item.idx}</span>
                          <span class="m-name ${item.gold ? "gold" : ""}">${item.zh}</span>
                        </div>
                        <div class="matrix-right">
                          ${
                            live
                              ? `<div class="m-val">${flagImg(topCc, true)}${live.kpis.top_country_zh} ${live.kpis.top_country_share.toFixed(0)}%</div>
                                 <div class="m-top"><span class="m-pattern-dot" style="background:${pColor}"></span>${live.pattern_label}</div>`
                              : `<div class="m-val pending">待拉取</div>`
                          }
                        </div>
                      </div>`;
                  })
                  .join("")}
              </div>`
            )
            .join("")}
        </div>

        ${footerHTML(`V5.4.3 人类现代科技史全实算模型：OpenAlex 1950–2024 × ${data.fields.length} 领域权威细分产业格局`)}
      </div>`;

    // Roll up Top-1 country leader counts
    leaderSummary.forEach((x, i) => {
      const el = document.getElementById(`sl-cnt-${i}`);
      if (el) animateCounter(el, x.count, false, "", 850);
    });
  }

  // ==================== RENDER OUTRO CREDITS & NOTES ====================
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
      const pctW = (r.score / maxScore) * 100;
      const tierCls = r.rank <= 4 ? ` rank-tier-${r.rank}` : "";
      const delay = ((0.12 + idx * 0.038) * animScale).toFixed(2);
      const bColor = barColorFor(r);
      const top1Badge = r.top1_count > 0 ? `<span class="rk-crown">★${r.top1_count}</span>` : "";
      return `
        <div class="rank-row anim-matrix-cell${tierCls}" style="animation-delay:${delay}s">
          <div class="rank-bar-bg" style="width:${pctW.toFixed(1)}%"></div>
          <span class="rk-pos tabular">${r.rank}</span>
          <span class="rk-country">${r.cc === "TW" ? "" : flagImg(r.cc)}<span class="rk-cname">${r.name_zh}</span>${top1Badge}</span>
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
        <span>相对实力</span>
        <span class="rk-right">综合总分</span>
        <span class="rk-right">平均份额</span>
      </div>`;

    const nFields = data.fields.length;
    const totalPool = (nFields * 100).toLocaleString("en-US");
    stage.innerHTML = `
      <div class="ranking-screen">
        <div class="ranking-header anim-header">
          <div>
            <div class="ranking-title">现代科技综合实力总榜 · ${nFields} 领域积分排名</div>
            <div class="summary-rule"></div>
            <div class="ranking-sub">${nFields} 个核心领域等权累计折算（每领域 1% = 1 分，全球总分池 ${totalPool} 分）· 前 20 名 · 苏联按历史实体单列</div>
          </div>
          <div class="ranking-rule-box tabular">
            <div class="rr-label">计分规则 · SCORING</div>
            <div class="rr-val">1.00% = <strong>1.0 分</strong> · ${nFields} 领域总分池 <strong>${totalPool} 分</strong></div>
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

        ${footerHTML(`各领域按综合份额计分 · ★ 表示位列领域第一的次数 · 苏联按历史实体单列`)}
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

  function renderOutro() {
    stage.style.setProperty("--accent", "#f0b94b");
    const totalWorks = fmtInt(data.meta.global_total_works);
    stage.innerHTML = `
      <div class="outro-screen">
        <div class="outro-header anim-header">
          <div class="outro-kicker">EPILOGUE · METHODOLOGY &amp; CREDITS</div>
          <div class="outro-title">制作说明与致谢</div>
          <div class="outro-rule"></div>
          <div class="outro-sub">《人类文明现代科技的全球版图 (1950–2026)》 · ${(data.meta.domains || []).length || 9} 大板块 × ${data.fields.length} 个硬核领域 · V5.4.3 全实算双轨模型</div>
        </div>

        <div class="outro-cards">
          <div class="outro-card anim-milestone" style="animation-delay:${(0.12 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">01 · 双轨量化口径</div>
            <div class="outro-card-title">现代科学史 × 产业现实双轨模型</div>
            <ul class="outro-list">
              <li><b>科学史底盘（1950–2024）</b>：汇总 OpenAlex 全球顶级期刊与顶会 <b>${totalWorks}</b> 篇高引文献，衡量基础公理、理论奠基与原始发现贡献。</li>
              <li><b>产业实绩（50% 或 70%）</b>：58 个双轨领域按主题选用市场份额、营收、产量和装机量等数据，来源包括 SEMI、WSTS、IEA、GWEC、IFR、USGS 与 IAEA。</li>
              <li><b>研发专利校验（10%–40%）</b>：高研发密度与标准必要专利（SEP）领域辅以 WIPO PCT 及生成式 AI/量子专利族作研发护城河校验，兼顾研发转化与市场真相。</li>
              <li><b>三档动态权重</b>：基础科学主导（100/0）、科研×产业双轨（50/50）、工程产业主导（30/70），避免单一论文或单一产能视角失真。</li>
              <li><b>高校与企业案例</b>：高校按跨年代科研证据（90%）和 2021–2025 OpenAlex 综合指标（10%）计分。企业案例按领域编排，部分条目可点击查阅来源。</li>
            </ul>
          </div>

          <div class="outro-card anim-milestone" style="animation-delay:${(0.22 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">02 · 统计边界与阅读说明</div>
            <div class="outro-card-title">客观还原多极世界，仅供参考</div>
            <ul class="outro-list">
              <li><b>苏联历史独立校准（50–91）</b>：针对冷战期俄语期刊与涉密工程低估，补充 24 种苏联科学院旗舰期刊并做加盟国去重切分，独立计入环状图、理论前三与里程碑。</li>
              <li><b>现存国界与地图规范</b>：世界地图仅映射 2026 现存主权国家（已解体政权不叠加现代版图），严守标准国界规范，所有综合份额按现存国界归一化判定格局。</li>
              <li><b>六大格局实算分类</b>：依双轨份额自动判定——美国引领（28）、多极制衡（22）、中国领跑（10）、中美双雄（9）、多极·灯塔（2）与日本领跑（1）。</li>
              <li><b>小国灯塔效应</b>：荷兰（光刻/温室）、瑞士（精密仪器/制药）、丹麦（风电/酶制剂）、以色列（网安/滴灌）、瑞典（通信/矿机）等虽体量有限，却牢控全球咽喉节点。</li>
              <li><b>九大板块视觉编码</b>：数理、算力、半导体、制造、空天、能源、材料化工、生命医学、地球农牧采用「一族一色」全色轮均匀区隔。</li>
            </ul>
          </div>

          <div class="outro-card anim-milestone" style="animation-delay:${(0.32 * animScale).toFixed(2)}s">
            <div class="outro-card-tag">03 · 开源数据、影像与配乐致谢</div>
            <div class="outro-card-title">向开放知识与创作者社区致敬</div>
            <ul class="outro-list">
              <li><b>开放科学、专利与地图</b>：感谢 OpenAlex 开放学术图谱、WIPO PCT 2025/2026 国际专利库、Natural Earth、TopoJSON 与各行业协会公开年度报告。</li>
              <li><b>实拍影像开放许可</b>：全片 ${data.fields.length} 个领域封面影像均采用 Wikimedia Commons、NASA、CERN、ESO 与 Unsplash 开放许可（CC BY / CC BY-SA / Public Domain）及科学可视化渲染，左下角保留完整署名。</li>
              <li><b>八首 Synthwave 无损混音</b>：精选 Timecop1983、R3cover、FM-84、Lazer Boomerang、The Midnight、FrankJavCee、Bloume 与 Aurolab 8 首无重复曲目，-16 LUFS 响度均衡无缝混音。</li>
              <li><b>音画卡点与广播级母版</b>：经 librosa 鼓点重拍检测实现 30fps 帧级切页卡点，1080p 无损 PNG 逐帧合成 H.264 High Profile (CRF 14) 严格 2 秒 Closed GOP，全片 55,148 帧零错帧。</li>
              <li><b>开源技术栈</b>：由 Python 数据管道、D3.js + TopoJSON、Playwright 与 FFmpeg 协同构建，谨以此片致敬人类 75 年科技探索史。</li>
            </ul>
          </div>
        </div>

        <div class="outro-quote-box anim-narrative">
          <div class="outro-quote">「科学拓展人类认知的边界，工程重塑文明前行的尺度。向七十五年来每一位推动世界向前的科学家、工程师与建设者致敬。」</div>
          <div class="outro-cta">感谢观看至最后 · 欢迎在评论区补充你心目中的硬核领域、标杆重镇或数据勘误</div>
        </div>

        ${footerHTML("END OF ATLAS · 《人类文明现代科技的全球版图 (1950–2026)》 · 1920×1080 Broadcast Master")}
      </div>`;
  }

  // ==================== NAVIGATION & HUD ====================
  function goTo(idx) {
    current = (idx + slides.length) % slides.length;
    const s = slides[current];
    if (s.type === "intro") renderIntro();
    else if (s.type === "field") renderField(s.field);
    else if (s.type === "summary") renderSummary();
    else if (s.type === "ranking") renderRanking();
    else renderOutro();
    slideSelect.value = String(current);
    slideCounter.textContent = `${current + 1} / ${slides.length}`;
  }

  btnPrev.addEventListener("click", () => goTo(current - 1));
  btnNext.addEventListener("click", () => goTo(current + 1));
  btnHide.addEventListener("click", () => hud.classList.toggle("hidden"));
  btnPlay.addEventListener("click", () => {
    if (playTimer) {
      clearInterval(playTimer);
      playTimer = null;
      btnPlay.textContent = "▶ 自动播放";
      btnPlay.classList.remove("active");
    } else {
      btnPlay.textContent = "⏸ 暂停 (15s)";
      btnPlay.classList.add("active");
      playTimer = setInterval(() => goTo(current + 1), 15000);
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

  if (params.get("frameclock") === "1") {
    window.__startAtlasCapture = () => goTo(current);
    stage.dataset.captureReady = "true";
  } else {
    goTo(current);
  }
})();
