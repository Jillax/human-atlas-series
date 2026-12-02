// Bilibili-Grade Anime Music Video Director & Kinetic Typography Engine (1920x1080)
// Combines real Blender 5.2 Grease Pencil rendered lineart/build sequences,
// manga diagonal triptych split-screens, kinetic magazine typography, 80s HUD overlays,
// film viewfinder framing, impact frames, anime speed lines, and beat-locked 85 BPM cuts.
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

  // Pre-build deterministic vector bird flock & rain
  const BIRDS = Array.from({ length: 12 }, (_, i) => ({
    x0: hash(i * 5 + 1) * 1.15 - 0.08,
    y0: 0.16 + hash(i * 5 + 2) * 0.28,
    vx: 0.017 + hash(i * 7 + 1) * 0.018,
    scale: 0.58 + hash(i * 7 + 2) * 0.72,
    flap: 5.2 + hash(i * 11 + 1) * 3.0,
    ph: hash(i * 13 + 3) * 6.28
  }));

  const RAIN = Array.from({ length: 95 }, (_, i) => ({
    x: hash(i * 13 + 5),
    y: hash(i * 13 + 9),
    len: 18 + hash(i * 17 + 1) * 38,
    spd: 0.55 + hash(i * 19 + 3) * 0.65,
    a: 0.05 + hash(i * 23 + 7) * 0.13
  }));

  // =========================================================================
  // MASTER BEAT-LOCKED TIMELINE (85.00 BPM | Anchor First Kick = 35.33s)
  // Every cut aligns strictly to real Kick / Snare / Drop transitions!
  // =========================================================================
  const SHOTS = [
    // ACT I: PRE-DAWN STILLNESS (0:00 - 0:23.5)
    { t0: 0.00,   t1: 14.20, mode: "CINEMA_INTRO",  tex: "scene_01", relight: 0.0, tint: [60, 105, 200], flare: [90, 185, 255],  jp: "黎明前夜",       en: "PRE-DAWN STILLNESS",  loc: "ROOFTOP OVERLOOK // 04:32 AM", cam: { s0: 1.04, s1: 1.13, x0: 0, x1: 0, y0: 0.015, y1: -0.015, rot: -0.004 } },
    { t0: 14.20,  t1: 23.50, mode: "VIEWFINDER",    tex: "scene_02", relight: 0.0, tint: [105, 70, 195], flare: [195, 115, 255], jp: "午前四時四十五分", en: "WAITING FOR DAWN",    loc: "OVERPASS RAMP E // 04:45 AM",  cam: { s0: 1.05, s1: 1.12, x0: -0.015, x1: 0.015, y0: 0, y1: 0, rot: 0.003 } },

    // ACT II: BLENDER 5.2 GREASE PENCIL SKETCH REVEAL (0:23.5 - 0:35.33)
    { t0: 23.50,  t1: 35.33, mode: "GP_SKETCH",     tex: "scene_02", build: "scene_02", relight: 0.0, tint: [110, 75, 210], flare: [120, 225, 255], jp: "輪郭の覚醒", en: "AWAKENING", loc: "GREASE PENCIL // LINEART", cam: { s0: 1.02, s1: 1.10, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 } },

    // ACT III: IGNITION — FIRST KICK @ 35.33s & SNARE @ 44.51s (0:35.33 - 0:56.47)
    { t0: 35.33,  t1: 44.51, mode: "KINETIC_HERO",  tex: "scene_03", relight: 0.0, tint: [170, 58, 190], flare: [255, 88, 195],  jp: "高速疾走",       en: "IGNITION",            loc: "EASTBOUND EXPRESSWAY",         cam: { s0: 1.04, s1: 1.18, x0: 0.015, x1: -0.02, y0: 0.015, y1: -0.01, rot: -0.008 }, punch: true, gpOverlay: 0.28, speedLines: true },
    { t0: 44.51,  t1: 50.85, mode: "MANGA_TRIPTYCH",tex: "scene_03", panels: ["scene_02", "scene_03", "scene_05"], relight: 0.0, tint: [185, 70, 175], flare: [255, 110, 210], jp: "加速する鼓動", en: "PULSE // 85 BPM", loc: "EXPRESSWAY SPLIT", cam: { s0: 1.05, s1: 1.12, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 }, punch: true },
    { t0: 50.85,  t1: 56.47, mode: "IMPACT_MONTAGE",tex: "scene_04", seq: ["scene_01","scene_02","scene_03","scene_05","scene_06","scene_04"], words: ["INTO","THE","NEON","CITY","DAWN","RISE"], relight: 0.0, tint: [220, 85, 150], flare: [255, 130, 185], jp: "突破口", en: "BREAKING THROUGH", loc: "BUILD-UP // DROP 01", cam: { s0: 1.06, s1: 1.18, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 } },

    // ACT IV: FIRST CHORUS DROP 1 @ 56.47s (0:56.47 - 1:52.94)
    { t0: 56.47,  t1: 67.76, mode: "KINETIC_HERO",  tex: "scene_04", relight: 0.0, tint: [225, 95, 140], flare: [255, 150, 175], jp: "最初の地平線",   en: "FIRST HORIZON",       loc: "BAY BRIDGE // 05:08 AM",       cam: { s0: 1.17, s1: 1.04, x0: -0.02, x1: 0.02, y0: -0.012, y1: 0.012, rot: 0.004 }, punch: true, birds: true, giantBgText: "FIRST HORIZON" },
    { t0: 67.76,  t1: 79.06, mode: "COCKPIT_HUD",   tex: "scene_05", relight: 0.0, tint: [230, 120, 125],flare: [255, 165, 115], jp: "光へ向かって",   en: "HEADING EAST",        loc: "COCKPIT POV // 05:16 AM",      cam: { s0: 1.04, s1: 1.16, x0: 0, x1: 0, y0: 0.01, y1: -0.01, rot: 0.004 }, punch: true, speedLines: true },
    { t0: 79.06,  t1: 90.35, mode: "MAGAZINE_SIDE", tex: "scene_06", relight: 0.0, tint: [238, 145, 150],flare: [255, 188, 150], jp: "海岸線・始発",   en: "BAYSIDE LINE",        loc: "ELEVATED RAIL // 05:24 AM",    cam: { s0: 1.09, s1: 1.09, x0: -0.035, x1: 0.035, y0: 0, y1: -0.008, rot: 0 }, birds: true },
    { t0: 90.35,  t1: 101.65,mode: "SYNTH_PIP",     tex: "scene_07", pipSeq: ["scene_03","scene_06","scene_07","scene_05"], relight: 0.0, tint: [240, 115, 165], flare: [80, 235, 255], jp: "電脳都市の朝", en: "SYNTH HORIZON", loc: "CYBERNETIC GRID // 05:30 AM", cam: { s0: 1.06, s1: 1.12, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 }, punch: true },
    { t0: 101.65, t1: 107.29,mode: "KINETIC_HERO",  tex: "scene_07", relight: 0.0, tint: [240, 158, 122],flare: [255, 205, 130], jp: "朝霧とネオン",   en: "MORNING MIST",        loc: "SKYWAY DISTRICT // 05:34 AM",  cam: { s0: 1.14, s1: 1.04, x0: 0.018, x1: -0.018, y0: -0.01, y1: 0.01, rot: -0.004 }, gpOverlay: 0.22 },
    { t0: 107.29, t1: 112.94,mode: "MANGA_TRIPTYCH",tex: "scene_07", panels: ["scene_04", "scene_06", "scene_07"], relight: 0.0, tint: [242, 165, 135], flare: [255, 195, 140], jp: "目覚める街", en: "CITY AWAKES", loc: "TRIPLE CUT // 05:38 AM", cam: { s0: 1.05, s1: 1.12, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 }, punch: true },

    // ACT V: DREAMY BREAKDOWN INTERLUDE (1:52.94 - 2:32.50 — Kick Drops Out!)
    { t0: 112.94, t1: 129.88,mode: "VIEWFINDER",    tex: "scene_08", relight: 0.0, tint: [240, 152, 168],flare: [255, 198, 170], jp: "静寂の朝",       en: "INTERLUDE",           loc: "HIGH-RISE BALCONY // 05:44 AM",cam: { s0: 1.04, s1: 1.12, x0: -0.012, x1: 0.012, y0: 0.008, y1: -0.008, rot: 0.002 } },
    { t0: 129.88, t1: 141.18,mode: "MAGAZINE_SIDE", tex: "scene_09", relight: 0.0, tint: [246, 178, 185],flare: [255, 222, 188], jp: "雲海を越えて",   en: "ABOVE THE CLOUDS",    loc: "STRATOSPHERE // 05:51 AM",     cam: { s0: 1.12, s1: 1.03, x0: 0.022, x1: -0.022, y0: 0.012, y1: -0.014, rot: -0.003 }, birds: true },
    { t0: 141.18, t1: 152.50,mode: "KINETIC_HERO",  tex: "scene_10", relight: 0.0, tint: [255, 148, 92], flare: [255, 190, 95],  jp: "燃える摩天楼",   en: "FIRST FIRE",          loc: "GLASS CANYON // 05:57 AM",     cam: { s0: 1.04, s1: 1.19, x0: 0, x1: 0, y0: 0.028, y1: -0.028, rot: 0.006 }, gpOverlay: 0.34 },

    // ACT VI: FINAL BUILD-UP — BLENDER 5.2 GOLDEN GREASE PENCIL BUILD + RAPID IMPACT! (2:32.50 - 2:38.15)
    { t0: 152.50, t1: 158.15,mode: "GP_CLIMAX_BUILD",tex: "scene_11", build: "scene_11", words: ["SUN","RISE","IN","THE","CITY"], relight: 0.0, tint: [255, 188, 90], flare: [255, 232, 140], jp: "黄金の夜明け", en: "SUNRISE", loc: "FINAL BUILD // 06:02 AM", cam: { s0: 1.03, s1: 1.16, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 } },

    // ACT VII: FINAL DROP — EXPLOSIVE GOLDEN SUNRISE @ 2:38.15! (2:38.15 - 3:16.00)
    { t0: 158.15, t1: 172.26,mode: "GOLDEN_CLIMAX", tex: "scene_11", relight: 0.0, tint: [255, 200, 105],flare: [255, 235, 148], jp: "都市の夜明け",   en: "SUNRISE IN THE CITY", loc: "IMAX CLIMAX // 06:03 AM",      cam: { s0: 1.20, s1: 1.03, x0: 0, x1: 0, y0: -0.012, y1: 0.012, rot: 0 }, punch: true, birds: true, giantBgText: "SUNRISE IN THE CITY" },
    { t0: 172.26, t1: 179.32,mode: "KINETIC_HERO",  tex: "scene_03", relight: 0.84,tint: [255, 206, 118],flare: [255, 236, 155], jp: "黄金のハイウェイ",en: "GOLDEN OVERDRIVE",    loc: "GOLDEN HIGHWAY // 06:10 AM",   cam: { s0: 1.18, s1: 1.04, x0: -0.025, x1: 0.025, y0: -0.014, y1: 0.014, rot: 0.006 }, punch: true, speedLines: true, gpOverlay: 0.25 },
    { t0: 179.32, t1: 186.38,mode: "MANGA_TRIPTYCH",tex: "scene_11", panels: ["scene_03", "scene_11", "scene_05"], relight: 0.78, tint: [255, 210, 128], flare: [255, 238, 165], jp: "光速の朝", en: "RADIANT TRIUMPH", loc: "GOLDEN TRIPTYCH // 06:14 AM", cam: { s0: 1.06, s1: 1.14, x0: 0, x1: 0, y0: 0, y1: 0, rot: 0 }, punch: true },
    { t0: 186.38, t1: 196.00,mode: "MAGAZINE_SIDE", tex: "scene_06", relight: 0.72,tint: [250, 218, 152],flare: [255, 242, 182], jp: "目覚めた世界",   en: "NEW MORNING",         loc: "AWAKENED METROPOLIS // 06:18 AM", cam: { s0: 1.15, s1: 1.04, x0: 0.03, x1: -0.03, y0: -0.01, y1: 0.01, rot: -0.003 }, birds: true, punch: true },

    // ACT VIII: FULL-CIRCLE GOLDEN ROOFTOP EPILOGUE (3:16.00 - 3:31.76)
    { t0: 196.00, t1: 211.77,mode: "EPILOGUE",      tex: "scene_01", relight: 0.90,tint: [246, 218, 168],flare: [255, 242, 198], jp: "新しい一日",     en: "SUNRISE IN THE CITY", loc: "ROOFTOP OVERLOOK // 06:24 AM", cam: { s0: 1.14, s1: 1.03, x0: 0.012, x1: -0.012, y0: -0.015, y1: 0.015, rot: 0.002 }, birds: true }
  ];

  class BiliPVDirector {
    constructor(overlayCanvas, webglEngine) {
      this.canvas = overlayCanvas;
      this.ctx = overlayCanvas.getContext("2d");
      this.gl = webglEngine;
      this.sceneImgs = {};
      this.gpLineart = {};  // Real Blender 5.2 Grease Pencil 2-frame boiling PNGs
      this.gpBuilds = {};   // Real Blender 5.2 GREASE_PENCIL_BUILD 18-frame PNG sequences
    }

    async loadAllAssets() {
      const loadImg = (src) => new Promise((resolve, reject) => {
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => reject(new Error("Failed to load " + src));
        img.src = src;
      });

      const sceneNames = Array.from({ length: 11 }, (_, i) => `scene_${String(i + 1).padStart(2, "0")}`);
      await this.gl.loadTextures(sceneNames);

      // Load 2D image copies (for manga split-screen panels & viewfinder) + Blender 5.2 GP lineart
      const tasks = [];
      for (const name of sceneNames) {
        tasks.push(loadImg(`../assets/scenes/${name}.jpg`).then(im => { this.sceneImgs[name] = im; }));
        this.gpLineart[name] = [null, null];
        tasks.push(loadImg(`../assets/gp_lineart/gp_${name}_b1.png`).then(im => { this.gpLineart[name][0] = im; }));
        tasks.push(loadImg(`../assets/gp_lineart/gp_${name}_b2.png`).then(im => { this.gpLineart[name][1] = im; }));
      }
      // Load real Blender 5.2 GREASE_PENCIL_BUILD sequences (18 frames each)
      for (const bName of ["scene_02", "scene_03", "scene_11"]) {
        this.gpBuilds[bName] = new Array(18);
        for (let k = 1; k <= 18; k++) {
          const idx = k - 1;
          tasks.push(loadImg(`../assets/gp_build/${bName}_build_${String(k).padStart(2, "0")}.png`).then(im => {
            this.gpBuilds[bName][idx] = im;
          }));
        }
      }
      await Promise.all(tasks);
    }

    getLetterbox(t) {
      if (t < 35.0) return 118;
      if (t < 36.2) return lerp(118, 74, easeOutCubic((t - 35.0) / 1.2));
      if (t < 157.5) return 74;
      if (t < 158.8) return lerp(74, 18, easeOutCubic((t - 157.5) / 1.3)); // IMAX BLAST OPEN ON FINAL DROP!
      if (t < 195.0) return 18;
      if (t < 198.5) return lerp(18, 114, easeInOutSine((t - 195.0) / 3.5));
      return 114;
    }

    formatClock(t, dur) {
      const mTotal = lerp(4 * 60 + 32, 6 * 60 + 24, clamp(t / dur, 0, 1));
      const h = Math.floor(mTotal / 60);
      const m = Math.floor(mTotal % 60);
      const s = Math.floor((mTotal * 60) % 60);
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")} AM`;
    }

    drawVerticalJP(text, x, y, fontSize, color, alpha, letterGap = 1.18) {
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.fillStyle = color;
      ctx.font = `600 ${fontSize}px "Yu Gothic", "Meiryo", "Microsoft YaHei", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      for (let i = 0; i < text.length; i++) {
        ctx.fillText(text[i], x, y + i * fontSize * letterGap);
      }
      ctx.restore();
    }

    // Draw image cover-fitted inside current clip region with subtle motion
    drawCoverClipped(img, rx, ry, rw, rh, scale, panX, panY, goldenAmt = 0) {
      const ctx = this.ctx;
      const ia = img.naturalWidth / img.naturalHeight;
      const ra = rw / rh;
      let dw, dh;
      if (ia > ra) { dh = rh * scale; dw = dh * ia; }
      else { dw = rw * scale; dh = dw / ia; }
      const cx = rx + rw / 2 + panX;
      const cy = ry + rh / 2 + panY;
      ctx.drawImage(img, cx - dw / 2, cy - dh / 2, dw, dh);
      if (goldenAmt > 0.05) {
        ctx.save();
        ctx.globalCompositeOperation = "soft-light";
        ctx.fillStyle = `rgba(255, 190, 90, ${goldenAmt * 0.72})`;
        ctx.fillRect(rx, ry, rw, rh);
        ctx.globalCompositeOperation = "screen";
        ctx.fillStyle = `rgba(255, 175, 80, ${goldenAmt * 0.25})`;
        ctx.fillRect(rx, ry, rw, rh);
        ctx.restore();
      }
    }

    // Draw real Blender 5.2 Grease Pencil lineart overlay (2-frame authentic boiling line!)
    drawBlenderGP(texName, boilIdx, alpha, scale, panX, panY, tintColor = null) {
      const pair = this.gpLineart[texName];
      if (!pair) return;
      const gpImg = pair[boilIdx % 2];
      if (!gpImg || alpha <= 0.01) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      ctx.globalAlpha = alpha;
      ctx.translate(W / 2 + panX * W, H / 2 + panY * H);
      ctx.scale(scale, scale);
      ctx.drawImage(gpImg, -W / 2, -H / 2, W, H);
      if (tintColor) {
        ctx.globalAlpha = alpha * 0.45;
        ctx.shadowColor = tintColor;
        ctx.shadowBlur = 14;
        ctx.drawImage(gpImg, -W / 2, -H / 2, W, H);
      }
      ctx.restore();
    }

    // Draw Bilibili-style Diagonal Manga Triptych (3 slanted panels popping in on Beats 1, 2, 3!)
    drawMangaTriptych(shot, t, dt, audio, boilIdx, barH) {
      const ctx = this.ctx;
      const beatSec = 60 / 85.0; // 0.7059s
      const slant = 125;
      const pad = 16;
      const topY = barH + 22;
      const botY = H - barH - 22;
      const pH = botY - topY;

      // 3 diagonal polygon panels spanning screen
      const xs = [
        { x0: -80,  x1: 685 },
        { x0: 705,  x1: 1295 },
        { x0: 1315, x1: 2020 }
      ];

      // Dark graphic backdrop with diagonal stripes
      ctx.save();
      ctx.fillStyle = "#080914";
      ctx.fillRect(0, 0, W, H);

      for (let i = 0; i < 3; i++) {
        // Staggered beat pop-in (panel 0 at beat 0, panel 1 at beat 1, panel 2 at beat 2)
        const delay = i * beatSec * 0.5;
        const pAnim = easeOutBack(clamp((dt - delay) / 0.34, 0, 1));
        if (pAnim <= 0.01) continue;

        const slideY = (1 - pAnim) * (i % 2 === 0 ? -180 : 180);
        const { x0, x1 } = xs[i];
        const scName = shot.panels[i];
        const img = this.sceneImgs[scName];
        const gpImg = this.gpLineart[scName] ? this.gpLineart[scName][boilIdx % 2] : null;

        ctx.save();
        ctx.translate(0, slideY);
        ctx.beginPath();
        ctx.moveTo(x0 + slant, topY);
        ctx.lineTo(x1 + slant, topY);
        ctx.lineTo(x1 - slant, botY);
        ctx.lineTo(x0 - slant, botY);
        ctx.closePath();

        // Clip and render panel artwork with live zoom + beat bounce
        ctx.save();
        ctx.clip();
        const panAmt = (i - 1) * 18 + Math.sin(t * 1.4 + i * 2) * 14;
        const zoom = 1.12 + audio.beat * 0.035 + (dt * 0.018);
        this.drawCoverClipped(img, x0 - slant, topY, (x1 - x0) + slant * 2, pH, zoom, panAmt, 0, shot.relight || 0);

        // Real Blender 5.2 Grease Pencil glowing cel-outline overlay inside each manga panel!
        if (gpImg) {
          ctx.globalCompositeOperation = "screen";
          ctx.globalAlpha = 0.28 + audio.snare * 0.32;
          this.drawCoverClipped(gpImg, x0 - slant, topY, (x1 - x0) + slant * 2, pH, zoom, panAmt, 0, 0);
        }
        ctx.restore();

        // Crisp high-fashion manga panel white/neon border
        ctx.strokeStyle = i === 1 ? `rgb(${shot.flare.join(",")})` : "rgba(255,255,255,0.92)";
        ctx.lineWidth = i === 1 ? 6 : 4;
        ctx.stroke();

        // Small manga panel index badge (01 / 02 / 03)
        ctx.fillStyle = "rgba(8,10,20,0.82)";
        ctx.fillRect(x0 + slant + 18, topY + 18, 54, 28);
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 15px 'Consolas', monospace";
        ctx.textAlign = "left";
        ctx.fillText(`0${i + 1}`, x0 + slant + 30, topY + 37);

        ctx.restore();
      }

      // Magazine Kinetic Corner Stamp
      const stampA = easeOutCubic(clamp((dt - 0.15) / 0.35, 0, 1));
      ctx.globalAlpha = stampA;
      ctx.fillStyle = "#ffffff";
      ctx.shadowColor = "rgba(0,0,0,0.85)";
      ctx.shadowBlur = 18;
      ctx.font = "900 56px 'Arial Black', 'Segoe UI', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(shot.en, 56, H - barH - 58);

      ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
      ctx.fillRect(56, H - barH - 46, 220, 4);
      ctx.restore();
    }

    // Draw Real Blender 5.2 GREASE_PENCIL_BUILD Progressive Hand-Drawn Sketch Reveal!
    drawBlenderSketchMode(shot, t, dt, durShot, audio, boilIdx, barH, isClimax) {
      const ctx = this.ctx;
      const prog = clamp(dt / durShot, 0, 1);
      const seq = this.gpBuilds[shot.build];
      const frameIdx = Math.min(17, Math.floor(prog * 18));
      const gpFrame = seq ? seq[frameIdx] : null;
      const baseImg = this.sceneImgs[shot.tex];

      ctx.save();
      // Deep anime blueprint / sakuga genga paper backdrop
      const bgGrad = ctx.createRadialGradient(W / 2, H / 2, 80, W / 2, H / 2, 1250);
      if (isClimax) {
        bgGrad.addColorStop(0, "#1c1208");
        bgGrad.addColorStop(1, "#07050a");
      } else {
        bgGrad.addColorStop(0, "#0d162c");
        bgGrad.addColorStop(1, "#040610");
      }
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, W, H);

      // Subtle animated anime production grid (Genga layout sheet lines!)
      ctx.strokeStyle = isClimax ? "rgba(255, 200, 110, 0.08)" : "rgba(110, 190, 255, 0.08)";
      ctx.lineWidth = 1;
      for (let x = 0; x < W; x += 96) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
      }
      for (let y = 0; y < H; y += 96) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
      }
      // Center crosshairs
      ctx.strokeStyle = isClimax ? "rgba(255, 210, 120, 0.22)" : "rgba(120, 210, 255, 0.22)";
      ctx.beginPath(); ctx.moveTo(W / 2, barH); ctx.lineTo(W / 2, H - barH); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, H / 2); ctx.lineTo(W, H / 2); ctx.stroke();

      // Ghostly emerging color wash underneath as progress approaches 100%
      const ghostAlpha = isClimax ? smoothstep(0.55, 0.96, prog) * 0.42 : smoothstep(0.62, 0.98, prog) * 0.35;
      if (ghostAlpha > 0.01 && baseImg) {
        ctx.save();
        ctx.globalAlpha = ghostAlpha;
        const sc = lerp(1.02, 1.11, prog);
        this.drawCoverClipped(baseImg, 0, 0, W, H, sc, 0, 0, 0);
        ctx.restore();
      }

      // REAL BLENDER 5.2 GREASE PENCIL BUILD LAYER (razor-sharp glowing luminous ink strokes!)
      if (gpFrame) {
        const sc = lerp(1.02, 1.11, prog) + audio.beat * 0.014;
        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(sc, sc);
        // Pass 1: subtle luminous halo
        ctx.globalCompositeOperation = "screen";
        ctx.shadowColor = isClimax ? "rgba(255, 195, 75, 0.95)" : "rgba(85, 210, 255, 0.95)";
        ctx.shadowBlur = 7 + audio.rms * 6;
        ctx.globalAlpha = 0.72;
        ctx.drawImage(gpFrame, -W / 2, -H / 2, W, H);
        // Pass 2: razor-sharp crisp hand-drawn ink strokes on top!
        ctx.shadowBlur = 0;
        ctx.globalAlpha = 0.98;
        ctx.drawImage(gpFrame, -W / 2, -H / 2, W, H);
        ctx.restore();
      }

      // Animation sheet corner markers (Bilibili sakuga PV signature!)
      ctx.fillStyle = isClimax ? "rgba(255, 220, 140, 0.85)" : "rgba(160, 225, 255, 0.82)";
      ctx.font = "600 15px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText(`GENGA // BLENDER 5.2 GREASE PENCIL  [${String(frameIdx + 1).padStart(2, "0")}/18]`, 54, H - barH - 34);
      ctx.textAlign = "right";
      ctx.fillText(`STROKES: ${Math.round(prog * 540)} / 540`, W - 54, H - barH - 34);

      // During final build-up (2:32.5 - 2:38.15), slam giant beat-synced words across the sketch!
      if (isClimax && shot.words) {
        const stepDur = durShot / shot.words.length;
        const wi = Math.min(shot.words.length - 1, Math.floor(dt / stepDur));
        const localT = (dt - wi * stepDur) / stepDur;
        const pop = easeOutBack(clamp(localT / 0.25, 0, 1));
        const word = shot.words[wi];

        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(0.8 + 0.32 * pop, 0.8 + 0.32 * pop);
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.font = "900 220px 'Arial Black', 'Impact', sans-serif";
        ctx.lineWidth = 4;
        ctx.strokeStyle = "rgba(255, 225, 130, 0.95)";
        ctx.strokeText(word, 0, 0);
        ctx.fillStyle = `rgba(255, 248, 225, ${0.22 + audio.snare * 0.55})`;
        ctx.fillText(word, 0, 0);
        ctx.restore();

        // Last 3 frames before Final Drop: stark white/black Sakuga Impact Flash!
        if (durShot - dt < 0.11) {
          ctx.fillStyle = (Math.floor(t * 30) % 2 === 0) ? "#ffffff" : "#050508";
          ctx.globalAlpha = 0.88;
          ctx.fillRect(0, 0, W, H);
          if (gpFrame) {
            ctx.globalCompositeOperation = "difference";
            ctx.globalAlpha = 1.0;
            ctx.drawImage(gpFrame, 0, 0, W, H);
          }
        }
      } else {
        // Intro sketch subtle vertical JP title + progress bar
        this.drawVerticalJP(shot.jp, W - 92, barH + 110, 34, "rgba(180, 230, 255, 0.88)", smoothstep(0.05, 0.2, prog));
        // Last 2 frames before First Kick @ 35.33s: crisp impact flash!
        if (durShot - dt < 0.08) {
          ctx.fillStyle = "#ffffff";
          ctx.globalAlpha = 0.82;
          ctx.fillRect(0, 0, W, H);
        }
      }
      ctx.restore();
    }

    // Draw 35mm Cinema Viewfinder Frame (Intimate Breakdown & Pre-Dawn Focus)
    drawViewfinder(shot, t, dt, durShot, audio, boilIdx, barH) {
      const ctx = this.ctx;
      const img = this.sceneImgs[shot.tex];
      const fw = 1220, fh = 686;
      const fx = (W - fw) / 2;
      const fy = (H - fh) / 2;
      const prog = clamp(dt / durShot, 0, 1);

      ctx.save();
      // Soft drop shadow behind crisp inner cinema frame
      ctx.shadowColor = "rgba(0,0,0,0.82)";
      ctx.shadowBlur = 55;
      ctx.fillStyle = "#080a14";
      ctx.fillRect(fx - 4, fy - 4, fw + 8, fh + 8);
      ctx.shadowBlur = 0;

      // Crisp inner frame artwork
      ctx.save();
      ctx.beginPath();
      ctx.rect(fx, fy, fw, fh);
      ctx.clip();
      const sc = lerp(1.04, 1.13, easeInOutSine(prog)) + audio.beat * 0.008;
      this.drawCoverClipped(img, fx, fy, fw, fh, sc, Math.sin(t * 0.5) * 10, 0, shot.relight || 0);
      ctx.restore();

      // Viewfinder corner brackets & center focus reticle
      ctx.strokeStyle = "rgba(255,255,255,0.78)";
      ctx.lineWidth = 2.5;
      const bLen = 28;
      const corners = [[fx, fy, 1, 1], [fx + fw, fy, -1, 1], [fx, fy + fh, 1, -1], [fx + fw, fy + fh, -1, -1]];
      for (const [cx, cy, dx, dy] of corners) {
        ctx.beginPath();
        ctx.moveTo(cx + dx * bLen, cy); ctx.lineTo(cx, cy); ctx.lineTo(cx, cy + dy * bLen);
        ctx.stroke();
      }
      // Subtle center focus cross
      ctx.strokeStyle = "rgba(255,255,255,0.28)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(W / 2 - 18, H / 2); ctx.lineTo(W / 2 + 18, H / 2);
      ctx.moveTo(W / 2, H / 2 - 18); ctx.lineTo(W / 2, H / 2 + 18);
      ctx.stroke();

      // Camera metadata bar inside viewfinder
      ctx.fillStyle = "rgba(255,255,255,0.78)";
      ctx.font = "500 14px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText("● REC   35MM ANAMORPHIC   ISO 800   F/1.4", fx + 22, fy + 30);
      ctx.textAlign = "right";
      ctx.fillText(shot.loc, fx + fw - 22, fy + 30);

      // Vertical poetic JP calligraphy flanking left side of viewfinder
      const aText = smoothstep(0.05, 0.22, prog) * (1 - smoothstep(0.84, 0.98, prog));
      this.drawVerticalJP(shot.jp, fx - 82, fy + 85, 38, "#ffffff", aText * 0.92);

      // Bottom subtle English chapter subtitle
      ctx.globalAlpha = aText * 0.85;
      ctx.textAlign = "center";
      ctx.font = "300 22px 'Segoe UI Light', sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.fillText(`—   ${shot.en}   —`, W / 2, fy + fh + 46);
      ctx.restore();
    }

    // Draw 80s Retro-Futuristic Cockpit Transparent HUD (Scene 05)
    drawCockpitHUD(t, dt, audio, barH) {
      const ctx = this.ctx;
      const speed = Math.round(136 + audio.rms * 38 + audio.kick * 14 + Math.sin(t * 2.1) * 4);
      const a = smoothstep(0.0, 0.45, dt) * 0.85;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.globalCompositeOperation = "screen";

      // Right-hand digital retro speedometer widget (cleanly separated from left title block!)
      const lx = W - 305, ly = H - barH - 142;
      ctx.fillStyle = "rgba(6, 10, 24, 0.58)";
      ctx.fillRect(lx, ly, 242, 94);
      ctx.strokeStyle = "rgba(90, 235, 255, 0.72)";
      ctx.lineWidth = 2;
      ctx.strokeRect(lx, ly, 242, 94);
      ctx.fillStyle = "rgba(90, 235, 255, 0.95)";
      ctx.font = "700 50px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText(`${speed}`, lx + 16, ly + 56);
      ctx.font = "600 14px 'Consolas', monospace";
      ctx.fillStyle = "rgba(255, 175, 120, 0.92)";
      ctx.fillText("KM/H // BOOST", lx + 116, ly + 52);

      // RPM bar segments synced to audio.spec
      for (let i = 0; i < 16; i++) {
        const active = i < Math.round(6 + audio.rms * 10);
        ctx.fillStyle = i > 12 ? "rgba(255, 80, 145, 0.95)" : "rgba(90, 235, 255, 0.88)";
        ctx.globalAlpha = active ? a : a * 0.16;
        ctx.fillRect(lx + 16 + i * 13.0, ly + 71, 9.5, 10);
      }

      // Center subtle horizon pitch ladder
      ctx.globalAlpha = a * 0.45;
      ctx.strokeStyle = "rgba(255, 195, 145, 0.8)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(W / 2 - 140, H / 2); ctx.lineTo(W / 2 - 55, H / 2);
      ctx.moveTo(W / 2 + 55, H / 2); ctx.lineTo(W / 2 + 140, H / 2);
      ctx.stroke();
      ctx.restore();
    }

    // Draw GLSL 3D Synthwave Grid + Floating Slanted Anime Picture-in-Picture (Mode SYNTH_PIP)
    drawSynthPiP(shot, t, dt, durShot, audio, boilIdx, barH) {
      const ctx = this.ctx;
      const beatSec = 60 / 85.0;
      const seqIdx = Math.floor(dt / (beatSec * 4)) % shot.pipSeq.length;
      const localDt = dt % (beatSec * 4);
      const pop = easeOutBack(clamp(localDt / 0.30, 0, 1));
      const scName = shot.pipSeq[seqIdx];
      const img = this.sceneImgs[scName];
      const gp = this.gpLineart[scName] ? this.gpLineart[scName][boilIdx % 2] : null;

      // Floating slanted anime card centered slightly right, letting 3D neon sun & grid shine around it!
      const cw = 1040, ch = 560;
      const cx = W / 2 + 70, cy = H / 2 + 8;
      const slant = 64;

      ctx.save();
      // Giant hollow kinetic watermark behind the card
      ctx.font = "900 185px 'Arial Black', sans-serif";
      ctx.strokeStyle = "rgba(90, 235, 255, 0.24)";
      ctx.lineWidth = 3;
      ctx.textAlign = "center";
      ctx.strokeText("SYNTHWAVE // 85 BPM", W / 2 + Math.sin(t * 0.9) * 45, barH + 175);

      // Slanted card with spring pop-in
      ctx.translate(cx, cy);
      ctx.scale(0.88 + 0.12 * pop + audio.beat * 0.025, 0.88 + 0.12 * pop + audio.beat * 0.025);
      ctx.beginPath();
      ctx.moveTo(-cw / 2 + slant, -ch / 2);
      ctx.lineTo( cw / 2 + slant, -ch / 2);
      ctx.lineTo( cw / 2 - slant,  ch / 2);
      ctx.lineTo(-cw / 2 - slant,  ch / 2);
      ctx.closePath();

      ctx.save();
      ctx.shadowColor = "rgba(255, 65, 175, 0.72)";
      ctx.shadowBlur = 45;
      ctx.fillStyle = "#080614";
      ctx.fill();
      ctx.restore();

      ctx.save();
      ctx.clip();
      this.drawCoverClipped(img, -cw / 2 - slant, -ch / 2, cw + slant * 2, ch, 1.08 + localDt * 0.02, 0, 0, 0);
      if (gp) {
        ctx.globalCompositeOperation = "screen";
        ctx.globalAlpha = 0.30 + audio.snare * 0.35;
        this.drawCoverClipped(gp, -cw / 2 - slant, -ch / 2, cw + slant * 2, ch, 1.08 + localDt * 0.02, 0, 0, 0);
      }
      ctx.restore();

      // Double neon border
      ctx.strokeStyle = "#62f4ff";
      ctx.lineWidth = 5;
      ctx.stroke();
      ctx.restore();

      // Left magazine column title
      this.drawVerticalJP(shot.jp, 128, barH + 120, 44, "#ffffff", 0.95);
      ctx.save();
      ctx.fillStyle = "#ff45a8";
      ctx.fillRect(168, barH + 96, 6, 260);
      ctx.fillStyle = "rgba(255,255,255,0.88)";
      ctx.font = "800 32px 'Arial Black', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(`CUT 0${seqIdx + 1}`, 78, H - barH - 72);
      ctx.restore();
    }

    // Draw Magazine Kinetic Typography Overlay (YOASOBI / Bilibili PV Style)
    drawKineticHeader(shot, dt, durShot, audio, barH) {
      const ctx = this.ctx;
      const pIn = easeOutCubic(clamp(dt / 0.55, 0, 1));
      const pOut = 1 - smoothstep(durShot - 0.7, durShot, dt);
      const a = pIn * pOut;
      if (a <= 0.01) return;

      ctx.save();
      // Optional Giant Hollow Watermark sweeping across the sky!
      if (shot.giantBgText) {
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        ctx.globalAlpha = a * (0.28 + audio.beat * 0.16);
        ctx.font = "900 175px 'Arial Black', 'Impact', sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.lineWidth = 3;
        ctx.strokeStyle = "#ffffff";
        const driftX = lerp(-60, 60, dt / durShot);
        ctx.strokeText(shot.giantBgText, W / 2 + driftX, H * 0.44);
        ctx.restore();
      }

      // Clipped kinetic slide-in lower-left title block
      const bx = 64, by = H - barH - 120;
      ctx.save();
      ctx.beginPath();
      ctx.rect(bx - 10, by - 70, 1100, 130);
      ctx.clip();

      const slideY = (1 - pIn) * 85;
      ctx.globalAlpha = a;
      ctx.shadowColor = "rgba(0,0,0,0.72)";
      ctx.shadowBlur = 18;
      ctx.fillStyle = "#ffffff";
      ctx.font = "900 62px 'Arial Black', 'Segoe UI', sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(shot.en, bx, by + slideY);

      // Accent bar + coordinates
      ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
      ctx.fillRect(bx, by + 16 + slideY, 260 * pIn, 5);

      ctx.fillStyle = "rgba(255,255,255,0.85)";
      ctx.font = "600 17px 'Consolas', monospace";
      ctx.fillText(shot.loc, bx, by + 44 + slideY);
      ctx.restore();

      // Right-hand Vertical Japanese Poetry Calligraphy
      this.drawVerticalJP(shot.jp, W - 82, barH + 115 + (1 - pIn) * 40, 38, "#ffffff", a * 0.90);
      ctx.restore();
    }

    drawMagazineSide(shot, dt, durShot, audio, barH) {
      const ctx = this.ctx;
      const pIn = easeOutCubic(clamp(dt / 0.65, 0, 1));
      const pOut = 1 - smoothstep(durShot - 0.7, durShot, dt);
      const a = pIn * pOut;
      if (a <= 0.01) return;

      ctx.save();
      // Clean translucent editorial vertical ribbon on left
      const rw = 116;
      ctx.fillStyle = `rgba(8, 10, 22, ${a * 0.56})`;
      ctx.fillRect(46, barH + 34, rw, H - barH * 2 - 68);
      ctx.fillStyle = `rgba(${shot.flare.join(",")}, ${a * 0.92})`;
      ctx.fillRect(46, barH + 34, 4, H - barH * 2 - 68);

      this.drawVerticalJP(shot.jp, 46 + rw / 2, barH + 108, 36, "#ffffff", a * 0.96);

      ctx.globalAlpha = a * 0.85;
      ctx.fillStyle = "#ffffff";
      ctx.font = "700 14px 'Consolas', monospace";
      ctx.textAlign = "center";
      ctx.fillText(shot.en.split(" ")[0], 46 + rw / 2, H - barH - 64);
      ctx.restore();
    }

    drawAnimeSpeedLines(t, boilIdx, flare, audio) {
      const intensity = clamp((audio.arousal - 0.35) * 1.15 + audio.kick * 0.45, 0, 1);
      if (intensity < 0.08) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      ctx.translate(W / 2, H * 0.48);
      const n = 42;
      for (let i = 0; i < n; i++) {
        const ang = (i / n) * Math.PI * 2 + (hash(i + boilIdx * 7) - 0.5) * 0.03;
        const r0 = 560 + hash(i * 11 + boilIdx * 3) * 260;
        const r1 = 1180;
        ctx.strokeStyle = `rgba(${flare.join(",")}, ${intensity * (0.14 + hash(i * 5 + boilIdx) * 0.24)})`;
        ctx.lineWidth = 1.4 + hash(i * 3 + boilIdx) * 2.4;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * r0, Math.sin(ang) * r0);
        ctx.lineTo(Math.cos(ang) * r1, Math.sin(ang) * r1);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawBirds(t, boilIdx, dark, opacity) {
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = opacity;
      ctx.strokeStyle = dark ? "rgba(65, 32, 20, 0.75)" : "rgba(40, 28, 58, 0.65)";
      ctx.lineCap = "round";
      for (let i = 0; i < BIRDS.length; i++) {
        const b = BIRDS[i];
        const bx = (((b.x0 + t * b.vx) % 1.24) - 0.12) * W;
        const by = (b.y0 + Math.sin(t * 0.7 + b.ph) * 0.022) * H;
        const wy = Math.sin(t * b.flap + b.ph) * 9 * b.scale;
        const sp = 14 * b.scale;
        ctx.lineWidth = 2.0 * b.scale;
        ctx.beginPath();
        ctx.moveTo(bx - sp, by - wy);
        ctx.quadraticCurveTo(bx - sp * 0.4, by - Math.abs(wy) * 0.35 - 3, bx, by);
        ctx.quadraticCurveTo(bx + sp * 0.4, by - Math.abs(wy) * 0.35 - 3, bx + sp, by - wy);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawRain(t, alphaMult) {
      const ctx = this.ctx;
      ctx.save();
      ctx.strokeStyle = "rgba(175, 215, 255, 0.24)";
      ctx.lineWidth = 1.3;
      for (let i = 0; i < RAIN.length; i++) {
        const d = RAIN[i];
        const rx = ((d.x + t * 0.04 * d.spd) % 1.1 - 0.05) * W;
        const ry = ((d.y + t * 0.85 * d.spd) % 1.15 - 0.08) * H;
        ctx.globalAlpha = d.a * alphaMult;
        ctx.beginPath();
        ctx.moveTo(rx, ry); ctx.lineTo(rx - d.len * 0.18, ry + d.len);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawHorizonSpectrum(t, flare, audio, barH) {
      const fadeIn = smoothstep(21, 26, t);
      const fadeOut = 1 - smoothstep(201, 208, t);
      const aM = fadeIn * fadeOut * 0.72;
      if (aM <= 0.01) return;
      const ctx = this.ctx;
      const spec = audio.spec;
      const n = spec.length; // 32
      const cx = W / 2, by = H - barH - 18, halfW = 480, step = halfW / n;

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

    // Master frame dispatch — pure deterministic function of frameIdx!
    renderFrame(idx, audioData) {
      const fps = audioData.fps;
      const t = idx / fps;
      const dur = audioData.duration;
      const boilIdx = Math.floor(idx / 3); // 10fps genuine anime boiling cadence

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

      // Locate active shot
      let sIdx = 0;
      for (let i = 0; i < SHOTS.length; i++) {
        if (t >= SHOTS[i].t0 && t < SHOTS[i].t1) { sIdx = i; break; }
        if (i === SHOTS.length - 1) sIdx = i;
      }
      const shot = SHOTS[sIdx];
      const prevShot = sIdx > 0 ? SHOTS[sIdx - 1] : shot;
      const dt = t - shot.t0;
      const durShot = Math.max(0.1, shot.t1 - shot.t0);
      const prog = clamp(dt / durShot, 0, 1);
      const barH = this.getLetterbox(t);

      // Determine WebGL base parameters
      let texA = prevShot.tex;
      let texB = shot.tex;
      let relightA = prevShot.relight || 0;
      let relightB = shot.relight || 0;
      let mix = (shot.punch || shot.mode === "IMPACT_MONTAGE") ? 1.0 : easeInOutSine(clamp(dt / 0.85, 0, 1));
      let zoomBlur = (shot.punch && dt < 0.38) ? Math.pow(1 - dt / 0.38, 1.8) : 0.0;
      let glitch = (shot.punch && dt < 0.22) ? Math.pow(1 - dt / 0.22, 1.5) * 0.85 : 0.0;
      let impact = 0.0;
      let synthMode = (shot.mode === "SYNTH_PIP") ? 1.0 : 0.0;
      let blurBg = (shot.mode === "VIEWFINDER") ? 1.0 : 0.0;
      let flash = (shot.punch && dt < 0.55) ? Math.pow(1 - dt / 0.55, 2.2) * (shot.mode === "GOLDEN_CLIMAX" ? 1.05 : 0.62) : 0.0;

      // Special fast-cut handling for IMPACT_MONTAGE (0:50.85 - 0:56.47)
      let montageWord = null;
      if (shot.mode === "IMPACT_MONTAGE") {
        const beatSec = 60 / 85.0;
        // Accelerating cut speed: first 4 cuts = 1 beat, last cuts = 0.5 beat!
        const stepIdx = Math.min(shot.seq.length - 1, Math.floor((dt / durShot) * shot.seq.length));
        const localT = ((dt / durShot) * shot.seq.length) % 1;
        texB = shot.seq[stepIdx];
        texA = texB;
        mix = 1.0;
        zoomBlur = Math.pow(1 - clamp(localT / 0.45, 0, 1), 1.8) * 0.9;
        glitch = localT < 0.25 ? (1 - localT / 0.25) * 0.9 : 0;
        montageWord = shot.words[stepIdx % shot.words.length];
        // Final 3 frames before DROP 1 @ 56.47s -> stark Sakuga B&W Impact Frame!
        if (durShot - dt < 0.11) impact = (idx % 2 === 0) ? 2.0 : 1.0;
      }

      // Compute 2.5D camera transform with beat kick zoom-punch
      const makeCam = (sh, p) => {
        const c = sh.cam;
        const ep = easeInOutSine(p);
        const kickBump = audio.kick * 0.016 + audio.beat * 0.010;
        const punchScale = (sh.punch && dt < 0.42) ? Math.pow(1 - dt / 0.42, 2.2) * 0.14 : 0;
        return {
          s: lerp(c.s0, c.s1, ep) + kickBump + punchScale,
          x: lerp(c.x0, c.x1, ep) + Math.sin(t * 0.45) * 0.0025,
          y: lerp(c.y0, c.y1, ep) + Math.cos(t * 0.38) * 0.0020,
          rot: lerp(-c.rot, c.rot, ep) + (audio.snare > 0.7 ? (hash(idx) - 0.5) * 0.004 : 0)
        };
      };

      const camB = makeCam(shot, prog);
      const camA = makeCam(prevShot, 1.0);

      // 1) Render Three.js + WebGL Base Layer (skipped only during pure opaque sketch/triptych modes for speed)
      const needsGL = (shot.mode !== "GP_SKETCH" && shot.mode !== "GP_CLIMAX_BUILD" && shot.mode !== "MANGA_TRIPTYCH");
      if (needsGL) {
        this.gl.render({
          t, texA, texB, mix, camA, camB, relightA, relightB,
          audio, zoomBlur, glitch, impact, blurBg, synthMode,
          flash,
          flashCol: shot.mode === "GOLDEN_CLIMAX" ? [1.0, 0.90, 0.62] : [shot.flare[0]/255, shot.flare[1]/255, shot.flare[2]/255],
          tint: shot.tint,
          flare: shot.flare,
          showParticles: (shot.mode !== "IMPACT_MONTAGE"),
          particleSpeed: shot.speedLines ? 4.2 : 1.1
        });
      }

      // 2) Render 2D Bilibili PV Overlay / Mode Layer
      const ctx = this.ctx;
      ctx.clearRect(0, 0, W, H);

      if (shot.mode === "GP_SKETCH") {
        this.drawBlenderSketchMode(shot, t, dt, durShot, audio, boilIdx, barH, false);
      } else if (shot.mode === "GP_CLIMAX_BUILD") {
        this.drawBlenderSketchMode(shot, t, dt, durShot, audio, boilIdx, barH, true);
      } else if (shot.mode === "MANGA_TRIPTYCH") {
        this.drawMangaTriptych(shot, t, dt, audio, boilIdx, barH);
      } else if (shot.mode === "VIEWFINDER") {
        this.drawViewfinder(shot, t, dt, durShot, audio, boilIdx, barH);
      } else if (shot.mode === "SYNTH_PIP") {
        this.drawSynthPiP(shot, t, dt, durShot, audio, boilIdx, barH);
      } else {
        // Fullscreen Cinema / Kinetic Hero / Golden Climax / Impact Montage / Intro / Epilogue
        if (shot.gpOverlay) {
          // Overlay real Blender 5.2 Grease Pencil boiling lineart synced to snare & beat!
          const gpA = shot.gpOverlay * (0.45 + audio.snare * 0.75 + audio.beat * 0.35);
          this.drawBlenderGP(texB, boilIdx, gpA, camB.s, camB.x, camB.y, `rgb(${shot.flare.join(",")})`);
        }
        if (shot.mode === "CINEMA_INTRO") {
          this.drawRain(t, 1.0);
          // High-fashion Bilibili opening title card (0:03.2 - 0:13.6)
          const aIn = smoothstep(3.2, 5.5, t);
          const aOut = 1 - smoothstep(11.6, 13.8, t);
          const a = aIn * aOut;
          if (a > 0.01) {
            ctx.save();
            const sc = ctx.createRadialGradient(W / 2, H / 2, 30, W / 2, H / 2, 560);
            sc.addColorStop(0, `rgba(4, 8, 22, ${a * 0.52})`);
            sc.addColorStop(1, "rgba(4, 8, 22, 0)");
            ctx.fillStyle = sc; ctx.fillRect(0, 0, W, H);

            ctx.globalAlpha = a;
            ctx.textAlign = "center";
            ctx.fillStyle = "rgba(155, 215, 255, 0.92)";
            ctx.font = "600 22px 'Consolas', monospace";
            ctx.fillText("B  L  O  U  M  E   //   DREAM JOURNEY", W / 2, H / 2 - 58);

            ctx.fillStyle = "#ffffff";
            ctx.font = "900 84px 'Arial Black', 'Segoe UI', sans-serif";
            ctx.shadowColor = "rgba(65, 145, 255, 0.65)";
            ctx.shadowBlur = 28;
            ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 + 24);

            ctx.shadowBlur = 0;
            ctx.fillStyle = "rgba(255,255,255,0.68)";
            ctx.fillRect(W / 2 - 90, H / 2 + 54, 180, 2);
            ctx.font = "500 17px 'Consolas', monospace";
            ctx.fillText("04:32 AM  →  06:24 AM   ·   85 BPM", W / 2, H / 2 + 86);
            ctx.restore();
            this.drawVerticalJP(shot.jp, 88, barH + 115, 36, "rgba(200, 230, 255, 0.9)", a * 0.85);
          }
        } else if (shot.mode === "IMPACT_MONTAGE") {
          this.drawAnimeSpeedLines(t, boilIdx, shot.flare, audio);
          this.drawBlenderGP(texB, boilIdx, 0.55, camB.s, 0, 0);
          if (montageWord && impact < 0.5) {
            ctx.save();
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.font = "900 190px 'Arial Black', 'Impact', sans-serif";
            ctx.fillStyle = "rgba(255,255,255,0.92)";
            ctx.shadowColor = `rgb(${shot.flare.join(",")})`;
            ctx.shadowBlur = 32;
            ctx.fillText(montageWord, W / 2, H / 2);
            ctx.restore();
          }
        } else if (shot.mode === "COCKPIT_HUD") {
          this.drawAnimeSpeedLines(t, boilIdx, shot.flare, audio);
          this.drawCockpitHUD(t, dt, audio, barH);
          this.drawKineticHeader(shot, dt, durShot, audio, barH);
        } else if (shot.mode === "MAGAZINE_SIDE") {
          if (shot.birds) this.drawBirds(t, boilIdx, shot.relight > 0.5, 0.85);
          this.drawMagazineSide(shot, dt, durShot, audio, barH);
        } else if (shot.mode === "EPILOGUE") {
          this.drawBirds(t, boilIdx, true, 0.82);
          this.drawBlenderGP("scene_01", boilIdx, 0.14, camB.s, camB.x, camB.y);
          // Closing Credits (3:18.5 - 3:29.5)
          const aC = smoothstep(198.5, 201.5, t) * (1 - smoothstep(207.2, 209.8, t));
          if (aC > 0.01) {
            ctx.save();
            const sc = ctx.createRadialGradient(W / 2, H / 2, 20, W / 2, H / 2, 480);
            sc.addColorStop(0, `rgba(18, 12, 8, ${aC * 0.48})`);
            sc.addColorStop(1, "rgba(18, 12, 8, 0)");
            ctx.fillStyle = sc; ctx.fillRect(0, 0, W, H);

            ctx.globalAlpha = aC;
            ctx.textAlign = "center";
            ctx.fillStyle = "#ffffff";
            ctx.font = "900 62px 'Arial Black', 'Segoe UI', sans-serif";
            ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 - 14);
            ctx.fillStyle = "rgba(255, 238, 210, 0.90)";
            ctx.font = "600 19px 'Consolas', monospace";
            ctx.fillText("BLOUME  ·  DREAM JOURNEY EP", W / 2, H / 2 + 34);
            ctx.font = "400 14px 'Consolas', monospace";
            ctx.fillStyle = "rgba(255, 230, 195, 0.70)";
            ctx.fillText("CODE-RENDERED PV  //  THREE.JS + GLSL + BLENDER 5.2 GREASE PENCIL", W / 2, H / 2 + 66);
            ctx.restore();
          }
        } else {
          // KINETIC_HERO & GOLDEN_CLIMAX
          if (shot.speedLines) this.drawAnimeSpeedLines(t, boilIdx, shot.flare, audio);
          if (shot.birds) this.drawBirds(t, boilIdx, shot.mode === "GOLDEN_CLIMAX", 0.88);
          this.drawKineticHeader(shot, dt, durShot, audio, barH);
        }
      }

      // 3) Global Cinema Letterbox + Top Micro-HUD + Horizon Silk Spectrum
      ctx.fillStyle = "#030408";
      ctx.fillRect(0, 0, W, barH);
      ctx.fillRect(0, H - barH, W, barH);
      ctx.fillStyle = "rgba(255,255,255,0.12)";
      ctx.fillRect(0, barH, W, 1);
      ctx.fillRect(0, H - barH - 1, W, 1);

      // Top minimal Cinema Clock + Live Beat Indicator (clean floating pill scrim so it never clashes with manga borders)
      const hudA = smoothstep(13.5, 16.0, t) * (1 - smoothstep(200, 206, t));
      if (hudA > 0.01) {
        ctx.save();
        ctx.globalAlpha = hudA;
        // Left clock pill
        ctx.fillStyle = "rgba(6, 8, 18, 0.62)";
        ctx.fillRect(22, barH + 14, 152, 28);
        ctx.fillStyle = `rgb(${shot.flare.join(",")})`;
        ctx.beginPath();
        ctx.arc(38, barH + 28, 4 + audio.beat * 3.0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.font = "600 16px 'Consolas', monospace";
        ctx.textAlign = "left";
        ctx.fillText(this.formatClock(t, dur), 52, barH + 34);

        // Right track tag pill
        const tag = `BLOUME — SUNRISE IN THE CITY  //  ${shot.loc}`;
        ctx.font = "600 13px 'Consolas', monospace";
        const tw = ctx.measureText(tag).width;
        ctx.fillStyle = "rgba(6, 8, 18, 0.62)";
        ctx.fillRect(W - tw - 48, barH + 14, tw + 26, 28);
        ctx.textAlign = "right";
        ctx.fillStyle = "rgba(255,255,255,0.86)";
        ctx.fillText(tag, W - 34, barH + 33);
        ctx.restore();
      }

      this.drawHorizonSpectrum(t, shot.flare, audio, barH);

      // 4) Master Fade-In & Fade-Out
      let blackFade = 0;
      if (t < 2.8) blackFade = 1 - easeInOutSine(t / 2.8);
      else if (t > dur - 3.2) blackFade = easeInOutSine((t - (dur - 3.2)) / 3.2);
      if (blackFade > 0.001) {
        ctx.fillStyle = `rgba(3, 4, 8, ${blackFade})`;
        ctx.fillRect(0, 0, W, H);
      }

      return needsGL;
    }
  }

  global.BiliPVDirector = BiliPVDirector;
})(window);
