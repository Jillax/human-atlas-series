// 1080p (1920x1080) Three.js + GLSL Trinitron CRT Phosphor Bloom, Scanline, Glitch & Power-Off Shader
// Upscales native 480x270 pixel art canvas by exact 4x integer nearest-neighbor with authentic PC-98 / VA-11 Hall-A glow!
(function (global) {
  const W = 1920;
  const H = 1080;

  const VERT = `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }
  `;

  const FRAG = `
    precision highp float;
    varying vec2 vUv;

    uniform sampler2D uPixelTex;
    uniform float uTime;
    uniform float uBeat;
    uniform float uKick;
    uniform float uRms;
    uniform float uGlitch;
    uniform float uImpact;
    uniform float uFlash;
    uniform vec3 uFlashColor;
    uniform float uCrtOff;    // 0.0 = normal, 0.0->1.0 = classic CRT power-off collapse!

    float hash21(vec2 p) {
      return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
    }

    // Gentle Trinitron barrel curvature (very subtle so UI stays super crisp!)
    vec2 crtCurve(vec2 uv) {
      vec2 p = uv * 2.0 - 1.0;
      vec2 off = abs(p.yx) / vec2(11.5, 9.5);
      p = p + p * off * off;
      return p * 0.5 + 0.5;
    }

    // Crisp nearest-neighbor sampling with optional subtle RGB subpixel chromatic pulse
    vec3 samplePixel(vec2 uv, float ca) {
      vec2 d = (uv - 0.5) * ca;
      float r = texture2D(uPixelTex, clamp(uv + d, 0.001, 0.999)).r;
      float g = texture2D(uPixelTex, clamp(uv, 0.001, 0.999)).g;
      float b = texture2D(uPixelTex, clamp(uv - d, 0.001, 0.999)).b;
      return vec3(r, g, b);
    }

    void main() {
      // Classic CRT Turn-Off Collapse at very end of song!
      if (uCrtOff > 0.001) {
        vec2 p = vUv - 0.5;
        float sy = mix(1.0, 0.004, smoothstep(0.0, 0.55, uCrtOff));
        float sx = mix(1.0, 0.002, smoothstep(0.45, 0.95, uCrtOff));
        vec2 cuv = vec2(p.x / max(0.001, sx), p.y / max(0.001, sy)) + 0.5;
        if (cuv.x < 0.0 || cuv.x > 1.0 || cuv.y < 0.0 || cuv.y > 1.0) {
          // Bright horizontal phosphor flash line during collapse
          float lineGlow = exp(-abs(p.y) * 180.0) * smoothstep(0.98, 0.25, uCrtOff) * smoothstep(abs(p.x) * 2.0, abs(p.x) * 2.0 - 0.05, sx);
          vec3 glow = vec3(0.75, 0.95, 1.0) * lineGlow * 1.4;
          gl_FragColor = vec4(clamp(glow, 0.0, 1.0), 1.0);
          return;
        }
        vec3 col = texture2D(uPixelTex, cuv).rgb + vec3(0.45, 0.65, 0.85) * smoothstep(0.1, 0.6, uCrtOff);
        gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
        return;
      }

      vec2 uv = crtCurve(vUv);
      if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        gl_FragColor = vec4(0.015, 0.012, 0.028, 1.0);
        return;
      }

      // Cyber VHS Glitch Band Slash on beat drops
      if (uGlitch > 0.01) {
        float row = floor(uv.y * 34.0);
        float rnd = hash21(vec2(row, floor(uTime * 24.0)));
        if (rnd > 0.65) {
          uv.x += (rnd - 0.82) * 0.14 * uGlitch;
        }
      }

      float ca = 0.0016 + uKick * 0.0055 + uGlitch * 0.018;
      vec3 col = samplePixel(uv, ca);

      // Authentic CRT Phosphor Glow (9-tap soft bloom on bright neon pixels!)
      vec3 bloom = vec3(0.0);
      float bx = 3.2 / 480.0;
      float by = 3.2 / 270.0;
      for (int ix = -1; ix <= 1; ix++) {
        for (int iy = -1; iy <= 1; iy++) {
          vec3 s = texture2D(uPixelTex, clamp(uv + vec2(float(ix) * bx, float(iy) * by), 0.001, 0.999)).rgb;
          bloom += max(s - 0.48, 0.0);
        }
      }
      bloom /= 9.0;
      col += bloom * (0.58 + uRms * 0.35 + uBeat * 0.25);

      // Crisp subtle CRT Scanlines aligned precisely to 270 native pixel rows (4 screen rows per pixel row)
      float scan = 0.90 + 0.10 * sin(vUv.y * 270.0 * 3.14159265 * 2.0);
      col *= scan;

      // Subtle Aperture Grille RGB phosphor triad micro-texture
      float grille = 0.97 + 0.03 * sin(vUv.x * 1920.0 * 1.0472);
      col *= grille;

      // Sakuga Pixel Invert Impact Frame on big drops!
      if (uImpact > 0.5) {
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        float bw = step(0.42, lum);
        col = (uImpact > 1.5) ? vec3(1.0 - bw) : vec3(bw);
      }

      // Drop Light Flash
      if (uFlash > 0.001) {
        float rad = 1.0 - length((vUv - vec2(0.5, 0.48)) * vec2(1.0, 1.2));
        col += uFlashColor * uFlash * clamp(rad + 0.55, 0.0, 1.3);
      }

      // Cozy CRT corner vignette
      float d = length((vUv - 0.5) * vec2(1.16, 1.0));
      col *= mix(0.68, 1.0, smoothstep(0.98, 0.38, d));

      // Subtle analog signal snow
      col += (hash21(vUv * vec2(480.0, 270.0) + fract(uTime * 23.1)) - 0.5) * 0.018;

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
    }
  `;

  class CRTPostEngine {
    constructor(outCanvas, pixelCanvas) {
      this.outCanvas = outCanvas;
      this.pixelCanvas = pixelCanvas;

      this.renderer = new THREE.WebGLRenderer({
        canvas: outCanvas,
        antialias: false,
        alpha: false,
        preserveDrawingBuffer: true
      });
      this.renderer.setSize(W, H, false);
      this.renderer.setPixelRatio(1);

      // Exact nearest-neighbor pixel texture!
      this.pixelTex = new THREE.CanvasTexture(pixelCanvas);
      this.pixelTex.minFilter = THREE.NearestFilter;
      this.pixelTex.magFilter = THREE.NearestFilter;
      this.pixelTex.generateMipmaps = false;

      this.mat = new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG,
        uniforms: {
          uPixelTex: { value: this.pixelTex },
          uTime: { value: 0 },
          uBeat: { value: 0 },
          uKick: { value: 0 },
          uRms: { value: 0 },
          uGlitch: { value: 0 },
          uImpact: { value: 0 },
          uFlash: { value: 0 },
          uFlashColor: { value: new THREE.Vector3(1, 0.85, 0.6) },
          uCrtOff: { value: 0 }
        }
      });

      this.scene = new THREE.Scene();
      this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
      this.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat));
    }

    render(p) {
      this.pixelTex.needsUpdate = true;
      const u = this.mat.uniforms;
      u.uTime.value = p.t;
      u.uBeat.value = p.beat;
      u.uKick.value = p.kick;
      u.uRms.value = p.rms;
      u.uGlitch.value = p.glitch;
      u.uImpact.value = p.impact;
      u.uFlash.value = p.flash;
      u.uFlashColor.value.set(p.flashCol[0], p.flashCol[1], p.flashCol[2]);
      u.uCrtOff.value = p.crtOff;
      this.renderer.render(this.scene, this.cam);
    }
  }

  global.CRTPostEngine = CRTPostEngine;
})(window);
