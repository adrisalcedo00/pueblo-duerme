/**
 * Ilustraciones SVG estilo grabado medieval / códice iluminado para cada rol y ornamentos de UI.
 */
(function () {
  const FRAME_START = (accent = "#8b1e1e", bg = "#231710") => `
    <svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" class="medieval-role-svg">
      <defs>
        <radialGradient id="medBg_${accent.replace('#','')}" cx="50%" cy="45%" r="55%">
          <stop offset="0%" stop-color="#3a2618"/>
          <stop offset="100%" stop-color="${bg}"/>
        </radialGradient>
        <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#f5d98e"/>
          <stop offset="50%" stop-color="#c9973f"/>
          <stop offset="100%" stop-color="#8b6220"/>
        </linearGradient>
      </defs>
      <!-- Medallón heráldico exterior -->
      <circle cx="60" cy="60" r="56" fill="url(#medBg_${accent.replace('#','')})" stroke="url(#goldGrad)" stroke-width="3.5"/>
      <circle cx="60" cy="60" r="49" fill="none" stroke="${accent}" stroke-width="1.6" stroke-dasharray="4 2"/>
      <!-- Filigranas cardinales -->
      <path d="M60 3 L63 10 L60 13 L57 10 Z M60 117 L63 110 L60 107 L57 110 Z M3 60 L10 63 L13 60 L10 57 Z M117 60 L110 63 L107 60 L110 57 Z" fill="url(#goldGrad)"/>
  `;
  const FRAME_END = `</svg>`;

  const ROLE_SVGS = {
    "Lobo": FRAME_START("#991b1b", "#170d0d") + `
      <!-- Luna creciente sangrienta -->
      <path d="M76 24 A20 20 0 1 0 94 52 A16 16 0 1 1 76 24 Z" fill="#e2b96f" opacity="0.85"/>
      <!-- Cabeza de lobo heráldico -->
      <path d="M28 86 L34 56 L26 34 L45 45 L58 42 L70 30 L72 48 L92 56 L78 68 L86 76 L68 78 L60 92 Z"
            fill="#2b1e19" stroke="#e5c17b" stroke-width="2.4" stroke-linejoin="round"/>
      <!-- Colmillos y ojo carmesí -->
      <path d="M74 68 L77 75 L81 69 M68 70 L70 76 L73 70" fill="#f8fafc"/>
      <polygon points="57,53 66,51 62,58" fill="#ef4444"/>
      <path d="M38 64 Q48 60 56 66" stroke="#c9973f" stroke-width="1.6" fill="none"/>
    ` + FRAME_END,

    "Lobo Albino": FRAME_START("#38bdf8", "#0f1726") + `
      <!-- Corona de escarcha / luna helada -->
      <circle cx="60" cy="60" r="34" fill="none" stroke="#7dd3fc" stroke-width="1" opacity="0.4"/>
      <path d="M46 25 L53 33 L60 22 L67 33 L74 25 L71 37 L49 37 Z" fill="#bae6fd" stroke="#e5c17b" stroke-width="1.5"/>
      <!-- Lobo blanco espectral -->
      <path d="M28 88 L35 56 L28 36 L46 46 L60 43 L74 34 L75 50 L93 58 L79 69 L86 77 L67 79 L58 93 Z"
            fill="#e2e8f0" stroke="#475569" stroke-width="2.2" stroke-linejoin="round"/>
      <polygon points="58,54 67,52 63,59" fill="#dc2626"/>
      <path d="M75 69 L78 76 L82 70" fill="#dc2626"/>
      <path d="M40 66 Q50 61 59 68" stroke="#94a3b8" stroke-width="1.8" fill="none"/>
    ` + FRAME_END,

    "Vidente": FRAME_START("#7c3aed", "#181026") + `
      <!-- Rayos místicos de astrolabio -->
      <g stroke="#e5c17b" stroke-width="1.4" opacity="0.75">
        <line x1="60" y1="18" x2="60" y2="30"/><line x1="60" y1="90" x2="60" y2="102"/>
        <line x1="22" y1="60" x2="32" y2="60"/><line x1="88" y1="60" x2="98" y2="60"/>
        <line x1="33" y1="33" x2="41" y2="41"/><line x1="79" y1="79" x2="87" y2="87"/>
        <line x1="87" y1="33" x2="79" y2="41"/><line x1="41" y1="79" x2="33" y2="87"/>
      </g>
      <!-- Orbe y Ojo clarividente -->
      <circle cx="60" cy="58" r="24" fill="#2a1945" stroke="#e5c17b" stroke-width="2.2"/>
      <path d="M38 58 Q60 38 82 58 Q60 78 38 58 Z" fill="#f3e5ab" stroke="#c9973f" stroke-width="2"/>
      <circle cx="60" cy="58" r="9" fill="#6d28d9" stroke="#1e1b4b" stroke-width="1.5"/>
      <circle cx="60" cy="58" r="4" fill="#0f172a"/>
      <circle cx="63" cy="55" r="2" fill="#fff"/>
      <!-- Pedestal del orbe -->
      <path d="M44 84 L76 84 L82 94 L38 94 Z" fill="url(#goldGrad)" stroke="#3b2313" stroke-width="1.5"/>
    ` + FRAME_END,

    "Bruja": FRAME_START("#10b981", "#121f1a") + `
      <!-- Vapores alquímicos y estrellas -->
      <path d="M48 36 Q43 26 52 20 M62 34 Q68 24 59 18 M74 37 Q79 28 71 22" stroke="#34d399" stroke-width="2" fill="none" stroke-linecap="round"/>
      <circle cx="38" cy="30" r="2" fill="#c084fc"/><circle cx="83" cy="29" r="2.2" fill="#34d399"/>
      <!-- Caldero de hierro forjado -->
      <path d="M34 50 L86 50 Q92 78 60 84 Q28 78 34 50 Z" fill="#1e293b" stroke="#e5c17b" stroke-width="2.3"/>
      <ellipse cx="60" cy="50" rx="26" ry="6" fill="#064e3b" stroke="#e5c17b" stroke-width="2"/>
      <ellipse cx="60" cy="50" rx="20" ry="3.5" fill="#10b981"/>
      <!-- Patas del caldero y fuego -->
      <path d="M43 81 L37 94 M77 81 L83 94" stroke="#e5c17b" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M52 95 Q60 80 68 95 Z" fill="#f59e0b"/>
      <path d="M56 95 Q60 85 64 95 Z" fill="#fde047"/>
    ` + FRAME_END,

    "Cupido": FRAME_START("#e11d48", "#261019") + `
      <!-- Alas heráldicas -->
      <path d="M36 52 Q18 36 24 60 Q28 70 42 66" fill="#f5d98e" stroke="#8b6220" stroke-width="1.5"/>
      <path d="M84 52 Q102 36 96 60 Q92 70 78 66" fill="#f5d98e" stroke="#8b6220" stroke-width="1.5"/>
      <!-- Corazón medieval -->
      <path d="M60 88 C60 88 33 70 33 49 C33 38 43 32 52 38 C57 41 60 46 60 46 C60 46 63 41 68 38 C77 32 87 38 87 49 C87 70 60 88 60 88 Z"
            fill="#be123c" stroke="#f5d98e" stroke-width="2.4"/>
      <!-- Flecha dorada atravesando -->
      <line x1="25" y1="84" x2="94" y2="27" stroke="#f5d98e" stroke-width="3"/>
      <polygon points="96,25 85,27 92,35" fill="#f5d98e"/>
      <path d="M24 85 L31 85 L27 91 M28 81 L35 81 L31 87" stroke="#f5d98e" stroke-width="1.8" fill="none"/>
    ` + FRAME_END,

    "Cazador": FRAME_START("#b45309", "#1f160e") + `
      <!-- Arco de ballesta medieval -->
      <path d="M26 56 Q60 24 94 56" fill="none" stroke="#d97706" stroke-width="5" stroke-linecap="round"/>
      <line x1="26" y1="56" x2="94" y2="56" stroke="#e2e8f0" stroke-width="1.6"/>
      <!-- Cuerpo de madera y virote de hierro -->
      <rect x="56" y="34" width="8" height="58" rx="3" fill="#78350f" stroke="#e5c17b" stroke-width="1.6"/>
      <line x1="60" y1="22" x2="60" y2="76" stroke="#f8fafc" stroke-width="2.6"/>
      <polygon points="60,17 53,30 67,30" fill="#e2e8f0" stroke="#991b1b" stroke-width="1.2"/>
    ` + FRAME_END,

    "Caballero de la Espada Oxidada": FRAME_START("#c2410c", "#1c1512") + `
      <!-- Escudo normando -->
      <path d="M34 32 L86 32 L86 58 Q86 84 60 96 Q34 84 34 58 Z" fill="#292524" stroke="url(#goldGrad)" stroke-width="2.5"/>
      <path d="M60 34 L60 93 M36 56 L84 56" stroke="#78350f" stroke-width="2" opacity="0.6"/>
      <!-- Espada oxidada y mellada -->
      <path d="M56 20 L64 20 L63 48 L59 51 L63 54 L62 78 L60 86 L58 78 L57 60 L60 57 L57 54 Z"
            fill="#9a3412" stroke="#f5d98e" stroke-width="1.6"/>
      <rect x="44" y="34" width="32" height="5" rx="2" fill="url(#goldGrad)"/>
      <circle cx="60" cy="18" r="4.5" fill="url(#goldGrad)"/>
      <!-- Manchas de óxido -->
      <circle cx="61" cy="44" r="2" fill="#ea580c"/><circle cx="59" cy="67" r="2.2" fill="#c2410c"/>
    ` + FRAME_END,

    "Cabeza de Turco": FRAME_START("#a16207", "#1f1912") + `
      <!-- Cuernos curvos de carnero / chivo -->
      <path d="M46 44 C26 24 18 48 30 60 C36 65 42 58 38 52" fill="none" stroke="#e5c17b" stroke-width="4.2" stroke-linecap="round"/>
      <path d="M74 44 C94 24 102 48 90 60 C84 65 78 58 82 52" fill="none" stroke="#e5c17b" stroke-width="4.2" stroke-linecap="round"/>
      <!-- Cráneo ceremonial -->
      <path d="M44 44 L76 44 L72 68 L64 88 L56 88 L48 68 Z" fill="#e7dcc8" stroke="#57412d" stroke-width="2.2" stroke-linejoin="round"/>
      <circle cx="52" cy="57" r="4.2" fill="#1c1917"/>
      <circle cx="68" cy="57" r="4.2" fill="#1c1917"/>
      <path d="M58 74 L60 80 L62 74" stroke="#57412d" stroke-width="1.8" fill="none"/>
    ` + FRAME_END,

    "El Tonto del Pueblo": FRAME_START("#eab308", "#211829") + `
      <!-- Gorro de bufón medieval de tres puntas con cascabeles -->
      <path d="M34 76 Q26 42 22 48 Q38 30 50 54 Q60 24 60 24 Q60 24 70 54 Q82 30 98 48 Q94 42 86 76 Z"
            fill="#991b1b" stroke="#f5d98e" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M50 54 L60 76 L70 54 Q60 24 60 24 Z" fill="#ca8a04" stroke="#f5d98e" stroke-width="1.8"/>
      <!-- Banda del gorro y cascabeles dorados -->
      <rect x="33" y="74" width="54" height="10" rx="4" fill="url(#goldGrad)" stroke="#451a03" stroke-width="1.5"/>
      <circle cx="21" cy="50" r="5" fill="#fde047" stroke="#854d0e" stroke-width="1.4"/>
      <circle cx="60" cy="22" r="5" fill="#fde047" stroke="#854d0e" stroke-width="1.4"/>
      <circle cx="99" cy="50" r="5" fill="#fde047" stroke="#854d0e" stroke-width="1.4"/>
    ` + FRAME_END,

    "Aldeano-Aldeano": FRAME_START("#f59e0b", "#241b0f") + `
      <!-- Sol radiante de inocencia pública -->
      <circle cx="60" cy="42" r="14" fill="#fbbf24" stroke="#fef3c7" stroke-width="1.8"/>
      <g stroke="#fbbf24" stroke-width="2">
        <line x1="60" y1="20" x2="60" y2="25"/><line x1="40" y1="42" x2="44" y2="42"/><line x1="76" y1="42" x2="80" y2="42"/>
        <line x1="46" y1="28" x2="49" y2="31"/><line x1="74" y1="28" x2="71" y2="31"/>
      </g>
      <!-- Gavilla de trigo dorado -->
      <path d="M46 92 Q56 68 44 48 M53 92 Q59 68 53 46 M60 93 L60 45 M67 92 Q61 68 67 46 M74 92 Q64 68 76 48"
            stroke="#f5d98e" stroke-width="2.8" fill="none" stroke-linecap="round"/>
      <rect x="49" y="70" width="22" height="6" rx="2" fill="#b91c1c" stroke="#fde047" stroke-width="1.2"/>
    ` + FRAME_END,

    "Aldeano": FRAME_START("#78716c", "#1c1815") + `
      <!-- Farol de hierro y horca de labranza -->
      <line x1="42" y1="28" x2="42" y2="94" stroke="#a8a29e" stroke-width="3.2" stroke-linecap="round"/>
      <path d="M33 28 L33 42 Q33 48 42 48 Q51 48 51 42 L51 28 M42 28 L42 48" fill="none" stroke="#e5c17b" stroke-width="2.4" stroke-linecap="round"/>
      <!-- Farol encendido -->
      <path d="M66 42 L84 42 L81 74 L69 74 Z" fill="#451a03" stroke="#e5c17b" stroke-width="2.2"/>
      <polygon points="64,42 86,42 75,32" fill="#78350f" stroke="#e5c17b" stroke-width="1.8"/>
      <ellipse cx="75" cy="59" rx="4.5" ry="7" fill="#fbbf24"/>
      <circle cx="75" cy="29" r="3" fill="none" stroke="#e5c17b" stroke-width="1.8"/>
    ` + FRAME_END
  };

  const WAX_SEAL_SVG = `
    <svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg" class="wax-seal-svg">
      <path d="M40 6 C50 4 58 10 65 16 C73 23 76 32 74 42 C73 53 69 63 60 69 C50 75 39 76 28 73 C17 70 9 62 7 50 C4 39 7 27 14 18 C21 10 30 7 40 6 Z"
            fill="#991b1b" stroke="#5c0f0f" stroke-width="2.5"/>
      <circle cx="40" cy="40" r="24" fill="#7f1d1d" stroke="#fca5a5" stroke-width="1.2" opacity="0.85"/>
      <path d="M40 23 L44 35 L56 35 L46 42 L50 54 L40 47 L30 54 L34 42 L24 35 L36 35 Z" fill="#f5d98e" opacity="0.9"/>
    </svg>
  `;

  function getRoleSvg(roleName) {
    return ROLE_SVGS[roleName] || ROLE_SVGS["Aldeano"];
  }

  window.MedievalArt = {
    getRoleSvg,
    WAX_SEAL_SVG
  };
})();
