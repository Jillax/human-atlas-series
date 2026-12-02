// Native 480x270 (exact 4x -> 1920x1080) VA-11 Hall-A Cyberpunk Pixel Art Engine!
// Features: Authentic PC-98 Bayer 4x4 Ordered Dithering, Cozy Cyberpunk Bar (bottles, jukebox,
// drink mixer shaker, blinds morning sunbeams, dialogue box), Glitch City neon skyline,
// 16-bit wet highway chase + retro pixel car, Bay Bridge + pixel commuter train,
// Breakdown apartment balcony + animated black cat, Blender 5.2 pixelized 3D blueprints,
// and Explosive Pixel Golden Sunrise + CRT Power-Off Collapse! (ZERO AI images, ZERO Japanese!)
(function (global) {
  const PW = 480;
  const PH = 270;

  // Classic 4x4 Bayer Ordered Dithering Matrix (0..15 normalized to -0.5..0.5)
  const BAYER4 = [
     0,  8,  2, 10,
    12,  4, 14,  6,
     3, 11,  1,  9,
    15,  7, 13,  5
  ].map(v => (v / 16.0) - 0.5);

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

  // Color quantizer with Bayer 4x4 ordered dithering (gives iconic PC-98 / VA-11 Hall-A texture!)
  function ditherQuant(r, g, b, x, y, levels = 12) {
    const bm = BAYER4[((y & 3) << 2) | (x & 3)];
    const spread = 255 / levels;
    return [
      clamp(Math.round((r + bm * spread) / spread) * spread, 0, 255) | 0,
      clamp(Math.round((g + bm * spread) / spread) * spread, 0, 255) | 0,
      clamp(Math.round((b + bm * spread) / spread) * spread, 0, 255) | 0
    ];
  }

  function mixCol(c1, c2, t) {
    return [lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t)];
  }

  // Pre-built deterministic pixel city skyline silhouettes (3 parallax layers)
  function buildCityRow(count, minW, maxW, minH, maxH, seed) {
    const list = [];
    let x = -20;
    for (let i = 0; i < count; i++) {
      const w = Math.floor(minW + hash(i * 3 + seed) * (maxW - minW));
      const h = Math.floor(minH + Math.pow(hash(i * 5 + seed + 7), 1.2) * (maxH - minH));
      const hasSpire = hash(i * 7 + seed) > 0.72;
      const neonCol = hash(i * 11 + seed) > 0.5 ? "#ff2a85" : "#28f0e8";
      const hasSign = hash(i * 13 + seed) > 0.58;
      list.push({ x, w, h, hasSpire, neonCol, hasSign, seed: i * 19 + seed });
      x += w + Math.floor(hash(i * 17 + seed) * 4) - 1;
    }
    return list;
  }

  const CITY_FAR  = buildCityRow(42, 10, 22, 18, 56, 11);
  const CITY_MID  = buildCityRow(34, 14, 28, 24, 78, 47);
  const CITY_NEAR = buildCityRow(26, 18, 36, 30, 96, 89);

  // Pre-built VA-11 Hall-A Bar Bottle Shelf (28 pixel bottles across 3 glowing shelves!)
  const BOTTLES = [];
  const BOTTLE_COLORS = [
    ["#ff2a6d", "#ff9bb8"], // Adelhyde
    ["#ff9233", "#ffd299"], // Bronson Ext
    ["#28e8ff", "#a8f6ff"], // Pwd Delta
    ["#4dff88", "#b8ffd0"], // Flanergide
    ["#c652ff", "#ebb8ff"], // Karmotrine
    ["#ffcf40", "#fff0a8"]  // Aged Gold
  ];
  for (let row = 0; row < 3; row++) {
    for (let i = 0; i < 10; i++) {
      const ci = Math.floor(hash(row * 31 + i * 7 + 3) * BOTTLE_COLORS.length);
      BOTTLES.push({
        row,
        x: 162 + i * 15 + Math.floor(hash(row * 13 + i) * 3),
        w: 6 + (i % 3 === 0 ? 2 : 0),
        h: 12 + Math.floor(hash(row * 17 + i * 5) * 6),
        col: BOTTLE_COLORS[ci][0],
        hi: BOTTLE_COLORS[ci][1],
        seed: row * 19 + i
      });
    }
  }

  // Pixel Birds & Rain
  const BIRDS = Array.from({ length: 12 }, (_, i) => ({
    x0: hash(i * 5 + 1), y0: 0.14 + hash(i * 5 + 2) * 0.28,
    vx: 0.020 + hash(i * 7 + 1) * 0.022, flap: 5.5 + hash(i * 11 + 1) * 3.0, ph: hash(i * 13 + 3) * 6.28
  }));
  const RAIN = Array.from({ length: 75 }, (_, i) => ({
    x: hash(i * 13 + 5), y: hash(i * 13 + 9), len: 6 + (hash(i * 17 + 1) * 10) | 0, spd: 0.6 + hash(i * 19 + 3) * 0.6
  }));

  // =========================================================================
  // MASTER 85.00 BPM TIMELINE (Anchor Kick 1 = 35.33s) — VA-11 Hall-A Story Arc!
  // =========================================================================
  const SHOTS = [
    // ACT I: 04:32 AM — LAST SHIFT AT VALHALLA BAR (0:00 - 0:23.5)
    { t0: 0.00,   t1: 14.50, mode: "BAR_INTRO",      dawn0: 0.00, dawn1: 0.05, speaker: "VALHALLA // 04:32 AM", line: "Rain taps against the glass. Last shift in Glitch City...", flare: "#28f0e8" },
    { t0: 14.50,  t1: 23.50, mode: "BAR_MIXING",     dawn0: 0.05, dawn1: 0.12, speaker: "BARTENDER",            line: "Time to mix drinks, queue the synth, and wait for the sun.", flare: "#ff2a85" },

    // ACT II: 04:48 AM — BLENDER 5.2 PIXELIZED 3D BLUEPRINT BOOT (0:23.5 - 0:35.33)
    { t0: 23.50,  t1: 35.33, mode: "PIXEL_BLUEPRINT",dawn0: 0.12, dawn1: 0.18, speaker: "GLITCH CITY OS",       line: "TRACK LOADED: BLOUME - SUNRISE IN THE CITY [85 BPM]", flare: "#28f0e8" },

    // ACT III: IGNITION — FIRST KICK @ 35.33s & SNARE @ 44.51s (0:35.33 - 0:56.47)
    { t0: 35.33,  t1: 44.51, mode: "PIXEL_HIGHWAY",  dawn0: 0.05, dawn1: 0.24, title: "IGNITION",          sub: "GLITCH CITY EXPRESSWAY // 04:52 AM", flare: "#ff2a85", punch: true },
    { t0: 44.51,  t1: 50.85, mode: "PIXEL_TRIPTYCH", dawn0: 0.24, dawn1: 0.35, title: "PULSE // 85 BPM",   sub: "LIVE MIX // MULTI-CAM", flare: "#ff48a8", punch: true },
    { t0: 50.85,  t1: 56.47, mode: "PIXEL_MONTAGE",  dawn0: 0.35, dawn1: 0.45, words: ["MIX","THE","NEON","NIGHT","INTO","DAWN"], flare: "#ff70a8" },

    // ACT IV: DROP 1 @ 56.47s — BAY BRIDGE DAWN, BAR SHAKER & PIXEL OUTRUN (0:56.47 - 1:52.94)
    { t0: 56.47,  t1: 72.00, mode: "PIXEL_BRIDGE",   dawn0: 0.18, dawn1: 0.54, title: "FIRST HORIZON",     sub: "BAYSIDE CROSSING // 05:08 AM", flare: "#ff7888", punch: true },
    { t0: 72.00,  t1: 86.12, mode: "BAR_PARTY",      dawn0: 0.36, dawn1: 0.52, speaker: "SHAKER // OVERDRIVE", line: "Adelhyde, Bronson, Karmotrine... served ice cold with neon.", flare: "#ff9233", punch: true },
    { t0: 86.12,  t1: 100.24,mode: "PIXEL_OUTRUN",   dawn0: 0.48, dawn1: 0.62, title: "SYNTH HORIZON",     sub: "JUKEBOX HYPERGRID // 05:24 AM", flare: "#28f0e8", punch: true },
    { t0: 100.24, t1: 107.29,mode: "PIXEL_HIGHWAY",  dawn0: 0.52, dawn1: 0.68, title: "EASTBOUND",         sub: "CHASING FIRST LIGHT // 05:32 AM", flare: "#ff9858" },
    { t0: 107.29, t1: 112.94,mode: "PIXEL_TRIPTYCH", dawn0: 0.62, dawn1: 0.72, title: "CITY AWAKES",       sub: "TRIPLE PIXEL FEED // 05:38 AM", flare: "#ffb84d", punch: true },

    // ACT V: BREAKDOWN INTERLUDE (1:52.94 - 2:32.50) — AFTER-SHIFT APARTMENT BALCONY & BLACK CAT!
    { t0: 112.94, t1: 134.00,mode: "BALCONY_CAT",    dawn0: 0.42, dawn1: 0.72, speaker: "APARTMENT BALCONY",  line: "No rush. Just warm coffee, a quiet cat, and the city waking up.", flare: "#ff9eb0" },
    { t0: 134.00, t1: 152.50,mode: "PIXEL_BRIDGE",   dawn0: 0.68, dawn1: 0.94, title: "FIRST FIRE",         sub: "CLOUDS CATCHING GOLD // 05:56 AM", flare: "#ffb84d" },

    // ACT VI: FINAL BUILD-UP — BLENDER 5.2 PIXELIZED GOLDEN 3D BUILD (2:32.50 - 2:38.15)
    { t0: 152.50, t1: 158.15,mode: "PIXEL_GOLD_BUILD",dawn0: 0.90, dawn1: 1.00, words: ["SUN","RISE","IN","THE","CITY"], flare: "#ffd258" },

    // ACT VII: FINAL DROP @ 2:38.15 — EXPLOSIVE PIXEL GOLDEN SUNRISE! (2:38.15 - 3:16.00)
    { t0: 158.15, t1: 174.00,mode: "PIXEL_SUNRISE",  dawn0: 0.96, dawn1: 1.00, title: "SUNRISE IN THE CITY", sub: "GLITCH CITY DAYBREAK // 06:03 AM", flare: "#ffd85e", punch: true },
    { t0: 174.00, t1: 185.00,mode: "PIXEL_HIGHWAY",  dawn0: 0.88, dawn1: 1.00, title: "GOLDEN OVERDRIVE",    sub: "SUNLIT EXPRESSWAY // 06:12 AM",    flare: "#ffc852", punch: true },
    { t0: 185.00, t1: 196.00,mode: "PIXEL_TRIPTYCH", dawn0: 0.95, dawn1: 1.00, title: "NEW MORNING",         sub: "SUNRISE SPECIAL // 06:18 AM",      flare: "#ffe078", punch: true },

    // ACT VIII: EPILOGUE (3:16.00 - 3:31.76) — MORNING SUNBEAMS THROUGH VALHALLA BAR BLINDS + CRT OFF!
    { t0: 196.00, t1: 211.77,mode: "BAR_MORNING",    dawn0: 0.92, dawn1: 1.00, speaker: "VALHALLA // 06:24 AM", line: "Shift complete. Welcome to a brand new morning, Glitch City.", flare: "#ffe28a" }
  ];

  class PixelArtEngine {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d", { alpha: false });
      this.ctx.imageSmoothingEnabled = false;
      this.imgData = this.ctx.createImageData(PW, PH);

      // Offscreen buffers for live 3-panel pixel triptych
      this.bufs = [0, 1, 2].map(() => {
        const c = document.createElement("canvas");
        c.width = PW; c.height = PH;
        const g = c.getContext("2d", { alpha: false });
        g.imageSmoothingEnabled = false;
        return { c, g };
      });

      this.gpBlue = new Array(24);
      this.gpGold = new Array(24);
    }

    async loadAssets() {
      const loadImg = (src) => new Promise((resolve, reject) => {
        const im = new Image();
        im.onload = () => resolve(im);
        im.onerror = () => reject(new Error("Missing " + src));
        im.src = src;
      });
      const tasks = [];
      for (let i = 1; i <= 24; i++) {
        const k = i - 1, n2 = String(i).padStart(2, "0");
        tasks.push(loadImg(`../assets/blender_gp/city_blueprint/city_blueprint_${n2}.png`).then(im => { this.gpBlue[k] = im; }));
        tasks.push(loadImg(`../assets/blender_gp/sunrise_city_build/sunrise_city_build_${n2}.png`).then(im => { this.gpGold[k] = im; }));
      }
      await Promise.all(tasks);
    }

    // Fill Bayer 4x4 Ordered-Dithered Pixel Sky directly into ImageData (ultra-fast & authentic PC-98!)
    fillDitheredSky(topCol, midCol, horCol, yStart, yEnd, sunX = -1, sunY = -1, sunCol = [255, 220, 110], sunPower = 0) {
      const data = this.imgData.data;
      const y0 = Math.max(0, yStart | 0), y1 = Math.min(PH, yEnd | 0);
      const span = Math.max(1, y1 - y0);
      for (let y = y0; y < y1; y++) {
        const u = (y - y0) / span; // 0 top -> 1 horizon
        const base = u < 0.55
          ? mixCol(topCol, midCol, u / 0.55)
          : mixCol(midCol, horCol, (u - 0.55) / 0.45);
        for (let x = 0; x < PW; x++) {
          let r = base[0], g = base[1], b = base[2];
          if (sunPower > 0.01) {
            const dx = (x - sunX) * 0.85, dy = y - sunY;
            const d = Math.sqrt(dx * dx + dy * dy);
            const glow = Math.exp(-d * 0.014) * sunPower;
            r += sunCol[0] * glow;
            g += sunCol[1] * glow;
            b += sunCol[2] * glow;
          }
          const [qr, qg, qb] = ditherQuant(r, g, b, x, y, 10);
          const idx = (y * PW + x) * 4;
          data[idx] = qr; data[idx + 1] = qg; data[idx + 2] = qb; data[idx + 3] = 255;
        }
      }
    }

    // Fill Dithered Shimmering Pixel Ocean with horizontal glints
    fillPixelOcean(horY, topCol, botCol, sunX, sunCol, t, beat) {
      const data = this.imgData.data;
      const y0 = Math.max(0, horY | 0);
      for (let y = y0; y < PH; y++) {
        const depth = (y - y0) / Math.max(1, PH - y0);
        const base = mixCol(topCol, botCol, Math.pow(depth, 0.72));
        const waveRow = Math.sin(y * 0.9 + t * 4.0) * 0.5 + 0.5;
        for (let x = 0; x < PW; x++) {
          let r = base[0], g = base[1], b = base[2];
          // Sun reflection track across pixel water ripples
          const wOff = Math.sin(y * 0.55 + t * 3.2) * (6 + depth * 18);
          const trackW = 24 + depth * 90;
          const dist = Math.abs(x - (sunX + wOff));
          if (dist < trackW) {
            const sp = Math.sin(x * 0.22 + y * 0.85 - t * 5.2) * waveRow;
            const factor = (1 - dist / trackW) * (sp > 0.32 ? (0.85 + beat * 0.35) : 0.18);
            r += sunCol[0] * factor;
            g += sunCol[1] * factor;
            b += sunCol[2] * factor;
          }
          const [qr, qg, qb] = ditherQuant(r, g, b, x, y, 9);
          const idx = (y * PW + x) * 4;
          data[idx] = qr; data[idx + 1] = qg; data[idx + 2] = qb; data[idx + 3] = 255;
        }
      }
    }

    // Crisp Pixel Clouds (stepped pixel puffs with backlit undersides!)
    drawPixelClouds(ctx, t, dawn, baseY) {
      const darkCol = dawn > 0.6 ? "#8e4a62" : "#2e1c4a";
      const midCol  = dawn > 0.6 ? "#e87868" : "#6c2c6e";
      const litCol  = dawn > 0.6 ? "#ffd97d" : "#ff6ea2";
      for (let i = 0; i < 9; i++) {
        const cx = (((hash(i * 7 + 1) * 560 + t * (3.5 + (i % 3) * 1.5)) % 580) - 50) | 0;
        const cy = (baseY - 20 - hash(i * 11 + 2) * 58) | 0;
        const cw = (48 + hash(i * 13 + 3) * 65) | 0;
        const ch = (12 + hash(i * 17 + 4) * 14) | 0;
        // Layered stepped pixel cloud body
        ctx.fillStyle = darkCol;
        ctx.fillRect(cx + 8, cy, cw - 16, ch);
        ctx.fillRect(cx, cy + 4, cw, ch - 4);
        ctx.fillStyle = midCol;
        ctx.fillRect(cx + 4, cy + ch - 7, cw - 8, 5);
        ctx.fillStyle = litCol;
        ctx.fillRect(cx + 6, cy + ch - 3, cw - 12, 3);
      }
    }

    // Crisp Pixel City Skyline Layer (with flickering neon signs & warm windows)
    drawPixelSkyline(ctx, list, horY, bodyCol, rimCol, winCol, scrollX, t, beat, showNeon) {
      for (let i = 0; i < list.length; i++) {
        const b = list[i];
        const bx = (((b.x - scrollX) % 540 + 540) % 540 - 30) | 0;
        const by = (horY - b.h) | 0;
        ctx.fillStyle = bodyCol;
        ctx.fillRect(bx, by, b.w, b.h);
        // 1px sunlit/neon rim edge
        ctx.fillStyle = rimCol;
        ctx.fillRect(bx + b.w - 1, by, 1, b.h);
        ctx.fillRect(bx, by, b.w, 1);

        // Spire + blinking red aviation beacon
        if (b.hasSpire) {
          const sx = (bx + (b.w >> 1)) | 0;
          ctx.fillStyle = bodyCol;
          ctx.fillRect(sx, by - 12, 1, 12);
          if (Math.sin(t * 3.5 + b.seed) > 0.1) {
            ctx.fillStyle = "#ff2442";
            ctx.fillRect(sx - 1, by - 13, 3, 2);
          }
        }

        // Crisp 2x2 pixel windows
        for (let wy = by + 4; wy < horY - 4; wy += 5) {
          for (let wx = bx + 3; wx < bx + b.w - 3; wx += 4) {
            if (hash(wx * 13 + wy * 7 + b.seed) > 0.56) {
              ctx.fillStyle = hash(wx + wy * 19 + b.seed) > 0.85 ? "#28f0e8" : winCol;
              ctx.fillRect(wx, wy, 2, 2);
            }
          }
        }

        // Cyberpunk vertical pixel neon sign
        if (showNeon && b.hasSign && b.h > 36) {
          const flicker = Math.sin(t * 14 + b.seed) > -0.82;
          if (flicker) {
            ctx.fillStyle = b.neonCol;
            ctx.fillRect(bx + 2, by + 8, 3, 14);
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(bx + 3, by + 10, 1, 10);
          }
        }
      }
    }

    drawPixelRain(ctx, t, count, col = "rgba(130, 235, 255, 0.45)") {
      ctx.fillStyle = col;
      for (let i = 0; i < count; i++) {
        const d = RAIN[i];
        const rx = (((d.x + t * 0.08 * d.spd) % 1.05) * PW) | 0;
        const ry = (((d.y + t * 0.95 * d.spd) % 1.05) * PH) | 0;
        for (let k = 0; k < d.len; k++) {
          ctx.fillRect(rx - (k >> 2), ry + k, 1, 1);
        }
      }
    }

    drawPixelBirds(ctx, t, dark) {
      ctx.fillStyle = dark ? "#2a1218" : "#1c1028";
      for (let i = 0; i < BIRDS.length; i++) {
        const b = BIRDS[i];
        const bx = ((((b.x0 + t * b.vx) % 1.16) - 0.08) * PW) | 0;
        const by = ((b.y0 + Math.sin(t * 0.8 + b.ph) * 0.02) * PH) | 0;
        const up = Math.sin(t * b.flap + b.ph) > 0;
        ctx.fillRect(bx, by, 2, 1);
        ctx.fillRect(bx - 2, up ? by - 1 : by + 1, 2, 1);
        ctx.fillRect(bx + 2, up ? by - 1 : by + 1, 2, 1);
        ctx.fillRect(bx - 4, up ? by - 2 : by + 1, 2, 1);
        ctx.fillRect(bx + 4, up ? by - 2 : by + 1, 2, 1);
      }
    }

    // Crisp Pixel Box with authentic VA-11 Hall-A double cyan/magenta bevel border!
    drawValhallaPanel(ctx, x, y, w, h, borderCol = "#28f0e8", accentCol = "#ff2a85", bg = "rgba(12, 8, 24, 0.92)") {
      ctx.fillStyle = bg;
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = borderCol;
      ctx.fillRect(x, y, w, 1);
      ctx.fillRect(x, y + h - 1, w, 1);
      ctx.fillRect(x, y, 1, h);
      ctx.fillRect(x + w - 1, y, 1, h);
      // Inner corner accent ticks
      ctx.fillStyle = accentCol;
      ctx.fillRect(x + 2, y + 2, 4, 1);
      ctx.fillRect(x + 2, y + 2, 1, 4);
      ctx.fillRect(x + w - 6, y + h - 3, 4, 1);
      ctx.fillRect(x + w - 3, y + h - 6, 1, 4);
    }

    // Authentic VA-11 Hall-A Bottom Dialogue / Narrative Box with Typewriter Effect!
    drawDialogueBox(ctx, speaker, fullText, progress, t, accent = "#28f0e8") {
      const bx = 28, by = 212, bw = 424, bh = 48;
      this.drawValhallaPanel(ctx, bx, by, bw, bh, accent, "#ff2a85", "rgba(10, 6, 22, 0.94)");

      // Speaker Nameplate tab
      const nw = Math.min(200, speaker.length * 7 + 16);
      ctx.fillStyle = "#180d30";
      ctx.fillRect(bx + 8, by - 11, nw, 12);
      ctx.fillStyle = accent;
      ctx.fillRect(bx + 8, by - 11, nw, 1);
      ctx.fillRect(bx + 8, by - 11, 1, 12);
      ctx.fillRect(bx + 8 + nw - 1, by - 11, 1, 12);

      ctx.font = "bold 9px 'Consolas', 'Courier New', monospace";
      ctx.fillStyle = accent;
      ctx.textAlign = "left";
      ctx.fillText(speaker, bx + 14, by - 2);

      // Typewriter reveal synced to shot progress
      const chars = Math.min(fullText.length, Math.floor(progress * fullText.length * 1.65));
      const shown = fullText.slice(0, chars);
      ctx.font = "11px 'Consolas', 'Courier New', monospace";
      ctx.fillStyle = "#f4f6ff";
      ctx.fillText(shown, bx + 14, by + 24);

      // Blinking retro pixel continue arrow ▼
      if (chars >= fullText.length && Math.floor(t * 4) % 2 === 0) {
        const ax = bx + bw - 16, ay = by + bh - 12;
        ctx.fillStyle = "#ff2a85";
        ctx.fillRect(ax, ay, 5, 1);
        ctx.fillRect(ax + 1, ay + 1, 3, 1);
        ctx.fillRect(ax + 2, ay + 2, 1, 1);
      }
    }

    // =========================================================================
    // SCENE A: VA-11 HALL-A CYBERPUNK BAR (Night -> Morning Sunbeams Through Blinds!)
    // =========================================================================
    renderValhallaBar(ctx, shot, t, dt, durShot, dawn, audio, showParty) {
      // 1) Wide Panoramic Glitch City Window behind the bar!
      const topC = mixCol([14, 9, 32],   [32, 92, 178],  dawn);
      const midC = mixCol([36, 16, 62],  [235, 138, 112], dawn);
      const horC = mixCol([75, 22, 95],  [255, 212, 118], dawn);
      this.fillDitheredSky(topC, midC, horC, 0, 152, 240, 102 - dawn * 35, [255, 218, 110], 0.2 + dawn * 0.9);
      ctx.putImageData(this.imgData, 0, 0);

      // Pixel clouds & Glitch City skyline outside bar window
      this.drawPixelClouds(ctx, t, dawn, 118);
      this.drawPixelSkyline(ctx, CITY_FAR, 142, dawn > 0.6 ? "#4c3858" : "#181030", dawn > 0.6 ? "#ffb866" : "#28f0e8", "#ffe082", t * 1.2, t, audio.beat, dawn < 0.7);
      this.drawPixelSkyline(ctx, CITY_MID, 146, dawn > 0.6 ? "#32243e" : "#110a24", dawn > 0.6 ? "#ffd278" : "#ff2a85", "#ffd278", t * 2.4, t, audio.beat, dawn < 0.7);

      if (dawn < 0.4) this.drawPixelRain(ctx, t, 55, "rgba(110, 230, 255, 0.35)");

      // Bar Window Frame & Horizontal Venetian Blinds (iconic cyberpunk noir detail!)
      ctx.fillStyle = "#160e26";
      ctx.fillRect(0, 0, PW, 16);        // Ceiling beam
      ctx.fillRect(0, 16, 132, 194);     // Left wall (holds Jukebox!)
      ctx.fillRect(348, 16, 132, 194);   // Right wall (holds Drink Mixer!)
      ctx.fillStyle = "#2b1b44";
      ctx.fillRect(132, 16, 2, 148);     // Window left trim
      ctx.fillRect(346, 16, 2, 148);     // Window right trim

      // Venetian blind slats across top of window
      for (let by = 18; by < 56; by += 5) {
        ctx.fillStyle = dawn > 0.7 ? "rgba(62, 42, 48, 0.72)" : "rgba(18, 12, 34, 0.76)";
        ctx.fillRect(134, by, 212, 2);
      }

      // Glowing Pixel Neon Sign "VALHALLA" hanging in bar window!
      const signOn = dawn < 0.85 || Math.sin(t * 20) > 0.2;
      if (signOn) {
        ctx.fillStyle = "#0e081c";
        ctx.fillRect(188, 22, 104, 18);
        ctx.fillStyle = dawn > 0.7 ? "#ff9852" : "#ff2a85";
        ctx.fillRect(188, 22, 104, 1); ctx.fillRect(188, 39, 104, 1);
        ctx.fillRect(188, 22, 1, 18);  ctx.fillRect(291, 22, 1, 18);
        ctx.font = "bold 11px 'Consolas', monospace";
        ctx.textAlign = "center";
        ctx.fillStyle = dawn > 0.7 ? "#ffe296" : "#28f0e8";
        ctx.fillText("VA-11 HALL-A", 240, 35);
      }

      // 2) Illuminated Pixel Liquor Shelf & 30 Glowing Cyberpunk Bottles!
      ctx.fillStyle = "#1a112c";
      ctx.fillRect(154, 88, 172, 68);
      ctx.fillStyle = "#32204f";
      ctx.fillRect(154, 88, 172, 2);
      for (let r = 0; r < 3; r++) {
        const sy = 108 + r * 20;
        ctx.fillStyle = "#2b1b44";
        ctx.fillRect(156, sy, 168, 3);
        // LED under-shelf glow strip synced to music!
        ctx.fillStyle = r === 1 ? "#ff2a85" : "#28f0e8";
        ctx.fillRect(156, sy + 2, 168, 1);
      }
      for (const bt of BOTTLES) {
        const sy = 108 + bt.row * 20;
        const by = sy - bt.h;
        // Bottle body & neck
        ctx.fillStyle = bt.col;
        ctx.fillRect(bt.x, by + 4, bt.w, bt.h - 4);
        ctx.fillRect(bt.x + ((bt.w - 2) >> 1), by, 2, 4);
        // Pixel glass glint highlight
        ctx.fillStyle = (audio.beat > 0.5 && (bt.seed % 3 === 0)) ? "#ffffff" : bt.hi;
        ctx.fillRect(bt.x + 1, by + 5, 1, bt.h - 7);
      }

      // 3) LEFT PANEL: Iconic VA-11 Hall-A RETRO JUKEBOX & CASSETTE DECK!
      this.drawValhallaPanel(ctx, 10, 24, 114, 128, "#28f0e8", "#ff2a85", "#100a20");
      ctx.font = "bold 8px 'Consolas', monospace";
      ctx.fillStyle = "#28f0e8";
      ctx.textAlign = "left";
      ctx.fillText("JUKEBOX // 85 BPM", 18, 36);

      // Scrolling track LCD screen
      ctx.fillStyle = "#061820";
      ctx.fillRect(16, 41, 102, 18);
      ctx.fillStyle = "#4dffb8";
      ctx.font = "8px 'Consolas', monospace";
      ctx.fillText("BLOUME", 20, 50);
      ctx.fillStyle = "#ffd258";
      ctx.fillText("SUNRISE IN CITY", 20, 57);

      // Dual Spinning Pixel Cassette Reels!
      ctx.fillStyle = "#1d1436";
      ctx.fillRect(18, 65, 98, 34);
      for (const rx of [44, 90]) {
        ctx.fillStyle = "#28f0e8";
        ctx.fillRect(rx - 8, 74, 16, 16);
        ctx.fillStyle = "#100a20";
        ctx.fillRect(rx - 6, 76, 12, 12);
        // Rotating pixel spokes
        const ang = t * 4.0;
        const sx = Math.round(Math.cos(ang) * 4), sy = Math.round(Math.sin(ang) * 4);
        ctx.fillStyle = "#ff2a85";
        ctx.fillRect(rx + sx - 1, 82 + sy - 1, 2, 2);
        ctx.fillRect(rx - sx - 1, 82 - sy - 1, 2, 2);
      }

      // 12-Bar Glowing Pixel LED Audio Equalizer!
      for (let i = 0; i < 12; i++) {
        const v = audio.spec[i * 2] / 255;
        const bars = Math.max(1, Math.round(v * 9));
        for (let b = 0; b < bars; b++) {
          ctx.fillStyle = b > 6 ? "#ff2a85" : (b > 3 ? "#ffb84d" : "#28f0e8");
          ctx.fillRect(18 + i * 8, 144 - b * 4, 6, 3);
        }
      }

      // 4) RIGHT PANEL: Iconic VA-11 Hall-A BARTENDER DRINK MIXER & SHAKER!
      this.drawValhallaPanel(ctx, 356, 24, 114, 128, "#ff2a85", "#28f0e8", "#100a20");
      ctx.font = "bold 8px 'Consolas', monospace";
      ctx.fillStyle = "#ff2a85";
      ctx.fillText("DRINK MIXER", 364, 36);

      // 5 Classic VA-11 Hall-A Ingredient Bars (Adelhyde, Bronson, Delta, Flanergide, Karmotrine)
      const ingNames = ["ADE", "BRO", "DEL", "FLA", "KAR"];
      const ingCols  = ["#ff2a6d", "#ff9233", "#28e8ff", "#4dff88", "#c652ff"];
      for (let i = 0; i < 5; i++) {
        const iy = 44 + i * 11;
        ctx.fillStyle = "#aab4d4";
        ctx.font = "7px 'Consolas', monospace";
        ctx.fillText(ingNames[i], 362, iy + 6);
        const lvl = Math.max(1, Math.min(8, Math.round((audio.spec[i * 4 + 2] / 255) * 8)));
        for (let c = 0; c < 8; c++) {
          ctx.fillStyle = c < lvl ? ingCols[i] : "#1d1432";
          ctx.fillRect(382 + c * 9, iy, 7, 7);
        }
      }

      // Animated Metallic Pixel Cocktail Shaker (shakes violently on beat during party/mixing!)
      const shakeAmt = (showParty || shot.mode === "BAR_MIXING") ? (1 + audio.beat * 4) : 0.4;
      const sx = (413 + Math.round(Math.sin(t * 28) * shakeAmt)) | 0;
      const sy = (118 + Math.round(Math.cos(t * 32) * shakeAmt)) | 0;
      ctx.fillStyle = "#c8d8f0";
      ctx.fillRect(sx - 9, sy - 6, 18, 22);
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(sx - 7, sy - 4, 3, 18);
      ctx.fillStyle = "#687898";
      ctx.fillRect(sx + 5, sy - 4, 4, 18);
      ctx.fillStyle = "#e8f2ff";
      ctx.fillRect(sx - 6, sy - 11, 12, 5); // Shaker cap
      ctx.fillStyle = "#ff2a85";
      ctx.fillRect(sx - 9, sy + 2, 18, 2);   // Neon stripe

      ctx.font = "bold 7px 'Consolas', monospace";
      ctx.textAlign = "center";
      ctx.fillStyle = showParty ? "#ffd258" : "#28f0e8";
      ctx.fillText(showParty ? "SHAKING // 85 BPM!" : (dawn > 0.7 ? "SUNRISE SPECIAL" : "READY TO MIX"), 413, 146);

      // 5) Cozy Pixel Bartender (Jill-inspired silhouette standing behind the counter!)
      const bx = 240, by = 122;
      const bBob = Math.round(Math.sin(t * 2.2) * 1);
      // Hair & head
      ctx.fillStyle = "#160d26";
      ctx.fillRect(bx - 8, by + bBob, 16, 15);
      ctx.fillRect(bx - 10, by + 4 + bBob, 20, 12); // Twin bob hair sides
      ctx.fillStyle = "#ffd6c8";
      ctx.fillRect(bx - 5, by + 5 + bBob, 10, 8);   // Face
      // Eyes (occasional blink!)
      if (Math.sin(t * 0.85) > -0.90) {
        ctx.fillStyle = "#ff2a85";
        ctx.fillRect(bx - 3, by + 8 + bBob, 2, 2);
        ctx.fillRect(bx + 2, by + 8 + bBob, 2, 2);
      }
      // Classic dark bartender vest + crisp white collar + cyan glowing earpiece!
      ctx.fillStyle = "#1c142e";
      ctx.fillRect(bx - 12, by + 16 + bBob, 24, 20);
      ctx.fillStyle = "#f2f4ff";
      ctx.fillRect(bx - 4, by + 16 + bBob, 8, 5);
      ctx.fillStyle = "#ff2a85";
      ctx.fillRect(bx - 1, by + 18 + bBob, 2, 7);   // Tie
      ctx.fillStyle = "#28f0e8";
      ctx.fillRect(bx + 8, by + 7 + bBob, 2, 3);    // Glowing cyber earpiece

      // 6) Foreground Wooden Bar Counter & Clean Dark Lower Floor (zero bleed behind dialogue box!)
      ctx.fillStyle = "#120a1c";
      ctx.fillRect(0, 210, PW, 60);
      ctx.fillStyle = "#241328";
      ctx.fillRect(0, 156, PW, 54);
      ctx.fillStyle = "#482644";
      ctx.fillRect(0, 156, PW, 4);
      ctx.fillStyle = dawn > 0.7 ? "#ffcf70" : "#ff2a85";
      ctx.fillRect(0, 159, PW, 1);

      // Glowing Pixel Cocktail Glass ("Sunrise Special") sitting on bar counter!
      const gx = 240, gy = 166;
      ctx.fillStyle = "#ff2a6d"; ctx.fillRect(gx - 8, gy + 12, 16, 6);
      ctx.fillStyle = "#ff9233"; ctx.fillRect(gx - 8, gy + 6,  16, 6);
      ctx.fillStyle = "#ffe066"; ctx.fillRect(gx - 8, gy + 1,  16, 5);
      ctx.fillStyle = "#ffffff"; ctx.fillRect(gx - 9, gy, 1, 20); ctx.fillRect(gx + 8, gy, 1, 20);
      ctx.fillRect(gx - 8, gy + 19, 16, 2); // Glass rim & base
      ctx.fillRect(gx - 6, gy + 3, 2, 12);  // Glass reflection glint
      // Pixel ice cubes floating inside!
      ctx.fillStyle = "rgba(255,255,255,0.75)";
      ctx.fillRect(gx - 3, gy + 3 + Math.round(Math.sin(t * 2) * 1), 4, 4);
      ctx.fillRect(gx + 2, gy + 7 + Math.round(Math.cos(t * 2) * 1), 4, 4);

      // Warm Golden Morning Sunbeams slanting through Venetian Blinds in Epilogue (3:16 - 3:31)!
      if (dawn > 0.72) {
        ctx.save();
        ctx.globalCompositeOperation = "screen";
        const a = (dawn - 0.72) * 1.15;
        ctx.fillStyle = `rgba(255, 224, 130, ${a * 0.42})`;
        for (let b = 0; b < 5; b++) {
          ctx.beginPath();
          ctx.moveTo(140 + b * 42, 20);
          ctx.lineTo(164 + b * 42, 20);
          ctx.lineTo(80 + b * 46, 210);
          ctx.lineTo(48 + b * 46, 210);
          ctx.closePath();
          ctx.fill();
        }
        ctx.restore();
      }

      // Opening Cinema Title on Bar Intro (0:02.6 - 0:10.5) — single clear focal hierarchy, then dialogue follows!
      if (shot.mode === "BAR_INTRO" && t > 2.4 && t < 10.6) {
        const a = smoothstep(2.6, 4.2, t) * (1 - smoothstep(8.8, 10.5, t));
        ctx.save();
        ctx.globalAlpha = a;
        ctx.fillStyle = "rgba(10, 6, 22, 0.84)";
        ctx.fillRect(92, 62, 296, 56);
        ctx.fillStyle = "#28f0e8";
        ctx.fillRect(92, 62, 296, 1); ctx.fillRect(92, 117, 296, 1);
        ctx.textAlign = "center";
        ctx.font = "bold 9px 'Consolas', monospace";
        ctx.fillStyle = "#ff2a85";
        ctx.fillText("BLOUME  //  GLITCH CITY EDITION", 240, 77);
        ctx.font = "bold 20px 'Consolas', monospace";
        ctx.fillStyle = "#ffffff";
        ctx.fillText("SUNRISE IN THE CITY", 240, 100);
        ctx.font = "8px 'Consolas', monospace";
        ctx.fillStyle = "#28f0e8";
        ctx.fillText("04:32 AM -> 06:24 AM  ·  85 BPM", 240, 112);
        ctx.restore();
      }

      // Bottom VA-11 Hall-A Narrative Dialogue Box (appears cleanly after opening title in BAR_INTRO!)
      if (shot.mode !== "BAR_INTRO" || t >= 8.5) {
        const dProg = shot.mode === "BAR_INTRO" ? clamp((t - 8.5) / 5.5, 0, 1) : (dt / durShot);
        this.drawDialogueBox(ctx, shot.speaker, shot.line, dProg, t, shot.flare);
      }
    }

    // =========================================================================
    // SCENE B: BLENDER 5.2 PIXELIZED 3D BLUEPRINT BOOT TERMINAL
    // =========================================================================
    renderPixelBlueprint(ctx, shot, t, dt, durShot, audio, isGold) {
      const prog = clamp(dt / durShot, 0, 1);
      const seq = isGold ? this.gpGold : this.gpBlue;
      const fIdx = Math.min(23, Math.floor(prog * 24));
      const gp = seq[fIdx];

      ctx.fillStyle = isGold ? "#160d04" : "#080c1e";
      ctx.fillRect(0, 0, PW, PH);

      // Crisp 16px pixel blueprint drafting grid
      ctx.fillStyle = isGold ? "rgba(255, 195, 80, 0.10)" : "rgba(40, 240, 232, 0.10)";
      for (let x = 0; x < PW; x += 16) ctx.fillRect(x, 0, 1, PH);
      for (let y = 0; y < PH; y += 16) ctx.fillRect(0, y, PW, 1);

      // Nearest-neighbor pixelized Blender 5.2 3D Orbiting Grease Pencil City!
      if (gp) {
        ctx.save();
        ctx.imageSmoothingEnabled = false;
        ctx.globalCompositeOperation = "screen";
        ctx.drawImage(gp, 0, 0, PW, PH);
        ctx.restore();
      }

      // Top & Bottom Terminal Frame (cleanly placed below top HUD clock bar!)
      ctx.fillStyle = isGold ? "#ffd258" : "#28f0e8";
      ctx.font = "bold 8px 'Consolas', monospace";
      ctx.textAlign = "left";
      ctx.fillText(`BLENDER 5.2 // PIXELIZED 3D GP [${String(fIdx + 1).padStart(2, "0")}/24]`, 12, 26);
      ctx.textAlign = "right";
      ctx.fillText(`LOAD: ${Math.round(prog * 100)}%`, PW - 12, 26);

      if (isGold && shot.words) {
        const wi = Math.min(shot.words.length - 1, Math.floor(prog * shot.words.length));
        ctx.font = "bold 56px 'Consolas', monospace";
        ctx.textAlign = "center";
        ctx.fillStyle = "#160d04";
        ctx.fillText(shot.words[wi], 242, 148);
        ctx.fillStyle = "#ffe278";
        ctx.fillText(shot.words[wi], 240, 146);
      } else {
        this.drawDialogueBox(ctx, shot.speaker, shot.line, prog, t, shot.flare);
      }
    }

    // =========================================================================
    // SCENE C: 16-BIT PIXEL NEON EXPRESSWAY + HAND-PIXELLED 80s RETRO CAR!
    // =========================================================================
    renderPixelHighway(ctx, t, dawn, audio, title = null, sub = null) {
      const hor = 124;
      const topC = mixCol([16, 8, 42],   [42, 92, 178],  dawn);
      const midC = mixCol([122, 24, 108],[242, 128, 86], dawn);
      const horC = mixCol([255, 76, 152],[255, 220, 118],dawn);
      this.fillDitheredSky(topC, midC, horC, 0, hor, 240, hor - 8 - dawn * 24, [255, 212, 110], 0.45 + dawn * 0.55);

      // Perspective 16-bit Wet Pixel Road directly into ImageData!
      const data = this.imgData.data;
      const curve = Math.sin(t * 0.45) * 28;
      for (let y = hor; y < PH; y++) {
        const dy = (y - hor) + 1;
        const depth = 48.0 / dy;
        const roadHalf = (22 + (y - hor) * 1.45);
        const centerX = 240 + curve * Math.exp(-(y - hor) * 0.025);
        const zMove = depth * 6.0 + t * 18.0;
        const isDash = (Math.floor(zMove) & 1) === 0;
        const lampGlow = Math.pow(0.5 + 0.5 * Math.cos(zMove * 0.7), 6);

        for (let x = 0; x < PW; x++) {
          const dx = x - centerX;
          let r, g, b;
          if (Math.abs(dx) < roadHalf) {
            // Wet asphalt with center sunrise reflection!
            r = 22 + dawn * 28 + lampGlow * 35;
            g = 14 + dawn * 22 + lampGlow * 18;
            b = 38 + dawn * 6  + lampGlow * 32;
            if (Math.abs(dx) < roadHalf * 0.35) {
              const sp = (1 - Math.abs(dx) / (roadHalf * 0.35)) * (0.45 + dawn * 0.4);
              r += (dawn > 0.5 ? 255 : 240) * sp;
              g += (dawn > 0.5 ? 185 : 68) * sp;
              b += (dawn > 0.5 ? 85  : 155) * sp;
            }
            if (isDash && Math.abs(dx) < 2.2) { r = 255; g = 232; b = 145; }
            if (Math.abs(Math.abs(dx) - (roadHalf - 4)) < 2.2) {
              r = dawn > 0.5 ? 255 : 40; g = dawn > 0.5 ? 200 : 240; b = dawn > 0.5 ? 95 : 232;
            }
          } else {
            // Highway outer steel ledge & cyber city abyss
            const rd = Math.abs(dx) - roadHalf;
            r = 14 + (rd < 4 ? 40 : 0);
            g = 10 + (rd < 4 ? (dawn > 0.5 ? 160 : 210) : 0);
            b = 26 + (rd < 4 ? (dawn > 0.5 ? 60 : 220) : 0);
          }
          const [qr, qg, qb] = ditherQuant(r, g, b, x, y, 10);
          const idx = (y * PW + x) * 4;
          data[idx] = qr; data[idx + 1] = qg; data[idx + 2] = qb; data[idx + 3] = 255;
        }
      }
      ctx.putImageData(this.imgData, 0, 0);

      // Pixel clouds + flanking Glitch City neon skyscrapers!
      this.drawPixelClouds(ctx, t, dawn, hor - 14);
      this.drawPixelSkyline(ctx, CITY_NEAR, hor, dawn > 0.6 ? "#361e30" : "#120a24", dawn > 0.6 ? "#ffd268" : "#ff2a85", "#ffe082", t * 38, t, audio.beat, true);

      // HAND-CRAFTED 16-BIT PIXEL ART 80s RETRO SPORTS CAR!
      const cx = (240 + Math.round(Math.sin(t * 1.1) * 14)) | 0;
      const cy = (196 + Math.round(audio.kick * 3)) | 0;

      // Glowing red pixel tail-light trails!
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      ctx.fillStyle = "rgba(255, 32, 92, 0.55)";
      ctx.beginPath(); ctx.moveTo(cx - 46, cy + 4); ctx.lineTo(cx - 24, cy + 4); ctx.lineTo(cx - 64, PH); ctx.lineTo(cx - 98, PH); ctx.fill();
      ctx.beginPath(); ctx.moveTo(cx + 24, cy + 4); ctx.lineTo(cx + 46, cy + 4); ctx.lineTo(cx + 98, PH); ctx.lineTo(cx + 64, PH); ctx.fill();
      ctx.restore();

      // Ground shadow
      ctx.fillStyle = "#080412";
      ctx.fillRect(cx - 56, cy + 25, 112, 6);
      // Wide tires
      ctx.fillStyle = "#0d0c18";
      ctx.fillRect(cx - 50, cy + 12, 18, 17);
      ctx.fillRect(cx + 32, cy + 12, 18, 17);
      ctx.fillStyle = "#2e3654";
      ctx.fillRect(cx - 48, cy + 14, 2, 12);
      ctx.fillRect(cx + 34, cy + 14, 2, 12);

      // Metallic Wedge Rear Body (3-tone pixel shading!)
      ctx.fillStyle = dawn > 0.6 ? "#4c2c3e" : "#222446";
      ctx.fillRect(cx - 54, cy - 6, 108, 22);
      ctx.fillStyle = dawn > 0.6 ? "#9e5e68" : "#444e86";
      ctx.fillRect(cx - 50, cy - 10, 100, 6);
      ctx.fillStyle = dawn > 0.6 ? "#ffd488" : "#82c8ff";
      ctx.fillRect(cx - 48, cy - 10, 96, 1); // Top metallic highlight!

      // Cabin & Louvered Fastback Rear Window
      ctx.fillStyle = dawn > 0.6 ? "#784458" : "#323b6b";
      ctx.fillRect(cx - 38, cy - 22, 76, 13);
      ctx.fillRect(cx - 32, cy - 26, 64, 5);
      ctx.fillStyle = "#101226";
      ctx.fillRect(cx - 30, cy - 24, 60, 12);
      // Classic 80s horizontal rear window louvers reflecting dawn sky!
      ctx.fillStyle = dawn > 0.6 ? "#ff9852" : "#ff4298";
      ctx.fillRect(cx - 28, cy - 22, 56, 1);
      ctx.fillRect(cx - 28, cy - 19, 56, 1);
      ctx.fillRect(cx - 28, cy - 16, 56, 1);

      // Rear Wing Spoiler
      ctx.fillStyle = "#e8f2ff";
      ctx.fillRect(cx - 52, cy - 13, 104, 2);
      ctx.fillStyle = "#ff2a85";
      ctx.fillRect(cx - 44, cy - 11, 3, 4);
      ctx.fillRect(cx + 41, cy - 11, 3, 4);

      // Incandescent Crimson 80s Tail-Light Clusters + Plate!
      ctx.fillStyle = "#ff1848";
      ctx.fillRect(cx - 48, cy - 1, 28, 7);
      ctx.fillRect(cx + 20, cy - 1, 28, 7);
      ctx.fillStyle = "#ff9eb8";
      ctx.fillRect(cx - 45, cy + 1, 22, 2);
      ctx.fillRect(cx + 23, cy + 1, 22, 2);
      ctx.fillStyle = "#ff2a6d";
      ctx.fillRect(cx - 18, cy + 2, 36, 1);
      // License Plate
      ctx.fillStyle = "#0e1020";
      ctx.fillRect(cx - 12, cy + 6, 24, 7);
      ctx.fillStyle = "#ffd258";
      ctx.fillRect(cx - 9, cy + 9, 18, 2);

      // Retro Pixel Speedometer HUD bottom-right!
      this.drawValhallaPanel(ctx, 384, 212, 84, 34, "#28f0e8", "#ff2a85", "rgba(10, 6, 22, 0.85)");
      const spd = Math.round(148 + audio.rms * 36 + audio.kick * 12);
      ctx.font = "bold 14px 'Consolas', monospace";
      ctx.fillStyle = "#28f0e8";
      ctx.textAlign = "left";
      ctx.fillText(`${spd}`, 392, 228);
      ctx.font = "bold 7px 'Consolas', monospace";
      ctx.fillStyle = "#ff9233";
      ctx.fillText("KM/H", 424, 227);
      for (let i = 0; i < 10; i++) {
        ctx.fillStyle = i < Math.round(4 + audio.rms * 6) ? (i > 7 ? "#ff2a85" : "#28f0e8") : "#1d1432";
        ctx.fillRect(392 + i * 7, 234, 5, 5);
      }

      if (title) this.drawPixelTitleStamp(ctx, title, sub, dawn > 0.6 ? "#ffd258" : "#ff2a85");
    }

    // =========================================================================
    // SCENE D: PIXEL BAY BRIDGE DAWN + COMMUTER TRAIN + DITHERED SEA
    // =========================================================================
    renderPixelBridge(ctx, t, dawn, audio, title, sub) {
      const hor = 154;
      const topC = mixCol([24, 14, 62],  [32, 98, 182], dawn);
      const midC = mixCol([168, 44, 118],[242, 132, 94],dawn);
      const horC = mixCol([255, 116, 98],[255, 222, 118],dawn);
      const sunX = 256, sunY = hor - 18 - dawn * 28;
      this.fillDitheredSky(topC, midC, horC, 0, hor, sunX, sunY, [255, 220, 120], 0.55 + dawn * 0.55);
      this.fillPixelOcean(hor, mixCol([210, 96, 118], [248, 178, 92], dawn), [16, 14, 38], sunX, [255, 215, 115], t, audio.beat);
      ctx.putImageData(this.imgData, 0, 0);

      // Rising Pixel Sun Disc
      if (dawn > 0.25) {
        ctx.fillStyle = "#fff4c8";
        ctx.beginPath(); ctx.arc(sunX, sunY, 16 + audio.beat * 2, 0, Math.PI * 2); ctx.fill();
      }
      this.drawPixelClouds(ctx, t, dawn, hor - 24);
      this.drawPixelSkyline(ctx, CITY_FAR, hor, "#281838", "#ffb268", "#ffe082", t * 2, t, audio.beat, false);

      // Iconic Pixel Suspension Bay Bridge!
      const deckY = hor - 18;
      ctx.fillStyle = "#120c24";
      ctx.fillRect(0, deckY, PW, 4);
      for (const tx of [142, 344]) {
        ctx.fillRect(tx - 5, hor - 62, 10, 66);
        ctx.fillStyle = "#ff9866"; ctx.fillRect(tx + 4, hor - 62, 1, 66);
        ctx.fillStyle = "#120c24";
      }
      // Pixel catenary cable + vertical suspender lines
      for (let x = 0; x < PW; x += 2) {
        let cy;
        if (x >= 142 && x <= 344) {
          const u = (x - 243) / 101;
          cy = Math.round(deckY - 4 - (1 - (1 - u * u)) * 40);
        } else {
          const d = x < 142 ? (142 - x) / 142 : (x - 344) / 136;
          cy = Math.round(hor - 60 + d * 42);
        }
        ctx.fillStyle = "#1a102e";
        ctx.fillRect(x, cy, 2, 2);
        if (x % 10 === 0 && cy < deckY) {
          ctx.fillStyle = "rgba(24, 16, 44, 0.72)";
          ctx.fillRect(x, cy, 1, deckY - cy);
        }
      }

      // Animated Glowing Pixel Commuter Train gliding across bridge!
      const trainX = (((t * 32) % (PW + 140)) - 70) | 0;
      ctx.fillStyle = "#263256";
      ctx.fillRect(trainX, deckY - 7, 74, 7);
      ctx.fillStyle = "#98c8ff";
      ctx.fillRect(trainX, deckY - 7, 74, 1);
      for (let wx = 4; wx < 70; wx += 8) {
        ctx.fillStyle = "#ffe078";
        ctx.fillRect(trainX + wx, deckY - 5, 5, 3);
      }

      this.drawPixelBirds(ctx, t, dawn > 0.65);
      if (title) this.drawPixelTitleStamp(ctx, title, sub, dawn > 0.65 ? "#ffd258" : "#ff6ea2");
    }

    // =========================================================================
    // SCENE E: PIXEL OUTRUN 3D NEON GRID + STRIPED SUN + JUKEBOX RING
    // =========================================================================
    renderPixelOutrun(ctx, t, audio, title, sub) {
      const hor = 132;
      this.fillDitheredSky([10, 6, 36], [116, 18, 102], [255, 96, 82], 0, hor, 240, 88, [255, 82, 162], 0.55);

      // Perspective Pixel Laser Grid Floor directly in ImageData
      const data = this.imgData.data;
      for (let y = hor; y < PH; y++) {
        const dy = (y - hor) + 1;
        const depth = 46.0 / dy;
        const gz = depth - t * 6.5;
        const zLine = Math.abs((gz - Math.floor(gz)) - 0.5) > 0.44;
        const fog = Math.exp(-depth * 0.14);
        for (let x = 0; x < PW; x++) {
          const gx = ((x - 240) / 110.0) * depth;
          const xLine = Math.abs((gx - Math.floor(gx)) - 0.5) > 0.45;
          let r = 10, g = 5, b = 24;
          if (xLine || zLine) {
            const side = Math.min(1, Math.abs(x - 240) / 180);
            r += lerp(40, 255, side) * fog * (1.1 + audio.kick * 0.5);
            g += lerp(240, 48, side) * fog * (1.1 + audio.kick * 0.5);
            b += lerp(232, 195, side) * fog * (1.1 + audio.kick * 0.5);
          }
          const idx = (y * PW + x) * 4;
          data[idx] = clamp(r, 0, 255); data[idx + 1] = clamp(g, 0, 255); data[idx + 2] = clamp(b, 0, 255); data[idx + 3] = 255;
        }
      }
      ctx.putImageData(this.imgData, 0, 0);

      // Classic Striped Pixel Outrun Sun!
      const sr = (42 + audio.kick * 4) | 0;
      const sy = 86;
      for (let y = sy - sr; y <= sy + sr; y++) {
        const dy = y - sy;
        const hw = Math.floor(Math.sqrt(Math.max(0, sr * sr - dy * dy)));
        const u = (y - (sy - sr)) / (2 * sr);
        // Classic horizontal cutouts in lower half
        if (u > 0.52 && ((y + Math.floor(t * 10)) % 7) < (u > 0.78 ? 3 : 2)) continue;
        const col = mixCol([255, 240, 108], [255, 36, 132], u);
        ctx.fillStyle = `rgb(${col[0] | 0},${col[1] | 0},${col[2] | 0})`;
        ctx.fillRect(240 - hw, y, hw * 2, 1);
      }

      // Pixel Silhouetted Cyber Mountains + Neon Cyan Ridge
      for (let x = 0; x < PW; x += 2) {
        const mh = (8 + Math.abs(Math.sin(x * 0.025 + 0.5)) * 22 + Math.abs(Math.cos(x * 0.06)) * 8) | 0;
        ctx.fillStyle = "#120628";
        ctx.fillRect(x, hor - mh, 2, mh);
        ctx.fillStyle = "#28f0e8";
        ctx.fillRect(x, hor - mh, 2, 1);
      }
      ctx.fillStyle = "#ff68c8";
      ctx.fillRect(0, hor, PW, 2);

      // 24-Bar Pixel Radial Audio Visualizer around the Sun!
      for (let i = 0; i < 24; i++) {
        const ang = (i / 24) * Math.PI * 2 - Math.PI / 2;
        const v = audio.spec[i] / 255;
        const r0 = sr + 8, r1 = r0 + 6 + Math.round(v * 34);
        ctx.fillStyle = i % 2 === 0 ? "#28f0e8" : "#ff2a85";
        for (let r = r0; r < r1; r += 2) {
          ctx.fillRect((240 + Math.cos(ang) * r) | 0, (sy + Math.sin(ang) * r) | 0, 2, 2);
        }
      }
      if (title) this.drawPixelTitleStamp(ctx, title, sub, "#28f0e8");
    }

    // =========================================================================
    // SCENE F: AFTER-SHIFT APARTMENT BALCONY + BLACK CAT FORE (Breakdown!)
    // =========================================================================
    renderBalconyCat(ctx, shot, t, dt, durShot, dawn, audio) {
      const hor = 166;
      this.fillDitheredSky([42, 58, 118], [228, 128, 152], [255, 206, 148], 0, PH, 232, 112, [255, 236, 185], 0.72);
      ctx.putImageData(this.imgData, 0, 0);

      // Glowing dawn sun behind pastel cloud sea
      ctx.fillStyle = "#fff6dc";
      ctx.beginPath(); ctx.arc(232, 112, 22, 0, Math.PI * 2); ctx.fill();

      // Distant city spires rising out of pastel clouds
      this.drawPixelSkyline(ctx, CITY_FAR, 168, "#3a2e58", "#ffbe96", "#ffe4a8", t * 1.0, t, 0, false);
      this.drawPixelClouds(ctx, t, 0.85, 178);
      this.drawPixelClouds(ctx, t * 1.4, 0.90, 205);

      // Cozy Apartment Balcony Railing
      const ry = 158;
      ctx.fillStyle = "#181028";
      ctx.fillRect(0, ry, PW, 4);
      ctx.fillStyle = "#ffb890";
      ctx.fillRect(0, ry, PW, 1); // Warm sunrise rim highlight on railing
      for (let x = 22; x < PW; x += 48) {
        ctx.fillStyle = "#181028";
        ctx.fillRect(x, ry, 3, 60);
      }

      // Small Balcony Table + Steaming Mug + Retro Cassette Player (left side)
      ctx.fillStyle = "#1a122c";
      ctx.fillRect(62, 184, 68, 4);
      ctx.fillRect(70, 188, 3, 30);
      ctx.fillRect(120, 188, 3, 30);
      // Ceramic coffee mug + rising animated pixel steam!
      ctx.fillStyle = "#e8d8cc"; ctx.fillRect(76, 175, 9, 9);
      ctx.fillStyle = "#ff9268"; ctx.fillRect(78, 177, 5, 2);
      ctx.fillStyle = "rgba(255, 245, 238, 0.72)";
      for (let k = 0; k < 5; k++) {
        const sy = (172 - ((Math.floor(t * 6) + k * 4) % 18)) | 0;
        const sx = (79 + Math.round(Math.sin(t * 3 + k) * 2)) | 0;
        ctx.fillRect(sx, sy, 2, 2);
      }
      // Retro cassette player
      ctx.fillStyle = "#28f0e8"; ctx.fillRect(100, 178, 18, 6);
      ctx.fillStyle = "#100c20"; ctx.fillRect(102, 180, 14, 2);

      // Iconic VA-11 Hall-A Tribute: Pixel BLACK CAT perched on railing with swishing tail & blinking eyes!
      const catX = 166, catY = ry - 15;
      ctx.fillStyle = "#120c20";
      ctx.fillRect(catX, catY + 5, 11, 10);       // Sitting body
      ctx.fillRect(catX + 1, catY, 9, 6);         // Head
      ctx.fillRect(catX + 1, catY - 2, 2, 2);     // Left ear
      ctx.fillRect(catX + 8, catY - 2, 2, 2);     // Right ear
      // Swishing pixel tail!
      const tWag = Math.round(Math.sin(t * 2.4) * 3);
      ctx.fillRect(catX - 4, catY + 11, 4, 2);
      ctx.fillRect(catX - 7, catY + 8 + tWag, 3, 4);
      // Blinking golden cat eyes!
      if (Math.sin(t * 0.9) > -0.88) {
        ctx.fillStyle = "#ffe052";
        ctx.fillRect(catX + 3, catY + 2, 1, 1);
        ctx.fillRect(catX + 7, catY + 2, 1, 1);
      }

      // Refined Pixel Bartender/Traveler Silhouette leaning gracefully on right railing watching sunrise!
      const tx = 318, ty = 128;
      const wind = Math.round(Math.sin(t * 3.5) * 2);
      ctx.fillStyle = "#140e24";
      // Rounded pixel head + neck + natural sloped bomber-jacket shoulders
      ctx.fillRect(tx - 5, ty, 10, 2);
      ctx.fillRect(tx - 7, ty + 2, 14, 11);
      ctx.fillRect(tx - 5, ty + 13, 10, 2);
      ctx.fillRect(tx - 3, ty + 15, 6, 3);          // Neck
      ctx.fillRect(tx - 11, ty + 18, 22, 4);        // Sloped shoulders
      ctx.fillRect(tx - 13, ty + 22, 26, 22);       // Bomber jacket upper torso + leaning elbows
      ctx.fillRect(tx - 10, ty + 44, 21, 38);       // Lower silhouette
      // Warm sunrise rim light along crown & left shoulder
      ctx.fillStyle = "#ffca9e";
      ctx.fillRect(tx - 5, ty, 10, 1);
      ctx.fillRect(tx - 7, ty + 2, 1, 9);
      ctx.fillRect(tx - 11, ty + 18, 1, 4);
      ctx.fillRect(tx - 13, ty + 22, 1, 20);
      // Wind-blown pixel hair locks & fluttering magenta scarf!
      ctx.fillStyle = "#140e24";
      ctx.fillRect(tx + 6, ty + 3, 7 + wind, 3);
      ctx.fillRect(tx + 7, ty + 7, 10 - wind, 3);
      ctx.fillRect(tx + 6, ty + 10, 6 + (wind >> 1), 2);
      ctx.fillStyle = "#ff2a85";
      ctx.fillRect(tx - 6, ty + 16, 15, 4);
      ctx.fillRect(tx + 8, ty + 17 + (wind >> 1), 14, 3);
      ctx.fillRect(tx + 21, ty + 19 + wind, 10, 2);

      this.drawPixelBirds(ctx, t, false);
      this.drawDialogueBox(ctx, shot.speaker, shot.line, dt / durShot, t, shot.flare);
    }

    // =========================================================================
    // SCENE G: EXPLOSIVE PIXEL GOLDEN SUNRISE CLIMAX (2:38.15 Final Drop!)
    // =========================================================================
    renderPixelSunrise(ctx, t, dt, durShot, audio, title, sub) {
      const hor = 166;
      const sunX = 240, sunY = (118 - (dt / durShot) * 14) | 0;
      this.fillDitheredSky([28, 76, 156], [238, 108, 68], [255, 208, 92], 0, hor, sunX, sunY, [255, 228, 120], 0.95);
      this.fillPixelOcean(hor, [248, 156, 62], [32, 20, 42], sunX, [255, 238, 138], t, audio.beat);
      ctx.putImageData(this.imgData, 0, 0);

      // Pixel Volumetric God Rays radiating behind the Glitch City skyline!
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      for (let i = 0; i < 12; i++) {
        const ang = -Math.PI + (i / 11) * Math.PI + Math.sin(t * 0.4 + i) * 0.04;
        ctx.fillStyle = `rgba(255, 230, 128, ${0.14 + audio.beat * 0.12})`;
        ctx.beginPath();
        ctx.moveTo(sunX, sunY);
        ctx.lineTo(sunX + Math.cos(ang - 0.06) * 320, sunY + Math.sin(ang - 0.06) * 320);
        ctx.lineTo(sunX + Math.cos(ang + 0.06) * 320, sunY + Math.sin(ang + 0.06) * 320);
        ctx.closePath();
        ctx.fill();
      }
      ctx.restore();

      // Giant Incandescent Pixel Sun Disc!
      const sr = (34 + audio.beat * 3) | 0;
      ctx.fillStyle = "#ffe888";
      ctx.beginPath(); ctx.arc(sunX, sunY, sr + 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fffbe0";
      ctx.beginPath(); ctx.arc(sunX, sunY, sr, 0, Math.PI * 2); ctx.fill();

      this.drawPixelClouds(ctx, t, 1.0, hor - 34);
      this.drawPixelSkyline(ctx, CITY_MID, hor, "#261426", "#ffe078", "#fff0a0", t * 3, t, audio.beat, false);
      this.drawPixelSkyline(ctx, CITY_NEAR, hor + 2, "#140b18", "#ffcf58", "#ffe488", t * 6, t, audio.beat, false);
      this.drawPixelBirds(ctx, t, true);

      // Dramatic Retro Pixel Title Stamp
      if (title) this.drawPixelTitleStamp(ctx, title, sub, "#ffe066");
    }

    // =========================================================================
    // LIVE 3-PANEL DIAGONAL PIXEL TRIPTYCH (3 Real-Time Pixel Worlds at Once!)
    // =========================================================================
    renderPixelTriptych(ctx, shot, t, dt, dawn, audio) {
      const beatSec = 60 / 85.0;
      // Render 3 live pixel feeds into offscreen 480x270 buffers!
      this.renderPixelBridge(this.bufs[0].g, t, dawn, audio, null, null);
      this.renderPixelHighway(this.bufs[1].g, t, dawn, audio, null, null);
      this.renderPixelOutrun(this.bufs[2].g, t, audio, null, null);

      ctx.fillStyle = "#080512";
      ctx.fillRect(0, 0, PW, PH);

      const slant = 28;
      const xs = [
        { x0: -20, x1: 168 },
        { x0: 172, x1: 318 },
        { x0: 322, x1: 500 }
      ];
      for (let i = 0; i < 3; i++) {
        const pAnim = easeOutBack(clamp((dt - i * beatSec * 0.45) / 0.30, 0, 1));
        if (pAnim <= 0.01) continue;
        const sy = Math.round((1 - pAnim) * (i % 2 === 0 ? -60 : 60));
        const { x0, x1 } = xs[i];
        ctx.save();
        ctx.translate(0, sy);
        ctx.beginPath();
        ctx.moveTo(x0 + slant, 18); ctx.lineTo(x1 + slant, 18);
        ctx.lineTo(x1 - slant, PH - 18); ctx.lineTo(x0 - slant, PH - 18);
        ctx.closePath();
        ctx.save();
        ctx.clip();
        ctx.drawImage(this.bufs[i].c, 0, 0);
        ctx.restore();
        ctx.strokeStyle = i === 1 ? shot.flare : "#ffffff";
        ctx.lineWidth = 2;
        ctx.stroke();

        // Channel badge
        ctx.fillStyle = "#0c081a";
        ctx.fillRect(x0 + slant + 5, 22, 26, 10);
        ctx.fillStyle = "#28f0e8";
        ctx.font = "bold 7px 'Consolas', monospace";
        ctx.textAlign = "left";
        ctx.fillText(`CH0${i + 1}`, x0 + slant + 8, 29);
        ctx.restore();
      }
      this.drawPixelTitleStamp(ctx, shot.title, shot.sub, shot.flare);
    }

    drawPixelTitleStamp(ctx, title, sub, accent) {
      const bx = 14, by = 224;
      ctx.fillStyle = "rgba(10, 6, 22, 0.84)";
      ctx.fillRect(bx, by, Math.min(265, title.length * 12 + 24), 32);
      ctx.fillStyle = accent;
      ctx.fillRect(bx, by, 3, 32);
      ctx.font = "bold 16px 'Consolas', monospace";
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "left";
      ctx.fillText(title, bx + 9, by + 16);
      ctx.font = "bold 7px 'Consolas', monospace";
      ctx.fillStyle = accent;
      ctx.fillText(sub || "", bx + 9, by + 27);
    }

    drawTopBarHUD(ctx, t, dur, audio, accent) {
      if (t < 13.5 || t > 206.0) return;
      const mTotal = lerp(4 * 60 + 32, 6 * 60 + 24, clamp(t / dur, 0, 1));
      const clk = `${String(Math.floor(mTotal / 60)).padStart(2, "0")}:${String(Math.floor(mTotal % 60)).padStart(2, "0")} AM`;

      ctx.fillStyle = "rgba(10, 6, 22, 0.82)";
      ctx.fillRect(8, 5, 62, 11);
      ctx.fillStyle = accent;
      ctx.fillRect(11, 8, audio.beat > 0.45 ? 5 : 3, 5);
      ctx.font = "bold 8px 'Consolas', monospace";
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "left";
      ctx.fillText(clk, 19, 13);

      ctx.fillStyle = "rgba(10, 6, 22, 0.82)";
      ctx.fillRect(306, 5, 166, 11);
      ctx.textAlign = "right";
      ctx.fillStyle = "#28f0e8";
      ctx.fillText("BLOUME - SUNRISE IN THE CITY", 468, 13);
    }

    drawMiniPixelSpectrum(ctx, t, audio, accent) {
      if (t < 21 || t > 205) return;
      const cx = 240, by = 264;
      for (let i = 0; i < 20; i++) {
        const v = audio.spec[i] / 255;
        const h = Math.max(1, Math.round(v * 14 * (1 - i / 22)));
        ctx.fillStyle = accent;
        ctx.fillRect(cx + i * 4 + 2, by - h, 2, h);
        ctx.fillRect(cx - i * 4 - 4, by - h, 2, h);
      }
    }

    renderFrame(idx, audioData) {
      const fps = audioData.fps;
      const t = idx / fps;
      const dur = audioData.duration;
      const audio = {
        rms: audioData.rms[idx] / 1000,
        kick: audioData.kick[idx] / 1000,
        snare: audioData.snare[idx] / 1000,
        beat: audioData.beat[idx] / 1000,
        high: audioData.high[idx] / 1000,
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
      const dawn = lerp(shot.dawn0, shot.dawn1, prog);

      const ctx = this.ctx;
      ctx.imageSmoothingEnabled = false;

      let glitch = (shot.punch && dt < 0.24) ? Math.pow(1 - dt / 0.24, 1.5) * 0.9 : 0;
      let impact = 0;
      let flash = (shot.punch && dt < 0.45) ? Math.pow(1 - dt / 0.45, 2.2) * (shot.mode === "PIXEL_SUNRISE" ? 0.95 : 0.52) : 0;
      let crtOff = (t > dur - 1.8) ? smoothstep(dur - 1.8, dur - 0.15, t) : 0;

      if (shot.mode === "BAR_INTRO" || shot.mode === "BAR_MIXING" || shot.mode === "BAR_PARTY" || shot.mode === "BAR_MORNING") {
        this.renderValhallaBar(ctx, shot, t, dt, durShot, dawn, audio, shot.mode === "BAR_PARTY");
      } else if (shot.mode === "PIXEL_BLUEPRINT") {
        this.renderPixelBlueprint(ctx, shot, t, dt, durShot, audio, false);
        if (durShot - dt < 0.08) impact = 2.0;
      } else if (shot.mode === "PIXEL_GOLD_BUILD") {
        this.renderPixelBlueprint(ctx, shot, t, dt, durShot, audio, true);
        if (durShot - dt < 0.11) impact = (idx % 2 === 0) ? 2.0 : 1.0;
      } else if (shot.mode === "PIXEL_HIGHWAY") {
        this.renderPixelHighway(ctx, t, dawn, audio, shot.title, shot.sub);
      } else if (shot.mode === "PIXEL_BRIDGE") {
        this.renderPixelBridge(ctx, t, dawn, audio, shot.title, shot.sub);
      } else if (shot.mode === "PIXEL_OUTRUN") {
        this.renderPixelOutrun(ctx, t, audio, shot.title, shot.sub);
      } else if (shot.mode === "BALCONY_CAT") {
        this.renderBalconyCat(ctx, shot, t, dt, durShot, dawn, audio);
      } else if (shot.mode === "PIXEL_SUNRISE") {
        this.renderPixelSunrise(ctx, t, dt, durShot, audio, shot.title, shot.sub);
      } else if (shot.mode === "PIXEL_TRIPTYCH") {
        this.renderPixelTriptych(ctx, shot, t, dt, dawn, audio);
      } else if (shot.mode === "PIXEL_MONTAGE") {
        const wi = Math.min(shot.words.length - 1, Math.floor(prog * shot.words.length));
        const subMode = wi % 3;
        if (subMode === 0) this.renderPixelHighway(ctx, t, dawn, audio, null, null);
        else if (subMode === 1) this.renderPixelOutrun(ctx, t, audio, null, null);
        else this.renderPixelBridge(ctx, t, dawn, audio, null, null);
        glitch = 0.55;
        ctx.font = "bold 54px 'Consolas', monospace";
        ctx.textAlign = "center";
        ctx.fillStyle = "#10081c"; ctx.fillText(shot.words[wi], 242, 148);
        ctx.fillStyle = "#ffffff"; ctx.fillText(shot.words[wi], 240, 146);
        if (durShot - dt < 0.11) impact = (idx % 2 === 0) ? 2.0 : 1.0;
      }

      // Top Minimal Pixel Clock + Bottom Subtle Pixel Equalizer
      this.drawTopBarHUD(ctx, t, dur, audio, shot.flare);
      if (shot.mode !== "BAR_INTRO" && shot.mode !== "BAR_MIXING" && shot.mode !== "BAR_PARTY" && shot.mode !== "BAR_MORNING" && shot.mode !== "BALCONY_CAT") {
        this.drawMiniPixelSpectrum(ctx, t, audio, shot.flare);
      }

      // Opening Fade-In from Black
      if (t < 2.6) {
        ctx.fillStyle = `rgba(6, 4, 14, ${1 - easeOutCubic(t / 2.6)})`;
        ctx.fillRect(0, 0, PW, PH);
      }

      // Closing Credits Overlay right before CRT Power-Off (3:22 - 3:29.5)
      if (t >= 202.0 && t <= 209.6) {
        const aC = smoothstep(202.5, 204.2, t) * (1 - smoothstep(208.0, 209.5, t));
        ctx.save();
        ctx.globalAlpha = aC;
        ctx.fillStyle = "rgba(10, 6, 22, 0.82)";
        ctx.fillRect(96, 70, 288, 52);
        ctx.fillStyle = "#ffd85e";
        ctx.fillRect(96, 70, 288, 1); ctx.fillRect(96, 121, 288, 1);
        ctx.textAlign = "center";
        ctx.font = "bold 16px 'Consolas', monospace";
        ctx.fillStyle = "#ffffff";
        ctx.fillText("SUNRISE IN THE CITY", 240, 92);
        ctx.font = "bold 8px 'Consolas', monospace";
        ctx.fillStyle = "#ffd85e";
        ctx.fillText("BLOUME  ·  DREAM JOURNEY EP", 240, 105);
        ctx.fillStyle = "#28f0e8";
        ctx.fillText("PIXEL CYBERPUNK PV // CODE + BLENDER 5.2", 240, 116);
        ctx.restore();
      }

      return {
        t, beat: audio.beat, kick: audio.kick, rms: audio.rms,
        glitch, impact, flash, crtOff,
        flashCol: shot.mode === "PIXEL_SUNRISE" ? [1.0, 0.90, 0.58] : [1.0, 0.35, 0.72]
      };
    }
  }

  global.PixelArtEngine = PixelArtEngine;
})(window);
