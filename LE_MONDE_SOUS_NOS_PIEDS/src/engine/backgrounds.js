/* LE MONDE SOUS NOS PIEDS - bibliothèque de décors SVG
   Chaque décor est un générateur de couches (fond / moyen / avant) pour
   permettre un vrai mouvement de caméra multi-plans. Tout est vectoriel. */
(function (root) {
  'use strict';
  const NS = root.LMSN = root.LMSN || {};
  const SVGNS = 'http://www.w3.org/2000/svg';

  // ---------- utilitaires ----------
  function rng(seed) {
    let s = seed >>> 0 || 1;
    return function () { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  }
  const W = 1920, H = 1080;

  function el(name, attrs, parent) {
    const n = document.createElementNS(SVGNS, name);
    if (attrs) for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function grad(defs, id, stops, x1, y1, x2, y2) {
    if (defs.querySelector('#' + id)) return 'url(#' + id + ')';
    const g = el('linearGradient', { id, x1: x1 || 0, y1: y1 || 0, x2: x2 === undefined ? 0 : x2, y2: y2 === undefined ? 1 : y2 }, defs);
    stops.forEach(s => el('stop', { offset: s[0], 'stop-color': s[1], 'stop-opacity': s[2] === undefined ? 1 : s[2] }, g));
    return 'url(#' + id + ')';
  }
  function rgrad(defs, id, stops, cx, cy, r) {
    if (defs.querySelector('#' + id)) return 'url(#' + id + ')';
    const g = el('radialGradient', { id, cx: cx === undefined ? 0.5 : cx, cy: cy === undefined ? 0.5 : cy, r: r === undefined ? 0.5 : r }, defs);
    stops.forEach(s => el('stop', { offset: s[0], 'stop-color': s[1], 'stop-opacity': s[2] === undefined ? 1 : s[2] }, g));
    return 'url(#' + id + ')';
  }

  // ligne de montagne / paroi procédurale
  function ridgeLayer(parent, opts) {
    const { width = W, height = 1080, base = 800, amp = 120, seed = 7, color = '#223', opacity = 1,
            freq = 3, step = 40, jag = 0.4 } = opts;
    const r = rng(seed);
    const ph = [r() * 6.28, r() * 6.28, r() * 6.28];
    const pts = [];
    for (let x = -40; x <= width + 40; x += step) {
      const n = Math.sin(x / width * freq * 6.28 + ph[0]) * 0.5 +
                Math.sin(x / width * freq * 13 + ph[1]) * 0.28 +
                Math.sin(x / width * freq * 31 + ph[2]) * 0.12;
      const j = (r() - 0.5) * jag * 22;
      pts.push([x, base - n * amp + j]);
    }
    let d = `M-40 ${height + 10}L-40 ${pts[0][1].toFixed(1)}`;
    pts.forEach(p => { d += `L${p[0].toFixed(1)} ${p[1].toFixed(1)}`; });
    d += `L${width + 40} ${height + 10}Z`;
    return el('path', { d, fill: color, opacity }, parent);
  }

  // nappe d'eau animée : plusieurs lignes de reflets
  function waterLayer(parent, opts) {
    const { y = 760, h = 320, color1 = '#0b2b3a', color2 = '#17495e', highlights = '#9fd8e6',
            seed = 3, count = 26, opacity = 1 } = opts;
    const g = el('g', { class: 'water', opacity }, parent);
    const r = rng(seed);
    el('rect', { x: 0, y, width: W, height: h, fill: color1 }, g);
    for (let i = 0; i < count; i++) {
      const yy = y + 6 + r() * h * 0.9;
      const w = 60 + r() * 420;
      const xx = r() * (W - w);
      const o = 0.06 + r() * 0.2 * (1 - (yy - y) / h);
      const hl = el('rect', { x: xx, y: yy, width: w, height: 1 + r() * 2.4, rx: 2, fill: highlights, opacity: o }, g);
      hl.setAttribute('data-phase', (r() * 6.28).toFixed(2));
      hl.setAttribute('data-speed', (0.4 + r() * 0.9).toFixed(2));
      hl.setAttribute('data-amp', (3 + r() * 8).toFixed(1));
      hl.classList.add('ripple');
    }
    for (let i = 0; i < 8; i++) {
      const yy = y + 10 + r() * h * 0.7, w = 200 + r() * 500, xx = r() * (W - w);
      el('rect', { x: xx, y: yy, width: w, height: 2.5, rx: 2, fill: color2, opacity: 0.35 }, g);
    }
    return g;
  }

  // particules flottantes (poussière, spores, cendres)
  function particles(parent, opts) {
    const { count = 60, color = '#fff', seed = 1, rmin = 0.6, rmax = 2.4, opacity = 0.5,
            area = [0, 0, W, H], speed = 1 } = opts;
    const g = el('g', { class: 'particles', opacity }, parent);
    const r = rng(seed);
    for (let i = 0; i < count; i++) {
      const c = el('circle', {
        cx: (area[0] + r() * area[2]).toFixed(1), cy: (area[1] + r() * area[3]).toFixed(1),
        r: (rmin + r() * (rmax - rmin)).toFixed(2), fill: color, opacity: (0.25 + r() * 0.75).toFixed(2)
      }, g);
      c.setAttribute('data-phase', (r() * 6.28).toFixed(2));
      c.setAttribute('data-speed', ((0.3 + r()) * speed).toFixed(2));
      c.setAttribute('data-amp', (10 + r() * 60).toFixed(1));
      c.classList.add('mote');
    }
    return g;
  }

  // halo lumineux (dégradé radial, pas de filtre coûteux)
  function glow(defs, parent, x, y, r, color, opacity) {
    const id = 'glow_' + Math.round(x) + '_' + Math.round(y) + '_' + Math.round(r);
    const fill = rgrad(defs, id, [[0, color, 0.85], [0.45, color, 0.28], [1, color, 0]], 0.5, 0.5, 0.5);
    return el('circle', { cx: x, cy: y, r, fill, opacity: opacity === undefined ? 1 : opacity }, parent);
  }

  // rayon de lumière
  function beam(parent, x1, y1, x2, y2, w, color, opacity) {
    const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy);
    const nx = -dy / len * w / 2, ny = dx / len * w / 2;
    return el('path', {
      d: `M${x1 + nx} ${y1 + ny}L${x2 + nx * 2.2} ${y2 + ny * 2.2}L${x2 - nx * 2.2} ${y2 - ny * 2.2}L${x1 - nx} ${y1 - ny}Z`,
      fill: color, opacity
    }, parent);
  }

  // ---------- décors ----------
  const BG = {};

  // Port de Hambourg, 1889, aube brumeuse
  BG.port_hamburg = function (defs, layers) {
    const far = layers.far, mid = layers.mid, near = layers.near;
    const sky = grad(defs, 'p_hh_sky', [[0, '#1e2a45'], [0.35, '#4a5578'], [0.62, '#a7746a'], [0.8, '#e0a07a'], [1, '#f2c69a']]);
    el('rect', { x: 0, y: 0, width: W, height: H, fill: sky }, far);
    const sun = glow(defs, far, 1380, 640, 260, '#ffd9a8', 0.9);
    sun.setAttribute('class', 'sun');
    // silhouette de la ville
    const r = rng(11);
    let x = -50;
    while (x < W + 50) {
      const bw = 40 + r() * 120, bh = 80 + r() * 260, y0 = 700 - bh;
      el('rect', { x, y: y0, width: bw, height: bh + 120, fill: '#2a2438', opacity: 0.85 }, far);
      // toits
      el('path', { d: `M${x - 6} ${y0}L${x + bw / 2} ${y0 - 30 - r() * 40}L${x + bw + 6} ${y0}Z`, fill: '#241f31' }, far);
      // fenêtres
      for (let wy = y0 + 18; wy < 690; wy += 26) {
        for (let wx = x + 8; wx < x + bw - 12; wx += 20) {
          if (r() > 0.6) el('rect', { x: wx, y: wy, width: 6, height: 9, fill: r() > 0.5 ? '#f0c070' : '#c98a4a', opacity: 0.5 + r() * 0.5 }, far);
        }
      }
      x += bw + 6 + r() * 30;
    }
    // grues du port
    for (let i = 0; i < 5; i++) {
      const gx = 120 + i * 390 + r() * 80, gh = 260 + r() * 120;
      el('path', { d: `M${gx} 700L${gx} ${700 - gh}M${gx - 8} 700L${gx + 8} ${700 - gh}`, stroke: '#1c1a26', 'stroke-width': 5, fill: 'none' }, far);
      el('path', { d: `M${gx - 70} ${700 - gh + 20}L${gx + 110} ${700 - gh + 10}`, stroke: '#1c1a26', 'stroke-width': 6 }, far);
      el('path', { d: `M${gx + 60} ${700 - gh + 14}L${gx + 60} ${700 - gh + 90}`, stroke: '#1c1a26', 'stroke-width': 2 }, far);
    }
    // mâts de navires
    for (let i = 0; i < 3; i++) {
      const mx = 300 + i * 620 + r() * 100, mh = 300 + r() * 160;
      el('path', { d: `M${mx} 760L${mx} ${760 - mh}`, stroke: '#191724', 'stroke-width': 4 }, mid);
      el('path', { d: `M${mx - 90} ${760 - mh + 60}L${mx + 90} ${760 - mh + 60}`, stroke: '#191724', 'stroke-width': 3 }, mid);
      el('path', { d: `M${mx} ${760 - mh}L${mx + 70} ${760 - mh + 50}L${mx} ${760 - mh + 44}Z`, fill: '#2a2532', opacity: 0.9 }, mid);
    }
    // brume
    const fog = el('rect', { x: 0, y: 600, width: W, height: 260, fill: '#e8b892', opacity: 0.18 }, mid);
    fog.setAttribute('class', 'fog');
    // eau
    waterLayer(near, { y: 760, h: 320, color1: '#132a38', color2: '#1f4a5c', highlights: '#e8b083', seed: 5, count: 30 });
    // quai / planches au premier plan
    const dock = el('g', {}, near);
    el('rect', { x: -20, y: 960, width: W + 40, height: 140, fill: '#231d1c' }, dock);
    for (let i = 0; i < 24; i++) el('rect', { x: i * 84, y: 960, width: 6, height: 120, fill: '#171312' }, dock);
    el('rect', { x: -20, y: 952, width: W + 40, height: 12, fill: '#2f2724' }, dock);
    // tonneaux et caisses
    for (let i = 0; i < 6; i++) {
      const bx = 60 + i * 300 + r() * 120, by = 900 + r() * 30;
      if (r() > 0.5) {
        el('rect', { x: bx, y: by, width: 84, height: 64, fill: '#3a2a1e' }, dock);
        el('rect', { x: bx, y: by, width: 84, height: 8, fill: '#4a3628' }, dock);
      } else {
        el('ellipse', { cx: bx, cy: by + 20, rx: 26, ry: 38, fill: '#3d2b1d' }, dock);
        el('rect', { x: bx - 26, y: by - 10, width: 52, height: 6, fill: '#241a12' }, dock);
      }
    }
    particles(mid, { count: 40, color: '#ffd9a8', seed: 8, rmin: 0.5, rmax: 1.8, opacity: 0.35, area: [0, 300, W, 500] });
  };

  // Laboratoire du professeur
  BG.labo = function (defs, layers) {
    const far = layers.far, mid = layers.mid, near = layers.near;
    const wall = grad(defs, 'p_lab_wall', [[0, '#171420'], [0.5, '#241d2a'], [1, '#120f18']]);
    el('rect', { x: 0, y: 0, width: W, height: H, fill: wall }, far);
    // murs à colombages
    const r = rng(21);
    for (let i = 0; i < 12; i++) {
      el('rect', { x: i * 170, y: 120, width: 10, height: 840, fill: '#1a1418', opacity: 0.6 }, far);
    }
    el('rect', { x: 0, y: 100, width: W, height: 16, fill: '#1a1418', opacity: 0.7 }, far);
    // fenêtre haute avec lune
    el('rect', { x: 1290, y: 150, width: 360, height: 300, fill: '#101826' }, far);
    el('rect', { x: 1290, y: 150, width: 360, height: 300, fill: 'none', stroke: '#2a2028', 'stroke-width': 12 }, far);
    el('path', { d: 'M1470 150V450M1290 300H1650', stroke: '#2a2028', 'stroke-width': 8 }, far);
    glow(defs, far, 1520, 240, 90, '#cfe0ff', 0.6);
    el('circle', { cx: 1520, cy: 240, r: 34, fill: '#e8eefc', opacity: 0.85 }, far);
    // étagères
    for (let s = 0; s < 3; s++) {
      const sy = 260 + s * 170;
      el('rect', { x: 60, y: sy, width: 520, height: 12, fill: '#2a1f1a' }, mid);
      let bx = 70;
      while (bx < 560) {
        const bw = 10 + r() * 22, bh = 50 + r() * 80;
        el('rect', { x: bx, y: sy - bh, width: bw, height: bh, fill: ['#5a2a2a', '#2a3a5a', '#3a4a2a', '#4a3a2a', '#5a4a2a'][Math.floor(r() * 5)], opacity: 0.9 }, mid);
        bx += bw + 4;
      }
    }
    // table de travail
    el('rect', { x: 640, y: 720, width: 760, height: 26, fill: '#3a2a20' }, mid);
    el('rect', { x: 660, y: 746, width: 20, height: 220, fill: '#2c2018' }, mid);
    el('rect', { x: 1360, y: 746, width: 20, height: 220, fill: '#2c2018' }, mid);
    // instruments, fioles lumineuses
    for (let i = 0; i < 9; i++) {
      const fx = 690 + i * 78 + r() * 20, fh = 40 + r() * 50;
      const col = ['#6fe0c0', '#e0a86f', '#9f8fe0', '#6fb8e0'][Math.floor(r() * 4)];
      el('rect', { x: fx, y: 720 - fh, width: 14 + r() * 8, height: fh, rx: 6, fill: col, opacity: 0.55 }, mid);
      glow(defs, mid, fx + 10, 720 - fh / 2, 34, col, 0.35);
    }
    // machine à bobines
    const mach = el('g', {}, mid);
    el('rect', { x: 1480, y: 520, width: 300, height: 200, fill: '#2a2a30' }, mach);
    el('rect', { x: 1500, y: 540, width: 260, height: 120, fill: '#1a1a20' }, mach);
    for (let i = 0; i < 3; i++) {
      const cx = 1540 + i * 70;
      el('circle', { cx, cy: 600, r: 26, fill: '#3a3a44' }, mach);
      const sp = el('circle', { cx, cy: 600, r: 20, fill: '#8a7a5a' }, mach);
      sp.setAttribute('class', 'spool');
      sp.setAttribute('data-speed', (1 + i * 0.4).toFixed(2));
    }
    glow(defs, mach, 1630, 600, 120, '#e8c070', 0.35);
    // lampe à pétrole
    el('path', { d: 'M980 720L990 660H1020L1030 720Z', fill: '#4a4038' }, mid);
    glow(defs, mid, 1005, 640, 70, '#ffcf80', 0.7);
    el('circle', { cx: 1005, cy: 648, r: 10, fill: '#ffe0a0' }, mid);
    // poutres et plafond
    el('rect', { x: 0, y: 0, width: W, height: 90, fill: '#0e0b10' }, near);
    for (let i = 0; i < 6; i++) el('rect', { x: 60 + i * 330, y: 0, width: 40, height: 120, fill: '#0e0b10' }, near);
    // poussière
    particles(near, { count: 70, color: '#ffe0b0', seed: 4, rmin: 0.5, rmax: 2.2, opacity: 0.35, area: [600, 200, 1200, 700] });
  };

  // Bibliothèque ancienne
  BG.bibliotheque = function (defs, layers) {
    const far = layers.far, mid = layers.mid, near = layers.near;
    const wall = grad(defs, 'p_bib_wall', [[0, '#2a1a12'], [0.5, '#3a2418'], [1, '#1a100a']]);
    el('rect', { x: 0, y: 0, width: W, height: H, fill: wall }, far);
    const r = rng(33);
    // rayonnages géants en perspective
    for (let side = 0; side < 2; side++) {
      for (let i = 0; i < 7; i++) {
        const depth = i / 7;
        const x0 = side === 0 ? -60 + depth * 520 : W + 60 - depth * 520;
        const w = 190 - depth * 90;
        const y0 = 60 + depth * 120, h = 900 - depth * 140;
        el('rect', { x: side === 0 ? x0 : x0 - w, y: y0, width: w, height: h, fill: '#241509', opacity: 0.9 }, far);
        for (let s = 0; s < 6; s++) {
          const sy = y0 + 30 + s * (h / 6);
          el('rect', { x: side === 0 ? x0 + 6 : x0 - w + 6, y: sy, width: w - 12, height: 8, fill: '#3a2412' }, far);
          let bx = side === 0 ? x0 + 10 : x0 - w + 10;
          while (bx < (side === 0 ? x0 + w - 14 : x0 - 10)) {
            const bw = 6 + r() * 14, bh = 22 + r() * 40;
            el('rect', { x: bx, y: sy - bh, width: bw, height: bh, fill: ['#6a2a1a', '#3a4a2a', '#2a3a5a', '#5a3a1a', '#4a2a3a'][Math.floor(r() * 5)] }, far);
            bx += bw + 3;
          }
        }
      }
    }
    // grande verrière
    el('path', { d: `M${W / 2 - 300} 0L${W / 2 - 180} 240L${W / 2 + 180} 240L${W / 2 + 300} 0Z`, fill: '#1a2232' }, far);
    glow(defs, far, W / 2, 140, 220, '#9fc4e8', 0.5);
    for (let i = 0; i < 7; i++) el('path', { d: `M${W / 2 - 300 + i * 100} 0L${W / 2 - 180 + i * 60} 240`, stroke: '#2a2018', 'stroke-width': 6 }, far);
    // allée centrale, sol
    el('path', { d: `M0 ${H}L${W / 2 - 160} 700L${W / 2 + 160} 700L${W} ${H}Z`, fill: '#1c120a' }, mid);
    for (let i = 0; i < 10; i++) {
      const t = i / 10;
      el('path', { d: `M${W / 2 - 160 - t * 800} ${700 + t * 380}L${W / 2 + 160 + t * 800} ${700 + t * 380}`, stroke: '#2e1e10', 'stroke-width': 2, opacity: 0.6 }, mid);
    }
    // table de lecture
    el('rect', { x: 700, y: 780, width: 520, height: 24, fill: '#3a2414' }, mid);
    el('rect', { x: 730, y: 804, width: 18, height: 140, fill: '#2a1a0e' }, mid);
    el('rect', { x: 1170, y: 804, width: 18, height: 140, fill: '#2a1a0e' }, mid);
    // livres ouverts et chandelier
    el('path', { d: 'M820 780L900 760L980 780L900 786Z', fill: '#d8cbb0' }, mid);
    el('path', { d: 'M900 762L902 784', stroke: '#8a7a5a', 'stroke-width': 2 }, mid);
    for (let i = 0; i < 3; i++) {
      el('rect', { x: 1020 + i * 10, y: 760 - i * 18, width: 10, height: 20 + i * 18, fill: '#e8dcc0' }, mid);
    }
    el('rect', { x: 1048, y: 720, width: 8, height: 60, fill: '#c9a54a' }, mid);
    glow(defs, mid, 1052, 706, 60, '#ffd890', 0.75);
    el('ellipse', { cx: 1052, cy: 706, rx: 4, ry: 9, fill: '#ffe8b0' }, mid);
    // poussière dans le rayon
    particles(near, { count: 90, color: '#e8d0a0', seed: 12, rmin: 0.4, rmax: 2, opacity: 0.4, area: [500, 100, 900, 700] });
    // vignette
    el('rect', { x: 0, y: 0, width: W, height: H, fill: rgrad(defs, 'p_bib_vig', [[0.6, '#000', 0], [1, '#000', 0.55]], 0.5, 0.5, 0.75) }, near);
  };

  // Galerie rocheuse (base réutilisée pour plusieurs cavernes)
  BG.grotte = function (defs, layers, opt) {
    opt = opt || {};
    const far = layers.far, mid = layers.mid, near = layers.near;
    const pal = opt.palette || { deep: '#0a1018', rock: '#1b2630', rock2: '#243540', glow: '#6fd8e8', warm: '#e8a86f' };
    el('rect', { x: 0, y: 0, width: W, height: H, fill: grad(defs, 'p_gr_bg_' + (opt.id || 'a'), [[0, pal.deep], [1, pal.rock]]) }, far);
    ridgeLayer(far, { base: 520, amp: 220, seed: 5, color: pal.rock, opacity: 0.75, freq: 2.2, step: 60 });
    ridgeLayer(far, { base: 640, amp: 160, seed: 9, color: pal.rock2, opacity: 0.85, freq: 3.4, step: 50 });
    // stalactites
    const r = rng(opt.seed || 44);
    for (let i = 0; i < 22; i++) {
      const x = r() * W, w = 20 + r() * 70, h = 80 + r() * 320;
      el('path', { d: `M${x - w / 2} 0L${x + w / 2} 0L${x + w * 0.1} ${h}L${x - w * 0.1} ${h - 20}Z`, fill: pal.rock, opacity: 0.9 }, mid);
    }
    for (let i = 0; i < 16; i++) {
      const x = r() * W, w = 30 + r() * 90, h = 60 + r() * 240;
      el('path', { d: `M${x - w / 2} ${H}L${x + w / 2} ${H}L${x + w * 0.1} ${H - h}Z`, fill: pal.rock2, opacity: 0.9 }, mid);
    }
    // sol
    el('path', { d: `M0 ${H}L0 880Q${W * 0.3} 830 ${W * 0.55} 870T${W} 850L${W} ${H}Z`, fill: pal.rock }, mid);
    // cristaux lumineux
    for (let i = 0; i < 18; i++) {
      const x = r() * W, y = 860 + r() * 120, h = 20 + r() * 90, w = 8 + r() * 22;
      el('path', { d: `M${x} ${y}L${x + w / 2} ${y - h * 0.6}L${x + w * 0.1} ${y - h}L${x - w * 0.3} ${y - h * 0.5}Z`, fill: pal.glow, opacity: 0.65 }, mid);
      glow(defs, mid, x, y - h * 0.5, 26 + h, pal.glow, 0.22);
    }
    // nappe d'eau au fond
    if (opt.water !== false) waterLayer(mid, { y: 900, h: 180, color1: '#0a1c24', color2: '#123240', highlights: pal.glow, seed: 7, count: 18, opacity: 0.85 });
    // avant-plan sombre
    el('path', { d: `M0 ${H}L0 ${H - 180}Q120 ${H - 260} 240 ${H - 120}L260 ${H}Z`, fill: '#05080c', opacity: 0.95 }, near);
    el('path', { d: `M${W} ${H}L${W} ${H - 220}Q${W - 160} ${H - 300} ${W - 260} ${H - 140}L${W - 280} ${H}Z`, fill: '#05080c', opacity: 0.95 }, near);
    particles(mid, { count: 50, color: pal.glow, seed: 3, rmin: 0.6, rmax: 2.4, opacity: 0.4, area: [0, 300, W, 600] });
    if (opt.beam) beam(mid, 900, 0, 1100, 900, 260, '#cfe8ff', 0.06);
  };

  // Cathédrale de cristaux
  BG.cathedrale_cristaux = function (defs, layers) {
    const far = layers.far, mid = layers.mid, near = layers.near;
    el('rect', { x: 0, y: 0, width: W, height: H, fill: grad(defs, 'p_cath_bg', [[0, '#050a18'], [0.5, '#0d1830'], [1, '#16284a']]) }, far);
    // voûte
    for (let i = 0; i < 9; i++) {
      const t = i / 8;
      el('path', { d: `M${W / 2 - 900 + t * 900} 0Q${W / 2 - 400 + t * 400} ${300 - t * 120} ${W / 2} ${260 - t * 60}`, stroke: '#274a6a', 'stroke-width': 3, fill: 'none', opacity: 0.5 }, far);
      el('path', { d: `M${W / 2 + 900 - t * 900} 0Q${W / 2 + 400 - t * 400} ${300 - t * 120} ${W / 2} ${260 - t * 60}`, stroke: '#274a6a', 'stroke-width': 3, fill: 'none', opacity: 0.5 }, far);
    }
    const r = rng(77);
    // colonnes cristallines géantes
    for (let side = 0; side < 2; side++) {
      for (let i = 0; i < 5; i++) {
        const depth = i / 5;
        const x = side === 0 ? 80 + depth * 560 : W - 80 - depth * 560;
        const w = 150 - depth * 80, h = 1000 - depth * 300;
        const y = H - h;
        const hue = ['#5f9fe8', '#7fd8e8', '#9f8fe8', '#6fe8d8'][Math.floor(r() * 4)];
        el('path', { d: `M${x - w / 2} ${H}L${x - w * 0.15} ${y}L${x + w * 0.2} ${y + 40}L${x + w / 2} ${H}Z`, fill: hue, opacity: 0.22 + depth * 0.25 }, far);
        el('path', { d: `M${x - w * 0.15} ${y}L${x + w * 0.2} ${y + 40}L${x + w * 0.1} ${H}`, stroke: '#cfe8ff', 'stroke-width': 2, opacity: 0.3, fill: 'none' }, far);
        glow(defs, far, x, y + 200, 180, hue, 0.16);
      }
    }
    // autel / cœur lumineux
    el('ellipse', { cx: W / 2, cy: 760, rx: 260, ry: 60, fill: '#0a1424' }, mid);
    el('path', { d: `M${W / 2 - 120} 760L${W / 2 - 60} 600L${W / 2} 540L${W / 2 + 60} 600L${W / 2 + 120} 760Z`, fill: '#1a3050' }, mid);
    const core = glow(defs, mid, W / 2, 620, 220, '#a8e8ff', 0.9);
    core.setAttribute('class', 'core');
    el('circle', { cx: W / 2, cy: 620, r: 26, fill: '#e8f8ff', opacity: 0.9 }, mid);
    // éclats flottants
    const shards = el('g', { class: 'shards' }, mid);
    for (let i = 0; i < 40; i++) {
      const x = r() * W, y = 200 + r() * 700, s = 4 + r() * 16;
      const sh = el('path', { d: `M${x} ${y}L${x + s * 0.5} ${y - s}L${x + s} ${y}L${x + s * 0.5} ${y + s * 0.6}Z`, fill: '#bfe8ff', opacity: 0.3 + r() * 0.5 }, shards);
      sh.setAttribute('data-phase', (r() * 6.28).toFixed(2));
      sh.setAttribute('data-speed', (0.3 + r() * 0.7).toFixed(2));
      sh.setAttribute('data-amp', (10 + r() * 40).toFixed(1));
      sh.classList.add('mote');
    }
    // sol réfléchissant
    el('path', { d: `M0 ${H}L0 860L${W} 860L${W} ${H}Z`, fill: '#0a1830' }, mid);
    for (let i = 0; i < 24; i++) {
      const y = 870 + i * 9, o = 0.25 - i * 0.01;
      el('rect', { x: W / 2 - 120 - i * 30, y, width: 240 + i * 60, height: 2, fill: '#7fc8e8', opacity: Math.max(0, o) }, mid);
    }
    particles(near, { count: 80, color: '#bfe8ff', seed: 21, rmin: 0.5, rmax: 2.6, opacity: 0.5, area: [0, 100, W, 800] });
  };

  NS.BG = BG;
  NS.bgUtil = { el, grad, rgrad, ridgeLayer, waterLayer, particles, glow, beam, rng, W, H };
})(typeof window !== 'undefined' ? window : globalThis);
