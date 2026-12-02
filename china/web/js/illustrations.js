// High-craft editorial vector plates for China's 8 industrial sectors (fallback before real photos)
window.renderIndustryPlate = function (motif, accent) {
  const bg = "#101317";
  const grid = "rgba(255,255,255,0.055)";

  if (motif === "agri") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <defs><linearGradient id="g-ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${accent}" stop-opacity="0.22"/><stop offset="100%" stop-color="${accent}" stop-opacity="0.02"/></linearGradient></defs>
      <rect width="560" height="240" fill="url(#g-ag)"/>
      ${[0,1,2,3,4,5,6,7].map(i => `<path d="M ${-40 + i*85} 240 Q ${120 + i*50} 135 ${280 + (i-3.5)*28} 76" fill="none" stroke="${accent}" stroke-opacity="${0.18 + (i%3)*0.12}" stroke-width="1.6"/>`).join("")}
      <line x1="0" y1="76" x2="560" y2="76" stroke="${accent}" stroke-opacity="0.45" stroke-dasharray="4 4"/>
      <circle cx="445" cy="44" r="22" fill="${accent}" fill-opacity="0.2" stroke="${accent}" stroke-width="1.4"/>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">GRAIN SECURITY · 1.4 TRILLION JIN · SMART FARMLAND</text>
    </svg>`;
  }

  if (motif === "energy") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <g stroke="${grid}" stroke-width="1">
        ${[48,96,144,192].map(y => `<line x1="0" y1="${y}" x2="560" y2="${y}"/>`).join("")}
      </g>
      <path d="M 30 175 L 140 175 L 180 85 L 220 175 L 340 175 L 380 55 L 420 175 L 530 175" fill="none" stroke="${accent}" stroke-width="2.2" stroke-opacity="0.85"/>
      <path d="M 30 175 L 140 175 L 180 85 L 220 175 L 340 175 L 380 55 L 420 175 L 530 175 L 530 240 L 30 240 Z" fill="${accent}" fill-opacity="0.09"/>
      <circle cx="180" cy="85" r="5" fill="#fff"/><circle cx="380" cy="55" r="6" fill="${accent}"/>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">UHV ±1100kV · SOLAR / WIND / COAL-CHEM BASE</text>
    </svg>`;
  }

  if (motif === "materials") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <g transform="translate(280,115)" fill="none" stroke="${accent}" stroke-width="1.6">
        ${[-120,-60,0,60,120].map((dx,i) => `<polygon points="${dx},-40 ${dx+35},-20 ${dx+35},20 ${dx},40 ${dx-35},20 ${dx-35},-20" stroke-opacity="${0.35 + (i%2)*0.4}" fill="${accent}" fill-opacity="${i===2?0.16:0.04}"/>`).join("")}
        <circle cx="0" cy="0" r="14" stroke-dasharray="3 3" stroke="#fff"/>
      </g>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">LFP / NCM CELL · 1000+ GWh · SOLID-STATE BATTERY</text>
    </svg>`;
  }

  if (motif === "machinery") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <g transform="translate(200,118)" fill="none" stroke="${accent}" stroke-width="1.8">
        <circle r="58" stroke-dasharray="8 6"/><circle r="38" stroke-opacity="0.65"/><circle r="12" fill="${accent}" fill-opacity="0.8"/>
      </g>
      <g transform="translate(335,134)" fill="none" stroke="${accent}" stroke-opacity="0.7" stroke-width="1.6">
        <circle r="40" stroke-dasharray="6 5"/><circle r="20"/><circle r="7" fill="#fff"/>
      </g>
      <line x1="200" y1="118" x2="335" y2="134" stroke="rgba(255,255,255,0.3)" stroke-width="1.5"/>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">HEAVY MACHINERY · CNC · TBM · SMART PRODUCTION LINE</text>
    </svg>`;
  }

  if (motif === "mobility") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <path d="M 40 150 Q 160 72 340 86 T 520 142" fill="none" stroke="${accent}" stroke-width="2.4"/>
      <path d="M 40 165 Q 190 112 370 116 T 520 158" fill="none" stroke="${accent}" stroke-opacity="0.38" stroke-width="1.4"/>
      <circle cx="156" cy="156" r="24" fill="none" stroke="#fff" stroke-opacity="0.7" stroke-width="1.8"/>
      <circle cx="394" cy="156" r="24" fill="none" stroke="#fff" stroke-opacity="0.7" stroke-width="1.8"/>
      <line x1="20" y1="182" x2="540" y2="182" stroke="${accent}" stroke-opacity="0.35"/>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">NEV ECOSYSTEM · 12.8M+ UNITS/YR · GLOBAL #1 EXPORT</text>
    </svg>`;
  }

  if (motif === "digital") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <g transform="translate(280,114)">
        <rect x="-78" y="-58" width="156" height="116" rx="6" fill="${accent}" fill-opacity="0.1" stroke="${accent}" stroke-width="1.8"/>
        <rect x="-46" y="-32" width="92" height="64" rx="3" fill="${accent}" fill-opacity="0.22" stroke="${accent}" stroke-width="1.2"/>
        ${[-60,-30,0,30,60].map(x => `<line x1="${x}" y1="-58" x2="${x}" y2="-84" stroke="${accent}" stroke-opacity="0.65"/><line x1="${x}" y1="58" x2="${x}" y2="84" stroke="${accent}" stroke-opacity="0.65"/>`).join("")}
        ${[-36,0,36].map(y => `<line x1="-78" y1="${y}" x2="-112" y2="${y}" stroke="${accent}" stroke-opacity="0.65"/><line x1="78" y1="${y}" x2="112" y2="${y}" stroke="${accent}" stroke-opacity="0.65"/>`).join("")}
      </g>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">IC FAB · OSAT · EDA · 300mm WAFER ECOSYSTEM</text>
    </svg>`;
  }

  if (motif === "consumer") {
    return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="240" fill="${bg}"/>
      <g fill="none" stroke="${accent}">
        ${[0,1,2,3,4,5].map(i => `<path d="M 30 ${60 + i*22} C 160 ${25 + i*22}, 380 ${95 + i*22}, 530 ${60 + i*22}" stroke-opacity="${0.22 + i*0.12}" stroke-width="1.6"/>`).join("")}
      </g>
      <circle cx="280" cy="115" r="46" fill="${accent}" fill-opacity="0.12" stroke="${accent}" stroke-width="1.5"/>
      <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">CONSUMER BRANDS · SMART HOME · BIO-PHARMA</text>
    </svg>`;
  }

  return `<svg viewBox="0 0 560 240" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <rect width="560" height="240" fill="${bg}"/>
    <g stroke="${accent}" stroke-opacity="0.35" stroke-width="1.2">
      <line x1="90" y1="150" x2="220" y2="75"/><line x1="220" y1="75" x2="360" y2="110"/>
      <line x1="360" y1="110" x2="465" y2="62"/><line x1="90" y1="150" x2="360" y2="110"/>
      <line x1="220" y1="75" x2="465" y2="62"/>
    </g>
    ${[[90,150,7],[220,75,9],[360,110,8],[465,62,10]].map(([x,y,r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${accent}" fill-opacity="0.85"/><circle cx="${x}" cy="${y}" r="${r+8}" fill="none" stroke="${accent}" stroke-opacity="0.3"/>`).join("")}
    <text x="20" y="222" fill="rgba(255,255,255,0.45)" font-size="11" font-family="monospace">FINANCIAL HUBS · MEGA PORTS · GLOBAL SUPPLY CHAIN</text>
  </svg>`;
};
