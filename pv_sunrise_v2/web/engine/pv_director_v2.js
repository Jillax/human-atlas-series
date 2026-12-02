// 100% Pure Code + GLSL + Native Blender 5.2 Grease Pencil PV Director (ZERO AI Images, ZERO Japanese!)
// Inspired by mexicat/pdoom-video + Swiss Graphic Design + Bilibili High-Impact Kinetic PV Direction.
(function (global) {
  const W = 1920;
  const H = 1080;

  function hash(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  }
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }
  function easeOutCubic(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
  function easeOutBack(t) {
    t = clamp(t, 0, 1);
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }
  function easeInOutSine(t) { return -(Math.cos(Math.PI * clamp(t, 0, 1)) - 1) / 2; }

  const BIRDS = Array.from({ length: 13 }, (_, i) => ({
    x0: hash(i * 5 + 1) * 1.15 - 0.08,
    y0: 0.14 + hash(i * 5 + 2) * 0.28,
    vx: 0.018 + hash(i * 7 + 1) * 0.018,
    scale: 0.56 + hash(i * 7 + 2) * 0.72,
    flap: 5.2 + hash(i * 11 + 1) * 3.0,
    ph: hash(i * 13 + 3) * 6.28
  }));

  const RAIN = Array.from({ length: 110 }, (_, i) => ({
    x: hash(i * 13 + 5),
    y: hash(i * 13 + 9),
    len: 20 + hash(i * 17 + 1) * 42,
    spd: 0.58 + hash(i * 19 + 3) * 0.65,
    a: 0.06 + hash(i * 23 + 7) * 0.14
  }));

  // =========================================================================
  // MASTER BEAT-LOCKED TIMELINE (85.00 BPM | Anchor First Kick = 35.33s)
  // 100% Pure English Swiss/Editorial Typography + Live GLSL Worlds + Blender 5.2 GP!
  // =========================================================================
  const SHOTS = [
    // ACT I: PRE-DAWN STILLNESS (0:00 - 0:23.5)
    { t0: 0.00,   t1: 15.00, world: 0, dawn0: 0.00, dawn1: 0.06, mode: "CINEMA_INTRO",   flare: [88, 188, 255],  title: "SUNRISE IN THE CITY", tag: "ACT I // PRE-DAWN",       loc: "HARBOR SKYLINE // 04:32 AM" },
    { t0: 15.00,  t1: 23.50, world: 0, dawn0: 0.06, dawn1: 0.14, mode: "VIEWFINDER_CITY",flare: [160, 140, 255], title: "BEFORE THE LIGHT",    tag: "04:45 AM // STILLNESS",   loc: "OBSERVATION DECK" },

    // ACT II: NATIVE BLENDER 5.2 3D GREASE PENCIL METROPOLIS BUILD (0:23.5 - 0:35.33)
    { t0: 23.50,  t1: 35.33, world: 0, dawn0: 0.14, dawn1: 0.20, mode: "GP_BLUEPRINT",   flare: [105, 225, 255], title: "AWAKENING",           tag: "ACT II // ARCHITECTURE",  loc: "3D GREASE PENCIL // BUILD" },

    // ACT III: IGNITION — FIRST KICK @ 35.33s & SNARE @ 44.51s (0:35.33 - 0:56.47)
    { t0: 35.33,  t1: 44.51, world: 1, dawn0: 0.05, dawn1: 0.22, mode: "HIGHWAY_CHASE",  flare: [255, 80, 195],  title: "IGNITION",            tag: "ACT III // OVERDRIVE",    loc: "EASTBOUND EXPRESSWAY", punch: true, speedLines: true },
    { t0: 44.51,  t1: 50.85, world: 1, dawn0: 0.22, dawn1: 0.34, mode: "LIVE_TRIPTYCH",  flare: [255, 105, 215], title: "PULSE // 85 BPM",     tag: "MULTI-ANGLE // LIVE",     loc: "EXPRESSWAY SPLIT",     punch: true, panels: [0, 1, 3] },
    { t0: 50.85,  t1: 56.47, world: 3, dawn0: 0.35, dawn1: 0.45, mode: "IMPACT_MONTAGE", flare: [255, 130, 185], title: "BREAKING DAWN",       tag: "DROP 01 // INCOMING",     loc: "ACCELERATION",         seq: [1, 3, 2, 0, 1, 2], words: ["INTO", "THE", "NEON", "CITY", "DAWN", "RISE"] },

    // ACT IV: FIRST CHORUS DROP 1 @ 56.47s (0:56.47 - 1:52.94)
    { t0: 56.47,  t1: 72.00, world: 2, dawn0: 0.15, dawn1: 0.52, mode: "KINETIC_HERO",   flare: [255, 152, 168], title: "FIRST HORIZON",       tag: "ACT IV // BAY BRIDGE",    loc: "COASTAL CROSSING // 05:08 AM", punch: true, birds: true, giantBg: "FIRST HORIZON" },
    { t0: 72.00,  t1: 86.12, world: 1, dawn0: 0.38, dawn1: 0.62, mode: "HIGHWAY_HUD",    flare: [255, 172, 115], title: "CHASING THE SUN",     tag: "168 KM/H // EASTBOUND",   loc: "VIADUCT LANE 01",              punch: true, speedLines: true },
    { t0: 86.12,  t1: 100.24,world: 3, dawn0: 0.50, dawn1: 0.65, mode: "OUTRUN_GRAPHIC", flare: [80, 238, 255],  title: "SYNTH HORIZON",       tag: "HYPERGRID // 85 BPM",     loc: "VECTOR SPACE // 05:26 AM",     punch: true },
    { t0: 100.24, t1: 107.29,world: 2, dawn0: 0.52, dawn1: 0.72, mode: "EDITORIAL_SIDE", flare: [255, 195, 135], title: "BAYSIDE LINE",        tag: "MORNING COMMUTE",         loc: "ELEVATED RAIL // 05:32 AM",    birds: true },
    { t0: 107.29, t1: 112.94,world: 2, dawn0: 0.65, dawn1: 0.75, mode: "LIVE_TRIPTYCH",  flare: [255, 185, 130], title: "CITY AWAKES",         tag: "TRIPLE CUT // SYNC",      loc: "HARBOR SECTOR",                punch: true, panels: [2, 1, 4] },

    // ACT V: DREAMY BREAKDOWN INTERLUDE (1:52.94 - 2:32.50 — Kick Drops Out!)
    { t0: 112.94, t1: 132.00,world: 4, dawn0: 0.40, dawn1: 0.68, mode: "BALCONY_INTERLUDE", flare: [255, 196, 168], title: "INTERLUDE",       tag: "ACT V // QUIET MORNING",  loc: "ROOFTOP BALCONY // 05:44 AM" },
    { t0: 132.00, t1: 145.00,world: 4, dawn0: 0.68, dawn1: 0.88, mode: "EDITORIAL_SIDE", flare: [255, 222, 180], title: "ABOVE THE CLOUDS",    tag: "STRATOSPHERE DRIFT",      loc: "CLOUD SEA // 05:53 AM",        birds: true },
    { t0: 145.00, t1: 152.50,world: 2, dawn0: 0.72, dawn1: 0.96, mode: "KINETIC_HERO",   flare: [255, 195, 102], title: "FIRST FIRE",          tag: "PRE-CLIMAX // RISING",    loc: "EASTERN SKYLINE // 05:59 AM",  giantBg: "FIRST FIRE" },

    // ACT VI: FINAL BUILD-UP — NATIVE BLENDER 5.2 GOLDEN 3D SUNRISE CITY BUILD (2:32.50 - 2:38.15)
    { t0: 152.50, t1: 158.15,world: 5, dawn0: 0.90, dawn1: 1.00, mode: "GP_CLIMAX_BUILD",flare: [255, 232, 132], title: "SUNRISE",             tag: "FINAL BUILD // 85 BPM",   loc: "GOLDEN LINEART // 06:02 AM",   words: ["SUN", "RISE", "IN", "THE", "CITY"] },

    // ACT VII: FINAL DROP — EXPLOSIVE GOLDEN SUNRISE WITH VOLUMETRIC GOD RAYS @ 2:38.15! (2:38.15 - 3:16.00)
    { t0: 158.15, t1: 173.68,world: 5, dawn0: 0.95, dawn1: 1.00, mode: "GOLDEN_CLIMAX",  flare: [255, 236, 145], title: "SUNRISE IN THE CITY", tag: "ACT VII // FULL DAYBREAK",loc: "IMAX HORIZON // 06:03 AM",     punch: true, birds: true, giantBg: "SUNRISE IN THE CITY" },
    { t0: 173.68, t1: 183.56,world: 1, dawn0: 0.85, dawn1: 1.00, mode: "HIGHWAY_CHASE",  flare: [255, 225, 130], title: "GOLDEN OVERDRIVE",    tag: "RADIANT RUN // 06:12 AM", loc: "SUNLIT EXPRESSWAY",            punch: true, speedLines: true },
    { t0: 183.56, t1: 190.62,world: 5, dawn0: 1.00, dawn1: 1.00, mode: "LIVE_TRIPTYCH",  flare: [255, 238, 155], title: "RADIANT TRIUMPH",     tag: "GOLDEN TRIPTYCH",         loc: "METROPOLIS // 06:16 AM",       punch: true, panels: [1, 5, 2] },
    { t0: 190.62, t1: 196.26,world: 2, dawn0: 0.92, dawn1: 1.00, mode: "EDITORIAL_SIDE", flare: [255, 240, 178], title: "NEW MORNING",         tag: "CITY IN GOLD",            loc: "BAY HARBOR // 06:20 AM",       birds: true, punch: true },

    // ACT VIII: FULL-CIRCLE RADIANT MORNING SKYLINE EPILOGUE (3:16.26 - 3:31.76)
    { t0: 196.26, t1: 211.77,world: 0, dawn0: 0.92, dawn1: 1.00, mode: "EPILOGUE",       flare: [255, 242, 196], title: "SUNRISE IN THE CITY", tag: "EPILOGUE // 06:24 AM",    loc: "HARBOR SKYLINE // NEW DAY",    birds: true }
  ];

  class PVDirectorV2 {
    constructor(overlayCanvas, glEngine) {
      this.canvas = overlayCanvas;
      this.ctx = overlayCanvas.getContext("2d");
      this.gl = glEngine;
      // Offscreen snapshots for LIVE multi-world triptych!
      this.panelCanvases = [0, 1, 2].map(() => {
        const c = document.createElement("canvas");
        c.width = W; c.height = H;
        return c;
      });
      this.gpBlueprints = new Array(24);
      this.gpGoldenBuild = new Array(24);
      this.gpCar = new Array(8);
      this.gpTraveler = new Array(12);
    }

    async loadAllAssets() {
      const loadImg = (src) => new Promise((resolve, reject) => {
        const im = new Image();
        im.onload = () => resolve(im);
        im.onerror = () => reject(new Error("Missing asset: " + src));
        im.src = src;
      });
      const tasks = [];
      for (let i = 1; i <= 24; i++) {
        const k = i - 1;
        const n2 = String(i).padStart(2, "0");
        tasks.push(loadImg(`../assets/blender_gp/city_blueprint/city_blueprint_${n2}.png`).then(im => { this.gpBlueprints[k] = im; }));
        tasks.push(loadImg(`../assets/blender_gp/sunrise_city_build/sunrise_city_build_${n2}.png`).then(im => { this.gpGoldenBuild[k] = im; }));
      }
      for (let i = 1; i <= 8; i++) {
        const k = i - 1;
        tasks.push(loadImg(`../assets/blender_gp/retro_car/car_${String(i).padStart(2, "0")}.png`).then(im => { this.gpCar[k] = im; }));
      }
      for (let i = 1; i <= 12; i++) {
        const k = i - 1;
        tasks.push(loadImg(`../assets/blender_gp/balcony_traveler/traveler_${String(i).padStart(2, "0")}.png`).then(im => { this.gpTraveler[k] = im; }));
      }
      await Promise.all(tasks);
    }

    getLetterbox(t) {
      if (t < 35.0) return 118;
      if (t < 36.2) return lerp(118, 72, easeOutCubic((t - 35.0) / 1.2));
      if (t < 157.5) return 72;
      if (t < 158.8) return lerp(72, 16, easeOutCubic((t - 157.5) / 1.3)); // IMAX BLAST OPEN!
      if (t < 195.2) return 16;
      if (t < 198.8) return lerp(16, 114, easeInOutSine((t - 195.2) / 3.6));
      return 114;
    }

    formatClock(t, dur) {
      const mTotal = lerp(4 * 60 + 32, 6 * 60 + 24, clamp(t / dur, 0, 1));
      const h = Math.floor(mTotal / 60);
      const m = Math.floor(mTotal % 60);
      const s = Math.floor((mTotal * 60) % 60);
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")} AM`;
    }

    drawVerticalEnglish(text, x, y, fontSize, color, alpha) {
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.translate(x, y);
      ctx.rotate(-Math.PI / 2);
      ctx.fillStyle = color;
      ctx.font = `700 ${fontSize}px "Consolas", "Segoe UI", monospace`;
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(text, 0, 0);
      ctx.restore();
    }

    drawRain(t, alphaMult) {
      const ctx = this.ctx;
      ctx.save();
      ctx.strokeStyle = "rgba(175, 220, 255, 0.25)";
      ctx.lineWidth = 1.4;
      for (let i = 0; i < RAIN.length; i++) {
        const d = RAIN[i];
        const rx = ((d.x + t * 0.04 * d.spd) % 1.1 - 0.05) * W;
        const ry = ((d.y + t * 0.88 * d.spd) % 1.15 - 0.08) * H;
        ctx.globalAlpha = d.a * alphaMult;
        ctx.beginPath();
        ctx.moveTo(rx, ry); ctx.lineTo(rx - d.len * 0.18, ry + d.len);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawBirds(t, dark, opacity) {
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = opacity;
      ctx.strokeStyle = dark ? "rgba(55, 24, 16, 0.78)" : "rgba(35, 24, 52, 0.68)";
      ctx.lineCap = "round";
      for (let i = 0; i < BIRDS.length; i++) {
        const b = BIRDS[i];
        const bx = (((b.x0 + t * b.vx) % 1.24) - 0.12) * W;
        const by = (b.y0 + Math.sin(t * 0.7 + b.ph) * 0.022) * H;
        const wy = Math.sin(t * b.flap + b.ph) * 9 * b.scale;
        const sp = 14 * b.scale;
        ctx.lineWidth = 2.1 * b.scale;
        ctx.beginPath();
        ctx.moveTo(bx - sp, by - wy);
        ctx.quadraticCurveTo(bx - sp * 0.4, by - Math.abs(wy) * 0.35 - 3, bx, by);
        ctx.quadraticCurveTo(bx + sp * 0.4, by - Math.abs(wy) * 0.35 - 3, bx + sp, by - wy);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawSpeedLines(boilIdx, flare, audio) {
      const intensity = clamp((audio.arousal - 0.32) * 1.15 + audio.kick * 0.45, 0, 1);
      if (intensity < 0.08) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      ctx.translate(W / 2, H * 0.47);
      const n = 44;
      for (let i = 0; i < n; i++) {
        const ang = (i / n) * Math.PI * 2 + (hash(i + boilIdx * 7) - 0.5) * 0.03;
        const r0 = 540 + hash(i * 11 + boilIdx * 3) * 260;
        const r1 = 1180;
        ctx.strokeStyle = `rgba(${flare.join(",")}, ${intensity * (0.14 + hash(i * 5 + boilIdx) * 0.25)})`;
        ctx.lineWidth = 1.4 + hash(i * 3 + boilIdx) * 2.4;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        ctx.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1);
        ctx.stroke();
      }
      ctx.restore();
    }

    // Studio Cel-Shaded Flat Fill + Native Blender 5.2 Grease Pencil Boiling Ink Overlay!
    drawCelRetroCarFill(ctx, goldenAmt) {
      // Exact coordinate match with Blender OrthoCar (ortho_scale = 3.5556 => 1 unit = 540px)
      const px = (x) => x * 540;
      const py = (z) => -z * 540;
      const y0 = -0.58;

      // Ground contact shadow
      ctx.fillStyle = "rgba(4, 3, 12, 0.78)";
      ctx.beginPath(); ctx.ellipse(0, py(y0 - 0.13), 360, 26, 0, 0, Math.PI * 2); ctx.fill();

      // Rear tires
      ctx.fillStyle = "#080a12";
      ctx.fillRect(px(-0.56), py(y0 + 0.08), px(0.20), py(y0 - 0.12) - py(y0 + 0.08));
      ctx.fillRect(px( 0.36), py(y0 + 0.08), px(0.20), py(y0 - 0.12) - py(y0 + 0.08));

      // Main metallic cel-shaded lower body
      const bGrad = ctx.createLinearGradient(0, py(y0 + 0.30), 0, py(y0 - 0.04));
      if (goldenAmt > 0.5) {
        bGrad.addColorStop(0, "#4c3244");
        bGrad.addColorStop(0.48, "#261b30");
        bGrad.addColorStop(1, "#120d1a");
      } else {
        bGrad.addColorStop(0, "#323b68");
        bGrad.addColorStop(0.5, "#191e3a");
        bGrad.addColorStop(1, "#0b0d1a");
      }
      ctx.fillStyle = bGrad;
      ctx.beginPath();
      ctx.moveTo(px(-0.62), py(y0 + 0.02)); ctx.lineTo(px(-0.58), py(y0 + 0.24));
      ctx.lineTo(px(-0.42), py(y0 + 0.29)); ctx.lineTo(px( 0.42), py(y0 + 0.29));
      ctx.lineTo(px( 0.58), py(y0 + 0.24)); ctx.lineTo(px( 0.62), py(y0 + 0.02));
      ctx.lineTo(px( 0.52), py(y0 - 0.04)); ctx.lineTo(px(-0.52), py(y0 - 0.04));
      ctx.closePath(); ctx.fill();

      // Upper fastback cabin
      const rGrad = ctx.createLinearGradient(0, py(y0 + 0.48), 0, py(y0 + 0.28));
      rGrad.addColorStop(0, goldenAmt > 0.5 ? "#ffb972" : "#6478b8");
      rGrad.addColorStop(1, goldenAmt > 0.5 ? "#4a2c44" : "#222a4d");
      ctx.fillStyle = rGrad;
      ctx.beginPath();
      ctx.moveTo(px(-0.44), py(y0 + 0.28)); ctx.lineTo(px(-0.32), py(y0 + 0.48));
      ctx.lineTo(px( 0.32), py(y0 + 0.48)); ctx.lineTo(px( 0.44), py(y0 + 0.28));
      ctx.closePath(); ctx.fill();

      // Dark tinted rear louvered glass reflecting sky
      const gGrad = ctx.createLinearGradient(0, py(y0 + 0.45), 0, py(y0 + 0.30));
      gGrad.addColorStop(0, goldenAmt > 0.5 ? "#ff9852" : "#ff4ca6");
      gGrad.addColorStop(0.45, "#161a32");
      gGrad.addColorStop(1, "#090b16");
      ctx.fillStyle = gGrad;
      ctx.beginPath();
      ctx.moveTo(px(-0.36), py(y0 + 0.30)); ctx.lineTo(px(-0.27), py(y0 + 0.45));
      ctx.lineTo(px( 0.27), py(y0 + 0.45)); ctx.lineTo(px( 0.36), py(y0 + 0.30));
      ctx.closePath(); ctx.fill();

      // Glowing incandescent crimson tail-lights + center license plate!
      ctx.save();
      ctx.shadowColor = "#ff184c"; ctx.shadowBlur = 24;
      ctx.fillStyle = "#ff2052";
      ctx.fillRect(px(-0.54), py(y0 + 0.20), px(0.32), py(y0 + 0.13) - py(y0 + 0.20));
      ctx.fillRect(px( 0.22), py(y0 + 0.20), px(0.32), py(y0 + 0.13) - py(y0 + 0.20));
      ctx.fillStyle = "#ff9bb5";
      ctx.fillRect(px(-0.50), py(y0 + 0.18), px(0.24), 8);
      ctx.fillRect(px( 0.26), py(y0 + 0.18), px(0.24), 8);
      ctx.restore();

      // Retro plate "BLOUME 85"
      ctx.fillStyle = "#111526";
      ctx.fillRect(px(-0.12), py(y0 + 0.12), px(0.24), 32);
      ctx.fillStyle = "#ffd98a";
      ctx.font = "700 13px 'Consolas', monospace";
      ctx.textAlign = "center";
      ctx.fillText("BLOUME 85", 0, py(y0 + 0.12) + 21);
    }

    drawBlenderRetroCar(t, idx, audio, goldenAmt) {
      const ctx = this.ctx;
      const carImg = this.gpCar[Math.floor(idx / 3) % 8];
      if (!carImg) return;
      const swayX = Math.sin(t * 0.85) * 32;
      const kickDrop = audio.kick * 8;

      ctx.save();
      // Glowing red neon tail-light speed streaks stretching toward camera!
      ctx.globalCompositeOperation = "screen";
      const trailY = H * 0.72 + kickDrop;
      for (const side of [-1, 1]) {
        const tx0 = W / 2 + swayX + side * 205;
        const tx1 = W / 2 + swayX + side * 410;
        const grad = ctx.createLinearGradient(tx0, trailY, tx1, H + 40);
        grad.addColorStop(0, "rgba(255, 30, 88, 0.88)");
        grad.addColorStop(0.5, "rgba(255, 40, 120, 0.30)");
        grad.addColorStop(1, "rgba(255, 20, 90, 0.0)");
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(tx0 - 42, trailY); ctx.lineTo(tx0 + 42, trailY);
        ctx.lineTo(tx1 + 88, H + 40); ctx.lineTo(tx1 - 88, H + 40);
        ctx.closePath(); ctx.fill();
      }
      const under = ctx.createRadialGradient(W / 2 + swayX, H * 0.82, 20, W / 2 + swayX, H * 0.82, 340);
      under.addColorStop(0, goldenAmt > 0.5 ? "rgba(255, 180, 80, 0.45)" : "rgba(255, 45, 110, 0.42)");
      under.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = under;
      ctx.fillRect(0, H * 0.62, W, H * 0.38);

      // Composite Cel-Shaded Solid Car Body + Native Blender 5.2 Boiling Grease Pencil Ink Contour!
      ctx.globalCompositeOperation = "source-over";
      ctx.translate(W / 2 + swayX, H / 2 + 22 + kickDrop);
      const sc = 0.94 + audio.beat * 0.018;
      ctx.scale(sc, sc);
      this.drawCelRetroCarFill(ctx, goldenAmt);
      ctx.drawImage(carImg, -W / 2, -H / 2, W, H);
      ctx.restore();
    }

    // Native Blender 5.2 3D Grease Pencil Blueprint / Golden Build Sequence!
    drawBlenderGPBuild(shot, t, dt, durShot, audio, barH, isGolden) {
      const ctx = this.ctx;
      const prog = clamp(dt / durShot, 0, 1);
      const seq = isGolden ? this.gpGoldenBuild : this.gpBlueprints;
      const fIdx = Math.min(23, Math.floor(prog * 24));
      const gpImg = seq[fIdx];

      ctx.save();
      // Deep architectural blueprint / golden darkroom canvas
      const bg = ctx.createRadialGradient(W / 2, H / 2, 60, W / 2, H / 2, 1280);
      if (isGolden) {
        bg.addColorStop(0, "#241608");
        bg.addColorStop(1, "#070509");
      } else {
        bg.addColorStop(0, "#0b1a36");
        bg.addColorStop(1, "#030610");
      }
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Swiss technical drafting grid
      ctx.strokeStyle = isGolden ? "rgba(255, 200, 105, 0.08)" : "rgba(95, 200, 255, 0.08)";
      ctx.lineWidth = 1;
      for (let x = 0; x < W; x += 80) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
      for (let y = 0; y < H; y += 80) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
      ctx.strokeStyle = isGolden ? "rgba(255, 215, 120, 0.22)" : "rgba(110, 215, 255, 0.22)";
      ctx.beginPath(); ctx.moveTo(W / 2, barH); ctx.lineTo(W / 2, H - barH); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, H / 2); ctx.lineTo(W, H / 2); ctx.stroke();

      // Native Blender 5.2 3D Orbiting Grease Pencil Strokes (razor-sharp luminous ink!)
      if (gpImg) {
        const sc = 1.0 + audio.beat * 0.016;
        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(sc, sc);
        ctx.globalCompositeOperation = "screen";
        ctx.shadowColor = isGolden ? "rgba(255, 195, 72, 0.92)" : "rgba(80, 210, 255, 0.92)";
        ctx.shadowBlur = 8 + audio.rms * 6;
        ctx.globalAlpha = 0.72;
        ctx.drawImage(gpImg, -W / 2, -H / 2, W, H);
        ctx.shadowBlur = 0;
        ctx.globalAlpha = 0.98;
        ctx.drawImage(gpImg, -W / 2, -H / 2, W, H);
        ctx.restore();
      }

      // Technical Drafting Metadata (pure English!)
      ctx.fillStyle = isGolden ? "rgba(255, 224, 145, 0.88)" : "rgba(150, 225, 255, 0.86)";
      ctx.font = "600 14px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText(`BLENDER 5.2 GREASE PENCIL // 3D CAMERA ORBIT  [${String(fIdx + 1).padStart(2, "0")}/24]`, 52, H - barH - 30);
      ctx.textAlign = "right";
      ctx.fillText(`BUILD PROGRESS: ${Math.round(prog * 100)}%`, W - 52, H - barH - 30);

      if (isGolden && shot.words) {
        const stepDur = durShot / shot.words.length;
        const wi = Math.min(shot.words.length - 1, Math.floor(dt / stepDur));
        const localT = (dt - wi * stepDur) / stepDur;
        const pop = easeOutBack(clamp(localT / 0.25, 0, 1));
        const word = shot.words[wi];

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(0.82 + 0.30 * pop, 0.82 + 0.30 * pop);
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.font = "900 225px 'Arial Black', 'Impact', sans-serif";
        ctx.lineWidth = 4;
        ctx.strokeStyle = "rgba(255, 230, 138, 0.98)";
        ctx.strokeText(word, 0, 0);
        ctx.fillStyle = `rgba(255, 248, 225, ${0.20 + audio.snare * 0.55})`;
        ctx.fillText(word, 0, 0);
        ctx.restore();

        // Final 3 frames before FINAL DROP: crisp monochrome impact flash!
        if (durShot - dt < 0.11) {
          ctx.fillStyle = (Math.floor(t * 30) % 2 === 0) ? "#ffffff" : "#050508";
          ctx.globalAlpha = 0.88;
          ctx.fillRect(0, 0, W, H);
          if (gpImg) {
            ctx.globalCompositeOperation = "difference";
            ctx.globalAlpha = 1.0;
            ctx.drawImage(gpImg, 0, 0, W, H);
          }
        }
      } else {
        this.drawVerticalEnglish("ARCHITECTURAL AWAKENING // 04:48 AM", W - 56, barH + 54, 15, "rgba(165, 228, 255, 0.85)", smoothstep(0.05, 0.25, prog));
        if (durShot - dt < 0.08) {
          ctx.fillStyle = "#ffffff";
          ctx.globalAlpha = 0.85;
          ctx.fillRect(0, 0, W, H);
        }
      }
      ctx.restore();
    }

    // LIVE 3-WORLD DIAGONAL MANGA TRIPTYCH (All 3 slanted panels run LIVE GLSL Shaders!)
    drawLiveTriptych(shot, t, dt, idx, audio, barH) {
      const ctx = this.ctx;
      const beatSec = 60 / 85.0;
      const slant = 122;
      const topY = barH + 20;
      const botY = H - barH - 20;
      const xs = [
        { x0: -80,  x1: 685 },
        { x0: 705,  x1: 1295 },
        { x0: 1315, x1: 2020 }
      ];

      // Render each of the 3 live GLSL worlds into its panel canvas!
      for (let i = 0; i < 3; i++) {
        this.gl.render({
          t: t + i * 1.7,
          world: shot.panels[i],
          dawn: lerp(shot.dawn0, shot.dawn1, 0.5),
          progress: 0.5,
          audio,
          zoomBlur: 0, glitch: 0, impact: 0, blurBg: 0, flash: 0,
          flashCol: [1, 0.85, 0.6], flare: shot.flare, showParticles: true, particleSpeed: 2.2
        });
        const pctx = this.panelCanvases[i].getContext("2d");
        pctx.drawImage(this.gl.canvas, 0, 0, W, H);
      }

      ctx.save();
      ctx.fillStyle = "#060710";
      ctx.fillRect(0, 0, W, H);

      for (let i = 0; i < 3; i++) {
        const delay = i * beatSec * 0.45;
        const pAnim = easeOutBack(clamp((dt - delay) / 0.34, 0, 1));
        if (pAnim <= 0.01) continue;
        const slideY = (1 - pAnim) * (i % 2 === 0 ? -170 : 170);
        const { x0, x1 } = xs[i];

        ctx.save();
        ctx.translate(0, slideY);
        ctx.beginPath();
        ctx.moveTo(x0 + slant, topY);
        ctx.lineTo(x1 + slant, topY);
        ctx.lineTo(x1 - slant, botY);
        ctx.lineTo(x0 - slant, botY);
        ctx.closePath();

        ctx.save();
        ctx.clip();
        ctx.drawImage(this.panelCanvases[i], 0, 0, W, H);
        // Overlay Solid Cel Car + Blender Boiling Ink inside highway panel!
        if (shot.panels[i] === 1) {
          const carImg = this.gpCar[Math.floor(idx / 3) % 8];
          if (carImg) {
            ctx.save();
            ctx.translate((x0 + x1) / 2, H * 0.48);
            ctx.scale(0.84, 0.84);
            this.drawCelRetroCarFill(ctx, lerp(shot.dawn0, shot.dawn1, 0.5));
            ctx.drawImage(carImg, -W / 2, -H / 2, W, H);
            ctx.restore();
          }
        }
        ctx.restore();

        ctx.strokeStyle = i === 1 ? `rgb(${shot.flare.join(",")})` : "rgba(255,255,255,0.94)";
        ctx.lineWidth = i === 1 ? 6 : 4;
        ctx.stroke();

        // Swiss Panel Number Tag
        ctx.fillStyle = "rgba(6,8,18,0.85)";
        ctx.fillRect(x0 + slant + 18, topY + 18, 62, 26);
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 14px 'Consolas', monospace";
        ctx.textAlign = "left";
        ctx.fillText(`CH-0${i + 1}`, x0 + slant + 26, topY + 36);
        ctx.restore();
      }

      // Bold Swiss Title Stamp bottom-left
      const a = easeOutCubic(clamp((dt - 0.12) / 0.35, 0, 1));
      ctx.globalAlpha = a;
      ctx.fillStyle = "rgba(6,8,18,0.72)";
      ctx.fillRect(42, H - barH - 118, 560, 82);
      ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
      ctx.fillRect(42, H - barH - 118, 6, 82);
      ctx.fillStyle = "#ffffff";
      ctx.font = "900 52px 'Arial Black', 'Segoe UI', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(shot.title, 66, H - barH - 64);
      ctx.restore();
    }

    // 35mm Cinema Viewfinder (used for Pre-Dawn Viewfinder & Breakdown Balcony Traveler!)
    drawViewfinder(shot, t, dt, durShot, idx, audio, barH, withTraveler) {
      const ctx = this.ctx;
      const fw = 1240, fh = 696;
      const fx = (W - fw) / 2, fy = (H - fh) / 2;
      const prog = clamp(dt / durShot, 0, 1);

      // Render crisp non-blurred GLSL world into panelCanvases[0] for inside the viewfinder!
      this.gl.render({
        t, world: shot.world,
        dawn: lerp(shot.dawn0, shot.dawn1, prog),
        progress: prog, audio,
        zoomBlur: 0, glitch: 0, impact: 0, blurBg: 0, flash: 0,
        flashCol: [1, 0.85, 0.6], flare: shot.flare, showParticles: true, particleSpeed: 0.7
      });
      this.panelCanvases[0].getContext("2d").drawImage(this.gl.canvas, 0, 0, W, H);

      // Re-render backdrop on main WebGL canvas & dim softly in 2D for instant viewfinder depth!
      ctx.save();
      ctx.filter = "blur(14px) brightness(0.55)";
      ctx.drawImage(this.panelCanvases[0], -20, -20, W + 40, H + 40);
      ctx.filter = "none";
      ctx.restore();

      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.85)";
      ctx.shadowBlur = 55;
      ctx.fillStyle = "#080a14";
      ctx.fillRect(fx - 4, fy - 4, fw + 8, fh + 8);
      ctx.shadowBlur = 0;

      // Crisp inner viewport
      ctx.save();
      ctx.beginPath();
      ctx.rect(fx, fy, fw, fh);
      ctx.clip();
      ctx.drawImage(this.panelCanvases[0], fx, fy, fw, fh);

      // Composite Solid Cel-Shaded Silhouette + Native Blender 5.2 Animated Balcony Traveler Ink inside Viewfinder!
      if (withTraveler) {
        const trIdx = Math.floor(idx / 3) % 12;
        const trImg = this.gpTraveler[trIdx];
        const ph = (trIdx / 12) * Math.PI * 2;
        const px = (x) => fx + fw / 2 + x * (fh / 2);
        const py = (z) => fy + fh / 2 - z * (fh / 2);
        const sway = Math.sin(ph) * 0.025, sway2 = Math.cos(ph) * 0.032;

        ctx.save();
        // Solid backlit silhouette body & head with warm sunrise rim halo
        ctx.shadowColor = "rgba(255, 195, 145, 0.85)";
        ctx.shadowBlur = 18;
        ctx.fillStyle = "#121022";
        const cx = 0.44;
        ctx.beginPath();
        ctx.moveTo(px(cx - 0.16), py(-1.02));
        ctx.lineTo(px(cx - 0.18 + sway * 0.3), py(-0.52));
        ctx.lineTo(px(cx - 0.15), py(-0.22));
        ctx.lineTo(px(cx - 0.05), py(-0.15));
        ctx.lineTo(px(cx + 0.06), py(-0.15));
        ctx.lineTo(px(cx + 0.18), py(-0.22));
        ctx.lineTo(px(cx + 0.23 + sway), py(-0.56));
        ctx.lineTo(px(cx + 0.27 + sway2), py(-1.02));
        ctx.closePath(); ctx.fill();

        ctx.beginPath();
        ctx.ellipse(px(cx + 0.01), py(-0.02), 0.095 * (fh / 2), 0.112 * (fh / 2), 0, 0, Math.PI * 2);
        ctx.fill();
        // Smooth neck connecting head & shoulders
        ctx.fillRect(px(cx - 0.042), py(-0.08), px(cx + 0.055) - px(cx - 0.042), py(-0.17) - py(-0.08));

        // Solid mug silhouette on left balcony table
        ctx.shadowBlur = 8;
        ctx.fillRect(px(-0.88), py(-0.45), px(-0.76) - px(-0.88), py(-0.56) - py(-0.45));
        ctx.restore();

        if (trImg) {
          ctx.drawImage(trImg, fx, fy, fw, fh);
        }
      }
      ctx.restore();

      // Viewfinder corner brackets & center focus reticle
      ctx.strokeStyle = "rgba(255,255,255,0.82)";
      ctx.lineWidth = 2.5;
      const bl = 28;
      for (const [cx, cy, dx, dy] of [[fx, fy, 1, 1], [fx + fw, fy, -1, 1], [fx, fy + fh, 1, -1], [fx + fw, fy + fh, -1, -1]]) {
        ctx.beginPath(); ctx.moveTo(cx + dx * bl, cy); ctx.lineTo(cx, cy); ctx.lineTo(cx, cy + dy * bl); ctx.stroke();
      }
      ctx.fillStyle = "rgba(255,255,255,0.82)";
      ctx.font = "500 14px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText("● REC   35MM ANAMORPHIC   ISO 800   F/1.4", fx + 22, fy + 30);
      ctx.textAlign = "right";
      ctx.fillText(shot.loc, fx + fw - 22, fy + 30);

      // Vertical pure-English editorial rail left of viewfinder
      const aT = smoothstep(0.05, 0.22, prog) * (1 - smoothstep(0.84, 0.98, prog));
      this.drawVerticalEnglish(`${shot.tag}   //   ${shot.title}`, fx - 44, fy + 24, 16, "#ffffff", aT * 0.88);

      ctx.globalAlpha = aT * 0.86;
      ctx.textAlign = "center";
      ctx.font = "300 22px 'Segoe UI Light', sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.fillText(`—   ${shot.title}   —`, W / 2, fy + fh + 44);
      ctx.restore();
    }

    // Outrun 3D Hypergrid + Kinetic Geometric Audio Sculpture & Live Blueprint PiP (1:26 - 1:40)
    drawOutrunGraphic(shot, t, dt, idx, audio, barH) {
      const ctx = this.ctx;
      const gpFrame = this.gpBlueprints[Math.floor((dt * 6) % 24)];
      const beatSec = 60 / 85.0;
      const pulse = 1.0 + audio.beat * 0.06;

      ctx.save();
      // Giant hollow kinetic English watermark
      ctx.font = "900 180px 'Arial Black', sans-serif";
      ctx.strokeStyle = "rgba(90, 238, 255, 0.22)";
      ctx.lineWidth = 3;
      ctx.textAlign = "center";
      ctx.strokeText("SYNTH HORIZON // 85 BPM", W / 2 + Math.sin(t * 0.8) * 50, barH + 170);

      // Center Geometric Audio Ring Sculpture synced to 32-band FFT!
      const cx = W / 2, cy = H * 0.48;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.globalCompositeOperation = "screen";

      // Rotating segmented cyber compass ring
      ctx.rotate(t * 0.25);
      ctx.strokeStyle = "rgba(95, 240, 255, 0.65)";
      ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc(0, 0, 240 * pulse, 0, Math.PI * 1.4); ctx.stroke();
      ctx.strokeStyle = "rgba(255, 65, 175, 0.72)";
      ctx.beginPath(); ctx.arc(0, 0, 265 * pulse, Math.PI * 0.6, Math.PI * 1.85); ctx.stroke();
      ctx.rotate(-t * 0.25);

      // 32-band radial audio rays around the Outrun sun!
      const spec = audio.spec;
      for (let i = 0; i < 32; i++) {
        const ang = (i / 32) * Math.PI * 2 - Math.PI / 2;
        const v = spec[i] / 255;
        const r0 = 195 * pulse;
        const r1 = r0 + 18 + Math.pow(v, 1.25) * 145;
        ctx.strokeStyle = i % 2 === 0 ? `rgba(95, 240, 255, ${0.45 + v * 0.55})` : `rgba(255, 75, 185, ${0.45 + v * 0.55})`;
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        ctx.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1);
        ctx.stroke();
      }
      ctx.restore();

      // Subtle holographic Blender 3D blueprint overlay pulsing on snare hits!
      if (gpFrame) {
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        ctx.globalAlpha = 0.24 + audio.snare * 0.42;
        ctx.drawImage(gpFrame, 0, 0, W, H);
        ctx.restore();
      }

      // Bold Swiss left editorial rail
      this.drawVerticalEnglish("VECTOR SPACE // SYNTH HORIZON", 68, barH + 54, 16, "#ffffff", 0.92);
      ctx.fillStyle = "#ff45a8";
      ctx.fillRect(92, barH + 50, 5, 280);
      ctx.restore();
    }

    drawDigitalSpeedHUD(t, dt, audio, barH) {
      const ctx = this.ctx;
      const speed = Math.round(142 + audio.rms * 36 + audio.kick * 14 + Math.sin(t * 2.2) * 4);
      const a = smoothstep(0.0, 0.45, dt) * 0.90;
      const lx = W - 310, ly = H - barH - 140;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.fillStyle = "rgba(6, 10, 24, 0.64)";
      ctx.fillRect(lx, ly, 248, 96);
      ctx.strokeStyle = "rgba(90, 238, 255, 0.80)";
      ctx.lineWidth = 2;
      ctx.strokeRect(lx, ly, 248, 96);

      ctx.fillStyle = "rgba(95, 240, 255, 0.96)";
      ctx.font = "700 50px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText(`${speed}`, lx + 16, ly + 56);
      ctx.font = "600 14px 'Consolas', monospace";
      ctx.fillStyle = "rgba(255, 185, 125, 0.94)";
      ctx.fillText("KM/H // BOOST", lx + 118, ly + 52);

      for (let i = 0; i < 16; i++) {
        const active = i < Math.round(6 + audio.rms * 10);
        ctx.fillStyle = i > 12 ? "rgba(255, 78, 148, 0.96)" : "rgba(90, 238, 255, 0.90)";
        ctx.globalAlpha = active ? a : a * 0.16;
        ctx.fillRect(lx + 16 + i * 13.4, ly + 72, 9.5, 10);
      }
      ctx.restore();
    }

    drawKineticHeader(shot, dt, durShot, audio, barH) {
      const ctx = this.ctx;
      const pIn = easeOutCubic(clamp(dt / 0.52, 0, 1));
      const pOut = 1 - smoothstep(durShot - 0.65, durShot, dt);
      const a = pIn * pOut;
      if (a <= 0.01) return;

      ctx.save();
      if (shot.giantBg) {
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        ctx.globalAlpha = a * (0.28 + audio.beat * 0.16);
        ctx.font = "900 172px 'Arial Black', 'Impact', sans-serif";
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.lineWidth = 3; ctx.strokeStyle = "#ffffff";
        ctx.strokeText(shot.giantBg, W / 2 + lerp(-55, 55, dt / durShot), H * 0.43);
        ctx.restore();
      }

      const bx = 62, by = H - barH - 118;
      ctx.save();
      ctx.beginPath(); ctx.rect(bx - 10, by - 72, 1120, 134); ctx.clip();
      const slideY = (1 - pIn) * 84;
      ctx.globalAlpha = a;
      ctx.shadowColor = "rgba(0,0,0,0.75)";
      ctx.shadowBlur = 18;
      ctx.fillStyle = "#ffffff";
      ctx.font = "900 62px 'Arial Black', 'Segoe UI', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(shot.title, bx, by + slideY);

      ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
      ctx.fillRect(bx, by + 16 + slideY, 270 * pIn, 5);
      ctx.fillStyle = "rgba(255,255,255,0.88)";
      ctx.font = "600 16px 'Consolas', monospace";
      ctx.fillText(`${shot.tag}   ·   ${shot.loc}`, bx, by + 44 + slideY);
      ctx.restore();

      // Pure English vertical Swiss rail on right edge
      this.drawVerticalEnglish(`${shot.tag}  //  ${shot.title}`, W - 54, barH + 54, 15, "rgba(255,255,255,0.86)", a * 0.85);
      ctx.restore();
    }

    drawEditorialSide(shot, dt, durShot, barH) {
      const ctx = this.ctx;
      const pIn = easeOutCubic(clamp(dt / 0.62, 0, 1));
      const pOut = 1 - smoothstep(durShot - 0.65, durShot, dt);
      const a = pIn * pOut;
      if (a <= 0.01) return;

      ctx.save();
      const rw = 94;
      ctx.fillStyle = `rgba(6, 8, 20, ${a * 0.56})`;
      ctx.fillRect(42, barH + 34, rw, H - barH * 2 - 68);
      ctx.fillStyle = `rgba(${shot.flare.join(",")}, ${a * 0.94})`;
      ctx.fillRect(42, barH + 34, 4, H - barH * 2 - 68);

      this.drawVerticalEnglish(`${shot.title}   //   ${shot.tag}`, 42 + rw / 2, barH + 64, 18, "#ffffff", a * 0.95);
      ctx.restore();
    }

    drawHorizonSpectrum(t, flare, audio, barH) {
      const fadeIn = smoothstep(21, 26, t);
      const fadeOut = 1 - smoothstep(201, 208, t);
      const aM = fadeIn * fadeOut * 0.74;
      if (aM <= 0.01) return;
      const ctx = this.ctx;
      const spec = audio.spec;
      const n = spec.length;
      const cx = W / 2, by = H - barH - 18, halfW = 490, step = halfW / n;

      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const lg = ctx.createLinearGradient(cx - halfW - 50, by, cx + halfW + 50, by);
      lg.addColorStop(0, `rgba(${flare.join(",")},0)`);
      lg.addColorStop(0.5, `rgba(255,252,245,${aM * 0.65})`);
      lg.addColorStop(1, `rgba(${flare.join(",")},0)`);
      ctx.fillStyle = lg;
      ctx.fillRect(cx - halfW - 50, by, (halfW + 50) * 2, 1.5);

      for (let i = 0; i < n; i++) {
        const v = spec[i] / 255;
        const taper = 1 - Math.pow(i / n, 1.45);
        const h = Math.max(2, Math.pow(v, 1.3) * 52 * taper);
        const dx = (i + 0.5) * step;
        ctx.fillStyle = `rgba(${flare.join(",")}, ${aM * (0.28 + v * 0.72) * taper})`;
        ctx.fillRect(cx + dx - 1.5, by - h, 3, h);
        ctx.fillRect(cx - dx - 1.5, by - h, 3, h);
      }
      ctx.restore();
    }

    renderFrame(idx, audioData) {
      const fps = audioData.fps;
      const t = idx / fps;
      const dur = audioData.duration;
      const boilIdx = Math.floor(idx / 3);

      const audio = {
        rms: audioData.rms[idx] / 1000,
        kick: audioData.kick[idx] / 1000,
        snare: audioData.snare[idx] / 1000,
        sub: audioData.sub[idx] / 1000,
        mid: audioData.mid[idx] / 1000,
        high: audioData.high[idx] / 1000,
        onset: audioData.onset[idx] / 1000,
        beat: audioData.beat[idx] / 1000,
        arousal: audioData.arousal[idx] / 1000,
        valence: audioData.valence[idx] / 1000,
        spec: audioData.spec[idx]
      };

      let sIdx = 0;
      for (let i = 0; i < SHOTS.length; i++) {
        if (t >= SHOTS[i].t0 && t < SHOTS[i].t1) { sIdx = i; break; }
        if (i === SHOTS.length - 1) sIdx = i;
      }
      const shot = SHOTS[sIdx];
      const dt = t - shot.t0;
      const durShot = Math.max(0.1, shot.t1 - shot.t0);
      const prog = clamp(dt / durShot, 0, 1);
      const dawn = lerp(shot.dawn0, shot.dawn1, easeInOutSine(prog));
      const barH = this.getLetterbox(t);

      let activeWorld = shot.world;
      let zoomBlur = (shot.punch && dt < 0.36) ? Math.pow(1 - dt / 0.36, 1.8) : 0.0;
      let glitch = (shot.punch && dt < 0.22) ? Math.pow(1 - dt / 0.22, 1.5) * 0.85 : 0.0;
      let impact = 0.0;
      let flash = (shot.punch && dt < 0.52) ? Math.pow(1 - dt / 0.52, 2.2) * (shot.mode === "GOLDEN_CLIMAX" ? 1.0 : 0.58) : 0.0;
      let montageWord = null;

      if (shot.mode === "IMPACT_MONTAGE") {
        const stepIdx = Math.min(shot.seq.length - 1, Math.floor(prog * shot.seq.length));
        const localT = (prog * shot.seq.length) % 1;
        activeWorld = shot.seq[stepIdx];
        zoomBlur = Math.pow(1 - clamp(localT / 0.45, 0, 1), 1.8) * 0.9;
        glitch = localT < 0.25 ? (1 - localT / 0.25) * 0.9 : 0;
        montageWord = shot.words[stepIdx % shot.words.length];
        if (durShot - dt < 0.11) impact = (idx % 2 === 0) ? 2.0 : 1.0;
      }

      const ctx = this.ctx;
      ctx.clearRect(0, 0, W, H);

      const isSelfManaged = (shot.mode === "GP_BLUEPRINT" || shot.mode === "GP_CLIMAX_BUILD" || shot.mode === "LIVE_TRIPTYCH" || shot.mode === "VIEWFINDER_CITY" || shot.mode === "BALCONY_INTERLUDE");

      if (!isSelfManaged) {
        this.gl.render({
          t, world: activeWorld, dawn, progress: prog, audio,
          zoomBlur, glitch, impact, blurBg: 0, flash,
          flashCol: shot.mode === "GOLDEN_CLIMAX" ? [1.0, 0.92, 0.62] : [shot.flare[0]/255, shot.flare[1]/255, shot.flare[2]/255],
          flare: shot.flare,
          showParticles: (shot.mode !== "IMPACT_MONTAGE"),
          particleSpeed: shot.speedLines ? 4.2 : 1.1
        });
      }

      if (shot.mode === "GP_BLUEPRINT") {
        this.drawBlenderGPBuild(shot, t, dt, durShot, audio, barH, false);
      } else if (shot.mode === "GP_CLIMAX_BUILD") {
        this.drawBlenderGPBuild(shot, t, dt, durShot, audio, barH, true);
      } else if (shot.mode === "LIVE_TRIPTYCH") {
        this.drawLiveTriptych(shot, t, dt, idx, audio, barH);
      } else if (shot.mode === "VIEWFINDER_CITY") {
        this.drawViewfinder(shot, t, dt, durShot, idx, audio, barH, false);
      } else if (shot.mode === "BALCONY_INTERLUDE") {
        this.drawViewfinder(shot, t, dt, durShot, idx, audio, barH, true);
      } else if (shot.mode === "OUTRUN_GRAPHIC") {
        this.drawOutrunGraphic(shot, t, dt, idx, audio, barH);
      } else if (shot.mode === "CINEMA_INTRO") {
        this.drawRain(t, 1.0);
        const aIn = smoothstep(3.0, 5.4, t);
        const aOut = 1 - smoothstep(12.2, 14.5, t);
        const a = aIn * aOut;
        if (a > 0.01) {
          ctx.save();
          const sc = ctx.createRadialGradient(W / 2, H / 2, 30, W / 2, H / 2, 580);
          sc.addColorStop(0, `rgba(4, 8, 22, ${a * 0.55})`);
          sc.addColorStop(1, "rgba(4, 8, 22, 0)");
          ctx.fillStyle = sc; ctx.fillRect(0, 0, W, H);

          ctx.globalAlpha = a;
          ctx.textAlign = "center";
          ctx.fillStyle = "rgba(155, 220, 255, 0.94)";
          ctx.font = "600 20px 'Consolas', monospace";
          ctx.fillText("B  L  O  U  M  E   //   DREAM JOURNEY EP", W / 2, H / 2 - 58);

          ctx.fillStyle = "#ffffff";
          ctx.font = "900 84px 'Arial Black', 'Segoe UI', sans-serif";
          ctx.shadowColor = "rgba(60, 150, 255, 0.62)";
          ctx.shadowBlur = 28;
          ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 + 24);

          ctx.shadowBlur = 0;
          ctx.fillStyle = "rgba(255,255,255,0.68)";
          ctx.fillRect(W / 2 - 96, H / 2 + 54, 192, 2);
          ctx.font = "500 16px 'Consolas', monospace";
          ctx.fillText("04:32 AM  →  06:24 AM   ·   85 BPM   ·   CODE + BLENDER 5.2", W / 2, H / 2 + 86);
          ctx.restore();
          this.drawVerticalEnglish("ACT I  //  PRE-DAWN STILLNESS", 62, barH + 54, 15, "rgba(190, 228, 255, 0.85)", a * 0.88);
        }
      } else if (shot.mode === "HIGHWAY_CHASE" || shot.mode === "HIGHWAY_HUD") {
        this.drawSpeedLines(boilIdx, shot.flare, audio);
        this.drawBlenderRetroCar(t, idx, audio, dawn);
        if (shot.mode === "HIGHWAY_HUD") this.drawDigitalSpeedHUD(t, dt, audio, barH);
        this.drawKineticHeader(shot, dt, durShot, audio, barH);
      } else if (shot.mode === "IMPACT_MONTAGE") {
        this.drawSpeedLines(boilIdx, shot.flare, audio);
        if (montageWord && impact < 0.5) {
          ctx.save();
          ctx.textAlign = "center"; ctx.textBaseline = "middle";
          ctx.font = "900 195px 'Arial Black', 'Impact', sans-serif";
          ctx.fillStyle = "rgba(255,255,255,0.94)";
          ctx.shadowColor = `rgb(${shot.flare.join(",")})`;
          ctx.shadowBlur = 32;
          ctx.fillText(montageWord, W / 2, H / 2);
          ctx.restore();
        }
      } else if (shot.mode === "EDITORIAL_SIDE") {
        if (shot.birds) this.drawBirds(t, dawn > 0.7, 0.85);
        this.drawEditorialSide(shot, dt, durShot, barH);
      } else if (shot.mode === "EPILOGUE") {
        this.drawBirds(t, true, 0.84);
        const aC = smoothstep(198.5, 201.5, t) * (1 - smoothstep(207.2, 209.8, t));
        if (aC > 0.01) {
          ctx.save();
          const sc = ctx.createRadialGradient(W / 2, H / 2, 20, W / 2, H / 2, 520);
          sc.addColorStop(0, `rgba(18, 12, 8, ${aC * 0.48})`);
          sc.addColorStop(1, "rgba(18, 12, 8, 0)");
          ctx.fillStyle = sc; ctx.fillRect(0, 0, W, H);

          ctx.globalAlpha = aC;
          ctx.textAlign = "center";
          ctx.fillStyle = "#ffffff";
          ctx.font = "900 62px 'Arial Black', 'Segoe UI', sans-serif";
          ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 - 14);
          ctx.fillStyle = "rgba(255, 238, 212, 0.92)";
          ctx.font = "600 18px 'Consolas', monospace";
          ctx.fillText("BLOUME  ·  DREAM JOURNEY EP", W / 2, H / 2 + 34);
          ctx.font = "400 14px 'Consolas', monospace";
          ctx.fillStyle = "rgba(255, 232, 198, 0.75)";
          ctx.fillText("100% PROCEDURAL GLSL SHADERS + THREE.JS + BLENDER 5.2 GREASE PENCIL", W / 2, H / 2 + 66);
          ctx.restore();
        }
      } else {
        // KINETIC_HERO & GOLDEN_CLIMAX
        if (shot.birds) this.drawBirds(t, shot.mode === "GOLDEN_CLIMAX", 0.88);
        this.drawKineticHeader(shot, dt, durShot, audio, barH);
      }

      // Global Cinema Letterbox + Top Micro-HUD Pills + Horizon Silk Spectrum
      ctx.fillStyle = "#030408";
      ctx.fillRect(0, 0, W, barH);
      ctx.fillRect(0, H - barH, W, barH);
      ctx.fillStyle = "rgba(255,255,255,0.12)";
      ctx.fillRect(0, barH, W, 1);
      ctx.fillRect(0, H - barH - 1, W, 1);

      const hudA = smoothstep(14.0, 16.5, t) * (1 - smoothstep(200, 206, t));
      if (hudA > 0.01) {
        ctx.save();
        ctx.globalAlpha = hudA;
        ctx.fillStyle = "rgba(6, 8, 18, 0.65)";
        ctx.fillRect(22, barH + 14, 152, 28);
        ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
        ctx.beginPath(); ctx.arc(38, barH + 28, 4 + audio.beat * 3.0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.font = "600 16px 'Consolas', monospace";
        ctx.textAlign = "left";
        ctx.fillText(this.formatClock(t, dur), 52, barH + 34);

        const tag = `BLOUME — SUNRISE IN THE CITY  //  ${shot.loc}`;
        ctx.font = "600 13px 'Consolas', monospace";
        const tw = ctx.measureText(tag).width;
        ctx.fillStyle = "rgba(6, 8, 18, 0.65)";
        ctx.fillRect(W - tw - 48, barH + 14, tw + 26, 28);
        ctx.textAlign = "right";
        ctx.fillStyle = "rgba(255,255,255,0.88)";
        ctx.fillText(tag, W - 34, barH + 33);
        ctx.restore();
      }

      this.drawHorizonSpectrum(t, shot.flare, audio, barH);

      // Master Fade-In & Fade-Out
      let blackFade = 0;
      if (t < 2.8) blackFade = 1 - easeInOutSine(t / 2.8);
      else if (t > dur - 3.2) blackFade = easeInOutSine((t - (dur - 3.2)) / 3.2);
      if (blackFade > 0.001) {
        ctx.fillStyle = `rgba(3, 4, 8, ${blackFade})`;
        ctx.fillRect(0, 0, W, H);
      }

      return !(shot.mode === "GP_BLUEPRINT" || shot.mode === "GP_CLIMAX_BUILD" || shot.mode === "LIVE_TRIPTYCH" || shot.mode === "VIEWFINDER_CITY" || shot.mode === "BALCONY_INTERLUDE");
    }
  }

  global.PVDirectorV2 = PVDirectorV2;
})(window);
