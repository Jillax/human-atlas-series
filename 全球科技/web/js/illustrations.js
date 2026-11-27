// Minimalist editorial scientific plates (SVG) for all 12 domain motifs
window.renderFieldIllustration = function (motif, accent) {
  const bg = "#121518";
  const grid = "rgba(255,255,255,0.06)";
  const muted = "rgba(255,255,255,0.28)";

  if (motif === "neural") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <defs><radialGradient id="g-n" cx="50%" cy="50%" r="55%"><stop offset="0%" stop-color="${accent}" stop-opacity="0.24"/><stop offset="100%" stop-color="${accent}" stop-opacity="0"/></radialGradient></defs>
      <rect width="460" height="256" fill="url(#g-n)"/>
      <g stroke="${accent}" stroke-opacity="0.3" stroke-width="1.2">
        ${[52,102,152,202].map(y1 => [40,84,128,172,216].map(y2 => `<line x1="82" y1="${y1}" x2="195" y2="${y2}"/>`).join("")).join("")}
        ${[40,84,128,172,216].map(y1 => [60,106,152,198].map(y2 => `<line x1="195" y1="${y1}" x2="305" y2="${y2}"/>`).join("")).join("")}
        ${[60,106,152,198].map(y1 => [92,164].map(y2 => `<line x1="305" y1="${y1}" x2="390" y2="${y2}"/>`).join("")).join("")}
      </g>
      <g>
        ${[52,102,152,202].map(y => `<circle cx="82" cy="${y}" r="5.5" fill="${bg}" stroke="${muted}" stroke-width="1.6"/>`).join("")}
        ${[40,84,128,172,216].map((y,i) => `<circle cx="195" cy="${y}" r="${i===2?8.5:6}" fill="${i===2?accent:bg}" stroke="${accent}" stroke-width="1.8"/>`).join("")}
        ${[60,106,152,198].map((y,i) => `<circle cx="305" cy="${y}" r="${i===1?7.5:5.5}" fill="${i===1?accent:bg}" stroke="${accent}" stroke-width="1.8"/>`).join("")}
        ${[92,164].map(y => `<circle cx="390" cy="${y}" r="7" fill="${accent}" fill-opacity="0.88"/>`).join("")}
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">ATTENTION(Q, K, V) = SOFTMAX(QKᵀ / √dₖ) V</text>
    </svg>`;
  }

  if (motif === "math") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g stroke="${grid}" stroke-width="1">
        ${[64,128,192].map(y => `<line x1="0" y1="${y}" x2="460" y2="${y}"/>`).join("")}
        ${[115,230,345].map(x => `<line x1="${x}" y1="0" x2="${x}" y2="256"/>`).join("")}
      </g>
      <g transform="translate(230,124)" fill="none">
        ${[0,15,30,45,60,75,90,105,120,135,150,165].map(a => `<ellipse rx="135" ry="44" transform="rotate(${a})" stroke="${accent}" stroke-opacity="0.22" stroke-width="1.1"/>`).join("")}
        <circle r="72" stroke="${accent}" stroke-width="1.8" stroke-dasharray="5 4"/>
        <circle r="6" fill="${accent}"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">∫_M K dA = 2π χ(M) · RIEMANNIAN MANIFOLD</text>
    </svg>`;
  }

  if (motif === "physics") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g transform="translate(230,124)" fill="none">
        <circle r="86" stroke="${muted}" stroke-width="1.2" stroke-dasharray="3 4"/>
        <ellipse rx="140" ry="46" transform="rotate(-24)" stroke="${accent}" stroke-width="1.8"/>
        <ellipse rx="140" ry="46" transform="rotate(24)" stroke="${accent}" stroke-width="1.6" stroke-opacity="0.7"/>
        <ellipse rx="140" ry="46" transform="rotate(84)" stroke="${muted}" stroke-width="1.2"/>
        <circle r="11" fill="${accent}" fill-opacity="0.85"/>
        <circle cx="116" cy="-48" r="5" fill="#fff"/>
        <circle cx="-102" cy="46" r="5" fill="${accent}"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">iℏ ∂ψ/∂t = Ĥψ · QUANTUM FIELD & SYMMETRY</text>
    </svg>`;
  }

  if (motif === "chem") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g transform="translate(230,122)" fill="none" stroke="${accent}" stroke-width="1.8">
        <polygon points="0,-54 47,-27 47,27 0,54 -47,27 -47,-27"/>
        <polygon points="94,-54 141,-27 141,27 94,54 47,27 47,-27" stroke-opacity="0.65"/>
        <polygon points="-94,-54 -47,-27 -47,27 -94,54 -141,27 -141,-27" stroke-opacity="0.65"/>
        <circle r="28" stroke-dasharray="4 3" stroke-opacity="0.6"/>
        <circle cx="0" cy="-54" r="5" fill="${accent}"/><circle cx="47" cy="27" r="5" fill="${accent}"/>
        <circle cx="-47" cy="27" r="5" fill="#fff"/><circle cx="94" cy="-54" r="5" fill="#fff"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">ΔG = ΔH − TΔS · MOLECULAR LATTICE & CATALYSIS</text>
    </svg>`;
  }

  if (motif === "litho") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <polygon points="75,38 145,38 128,112 92,112" fill="${accent}" fill-opacity="0.16"/>
      <polygon points="92,112 128,112 270,174 250,192" fill="${accent}" fill-opacity="0.22"/>
      <rect x="64" y="28" width="92" height="9" rx="2" fill="none" stroke="#E5E7EB" stroke-width="1.5"/>
      <ellipse cx="110" cy="115" rx="44" ry="8" fill="none" stroke="${accent}" stroke-width="1.8"/>
      <g transform="translate(290, 162)">
        <ellipse rx="112" ry="48" fill="#181C20" stroke="${accent}" stroke-width="1.8"/>
        <g stroke="${accent}" stroke-opacity="0.45" stroke-width="1">
          <line x1="-80" y1="-14" x2="80" y2="-14"/><line x1="-95" y1="0" x2="95" y2="0"/><line x1="-80" y1="14" x2="80" y2="14"/>
          <line x1="-45" y1="-34" x2="-45" y2="34"/><line x1="0" y1="-40" x2="0" y2="40"/><line x1="45" y1="-34" x2="45" y2="34"/>
        </g>
        <rect x="-20" y="-11" width="40" height="22" fill="${accent}" fill-opacity="0.32" stroke="${accent}" stroke-width="1.4"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">EUV λ = 13.5 nm · GAA 2nm · 300mm WAFER</text>
    </svg>`;
  }

  if (motif === "robotics") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g fill="none" stroke="${accent}" stroke-width="2">
        <path d="M90,206 L160,206 L160,188 L90,188 Z" fill="#181c20"/>
        <line x1="125" y1="188" x2="188" y2="108" stroke-width="4"/>
        <line x1="188" y1="108" x2="310" y2="76" stroke-width="3.2"/>
        <line x1="310" y1="76" x2="352" y2="128" stroke-width="2.4"/>
        <circle cx="125" cy="188" r="10" fill="${bg}"/>
        <circle cx="188" cy="108" r="11" fill="${accent}" fill-opacity="0.3"/>
        <circle cx="310" cy="76" r="8" fill="${bg}"/>
        <circle cx="352" cy="128" r="24" stroke-dasharray="4 4" stroke-opacity="0.5"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">6-DOF KINEMATICS · CLOSED-LOOP SERVO CONTROL</text>
    </svg>`;
  }

  if (motif === "fusion") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g transform="translate(230, 124)" fill="none">
        <ellipse rx="152" ry="76" stroke="${muted}" stroke-width="1.3"/>
        <ellipse rx="126" ry="61" stroke="${accent}" stroke-width="2.2"/>
        <ellipse rx="98" ry="46" stroke="${accent}" stroke-width="1.3" stroke-dasharray="6 4"/>
        <ellipse rx="64" ry="30" stroke="${muted}" stroke-width="1.3"/>
        ${[0,30,60,90,120,150].map(deg => `<ellipse rx="28" ry="68" transform="rotate(${deg})" stroke="${accent}" stroke-opacity="0.22" stroke-width="1.1"/>`).join("")}
        <circle r="9" fill="${accent}" fill-opacity="0.88"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">D + T → ⁴He (3.5 MeV) + n (14.1 MeV) · TOKAMAK</text>
    </svg>`;
  }

  if (motif === "energy") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g transform="translate(230,122)" fill="none">
        <rect x="-135" y="-56" width="270" height="112" rx="6" stroke="${muted}" stroke-width="1.4"/>
        <line x1="-10" y1="-56" x2="-10" y2="56" stroke="${accent}" stroke-dasharray="5 4" stroke-width="1.5"/>
        <rect x="-118" y="-38" width="90" height="76" fill="${accent}" fill-opacity="0.16" stroke="${accent}" stroke-width="1.5"/>
        <rect x="10" y="-38" width="108" height="76" fill="rgba(255,255,255,0.03)" stroke="${muted}" stroke-width="1.3"/>
        <path d="M-40,0 L48,0" stroke="${accent}" stroke-width="2.4"/>
        <polygon points="48,-6 60,0 48,6" fill="${accent}"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">ELECTROCHEMICAL & RENEWABLE ENERGY CONVERSION</text>
    </svg>`;
  }

  if (motif === "geothermal") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <path d="M0,72 Q120,60 230,74 T460,68" fill="none" stroke="#D1D5DB" stroke-width="1.5"/>
      <path d="M0,126 Q150,138 270,122 T460,132" fill="none" stroke="${muted}" stroke-width="1.2" stroke-dasharray="5 4"/>
      <path d="M0,180 Q140,166 260,182 T460,174" fill="none" stroke="${accent}" stroke-width="1.4" stroke-opacity="0.65"/>
      <path d="M168,68 L168,170 Q168,198 198,198 L262,198 Q292,198 292,170 L292,70" fill="none" stroke="${accent}" stroke-width="2.4"/>
      <rect x="150" y="38" width="160" height="26" rx="3" fill="#181C20" stroke="${accent}" stroke-width="1.3"/>
      <text x="230" y="55" text-anchor="middle" fill="#F3F4F6" font-size="10.5" font-family="monospace">EARTH SYSTEMS & EGS</text>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">LITHOSPHERE · HYDROSPHERE · CRYOSPHERE</text>
    </svg>`;
  }

  if (motif === "space") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g fill="none">
        <circle cx="115" cy="195" r="95" fill="#171b20" stroke="${muted}" stroke-width="1.4"/>
        <ellipse cx="220" cy="145" rx="185" ry="64" transform="rotate(-16 220 145)" stroke="${accent}" stroke-width="1.8" stroke-dasharray="6 4"/>
        <path d="M148,118 Q245,42 365,62" stroke="${accent}" stroke-width="2.4"/>
        <circle cx="365" cy="62" r="6" fill="${accent}"/>
        <circle cx="290" cy="108" r="3" fill="#fff"/>
        <circle cx="340" cy="152" r="2.5" fill="${muted}"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">Δv = vₑ ln(m₀/m_f) · REUSABLE ORBITAL LAUNCH</text>
    </svg>`;
  }

  if (motif === "ev") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g transform="translate(230,126)" fill="none">
        <path d="M-155,26 L-138,-14 L-62,-44 L64,-44 L136,-8 L158,26 Z" stroke="${accent}" stroke-width="2" fill="${accent}" fill-opacity="0.08"/>
        <rect x="-86" y="6" width="172" height="14" rx="2" fill="${accent}" fill-opacity="0.3" stroke="${accent}" stroke-width="1.2"/>
        <circle cx="-94" cy="30" r="22" fill="${bg}" stroke="#e5e7eb" stroke-width="2"/>
        <circle cx="96" cy="30" r="22" fill="${bg}" stroke="#e5e7eb" stroke-width="2"/>
        <path d="M158,-4 L205,-24 M158,4 L212,4 M158,12 L205,28" stroke="${accent}" stroke-opacity="0.55" stroke-width="1.4" stroke-dasharray="4 3"/>
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">800V POWERTRAIN · END-TO-END AUTONOMOUS MOBILITY</text>
    </svg>`;
  }

  if (motif === "bio") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g fill="none">
        <path d="M50,122 C110,48 170,196 230,122 C290,48 350,196 410,122" stroke="${accent}" stroke-width="2.4"/>
        <path d="M50,122 C110,196 170,48 230,122 C290,196 350,48 410,122" stroke="#d1d5db" stroke-opacity="0.55" stroke-width="2"/>
        ${[85,120,155,190,270,305,340,375].map(x => `<line x1="${x}" y1="88" x2="${x}" y2="156" stroke="${accent}" stroke-opacity="0.35" stroke-width="1.4"/>`).join("")}
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">CRISPR-Cas9 · mRNA · STRUCTURAL PROTEOMICS</text>
    </svg>`;
  }

  if (motif === "agri" || motif === "civil") {
    return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="460" height="256" fill="${bg}"/>
      <g fill="none" stroke="${accent}" stroke-width="1.6">
        <line x1="34" y1="184" x2="426" y2="184" stroke="#d1d5db" stroke-width="2"/>
        <line x1="138" y1="54" x2="138" y2="184" stroke-width="2.4"/>
        <line x1="322" y1="54" x2="322" y2="184" stroke-width="2.4"/>
        <path d="M34,184 Q138,54 230,154 Q322,54 426,184" stroke-width="2"/>
        ${[68,102,174,210,250,286,358,392].map(x => `<line x1="${x}" y1="128" x2="${x}" y2="184" stroke-opacity="0.4"/>`).join("")}
      </g>
      <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">${motif === "agri" ? "PRECISION AGRITECH · GENOMIC BREEDING" : "STRUCTURAL MECHANICS · MEGA-INFRASTRUCTURE"}</text>
    </svg>`;
  }

  // tropical default
  return `<svg viewBox="0 0 460 256" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <rect width="460" height="256" fill="${bg}"/>
    <g transform="translate(230, 124)" fill="none">
      <circle r="86" stroke="${muted}" stroke-width="1.3"/>
      <circle r="60" stroke="${accent}" stroke-width="1.2" stroke-dasharray="4 4"/>
      <circle cx="-34" cy="-20" r="22" stroke="${accent}" stroke-width="1.8" fill="${accent}" fill-opacity="0.12"/>
      <circle cx="-28" cy="-24" r="5" fill="${accent}"/>
      <circle cx="36" cy="16" r="25" stroke="${accent}" stroke-width="1.8" fill="${accent}" fill-opacity="0.1"/>
      <circle cx="43" cy="11" r="6" fill="${accent}"/>
    </g>
    <text x="18" y="240" fill="rgba(255,255,255,0.45)" font-size="10.5" font-family="monospace">VECTOR-BORNE PATHOGENS · GLOBAL HEALTH</text>
  </svg>`;
};
