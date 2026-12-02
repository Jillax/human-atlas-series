// 1080p (1920x1080) Three.js + Custom GLSL Cinema, Radial Zoom-Punch, Impact Frame & Synthwave 3D Grid Engine
// Inspired by mexicat/pdoom-video deterministic time-driven rendering architecture.
(function (global) {
  const W = 1920;
  const H = 1080;

  function hash(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  }

  function createBokehTexture() {
    const c = document.createElement("canvas");
    c.width = 128; c.height = 128;
    const g = c.getContext("2d");
    const grad = g.createRadialGradient(64, 64, 2, 64, 64, 60);
    grad.addColorStop(0.0, "rgba(255,255,255,1.0)");
    grad.addColorStop(0.26, "rgba(255,248,238,0.75)");
    grad.addColorStop(0.60, "rgba(255,220,190,0.18)");
    grad.addColorStop(1.0, "rgba(255,200,160,0.0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }

  const VERT = `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }
  `;

  // Master 1080p GLSL Shader:
  // Supports:
  // - 2.5D Camera Transform + Water Shimmer
  // - Radial Zoom-Punch Motion Blur on Beat Drops!
  // - RGB Chromatic Glitch & Beat Split
  // - Golden-Hour Relighting (Night -> Radiant Morning)
  // - Sakuga Anime Impact Frame (High-Contrast Black/White Invert Flash!)
  // - Procedural GLSL Outrun Synthwave 3D Neon Grid + Striped Sun background mode!
  const MASTER_FRAG = `
    precision highp float;
    varying vec2 vUv;

    uniform sampler2D uTexA;
    uniform sampler2D uTexB;
    uniform float uMix;
    uniform float uTime;

    uniform vec4 uCamA;      // (scale, panX, panY, rot)
    uniform vec4 uCamB;
    uniform float uRelightA;
    uniform float uRelightB;

    uniform float uBeat;
    uniform float uKick;
    uniform float uSnare;
    uniform float uRms;
    uniform float uZoomBlur;   // Radial zoom-punch blur strength (0..1)
    uniform float uGlitch;     // Horizontal RGB glitch tear (0..1)
    uniform float uImpact;     // >0.5 triggers anime B&W invert impact frame!
    uniform float uBlurBg;     // Soft bokeh blur for viewfinder background
    uniform float uSynthMode;  // 0 = anime plate, 1 = procedural GLSL Outrun 3D neon grid & sun
    uniform float uFlash;
    uniform vec3 uFlashColor;
    uniform vec3 uTint;

    float rand(vec2 co) {
      return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
    }

    vec2 xformUv(vec2 uv, vec4 cam) {
      vec2 p = uv - 0.5;
      float c = cos(cam.w);
      float s = sin(cam.w);
      p = mat2(c, -s, s, c) * p;
      p /= max(0.01, cam.x);
      p -= vec2(cam.y, cam.z);
      return p + 0.5;
    }

    vec3 goldenRelight(vec3 col, vec2 uv, float amt) {
      if (amt <= 0.001) return col;
      float lum = dot(col, vec3(0.299, 0.587, 0.114));
      vec3 g = vec3(
        pow(clamp(col.r * 1.18 + lum * 0.35, 0.0, 1.0), 0.89),
        pow(clamp(col.g * 1.02 + lum * 0.22, 0.0, 1.0), 0.96),
        pow(clamp(col.b * 0.70 + lum * 0.08, 0.0, 1.0), 1.08)
      );
      float sd = length((uv - vec2(0.54, 0.56)) * vec2(1.0, 1.35));
      g += vec3(1.0, 0.78, 0.42) * exp(-sd * 2.3) * 0.44;
      g = mix(g, g + vec3(0.08, 0.05, 0.03), 1.0 - lum);
      return mix(col, clamp(g, 0.0, 1.0), amt);
    }

    // Ultra-crisp procedural GLSL Synthwave 3D Neon Grid + Striped Outrun Sunrise
    vec3 renderSynthwave3D(vec2 uv) {
      vec2 p = (uv - vec2(0.5, 0.46)) * vec2(1.7778, 1.0);
      vec3 col = vec3(0.03, 0.02, 0.09);

      if (p.y > 0.0) {
        // Sky gradient: deep cyber indigo -> magenta -> warm amber horizon
        vec3 skyTop = vec3(0.04, 0.03, 0.14);
        vec3 skyMid = vec3(0.46, 0.09, 0.38);
        vec3 skyHor = vec3(1.00, 0.46, 0.34);
        col = mix(skyHor, skyMid, smoothstep(0.0, 0.24, p.y));
        col = mix(col, skyTop, smoothstep(0.20, 0.62, p.y));

        // Smooth circular twinkling stars (zero pixelation!)
        vec2 stUv = uv * vec2(120.0, 68.0);
        vec2 stGrid = floor(stUv);
        vec2 stLocal = fract(stUv) - 0.5;
        float st = rand(stGrid);
        if (st > 0.965) {
          float starDot = smoothstep(0.26, 0.04, length(stLocal));
          float tw = 0.45 + 0.55 * sin(uTime * 3.8 + st * 90.0);
          col += vec3(0.88, 0.94, 1.0) * starDot * tw * smoothstep(0.08, 0.40, p.y);
        }

        // Giant Outrun Striped Rising Sun
        vec2 sunC = vec2(0.0, 0.17 + uBeat * 0.012);
        float dSun = length(p - sunC);
        float sunR = 0.21 + uKick * 0.012;
        if (dSun < sunR) {
          float sy = (p.y - (sunC.y - sunR)) / (2.0 * sunR);
          vec3 sunCol = mix(vec3(1.0, 0.16, 0.52), vec3(1.0, 0.94, 0.42), sy);
          // Classic horizontal slice bars in lower half of sun
          float stripe = step(0.16 + (1.0 - sy) * 0.42, fract(sy * 11.0 - uTime * 0.35));
          float mask = sy > 0.52 ? 1.0 : stripe;
          col = mix(col, sunCol, mask);
        }
        // Sun outer glow
        col += vec3(1.0, 0.32, 0.58) * exp(-dSun * 4.2) * (0.55 + uBeat * 0.35);

        // Distant silhouetted synth mountains
        float mH = 0.025 + 0.048 * abs(sin(p.x * 3.8 + 0.6)) * abs(cos(p.x * 1.9)) + 0.018 * sin(p.x * 11.0);
        if (p.y < mH) {
          col = vec3(0.06, 0.02, 0.14);
          // Glowing cyan mountain ridge highlight
          col += vec3(0.15, 0.85, 1.0) * smoothstep(0.008, 0.0, mH - p.y) * 0.85;
        }
      } else {
        // Infinite 3D Perspective Neon Highway Grid racing forward at 85 BPM!
        float depth = 0.26 / max(0.008, -p.y);
        float gx = p.x * depth;
        float gz = depth - uTime * 7.8;

        // Perspective grid lines (anti-aliased)
        float lx = abs(fract(gx * 0.85 + 0.5) - 0.5) / max(0.001, fwidth(gx * 0.85));
        float lz = abs(fract(gz * 0.65 + 0.5) - 0.5) / max(0.001, fwidth(gz * 0.65));
        float gridLine = 1.0 - min(min(lx, lz), 1.0);

        float fog = exp(-depth * 0.075);
        vec3 floorCol = vec3(0.03, 0.01, 0.08);
        // Sun reflection strip down the center of the floor
        float sunRefl = exp(-abs(p.x) * 6.5) * exp(-(-p.y) * 4.5);
        floorCol += vec3(1.0, 0.35, 0.55) * sunRefl * (0.55 + uBeat * 0.35);

        // Electric cyan & magenta neon grid glow
        vec3 neonCol = mix(vec3(0.08, 0.92, 1.0), vec3(1.0, 0.18, 0.78), smoothstep(0.0, 1.8, abs(p.x)));
        col = floorCol + neonCol * gridLine * fog * (1.25 + uKick * 0.55);
      }

      // Horizon neon laser line
      float hLine = exp(-abs(p.y) * 95.0);
      col += vec3(1.0, 0.62, 0.88) * hLine * (1.1 + uBeat * 0.5);
      return clamp(col, 0.0, 1.0);
    }

    vec3 samplePlate(vec2 uv, float ca) {
      vec2 uvA = xformUv(uv, uCamA);
      vec2 uvB = xformUv(uv, uCamB);
      vec2 dir = (uv - 0.5) * ca;

      vec3 cA = vec3(
        texture2D(uTexA, clamp(uvA + dir, 0.001, 0.999)).r,
        texture2D(uTexA, clamp(uvA, 0.001, 0.999)).g,
        texture2D(uTexA, clamp(uvA - dir, 0.001, 0.999)).b
      );
      vec3 cB = vec3(
        texture2D(uTexB, clamp(uvB + dir, 0.001, 0.999)).r,
        texture2D(uTexB, clamp(uvB, 0.001, 0.999)).g,
        texture2D(uTexB, clamp(uvB - dir, 0.001, 0.999)).b
      );
      cA = goldenRelight(cA, uvA, uRelightA);
      cB = goldenRelight(cB, uvB, uRelightB);
      return mix(cA, cB, uMix);
    }

    void main() {
      vec2 uv = vUv;

      // Optional horizontal VHS/Cyber Glitch Tear on beat transitions
      if (uGlitch > 0.01) {
        float band = floor(uv.y * 28.0);
        float rnd = rand(vec2(band, floor(uTime * 24.0)));
        if (rnd > 0.62) {
          uv.x += (rnd - 0.81) * 0.14 * uGlitch;
        }
      }

      float ca = 0.001 + uKick * 0.0055 + uGlitch * 0.018 + uZoomBlur * 0.012;
      vec3 col;

      if (uSynthMode > 0.99) {
        col = renderSynthwave3D(uv);
      } else {
        if (uZoomBlur > 0.02) {
          // 9-tap radial zoom-punch motion blur (Bilibili PV signature drop punch!)
          vec3 acc = vec3(0.0);
          vec2 toCenter = uv - 0.5;
          for (int i = 0; i < 9; i++) {
            float f = float(i) / 8.0;
            vec2 suv = uv - toCenter * f * 0.095 * uZoomBlur;
            acc += samplePlate(suv, ca);
          }
          col = acc / 9.0;
        } else if (uBlurBg > 0.02) {
          // Soft bokeh blur for viewfinder background
          vec3 acc = vec3(0.0);
          float r = 0.0085 * uBlurBg;
          acc += samplePlate(uv + vec2(-r, -r), ca);
          acc += samplePlate(uv + vec2( r, -r), ca);
          acc += samplePlate(uv + vec2(-r,  r), ca);
          acc += samplePlate(uv + vec2( r,  r), ca);
          acc += samplePlate(uv + vec2(0.0,  r * 1.4), ca);
          acc += samplePlate(uv + vec2(0.0, -r * 1.4), ca);
          acc += samplePlate(uv + vec2( r * 1.4, 0.0), ca);
          acc += samplePlate(uv + vec2(-r * 1.4, 0.0), ca);
          col = (acc / 8.0) * 0.52;
        } else {
          col = samplePlate(uv, ca);
        }

        if (uSynthMode > 0.01) {
          col = mix(col, renderSynthwave3D(uv), uSynthMode);
        }
      }

      // Optical halation on bright highlights
      vec3 bright = max(col - 0.60, 0.0) * (0.35 + uRms * 0.35 + uBeat * 0.32);
      col += bright * vec3(1.06, 0.96, 0.92);

      // Subtle emotional tint
      col = mix(col, col * (0.86 + 0.28 * uTint), 0.16);

      // Anime Sakuga Impact Frame (high-contrast stark monochrome / inverted flash!)
      if (uImpact > 0.5) {
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        float bw = smoothstep(0.32, 0.56, lum);
        col = (uImpact > 1.5) ? vec3(1.0 - bw) : vec3(bw);
      }

      // Light-leak / flash burst
      if (uFlash > 0.001) {
        float rad = 1.0 - length((vUv - vec2(0.5, 0.48)) * vec2(1.0, 1.2));
        col += uFlashColor * uFlash * clamp(rad + 0.52, 0.0, 1.3);
      }

      // Vignette
      float d = length((vUv - 0.5) * vec2(1.20, 1.0));
      col *= mix(0.66, 1.0, smoothstep(0.98, 0.36, d));

      // Fine 35mm grain
      col += (rand(vUv * vec2(1920.0, 1080.0) + fract(uTime * 17.31)) - 0.5) * 0.022;

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
    }
  `;

  class WebGLSynthEngine {
    constructor(canvas) {
      this.canvas = canvas;
      this.renderer = new THREE.WebGLRenderer({
        canvas,
        antialias: true,
        alpha: false,
        preserveDrawingBuffer: true
      });
      this.renderer.setSize(W, H, false);
      this.renderer.setPixelRatio(1);
      this.renderer.autoClear = false;

      this.scene = new THREE.Scene();
      this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
      this.mat = new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: MASTER_FRAG,
        uniforms: {
          uTexA: { value: null },
          uTexB: { value: null },
          uMix: { value: 1.0 },
          uTime: { value: 0.0 },
          uCamA: { value: new THREE.Vector4(1.05, 0, 0, 0) },
          uCamB: { value: new THREE.Vector4(1.05, 0, 0, 0) },
          uRelightA: { value: 0.0 },
          uRelightB: { value: 0.0 },
          uBeat: { value: 0.0 },
          uKick: { value: 0.0 },
          uSnare: { value: 0.0 },
          uRms: { value: 0.0 },
          uZoomBlur: { value: 0.0 },
          uGlitch: { value: 0.0 },
          uImpact: { value: 0.0 },
          uBlurBg: { value: 0.0 },
          uSynthMode: { value: 0.0 },
          uFlash: { value: 0.0 },
          uFlashColor: { value: new THREE.Vector3(1, 0.88, 0.65) },
          uTint: { value: new THREE.Vector3(1, 1, 1) }
        }
      });
      this.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat));

      // 3D Depth Soft Bokeh Particle Cloud
      this.fxScene = new THREE.Scene();
      this.fxCam = new THREE.PerspectiveCamera(55, W / H, 0.1, 300);
      this.fxCam.position.set(0, 0, 36);
      this._buildParticles();

      this.texMap = {};
    }

    _buildParticles() {
      const count = 190;
      const pos = new Float32Array(count * 3);
      this.pSeeds = [];
      for (let i = 0; i < count; i++) {
        const x = (hash(i * 3 + 1) - 0.5) * 90;
        const y = (hash(i * 3 + 2) - 0.5) * 52;
        const z = (hash(i * 3 + 3) - 0.5) * 48;
        pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
        this.pSeeds.push({ x, y, z, spd: 0.35 + hash(i * 7 + 1) * 1.35, ph: hash(i * 11 + 2) * 6.28 });
      }
      this.pGeo = new THREE.BufferGeometry();
      this.pGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.pMat = new THREE.PointsMaterial({
        size: 0.90,
        map: createBokehTexture(),
        color: 0xffdfa8,
        transparent: true,
        opacity: 0.45,
        blending: THREE.AdditiveBlending,
        depthWrite: false
      });
      this.fxScene.add(new THREE.Points(this.pGeo, this.pMat));
    }

    async loadTextures(names) {
      const loader = new THREE.TextureLoader();
      await Promise.all(names.map(name => new Promise((resolve, reject) => {
        loader.load(`../assets/scenes/${name}.jpg`, tex => {
          tex.minFilter = THREE.LinearFilter;
          tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          this.texMap[name] = tex;
          resolve();
        }, undefined, reject);
      })));
    }

    render(params) {
      const u = this.mat.uniforms;
      u.uTexA.value = this.texMap[params.texA] || this.texMap[params.texB];
      u.uTexB.value = this.texMap[params.texB];
      u.uMix.value = params.mix;
      u.uTime.value = params.t;
      u.uCamA.value.set(params.camA.s, params.camA.x, params.camA.y, params.camA.rot);
      u.uCamB.value.set(params.camB.s, params.camB.x, params.camB.y, params.camB.rot);
      u.uRelightA.value = params.relightA;
      u.uRelightB.value = params.relightB;
      u.uBeat.value = params.audio.beat;
      u.uKick.value = params.audio.kick;
      u.uSnare.value = params.audio.snare;
      u.uRms.value = params.audio.rms;
      u.uZoomBlur.value = params.zoomBlur;
      u.uGlitch.value = params.glitch;
      u.uImpact.value = params.impact;
      u.uBlurBg.value = params.blurBg;
      u.uSynthMode.value = params.synthMode;
      u.uFlash.value = params.flash;
      u.uFlashColor.value.set(params.flashCol[0], params.flashCol[1], params.flashCol[2]);
      u.uTint.value.set(params.tint[0] / 255, params.tint[1] / 255, params.tint[2] / 255);

      this.renderer.clear();
      this.renderer.render(this.scene, this.cam);

      if (params.showParticles) {
        const arr = this.pGeo.attributes.position.array;
        const sm = params.particleSpeed || 1.0;
        for (let i = 0; i < this.pSeeds.length; i++) {
          const s = this.pSeeds[i];
          arr[i * 3]     = ((s.x + params.t * 0.55 * s.spd + Math.sin(params.t * 0.8 + s.ph) * 0.8 + 45.0) % 90.0) - 45.0;
          arr[i * 3 + 1] = ((s.y + params.t * 0.85 * s.spd + 26.0) % 52.0) - 26.0;
          arr[i * 3 + 2] = ((s.z + params.t * 2.4 * sm * s.spd + 24.0) % 48.0) - 24.0;
        }
        this.pGeo.attributes.position.needsUpdate = true;
        const [fr, fg, fb] = params.flare;
        this.pMat.color.setRGB(fr / 255, fg / 255, fb / 255);
        this.pMat.opacity = Math.min(0.75, 0.16 + params.audio.rms * 0.35 + params.audio.high * 0.22);
        this.pMat.size = 0.85 + params.audio.high * 0.40;
        this.renderer.clearDepth();
        this.renderer.render(this.fxScene, this.fxCam);
      }
    }
  }

  global.WebGLSynthEngine = WebGLSynthEngine;
})(window);
