// 2K (2560x1440) Blender Grease-Pencil Aesthetic + Code-Driven Vector Anime Overlay
// Features: 10fps boiling hand-drawn cel lines, flapping vector bird flock,
// anime speed lines on highway chases, soft radial golden sunrise aura, anamorphic lens flares,
// emotion-reactive horizon silk spectrum, dynamic IMAX letterboxing, cinema typography.
(function (global) {
  const W = 2560;
  const H = 1440;

  function hash(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  }
  function easeInOutSine(t) {
    return -(Math.cos(Math.PI * Math.max(0, Math.min(1, t))) - 1) / 2;
  }
  function smoothstep(e0, e1, x) {
    const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0)));
    return t * t * (3 - 2 * t);
  }
  function lerp(a, b, t) { return a + (b - a) * t; }

  // Pre-build deterministic vector bird flock
  const BIRDS = [];
  for (let i = 0; i < 12; i++) {
    BIRDS.push({
      x0: hash(i * 5 + 1) * 1.15 - 0.08,
      y0: 0.17 + hash(i * 5 + 2) * 0.28,
      vx: 0.016 + hash(i * 7 + 1) * 0.018,
      scale: 0.58 + hash(i * 7 + 2) * 0.78,
      flapSpd: 5.2 + hash(i * 11 + 1) * 3.2,
      phase: hash(i * 13 + 3) * Math.PI * 2
    });
  }

  // Pre-build subtle rain streaks for intro scenes 1-2
  const RAIN = [];
  for (let i = 0; i < 100; i++) {
    RAIN.push({
      x: hash(i * 13 + 5),
      y: hash(i * 13 + 9),
      len: 22 + hash(i * 17 + 1) * 44,
      spd: 0.55 + hash(i * 19 + 3) * 0.65,
      alpha: 0.05 + hash(i * 23 + 7) * 0.12
    });
  }

  class GreasePencilLayer {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
    }

    jitter(seed, boilFrame, amp = 1.6) {
      return (hash(seed + boilFrame * 19.3) - 0.5) * 2.0 * amp;
    }

    getLetterboxBar(t) {
      if (t < 39.5) return 172; // 2.39:1 cinema intro
      if (t < 42.5) return lerp(172, 114, easeInOutSine((t - 39.5) / 3.0));
      if (t < 148.5) return 114;
      if (t < 151.5) return lerp(114, 34, easeInOutSine((t - 148.5) / 3.0)); // IMAX EXPANSION!
      if (t < 195.0) return 34;
      if (t < 199.0) return lerp(34, 156, easeInOutSine((t - 195.0) / 4.0));
      return 156;
    }

    formatDawnClock(t, dur) {
      const totalMinutes = lerp(4 * 60 + 32, 6 * 60 + 24, Math.min(1, t / dur));
      const h = Math.floor(totalMinutes / 60);
      const m = Math.floor(totalMinutes % 60);
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")} AM`;
    }

    // Animated flapping vector bird flock (Grease-Pencil subtle cel boiling line)
    drawBirdFlock(t, boilFrame, scene, opacity) {
      if (opacity <= 0.01) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = opacity;
      ctx.strokeStyle = scene.id >= 11 ? "rgba(75, 36, 22, 0.72)" : "rgba(42, 30, 62, 0.65)";
      ctx.lineCap = "round";

      for (let i = 0; i < BIRDS.length; i++) {
        const b = BIRDS[i];
        const bx = (((b.x0 + t * b.vx) % 1.24) - 0.12) * W;
        const by = (b.y0 + Math.sin(t * 0.7 + b.phase) * 0.022) * H;
        const flap = Math.sin(t * b.flapSpd + b.phase);
        const span = 17 * b.scale;
        const wingY = flap * 10 * b.scale;
        const jx = this.jitter(i * 3, boilFrame, 0.7);

        ctx.lineWidth = 2.2 * b.scale;
        ctx.beginPath();
        ctx.moveTo(bx - span + jx, by - wingY);
        ctx.quadraticCurveTo(bx - span * 0.4, by - Math.abs(wingY) * 0.35 - 3.5, bx, by);
        ctx.quadraticCurveTo(bx + span * 0.4, by - Math.abs(wingY) * 0.35 - 3.5, bx + span + jx, by - wingY);
        ctx.stroke();
      }
      ctx.restore();
    }

    // Subtle hand-drawn anime radial speed lines on high-energy highway drives
    drawAnimeSpeedLines(t, boilFrame, scene, audio) {
      const intensity = Math.max(0, (audio.arousal - 0.45) * 1.15 + audio.onset * 0.38);
      if (intensity <= 0.08) return;
      const ctx = this.ctx;
      const [fr, fg, fb] = scene.flare;

      ctx.save();
      ctx.globalCompositeOperation = "screen";
      ctx.translate(W / 2, H * 0.48);

      const lineCount = 38;
      for (let i = 0; i < lineCount; i++) {
        const ang = (i / lineCount) * Math.PI * 2 + this.jitter(i, boilFrame, 0.02);
        const rInner = 760 + hash(i * 7 + boilFrame * 3) * 320;
        const rOuter = 1520;
        const alpha = Math.min(0.32, intensity * (0.10 + hash(i * 11 + boilFrame) * 0.20));

        ctx.strokeStyle = `rgba(${fr}, ${fg}, ${fb}, ${alpha})`;
        ctx.lineWidth = 1.2 + hash(i * 5 + boilFrame) * 2.0;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * rInner, Math.sin(ang) * rInner);
        ctx.lineTo(Math.cos(ang) * rOuter, Math.sin(ang) * rOuter);
        ctx.stroke();
      }
      ctx.restore();
    }

    // Soft, seamless 360-degree sunrise atmospheric bloom (no harsh geometric wedge edges!)
    drawSunriseAura(t, sIdx, scene, audio) {
      if (sIdx < 3) return;
      const ctx = this.ctx;
      const sunriseStrength = smoothstep(3, 10.5, sIdx);
      const climaxBoost = (sIdx >= 10 && sIdx <= 12) ? 1.35 : 0.9;
      const pulse = 0.85 + audio.beat * 0.25 + audio.mid * 0.22;
      const alpha = Math.min(0.42, (0.08 + sunriseStrength * 0.18) * climaxBoost * pulse);

      const ox = W * (sIdx === 10 ? 0.50 : 0.52 + Math.sin(t * 0.16) * 0.04);
      const oy = H * (sIdx >= 10 ? 0.42 : 0.48);
      const [fr, fg, fb] = scene.flare;

      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const grad = ctx.createRadialGradient(ox, oy, 20, ox, oy, 1180);
      grad.addColorStop(0.0, `rgba(255, 246, 218, ${alpha})`);
      grad.addColorStop(0.28, `rgba(${fr}, ${fg}, ${fb}, ${alpha * 0.52})`);
      grad.addColorStop(0.62, `rgba(${fr}, ${fg}, ${fb}, ${alpha * 0.16})`);
      grad.addColorStop(1.0, `rgba(${fr}, ${fg}, ${fb}, 0)`);
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }

    drawAnamorphicFlare(t, scene, audio) {
      const energy = audio.high * 0.65 + audio.beat * 0.35;
      if (energy < 0.14) return;
      const ctx = this.ctx;
      const [r, g, b] = scene.flare;
      const yPos = H * (scene.id >= 11 ? 0.43 : 0.49) + Math.sin(t * 0.45) * 14;
      const alpha = Math.min(0.42, (energy - 0.12) * 0.40);
      const flareW = W * (0.52 + energy * 0.42);

      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const grad = ctx.createLinearGradient(W / 2 - flareW / 2, yPos, W / 2 + flareW / 2, yPos);
      grad.addColorStop(0, `rgba(${r},${g},${b},0)`);
      grad.addColorStop(0.32, `rgba(${r},${g},${b},${alpha * 0.42})`);
      grad.addColorStop(0.5, `rgba(255,252,244,${alpha * 0.90})`);
      grad.addColorStop(0.68, `rgba(${r},${g},${b},${alpha * 0.42})`);
      grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      ctx.fillStyle = grad;
      ctx.fillRect(W / 2 - flareW / 2, yPos - 3, flareW, 6);
      ctx.restore();
    }

    drawRain(t, scene) {
      if (scene.id > 2) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.strokeStyle = "rgba(175, 210, 255, 0.22)";
      ctx.lineWidth = 1.5;
      for (let i = 0; i < RAIN.length; i++) {
        const d = RAIN[i];
        const rx = ((d.x + t * 0.04 * d.spd) % 1.1 - 0.05) * W;
        const ry = ((d.y + t * 0.85 * d.spd) % 1.15 - 0.08) * H;
        ctx.globalAlpha = d.alpha * (scene.id === 1 ? 1.0 : 0.50);
        ctx.beginPath();
        ctx.moveTo(rx, ry);
        ctx.lineTo(rx - d.len * 0.18, ry + d.len);
        ctx.stroke();
      }
      ctx.restore();
    }

    drawHorizonSpectrum(t, scene, audio, barH) {
      const fadeIn = smoothstep(18, 25, t);
      const fadeOut = 1 - smoothstep(202, 209, t);
      const masterAlpha = fadeIn * fadeOut * 0.62;
      if (masterAlpha <= 0.01) return;

      const ctx = this.ctx;
      const spec = audio.spec;
      const count = spec.length;
      const centerX = W / 2;
      const baseY = H - barH - 28;
      const halfW = 620;
      const step = halfW / count;
      const [r, g, b] = scene.flare;

      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const lineGrad = ctx.createLinearGradient(centerX - halfW - 60, baseY, centerX + halfW + 60, baseY);
      lineGrad.addColorStop(0, `rgba(${r},${g},${b},0)`);
      lineGrad.addColorStop(0.5, `rgba(255,252,245,${masterAlpha * 0.55})`);
      lineGrad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      ctx.fillStyle = lineGrad;
      ctx.fillRect(centerX - halfW - 60, baseY, (halfW + 60) * 2, 1.5);

      for (let i = 0; i < count; i++) {
        const v = spec[i] / 255;
        const taper = 1 - Math.pow(i / count, 1.45);
        const h = Math.max(2, Math.pow(v, 1.35) * 58 * taper);
        const dx = (i + 0.5) * step;
        const a = masterAlpha * (0.28 + v * 0.72) * taper;

        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${a})`;
        ctx.fillRect(centerX + dx - 2, baseY - h, 4, h);
        ctx.fillRect(centerX - dx - 2, baseY - h, 4, h);

        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${a * 0.25})`;
        ctx.fillRect(centerX + dx - 2, baseY + 3, 4, h * 0.35);
        ctx.fillRect(centerX - dx - 2, baseY + 3, 4, h * 0.35);
      }
      ctx.restore();
    }

    drawTypography(t, dur, scene, sceneProgress, barH, audio) {
      const ctx = this.ctx;
      ctx.save();

      // Minimal Cinema HUD
      const hudFade = smoothstep(16, 20, t) * (1 - smoothstep(200, 206, t));
      if (hudFade > 0.01) {
        const yTop = barH + 46;
        ctx.globalAlpha = hudFade * 0.78;
        ctx.fillStyle = "#ffffff";
        ctx.shadowColor = "rgba(0,0,0,0.75)";
        ctx.shadowBlur = 16;

        ctx.font = "500 24px 'Consolas', 'Courier New', monospace";
        ctx.textAlign = "left";
        ctx.fillText(this.formatDawnClock(t, dur), 72, yTop);

        const locAlpha = smoothstep(0.05, 0.16, sceneProgress) * (1 - smoothstep(0.84, 0.96, sceneProgress));
        ctx.globalAlpha = hudFade * locAlpha * 0.66;
        ctx.font = "400 17px 'Segoe UI', 'Helvetica Neue', sans-serif";
        ctx.fillText(scene.loc, 72, yTop + 28);

        ctx.globalAlpha = hudFade * 0.60;
        ctx.textAlign = "right";
        ctx.font = "500 17px 'Segoe UI', 'Helvetica Neue', sans-serif";
        ctx.fillText("BLOUME  —  SUNRISE IN THE CITY", W - 72, yTop);

        const moodLabel = audio.arousal > 0.72 ? "CLIMAX // RADIANT" :
                          audio.arousal > 0.45 ? "DRIVE // AWAKENING" :
                          t > 108 && t < 142 ? "INTERLUDE // SERENE" : "PRE-DAWN // STILLNESS";
        ctx.globalAlpha = hudFade * 0.48;
        ctx.font = "400 14px 'Consolas', 'Courier New', monospace";
        ctx.fillText(moodLabel, W - 72, yTop + 26);
      }

      // Opening Cinema Title Card (0:03.5 -> 0:16.8) with soft dark readability scrim
      if (t >= 3.0 && t <= 17.5) {
        const aIn = smoothstep(3.5, 6.2, t);
        const aOut = 1 - smoothstep(13.8, 16.8, t);
        const a = aIn * aOut;
        const drift = lerp(18, 0, easeInOutSine(Math.min(1, (t - 3.5) / 13.0)));

        // Subtle radial scrim behind title for crisp cinema legibility
        const scrim = ctx.createRadialGradient(W / 2, H / 2 + 10, 40, W / 2, H / 2 + 10, 620);
        scrim.addColorStop(0, `rgba(4, 8, 22, ${a * 0.48})`);
        scrim.addColorStop(1, "rgba(4, 8, 22, 0)");
        ctx.fillStyle = scrim;
        ctx.fillRect(0, 0, W, H);

        ctx.globalAlpha = a;
        ctx.textAlign = "center";
        ctx.shadowColor = "rgba(15, 30, 70, 0.85)";
        ctx.shadowBlur = 24;

        ctx.fillStyle = "rgba(210, 230, 255, 0.92)";
        ctx.font = "500 28px 'Segoe UI', 'Helvetica Neue', sans-serif";
        ctx.fillText("B  L  O  U  M  E", W / 2, H / 2 - 64 + drift * 0.5);

        ctx.fillStyle = "rgba(255, 255, 255, 0.62)";
        ctx.fillRect(W / 2 - 78, H / 2 - 34 + drift * 0.5, 156, 2);

        ctx.fillStyle = "#ffffff";
        ctx.font = "300 92px 'Segoe UI Light', 'Helvetica Neue', sans-serif";
        ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 + 60 + drift);

        ctx.globalAlpha = a * 0.78;
        ctx.font = "400 21px 'Consolas', 'Courier New', monospace";
        ctx.fillStyle = "rgba(232, 240, 255, 0.92)";
        ctx.fillText("04:32 AM  →  06:24 AM   //   DREAM JOURNEY", W / 2, H / 2 + 116 + drift);
      }

      // Closing Cinema Credits (3:18 -> 3:30) with soft scrim
      if (t >= 198.0 && t <= 210.5) {
        const aIn = smoothstep(199.0, 202.0, t);
        const aOut = 1 - smoothstep(207.2, 209.8, t);
        const a = aIn * aOut;

        const scrim = ctx.createRadialGradient(W / 2, H / 2, 30, W / 2, H / 2, 580);
        scrim.addColorStop(0, `rgba(18, 12, 8, ${a * 0.42})`);
        scrim.addColorStop(1, "rgba(18, 12, 8, 0)");
        ctx.fillStyle = scrim;
        ctx.fillRect(0, 0, W, H);

        ctx.globalAlpha = a;
        ctx.textAlign = "center";
        ctx.shadowColor = "rgba(35, 18, 8, 0.85)";
        ctx.shadowBlur = 24;

        ctx.fillStyle = "#ffffff";
        ctx.font = "300 68px 'Segoe UI Light', 'Helvetica Neue', sans-serif";
        ctx.fillText("SUNRISE IN THE CITY", W / 2, H / 2 - 14);

        ctx.fillStyle = "rgba(255, 238, 214, 0.90)";
        ctx.font = "500 23px 'Segoe UI', 'Helvetica Neue', sans-serif";
        ctx.fillText("MUSIC BY BLOUME   ·   DREAM JOURNEY EP", W / 2, H / 2 + 44);
      }
      ctx.restore();
    }

    render(state) {
      const { idx, t, dur, sIdx, sProgress, scene, audio } = state;
      const ctx = this.ctx;
      const boilFrame = Math.floor(idx / 3);
      const barH = this.getLetterboxBar(t);

      ctx.clearRect(0, 0, W, H);

      // 1) Rain (intro blue hour)
      this.drawRain(t, scene);

      // 2) Seamless Sunrise Atmospheric Aura & Anamorphic Flares
      this.drawSunriseAura(t, sIdx, scene, audio);
      this.drawAnamorphicFlare(t, scene, audio);

      // 3) Vector Animated Flapping Bird Flock (Bay Bridge, Cloud Sea, Golden Climax, Panorama, Epilogue)
      if (sIdx === 3 || sIdx === 8 || sIdx === 10 || sIdx === 12 || sIdx === 13) {
        const birdAlpha = smoothstep(0.05, 0.2, sProgress) * (1 - smoothstep(0.85, 0.98, sProgress));
        this.drawBirdFlock(t, boilFrame, scene, birdAlpha * 0.86);
      }

      // 4) Anime Hand-Drawn Speed Lines on Highway Chases (Scenes 3, 5, 12)
      if (sIdx === 2 || sIdx === 4 || sIdx === 11) {
        this.drawAnimeSpeedLines(t, boilFrame, scene, audio);
      }

      // 5) Dynamic IMAX Cinema Letterbox
      ctx.fillStyle = "#030408";
      ctx.fillRect(0, 0, W, barH);
      ctx.fillRect(0, H - barH, W, barH);
      ctx.fillStyle = "rgba(255,255,255,0.09)";
      ctx.fillRect(0, barH, W, 1.5);
      ctx.fillRect(0, H - barH - 1.5, W, 1.5);

      // 6) Horizon Silk Spectrum & Cinema Typography
      this.drawHorizonSpectrum(t, scene, audio, barH);
      this.drawTypography(t, dur, scene, sProgress, barH, audio);

      // 7) Master Fade-In & Fade-Out
      let blackFade = 0;
      if (t < 3.2) blackFade = 1 - easeInOutSine(t / 3.2);
      else if (t > dur - 3.2) blackFade = easeInOutSine((t - (dur - 3.2)) / 3.2);
      if (blackFade > 0.001) {
        ctx.fillStyle = `rgba(3, 4, 8, ${blackFade})`;
        ctx.fillRect(0, 0, W, H);
      }
    }
  }

  global.GreasePencilLayer = GreasePencilLayer;
})(window);
