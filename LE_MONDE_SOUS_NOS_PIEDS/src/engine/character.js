/* LE MONDE SOUS NOS PIEDS - bibliothèque de personnages SVG
   Rig procédural : squelette + poses + visage (yeux, sourcils, bouche/visèmes).
   Utilisé par le lecteur (index.html) et par le moteur de rendu. */
(function (root) {
  'use strict';
  const NS = root.LMSN = root.LMSN || {};

  // ---------- utilitaires ----------
  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  // interpolation douce
  const ease = t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

  // ---------- données des personnages ----------
  // Couleurs et traits : bible graphique, constante d'un bout à l'autre.
  const CAST = {
    elias: {
      name: 'Elias Voss', age: '16 ans',
      skin: '#e8b995', skinShade: '#cf9a74',
      hair: '#5a3a22', hairShade: '#3f2716',
      coat: '#2f6f74', coatShade: '#204c50', coatLight: '#4a949a',
      shirt: '#e6dcc0', scarf: '#c8563c', pants: '#3b3f52', boots: '#2a211c',
      build: 0.94, hairStyle: 'messy', eyes: '#2f4a3a', brow: '#4a2f1a',
      glasses: false, beard: false, cap: false, satchel: true,
      gait: 1.06, voicePitch: 1.0
    },
    viktor: {
      name: 'Professeur Viktor Haldane', age: '58 ans',
      skin: '#e3b294', skinShade: '#c58f6d',
      hair: '#c9c4bb', hairShade: '#9a958c',
      coat: '#5b2430', coatShade: '#3d1720', coatLight: '#7d3543',
      shirt: '#d8cfba', scarf: '#2a3b4d', pants: '#2c2a30', boots: '#1e1a18',
      build: 1.0, hairStyle: 'swept', eyes: '#3b4f63', brow: '#b9b2a6',
      glasses: true, beard: true, cap: false, satchel: false,
      gait: 0.92, voicePitch: 0.86
    },
    anna: {
      name: 'Anna Lindqvist', age: '27 ans',
      skin: '#eec5a6', skinShade: '#d3a081',
      hair: '#8a4a24', hairShade: '#5f3016',
      coat: '#395a78', coatShade: '#263f56', coatLight: '#587e9f',
      shirt: '#efe6d6', scarf: '#a8b8c4', pants: '#33384a', boots: '#241f1b',
      build: 0.9, hairStyle: 'braid', eyes: '#4a6b5f', brow: '#6a3b1c',
      glasses: false, beard: false, cap: false, satchel: true,
      gait: 1.0, voicePitch: 1.02
    },
    soren: {
      name: 'Capitaine Soren Eiriksson', age: '64 ans',
      skin: '#dda887', skinShade: '#bd8868',
      hair: '#b6b0a6', hairShade: '#8b857b',
      coat: '#4a4634', coatShade: '#2f2c21', coatLight: '#6b664d',
      shirt: '#b9b09a', scarf: '#7a2d28', pants: '#38352c', boots: '#211d19',
      build: 1.06, hairStyle: 'shaggy', eyes: '#4d5a5e', brow: '#a8a196',
      glasses: false, beard: true, cap: true, satchel: false,
      gait: 0.86, voicePitch: 0.74
    }
  };

  // ---------- squelette ----------
  // Repère : pieds à y=0, tête vers y négatif. Hauteur totale ~ 300.
  const H = 300;
  const J = {
    pelvis: [0, -140], chest: [0, -204], neck: [0, -228], head: [0, -258],
    shoulderL: [-20, -206], shoulderR: [20, -206],
    hipL: [-11, -140], hipR: [11, -140]
  };

  const POSES = {
    idle:       { armL: [8, 6], armR: [-8, 6], legL: [2, 2], legR: [-2, 2], lean: 0, head: 0 },
    talk:       { armL: [14, 22], armR: [-12, 14], legL: [2, 2], legR: [-2, 2], lean: 1, head: 1 },
    point:      { armL: [8, 6], armR: [-62, 10], legL: [2, 2], legR: [-2, 2], lean: 2, head: 2 },
    reach:      { armL: [8, 6], armR: [-40, 18], legL: [2, 2], legR: [-2, 2], lean: 3, head: -2 },
    hold:       { armL: [26, 30], armR: [-26, 30], legL: [2, 2], legR: [-2, 2], lean: 1, head: 0 },
    climb:      { armL: [58, 24], armR: [-58, 24], legL: [-22, 30], legR: [22, 30], lean: 4, head: -6 },
    sit:        { armL: [30, 40], armR: [-30, 40], legL: [54, -8], legR: [48, -4], lean: 2, head: 0 },
    run:        { armL: [34, 46], armR: [-34, 46], legL: [26, 40], legR: [-26, 40], lean: 8, head: -2 },
    swim:       { armL: [40, 30], armR: [-40, 30], legL: [10, 12], legR: [-10, 12], lean: -10, head: -4 },
    fall:       { armL: [50, 20], armR: [-50, 20], legL: [18, 14], legR: [-18, 14], lean: -6, head: -4 },
    kneel:      { armL: [24, 34], armR: [-24, 34], legL: [62, 10], legR: [30, 20], lean: 4, head: 4 },
    shield:     { armL: [30, 66], armR: [-24, 54], legL: [12, 10], legR: [-12, 10], lean: -3, head: 6 }
  };

  const DEG = Math.PI / 180;
  function limbEnd(p, angleDeg, len) {
    const a = angleDeg * DEG;
    return [p[0] + Math.sin(a) * len, p[1] + Math.cos(a) * len];
  }
  function capPath(a, b, w1, w2) {
    // segment en capsule (polygone à bouts arrondis approchés)
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const len = Math.hypot(dx, dy) || 1;
    const nx = -dy / len, ny = dx / len;
    return `M${(a[0] + nx * w1).toFixed(1)} ${(a[1] + ny * w1).toFixed(1)}` +
      `L${(b[0] + nx * w2).toFixed(1)} ${(b[1] + ny * w2).toFixed(1)}` +
      `A${w2} ${w2} 0 0 1 ${(b[0] - nx * w2).toFixed(1)} ${(b[1] - ny * w2).toFixed(1)}` +
      `L${(a[0] - nx * w1).toFixed(1)} ${(a[1] - ny * w1).toFixed(1)}` +
      `A${w1} ${w1} 0 0 1 ${(a[0] + nx * w1).toFixed(1)} ${(a[1] + ny * w1).toFixed(1)}Z`;
  }

  // Calcule la pose à l'instant t (secondes) pour un état donné.
  function computePose(cfg, state, t, opts) {
    opts = opts || {};
    const P = POSES[state] || POSES.idle;
    const g = cfg.gait || 1;
    const breathe = Math.sin(t * 1.6 * g) * 1.4;
    const sway = Math.sin(t * 1.1 * g) * 0.8;
    let [aL1, aL2] = P.armL, [aR1, aR2] = P.armR;
    let [lL1, lL2] = P.legL, [lR1, lR2] = P.legR;
    let lean = P.lean, head = P.head;

    if (state === 'walk' || opts.walk) {
      const ph = t * 2.6 * g;
      const s = Math.sin(ph), c = Math.cos(ph);
      lL1 = 22 * s; lR1 = -22 * s;
      lL2 = 18 * Math.max(0, s) + 4; lR2 = 18 * Math.max(0, -s) + 4;
      aL1 = -20 * s; aR1 = 20 * s;
      aL2 = 22 + 10 * c; aR2 = 22 - 10 * c;
      lean = 2; head = Math.abs(s) * -1.5;
      opts.bob = Math.abs(s) * 3;
    }
    if (state === 'talk' || opts.talk) {
      aL1 += Math.sin(t * 2.3) * 7; aL2 += Math.cos(t * 1.9) * 9;
      aR1 += Math.cos(t * 2.1) * 6; aR2 += Math.sin(t * 1.7) * 8;
      head += Math.sin(t * 1.5) * 1.5;
    }
    if (opts.emotion === 'afraid') { lean -= 3; head += 3; }
    if (opts.emotion === 'angry') { lean += 3; head -= 2; }
    if (opts.emotion === 'sad') { lean -= 1; head += 4; }
    if (opts.emotion === 'determined') { lean += 2; head -= 3; }

    const pelvis = [J.pelvis[0] + sway, J.pelvis[1] + breathe * 0.5];
    const chest = [J.chest[0] + sway * 0.6 + lean * 0.6, J.chest[1] + breathe];
    const neck = [J.neck[0] + sway * 0.5 + lean * 0.8, J.neck[1] + breathe];
    const headP = [J.head[0] + sway * 0.4 + lean * 1.0, J.head[1] + breathe + (opts.bob || 0) * -0.4];
    const shL = [chest[0] - 20, chest[1] - 2];
    const shR = [chest[0] + 20, chest[1] - 2];
    const hipL = [pelvis[0] - 11, pelvis[1]];
    const hipR = [pelvis[0] + 11, pelvis[1]];
    const elL = limbEnd(shL, aL1, 42), haL = limbEnd(elL, aL1 + aL2, 38);
    const elR = limbEnd(shR, aR1, 42), haR = limbEnd(elR, aR1 + aR2, 38);
    const knL = limbEnd(hipL, lL1, 68), ftL = limbEnd(knL, lL1 + lL2, 64);
    const knR = limbEnd(hipR, lR1, 68), ftR = limbEnd(knR, lR1 + lR2, 64);
    return { pelvis, chest, neck, head: headP, shL, shR, elL, haL, elR, haR, knL, ftL, knR, ftR, hipL, hipR, headTilt: head, breathe };
  }

  // ---------- visage ----------
  // Formes de bouche (visèmes Rhubarb A-H, X = repos), en unités locales.
  function mouthPath(shape, w, h) {
    const s = { A: [1.0, 1.05], B: [0.85, 0.45], C: [0.75, 0.3], D: [1.1, 0.95], E: [0.95, 0.6], F: [0.7, 0.35], G: [0.65, 0.3], H: [0.9, 0.7], X: [0.55, 0.12] }[shape] || [0.55, 0.12];
    const mw = w * s[0], mh = h * s[1];
    if (shape === 'X' || shape === 'C' || shape === 'G') {
      return `M${-mw} 0Q0 ${mh * 1.4} ${mw} 0`;
    }
    return `M${-mw} ${-mh * 0.2}Q0 ${-mh} ${mw} ${-mh * 0.2}Q0 ${mh} ${-mw} ${-mh * 0.2}Z`;
  }

  // ---------- rendu ----------
  // Structure DOM créée une fois, mise à jour image par image.
  function createCharacter(cfg, opts) {
    opts = opts || {};
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.setAttribute('class', 'character');
    g.setAttribute('data-char', opts.id || '');
    const shade = opts.silhouette ? '#0b0f1a' : null;
    const C = Object.assign({ cfgNose: cfg.skinShade, hairStyle: 'short' }, cfg);
    const c = p => shade || p;
    g.innerHTML = `
      <g class="shadowG"><ellipse class="shadow" cx="0" cy="4" rx="42" ry="8" fill="#000" opacity="0.28"/></g>
      <g class="rig">
        <g class="arm-back"><path class="limb armL1" fill="${c(cfg.coatShade)}"/><path class="limb armL2" fill="${c(cfg.coatShade)}"/><circle class="handL" r="6.5" fill="${c(cfg.skinShade)}"/></g>
        <g class="leg-back"><path class="limb legL1" fill="${c(cfg.pants)}"/><path class="limb legL2" fill="${c(cfg.pants)}"/><path class="bootL" fill="${c(cfg.boots)}"/></g>
        <path class="torso" fill="${c(cfg.coat)}"/>
        <path class="coatFlap" fill="${c(cfg.coatShade)}" opacity="${shade ? 0 : 0.55}"/>
        <path class="shirt" fill="${c(cfg.shirt)}"/>
        <path class="scarf" fill="${c(cfg.scarf)}"/>
        <g class="leg-front"><path class="limb legR1" fill="${c(cfg.pants)}"/><path class="limb legR2" fill="${c(cfg.pants)}"/><path class="bootR" fill="${c(cfg.boots)}"/></g>
        <g class="arm-front"><path class="limb armR1" fill="${c(cfg.coat)}"/><path class="limb armR2" fill="${c(cfg.coat)}"/><circle class="handR" r="7" fill="${c(cfg.skin)}"/></g>
        <g class="headG">
          <path class="neck" fill="${c(cfg.skinShade)}"/>
          <ellipse class="skull" cx="0" cy="0" rx="26" ry="30" fill="${c(cfg.skin)}"/>
          <path class="jaw" fill="${c(cfg.skin)}"/>
          <path class="earL" fill="${c(cfg.skinShade)}"/>
          <path class="earR" fill="${c(cfg.skinShade)}"/>
          <g class="face">
            <g class="eyeL"><ellipse class="eyeWhiteL" rx="6.5" ry="5" cx="-10" cy="-4" fill="#f6f1e6"/><circle class="pupilL" r="2.8" cx="-10" cy="-4" fill="${cfg.eyes}"/><path class="lidL" fill="${c(cfg.skin)}"/></g>
            <g class="eyeR"><ellipse class="eyeWhiteR" rx="6.5" ry="5" cx="10" cy="-4" fill="#f6f1e6"/><circle class="pupilR" r="2.8" cx="10" cy="-4" fill="${cfg.eyes}"/><path class="lidR" fill="${c(cfg.skin)}"/></g>
            <path class="browL" fill="${c(cfg.brow)}"/>
            <path class="browR" fill="${c(cfg.brow)}"/>
            <path class="nose" fill="${c(cfg.cfgNose || cfg.skinShade)}"/>
            <path class="mouth" fill="${shade ? '#0b0f1a' : '#7a3b3b'}"/>
            <path class="mouthLine" fill="none" stroke="${shade ? '#0b0f1a' : '#5a2a2a'}" stroke-width="1.2"/>
          </g>
          ${C.beard && !shade ? `<path class="beard" fill="${cfg.hairShade}" opacity="0.95"/>` : ''}
          <path class="hair" fill="${c(cfg.hair)}"/>
          ${C.cap && !shade ? `<path class="cap" fill="${cfg.coatShade}"/><path class="capBand" fill="#1c1a17"/>` : ''}
          ${C.glasses && !shade ? `<g class="glasses" fill="none" stroke="#c9a54a" stroke-width="1.6"><circle cx="-10" cy="-4" r="8"/><circle cx="10" cy="-4" r="8"/><path d="M-2 -4H2"/></g>` : ''}
        </g>
      </g>`;
    const q = s => g.querySelector(s);
    const refs = {
      g, shadow: q('.shadow'), rig: q('.rig'),
      armL1: q('.armL1'), armL2: q('.armL2'), handL: q('.handL'),
      armR1: q('.armR1'), armR2: q('.armR2'), handR: q('.handR'),
      legL1: q('.legL1'), legL2: q('.legL2'), bootL: q('.bootL'),
      legR1: q('.legR1'), legR2: q('.legR2'), bootR: q('.bootR'),
      torso: q('.torso'), coatFlap: q('.coatFlap'), shirt: q('.shirt'), scarf: q('.scarf'),
      headG: q('.headG'), jaw: q('.jaw'), hair: q('.hair'),
      lidL: q('.lidL'), lidR: q('.lidR'), pupilL: q('.pupilL'), pupilR: q('.pupilR'),
      browL: q('.browL'), browR: q('.browR'), nose: q('.nose'),
      mouth: q('.mouth'), mouthLine: q('.mouthLine'), beard: q('.beard')
    };
    refs.cfg = C;
    const api = { refs, cfg: C, opts };
    api.update = function (t, state, extra) {
      extra = extra || {};
      const P = computePose(C, state, t, extra);
      const b = C.build;
      // tête
      refs.headG.setAttribute('transform', `translate(${P.head[0].toFixed(1)} ${P.head[1].toFixed(1)}) rotate(${(P.headTilt + (extra.headTilt || 0)).toFixed(1)})`);
      // torse
      refs.torso.setAttribute('d', `M${P.shL[0]} ${P.shL[1]}Q${P.chest[0] - 26} ${P.chest[1] + 24} ${P.hipL[0] - 6} ${P.hipL[1] + 6}L${P.hipR[0] + 6} ${P.hipR[1] + 6}Q${P.chest[0] + 26} ${P.chest[1] + 24} ${P.shR[0]} ${P.shR[1]}Q${P.chest[0]} ${P.chest[1] - 10} ${P.shL[0]} ${P.shL[1]}Z`);
      refs.coatFlap.setAttribute('d', `M${P.hipL[0] - 4} ${P.hipL[1] + 4}L${P.hipL[0] - 16} ${P.hipL[1] + 60}L${P.hipR[0] + 14} ${P.hipR[1] + 58}L${P.hipR[0] + 4} ${P.hipR[1] + 4}Z`);
      refs.shirt.setAttribute('d', `M${P.chest[0] - 7} ${P.chest[1] - 4}L${P.chest[0] + 7} ${P.chest[1] - 4}L${P.chest[0] + 4} ${P.chest[1] + 22}L${P.chest[0] - 4} ${P.chest[1] + 22}Z`);
      refs.scarf.setAttribute('d', `M${P.neck[0] - 14} ${P.neck[1] + 2}Q${P.neck[0]} ${P.neck[1] - 6} ${P.neck[0] + 14} ${P.neck[1] + 2}Q${P.neck[0] + 6} ${P.neck[1] + 12} ${P.neck[0] - 6} ${P.neck[1] + 11}Z`);
      // bras
      refs.armL1.setAttribute('d', capPath(P.shL, P.elL, 9, 7.5));
      refs.armL2.setAttribute('d', capPath(P.elL, P.haL, 7.5, 6));
      refs.handL.setAttribute('cx', P.haL[0]); refs.handL.setAttribute('cy', P.haL[1]);
      refs.armR1.setAttribute('d', capPath(P.shR, P.elR, 9.5, 8));
      refs.armR2.setAttribute('d', capPath(P.elR, P.haR, 8, 6.5));
      refs.handR.setAttribute('cx', P.haR[0]); refs.handR.setAttribute('cy', P.haR[1]);
      // jambes
      refs.legL1.setAttribute('d', capPath(P.hipL, P.knL, 11, 9));
      refs.legL2.setAttribute('d', capPath(P.knL, P.ftL, 9, 7));
      refs.bootL.setAttribute('d', bootPath(P.ftL, 1));
      refs.legR1.setAttribute('d', capPath(P.hipR, P.knR, 11.5, 9.5));
      refs.legR2.setAttribute('d', capPath(P.knR, P.ftR, 9.5, 7));
      refs.bootR.setAttribute('d', bootPath(P.ftR, 1));
      refs.shadow.setAttribute('rx', (40 + Math.abs(P.pelvis[0]) * 0.6).toFixed(1));
      // visage
      const blink = (extra.blink !== undefined) ? extra.blink : blinkAt(t);
      setFace(refs, extra.expression || 'neutral', blink, extra.mouth || 'X', extra.look || 0);
      return P;
    };
    return api;
  }

  function bootPath(f, dir) {
    return `M${f[0] - 7} ${f[1] - 6}L${f[0] + 7} ${f[1] - 6}L${f[0] + 11 * dir} ${f[1] + 2}L${f[0] - 8 * dir} ${f[1] + 2}Z`;
  }
  function blinkAt(t) {
    const p = (t * 0.7) % 4.3;
    return p < 0.16 ? Math.sin(p / 0.16 * Math.PI) : 0;
  }

  // Expressions : sourcils, paupières, bouche de repos.
  const EXPR = {
    neutral:    { browL: [-17, -15, 3, 0], browR: [11, -15, 3, 0], lid: 0, open: 1 },
    curious:    { browL: [-17, -18, 4, -3], browR: [11, -14, 3, 1], lid: 0.15, open: 1.15 },
    worried:    { browL: [-17, -14, 3, 3], browR: [11, -14, 3, 3], lid: 0.2, open: 0.95 },
    afraid:     { browL: [-17, -19, 4, 2], browR: [11, -19, 4, 2], lid: -0.4, open: 1.25 },
    happy:      { browL: [-17, -17, 4, -2], browR: [11, -17, 4, -2], lid: 0.5, open: 1 },
    sad:        { browL: [-17, -13, 3, 4], browR: [11, -13, 3, 4], lid: 0.45, open: 0.9 },
    angry:      { browL: [-17, -13, 4, 5], browR: [11, -13, 4, 5], lid: 0.1, open: 1 },
    determined: { browL: [-17, -14, 4, 3], browR: [11, -14, 4, 3], lid: 0.1, open: 1.05 },
    calm:       { browL: [-17, -15, 3, 1], browR: [11, -15, 3, 1], lid: 0.35, open: 0.95 },
    awe:        { browL: [-17, -20, 3, -2], browR: [11, -20, 3, -2], lid: -0.3, open: 1.2 },
    urgent:     { browL: [-17, -16, 4, 1], browR: [11, -16, 4, 1], lid: -0.2, open: 1.1 },
    mysterious: { browL: [-17, -14, 3, 2], browR: [11, -14, 3, 2], lid: 0.5, open: 0.9 }
  };

  function setFace(refs, expr, blink, mouth, look) {
    const e = EXPR[expr] || EXPR.neutral;
    const bl = expressBrow(e.browL, refs.browL), br = expressBrow(e.browR, refs.browR);
    refs.browL.setAttribute('d', bl);
    refs.browR.setAttribute('d', br);
    refs.lidL.setAttribute('d', lidPath(-10, -4, 6.5, clamp(blink + e.lid * 0.3, 0, 1)));
    refs.lidR.setAttribute('d', lidPath(10, -4, 6.5, clamp(blink + e.lid * 0.3, 0, 1)));
    refs.pupilL.setAttribute('cx', -10 + look * 2.2); refs.pupilR.setAttribute('cx', 10 + look * 2.2);
    refs.nose.setAttribute('d', 'M-1 -2q3 3 -1 5q-2 0 -3 -1');
    const mw = 8 * (e.open || 1);
    refs.mouth.setAttribute('d', mouthPath(mouth, mw, 5.5));
    refs.mouthLine.setAttribute('d', mouth === 'X' ? `M-5 10q5 2 9 0` : '');
    refs.jaw.setAttribute('d', `M-22 4q6 24 22 24q16 0 22 -24q-20 8 -44 0Z`);
    refs.hair.setAttribute('d', hairPath(refs.cfg.hairStyle, 0));
  }
  function expressBrow(b, el) {
    const [x, y, w, tilt] = b;
    return `M${x} ${y}q${w} ${tilt - 1} ${w * 2} ${tilt}`;
  }
  function lidPath(cx, cy, r, k) {
    const y = cy - r + k * (2 * r);
    return `M${cx - r - 1} ${cy - r - 1}L${cx + r + 1} ${cy - r - 1}L${cx + r + 1} ${y.toFixed(1)}Q${cx} ${(y + 3).toFixed(1)} ${cx - r - 1} ${y.toFixed(1)}Z`;
  }
  function hairPath(style, seed) {
    switch (style) {
      case 'messy': return 'M-27 -6q-2 -30 27 -30q29 0 27 30q-4 -12 -12 -14q-6 8 -18 6q-10 -2 -14 8Z';
      case 'swept': return 'M-26 -8q-2 -28 26 -28q28 0 26 28q-6 -14 -18 -16q-14 -2 -20 8q-6 -2 -14 8Z';
      case 'braid': return 'M-27 -4q-3 -32 27 -32q30 0 27 32q-5 -16 -16 -18q-12 -2 -18 6q-8 -2 -20 12Z';
      case 'shaggy': return 'M-28 -2q-4 -32 28 -32q32 0 28 32q-6 -12 -14 -12q-4 8 -14 6q-10 -2 -14 6q-8 0 -14 0Z';
      default: return 'M-26 -6q-2 -28 26 -28q28 0 26 28q-8 -12 -26 -12q-18 0 -26 12Z';
    }
  }

  NS.CAST = CAST;
  NS.createCharacter = createCharacter;
  NS.computePose = computePose;
  NS.mouthPath = mouthPath;
  NS.ease = ease; NS.lerp = lerp; NS.clamp = clamp;
})(typeof window !== 'undefined' ? window : globalThis);
