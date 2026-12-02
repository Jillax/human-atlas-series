// Three.js + WebGL 2K (2560x1440) Deterministic 2.5D Anime Cinema & GLSL Relighting Engine
// Inspired by mexicat/pdoom-video: every frame is a pure deterministic function of song time t.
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
  function lerp(a, b, t) { return a + (b - a) * t; }

  // Soft circular Bokeh sprite texture for 3D GPU particles (eliminates harsh square pixels)
  function createBokehTexture() {
    const c = document.createElement("canvas");
    c.width = 128; c.height = 128;
    const g = c.getContext("2d");
    const grad = g.createRadialGradient(64, 64, 2, 64, 64, 62);
    grad.addColorStop(0.0, "rgba(255, 255, 255, 1.0)");
    grad.addColorStop(0.28, "rgba(255, 250, 240, 0.72)");
    grad.addColorStop(0.62, "rgba(255, 230, 200, 0.20)");
    grad.addColorStop(1.0, "rgba(255, 210, 170, 0.0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }

  const PLATE_VERT = `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }
  `;

  // Custom 2K Cinema GLSL Shader:
  // - 2.5D Camera Choreography & Subtle Water/Atmosphere Shimmer
  // - Beat-Synced Subtle Chromatic Aberration
  // - Golden Hour Relighting Pass (for Sunrise Callbacks in Scenes 12-14)
  // - Optical Halation Bloom, Filmic S-Curve, Vignette, 35mm Fine Grain
  const PLATE_FRAG = `
    precision highp float;
    varying vec2 vUv;

    uniform sampler2D uTexA;
    uniform sampler2D uTexB;
    uniform float uMix;
    uniform float uTime;

    uniform vec4 uCamA;
    uniform vec4 uCamB;
    uniform float uRelightA;
    uniform float uRelightB;

    uniform float uBeat;
    uniform float uOnset;
    uniform float uRms;
    uniform float uArousal;
    uniform float uWarmth;
    uniform float uFlash;
    uniform vec3 uFlashColor;
    uniform vec3 uTint;

    vec2 transformUv(vec2 uv, vec4 cam, float waveAmt) {
      vec2 p = uv - 0.5;
      float c = cos(cam.w);
      float s = sin(cam.w);
      p = mat2(c, -s, s, c) * p;
      p /= cam.x;
      p -= vec2(cam.y, cam.z);
      // Subtle atmospheric heat/water shimmer in lower third
      float lower = smoothstep(0.38, 0.0, uv.y);
      p.x += sin(uv.y * 44.0 + uTime * 2.2) * 0.0007 * lower * waveAmt;
      return p + 0.5;
    }

    vec3 applyGoldenRelight(vec3 col, vec2 uv, float amt) {
      if (amt <= 0.001) return col;
      float lum = dot(col, vec3(0.299, 0.587, 0.114));
      // Transform cool night blues/purples into radiant golden morning hues while preserving detail
      vec3 golden = vec3(
        pow(clamp(col.r * 1.18 + lum * 0.34, 0.0, 1.0), 0.90),
        pow(clamp(col.g * 1.02 + lum * 0.22, 0.0, 1.0), 0.96),
        pow(clamp(col.b * 0.72 + lum * 0.08, 0.0, 1.0), 1.06)
      );
      // Add warm rising sun backlight gradient from upper-center horizon
      float sunDist = length((uv - vec2(0.54, 0.56)) * vec2(1.0, 1.35));
      float sunBloom = exp(-sunDist * 2.4) * 0.42;
      golden += vec3(1.0, 0.78, 0.42) * sunBloom;
      // Lift shadows softly for airy morning clarity
      golden = mix(golden, golden + vec3(0.08, 0.05, 0.03), 1.0 - lum);
      return mix(col, clamp(golden, 0.0, 1.0), amt);
    }

    vec3 sampleWithChroma(sampler2D tex, vec2 uv, float ca) {
      vec2 dir = (uv - 0.5) * ca;
      float r = texture2D(tex, clamp(uv + dir, 0.001, 0.999)).r;
      float g = texture2D(tex, clamp(uv, 0.001, 0.999)).g;
      float b = texture2D(tex, clamp(uv - dir, 0.001, 0.999)).b;
      return vec3(r, g, b);
    }

    float rand(vec2 co) {
      return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
    }

    void main() {
      float ca = (0.0008 + uOnset * 0.0036 + uBeat * 0.0016) * smoothstep(0.20, 0.92, uArousal);
      vec2 uvA = transformUv(vUv, uCamA, 0.5 + uRms * 0.5);
      vec2 uvB = transformUv(vUv, uCamB, 0.5 + uRms * 0.5);

      vec3 colA = applyGoldenRelight(sampleWithChroma(uTexA, uvA, ca), uvA, uRelightA);
      vec3 colB = applyGoldenRelight(sampleWithChroma(uTexB, uvB, ca), uvB, uRelightB);
      vec3 col = mix(colA, colB, uMix);

      // Soft cinema optical halation / bloom on highlights
      vec3 bright = max(col - 0.62, 0.0) * (0.38 + uRms * 0.36 + uBeat * 0.28);
      col += bright * vec3(1.06, 0.96, 0.90);

      // Subtle emotional color grade
      col = mix(col, col * (0.86 + 0.28 * uTint), 0.18);

      // Light-leak flash on major section transitions
      if (uFlash > 0.001) {
        float radial = 1.0 - length((vUv - vec2(0.5, 0.48)) * vec2(1.05, 1.25));
        col += uFlashColor * uFlash * clamp(radial + 0.48, 0.0, 1.25);
      }

      // Smooth cinema vignette
      float d = length((vUv - 0.5) * vec2(1.22, 1.0));
      float vig = smoothstep(0.98, 0.38, d);
      col *= mix(0.68 + uWarmth * 0.12, 1.0, vig);

      // Ultra-fine 35mm film grain
      float grain = (rand(vUv * vec2(2560.0, 1440.0) + fract(uTime * 13.37)) - 0.5) * 0.024;
      col += grain;

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
    }
  `;

  class WebGLWorld {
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

      // 1) 2.5D Anime Cinema Plate Scene
      this.plateScene = new THREE.Scene();
      this.plateCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
      this.plateMat = new THREE.ShaderMaterial({
        vertexShader: PLATE_VERT,
        fragmentShader: PLATE_FRAG,
        uniforms: {
          uTexA: { value: null },
          uTexB: { value: null },
          uMix: { value: 0.0 },
          uTime: { value: 0.0 },
          uCamA: { value: new THREE.Vector4(1.05, 0, 0, 0) },
          uCamB: { value: new THREE.Vector4(1.05, 0, 0, 0) },
          uRelightA: { value: 0.0 },
          uRelightB: { value: 0.0 },
          uBeat: { value: 0.0 },
          uOnset: { value: 0.0 },
          uRms: { value: 0.0 },
          uArousal: { value: 0.0 },
          uWarmth: { value: 0.0 },
          uFlash: { value: 0.0 },
          uFlashColor: { value: new THREE.Vector3(1, 0.85, 0.6) },
          uTint: { value: new THREE.Vector3(1, 1, 1) }
        }
      });
      this.plateScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.plateMat));

      // 2) 3D Depth Soft Bokeh Particle Cloud (real 3D Three.js depth parallax!)
      this.fxScene = new THREE.Scene();
      this.fxCam = new THREE.PerspectiveCamera(55, W / H, 0.1, 300);
      this.fxCam.position.set(0, 0, 36);
      this._buildSoftBokehParticles();

      this.texMap = {};
    }

    _buildSoftBokehParticles() {
      const count = 210;
      const pos = new Float32Array(count * 3);
      this.pSeeds = [];
      for (let i = 0; i < count; i++) {
        const x = (hash(i * 3 + 1) - 0.5) * 90;
        const y = (hash(i * 3 + 2) - 0.5) * 52;
        const z = (hash(i * 3 + 3) - 0.5) * 48;
        pos[i * 3] = x;
        pos[i * 3 + 1] = y;
        pos[i * 3 + 2] = z;
        this.pSeeds.push({ x, y, z, spd: 0.35 + hash(i * 7 + 1) * 1.25, ph: hash(i * 11 + 2) * 6.28 });
      }
      this.pGeo = new THREE.BufferGeometry();
      this.pGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.pMat = new THREE.PointsMaterial({
        size: 0.95,
        map: createBokehTexture(),
        color: 0xffdfa8,
        transparent: true,
        opacity: 0.45,
        blending: THREE.AdditiveBlending,
        depthWrite: false
      });
      this.particles = new THREE.Points(this.pGeo, this.pMat);
      this.fxScene.add(this.particles);
    }

    async loadKeyframes(files) {
      const uniqueFiles = [...new Set(files)];
      const loader = new THREE.TextureLoader();
      await Promise.all(uniqueFiles.map(file => new Promise((resolve, reject) => {
        loader.load("../assets/scenes/" + file, tex => {
          tex.minFilter = THREE.LinearFilter;
          tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          this.texMap[file] = tex;
          resolve();
        }, undefined, reject);
      })));
    }

    render(state) {
      const { t, sIdx, sProgress, prevProg, xfade, scene, prevScene, audio, flash, flashColor } = state;

      this.renderer.clear();

      const texA = this.texMap[(prevScene || scene).file];
      const texB = this.texMap[scene.file];

      const makeCamVec = (sc, prog) => {
        const p = easeInOutSine(prog);
        const c = sc.cam;
        const bump = audio.beat * 0.0075 + audio.sub * 0.0055;
        return new THREE.Vector4(
          lerp(c.s0, c.s1, p) + bump,
          lerp(c.x0, c.x1, p) + Math.sin(t * 0.40 + sc.id) * 0.0028,
          lerp(c.y0, c.y1, p) + Math.cos(t * 0.34 + sc.id) * 0.0020,
          lerp(-c.rot, c.rot, p) + Math.sin(t * 0.26 + sc.id) * 0.0014
        );
      };

      this.plateMat.uniforms.uTexA.value = texA;
      this.plateMat.uniforms.uTexB.value = texB;
      this.plateMat.uniforms.uMix.value = xfade;
      this.plateMat.uniforms.uTime.value = t;
      this.plateMat.uniforms.uCamA.value.copy(makeCamVec(prevScene || scene, prevProg));
      this.plateMat.uniforms.uCamB.value.copy(makeCamVec(scene, sProgress));
      this.plateMat.uniforms.uRelightA.value = (prevScene || scene).relight || 0.0;
      this.plateMat.uniforms.uRelightB.value = scene.relight || 0.0;
      this.plateMat.uniforms.uBeat.value = audio.beat;
      this.plateMat.uniforms.uOnset.value = audio.onset;
      this.plateMat.uniforms.uRms.value = audio.rms;
      this.plateMat.uniforms.uArousal.value = audio.arousal;
      this.plateMat.uniforms.uWarmth.value = audio.valence;
      this.plateMat.uniforms.uFlash.value = flash;
      this.plateMat.uniforms.uFlashColor.value.set(flashColor[0], flashColor[1], flashColor[2]);
      this.plateMat.uniforms.uTint.value.set(scene.tint[0] / 255, scene.tint[1] / 255, scene.tint[2] / 255);

      this.renderer.render(this.plateScene, this.plateCam);

      // Update 3D Soft Bokeh Particle Cloud
      const posAttr = this.pGeo.attributes.position;
      const arr = posAttr.array;
      const speedMult = (sIdx === 2 || sIdx === 4 || sIdx === 11) ? 3.8 : 1.0;
      for (let i = 0; i < this.pSeeds.length; i++) {
        const s = this.pSeeds[i];
        arr[i * 3]     = ((s.x + t * 0.55 * s.spd + Math.sin(t * 0.8 + s.ph) * 0.8 + 45.0) % 90.0) - 45.0;
        arr[i * 3 + 1] = ((s.y + t * 0.85 * s.spd + 26.0) % 52.0) - 26.0;
        arr[i * 3 + 2] = ((s.z + t * 2.2 * speedMult * s.spd + 24.0) % 48.0) - 24.0;
      }
      posAttr.needsUpdate = true;
      const [fr, fg, fb] = scene.flare;
      this.pMat.color.setRGB(fr / 255, fg / 255, fb / 255);
      this.pMat.opacity = Math.min(0.75, 0.16 + audio.rms * 0.36 + audio.high * 0.22);
      this.pMat.size = (sIdx >= 10 ? 1.25 : 0.82) + audio.high * 0.35;

      this.renderer.clearDepth();
      this.renderer.render(this.fxScene, this.fxCam);
    }
  }

  global.WebGLWorld = WebGLWorld;
})(window);
