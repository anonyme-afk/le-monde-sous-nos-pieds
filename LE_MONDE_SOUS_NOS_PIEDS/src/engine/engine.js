/* LE MONDE SOUS NOS PIEDS - moteur de scène
   Rend une scène à un instant t : caméra multi-plans, personnages, bouche
   synchronisée avec les fichiers de lip-sync (Rhubarb), effets, sous-titres. */
(function (root) {
  'use strict';
  const NS = root.LMSN = root.LMSN || {};
  const SVGNS = 'http://www.w3.org/2000/svg';
  const W = 1920, H = 1080;

  function el(name, attrs, parent) {
    const n = document.createElementNS(SVGNS, name);
    if (attrs) for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  // transitions de caméra
  const EASE = {
    linear: t => t,
    easeInOut: ease,
    easeIn: t => t * t,
    easeOut: t => 1 - (1 - t) * (1 - t),
    hold: () => 0
  };

  // ---------- caméra ----------
  // Champ : centre (x,y) et zoom z. Les couches bougent à des vitesses différentes.
  function camAt(shot, t) {
    const d = Math.max(0.001, shot.t1 - shot.t0);
    let u = clamp((t - shot.t0) / d, 0, 1);
    const cam = shot.cam || {};
    const f = EASE[cam.ease || 'easeInOut'];
    u = f(u);
    const a = cam.from || { x: W / 2, y: H / 2, z: 1 };
    const b = cam.to || a;
    return { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), z: lerp(a.z, b.z, u) };
  }

  function applyLayer(transform, cam, depth, baseScale) {
    // profondeur 0 = lointain (quasi fixe), 1 = premier plan (suit la caméra)
    const px = (cam.x - W / 2) * depth;
    const py = (cam.y - H / 2) * depth;
    const z = 1 + (cam.z - 1) * (0.35 + depth * 0.8);
    transform.setAttribute('transform',
      `translate(${(-px * 0.55).toFixed(2)} ${(-py * 0.55).toFixed(2)}) translate(${W / 2} ${H / 2}) scale(${z.toFixed(4)}) translate(${-W / 2} ${-H / 2})`);
  }

  // ---------- décor : construit une fois, puis mis en mouvement ----------
  function buildBackdrop(bgId, defs) {
    const rootG = el('g', { class: 'backdrop' });
    const far = el('g', { class: 'layer-far' }, rootG);
    const mid = el('g', { class: 'layer-mid' }, rootG);
    const near = el('g', { class: 'layer-near' }, rootG);
    const layers = { far, mid, near };
    const fn = NS.BG[bgId];
    if (fn) fn(defs, layers, {});
    else el('rect', { x: 0, y: 0, width: W, height: H, fill: '#101018' }, far);
    return { rootG, layers };
  }

  // animation ambiante des éléments marqués
  function animateAmbient(rootG, t) {
    rootG.querySelectorAll('.mote').forEach(n => {
      const ph = +n.getAttribute('data-phase') || 0, sp = +n.getAttribute('data-speed') || 1, amp = +n.getAttribute('data-amp') || 20;
      const x = Math.sin(t * sp + ph) * amp, y = Math.cos(t * sp * 0.7 + ph) * amp * 0.5;
      n.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
    });
    rootG.querySelectorAll('.ripple').forEach(n => {
      const ph = +n.getAttribute('data-phase') || 0, sp = +n.getAttribute('data-speed') || 1, amp = +n.getAttribute('data-amp') || 4;
      const dx = Math.sin(t * sp * 0.8 + ph) * amp;
      n.setAttribute('transform', `translate(${dx.toFixed(1)} 0)`);
      n.setAttribute('opacity', (0.5 + 0.5 * Math.sin(t * sp * 1.3 + ph)).toFixed(2));
    });
    rootG.querySelectorAll('.spool').forEach(n => {
      const sp = +n.getAttribute('data-speed') || 1;
      n.setAttribute('transform', `rotate(${(t * 120 * sp % 360).toFixed(1)} ${n.getAttribute('cx')} ${n.getAttribute('cy')})`);
    });
    const core = rootG.querySelector('.core');
    if (core) core.setAttribute('opacity', (0.65 + 0.35 * Math.sin(t * 1.2)).toFixed(2));
  }

  // ---------- bouche / expressions ----------
  // lipData[lineId] = [{t0, t1, v:'A'|'B'...|'X'}]
  function mouthAt(line, t, lipData, delay) {
    if (!line) return 'X';
    const d = delay || 0;
    const seq = lipData[line.id];
    if (!seq) return 'X';
    const lt = t - line.t - d;
    if (lt < 0 || lt > line.dur + 0.05) return 'X';
    for (let i = 0; i < seq.length; i++) {
      if (lt >= seq[i].t0 && lt < seq[i].t1) return seq[i].v;
    }
    return 'X';
  }

  // ---------- scène ----------
  function createScene(svg, scene, filmData) {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    const defs = el('defs', {}, svg);
    const back = buildBackdrop(scene.bg, defs);
    svg.appendChild(back.rootG);
    const charsG = el('g', { class: 'chars' }, svg);
    const fxG = el('g', { class: 'fx' }, svg);
    const vig = el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#vig_global)', 'pointer-events': 'none' }, svg);
    const vigGrad = el('radialGradient', { id: 'vig_global', cx: 0.5, cy: 0.5, r: 0.72 }, defs);
    el('stop', { offset: 0.55, 'stop-color': '#000', 'stop-opacity': 0 }, vigGrad);
    el('stop', { offset: 1, 'stop-color': '#000', 'stop-opacity': 0.5 }, vigGrad);

    const chars = {};
    (scene.cast || []).forEach(id => {
      const cfg = NS.CAST[id];
      if (!cfg) return;
      const c = NS.createCharacter(cfg, { id });
      c.refs.g.style.display = 'none';
      charsG.appendChild(c.refs.g);
      chars[id] = c;
    });

    const lipData = filmData.lipsync || {};
    const api = { svg, scene, back, chars, charsG, fxG, defs, vig };

    api.shotAt = function (t) {
      const shots = scene.shots;
      for (let i = 0; i < shots.length; i++) if (t >= shots[i].t0 && t < shots[i].t1) return shots[i];
      return shots[shots.length - 1];
    };
    api.lineAt = function (t) {
      const lines = scene.lines || [];
      for (let i = 0; i < lines.length; i++) {
        const l = lines[i];
        if (t >= l.t - 0.02 && t < l.t + l.dur + 0.02) return l;
      }
      return null;
    };

    api.render = function (t) {
      const shot = api.shotAt(t);
      const cam = camAt(shot, t);
      applyLayer(back.layers.far, cam, 0.15);
      applyLayer(back.layers.mid, cam, 0.5);
      applyLayer(back.layers.near, cam, 1.0);
      animateAmbient(back.rootG, t);

      // personnages du plan
      const active = shot.chars || [];
      const activeIds = {};
      active.forEach(c => { activeIds[c.id] = c; });
      Object.keys(chars).forEach(id => {
        const c = chars[id];
        const cd = activeIds[id];
        if (!cd) { c.refs.g.style.display = 'none'; return; }
        c.refs.g.style.display = '';
        const line = api.lineAt(t);
        const speaking = line && line.char === id;
        const base = cd.state || 'idle';
        let state = base;
        if (speaking && (base === 'idle' || base === 'talk')) state = 'talk';
        const mouth = speaking ? mouthAt(line, t, lipData, cd.lipDelay || 0) : 'X';
        const expr = speaking ? (line.emotion || cd.expression || 'neutral') : (cd.expression || 'neutral');
        const sc = (cd.scale || 1) * (1 + (cam.z - 1) * 0.35);
        const depth = cd.depth === undefined ? 0.8 : cd.depth;
        const px = (cam.x - W / 2) * depth, py = (cam.y - H / 2) * depth;
        const z = 1 + (cam.z - 1) * (0.35 + depth * 0.8);
        const x = cd.x - px * 0.55, y = cd.y - py * 0.55;
        c.refs.g.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)}) scale(${(sc * z).toFixed(4)}) translate(${W / 2} ${H / 2}) scale(${(1 / z).toFixed(4)}) translate(${-W / 2} ${-H / 2})`);
        c.refs.g.setAttribute('opacity', cd.opacity === undefined ? 1 : cd.opacity);
        c.update(t + (cd.animOffset || 0), state, { expression: expr, mouth, look: cd.look || 0, blink: undefined, headTilt: cd.headTilt || 0, emotion: expr });
      });

      // effets du plan (pluie, neige, étincelles, éclairs...)
      renderFx(fxG, shot, t, defs);
      return shot;
    };
    return api;
  }

  // ---------- effets ----------
  function renderFx(g, shot, t, defs) {
    const fx = shot.fx || [];
    // on ne recrée pas les éléments : on les réutilise par clé
    const key = JSON.stringify(fx);
    if (g.getAttribute('data-key') !== key) {
      while (g.firstChild) g.removeChild(g.firstChild);
      g.setAttribute('data-key', key);
      fx.forEach((f, idx) => {
        if (f.type === 'rain') {
          const grp = el('g', { class: 'fx-rain', 'data-idx': idx }, g);
          const r = NS.bgUtil.rng(5);
          for (let i = 0; i < 220; i++) {
            const x = r() * (W + 200), y = r() * H, len = 20 + r() * 40;
            el('path', { d: `M${x} ${y}l${-len * 0.25} ${len}`, stroke: '#b8d0e8', 'stroke-width': 1 + r() * 1.4, opacity: (0.15 + r() * 0.3).toFixed(2) }, grp);
          }
        } else if (f.type === 'snow' || f.type === 'embers' || f.type === 'spores') {
          const grp = el('g', { class: 'fx-flakes', 'data-idx': idx }, g);
          const r = NS.bgUtil.rng(f.type === 'snow' ? 9 : f.type === 'embers' ? 13 : 17);
          const col = f.type === 'snow' ? '#e8f0ff' : f.type === 'embers' ? '#ffb060' : '#a8f0d0';
          for (let i = 0; i < 140; i++) {
            el('circle', { cx: (r() * W).toFixed(1), cy: (r() * H).toFixed(1), r: (1 + r() * 3).toFixed(2), fill: col, opacity: (0.2 + r() * 0.6).toFixed(2), 'data-sp': (20 + r() * 60).toFixed(0), 'data-ph': (r() * 6.28).toFixed(2) }, grp);
          }
        } else if (f.type === 'flash') {
          el('rect', { class: 'fx-flash', x: 0, y: 0, width: W, height: H, fill: '#dfeaff', opacity: 0, 'data-t': f.at || 0 }, g);
        } else if (f.type === 'fade') {
          el('rect', { class: 'fx-fade', x: 0, y: 0, width: W, height: H, fill: f.color || '#000', opacity: 0, 'data-in': f.in || 0.6, 'data-out': f.out || 0.6, 'data-t0': f.t0 || 0, 'data-t1': f.t1 || 9999 }, g);
        } else if (f.type === 'glow') {
          const id = 'fxglow_' + idx;
          NS.bgUtil.rgrad(defs, id, [[0, f.color || '#fff', 0.7], [1, f.color || '#fff', 0]], 0.5, 0.5, 0.5);
          el('circle', { class: 'fx-glow', cx: f.x, cy: f.y, r: f.r || 300, fill: `url(#${id})`, opacity: 0.6 }, g);
        }
      });
    }
    // animation
    g.querySelectorAll('.fx-rain path').forEach(n => {
      const m = /^M([\d.]+) ([\d.]+)l/.exec(n.getAttribute('d'));
      if (!m) return;
      const x = +m[1], y = +m[2];
      const ny = ((y + t * 900) % (H + 200));
      n.setAttribute('transform', `translate(${(-t * 220 % 60).toFixed(1)} ${(ny - y).toFixed(1)})`);
    });
    g.querySelectorAll('.fx-flakes circle').forEach(n => {
      const sp = +n.getAttribute('data-sp'), ph = +n.getAttribute('data-ph');
      const cy = +n.getAttribute('cy'), cx = +n.getAttribute('cx');
      const dy = ((cy + t * sp) % (H + 40));
      const dx = Math.sin(t * 0.6 + ph) * 26;
      n.setAttribute('transform', `translate(${dx.toFixed(1)} ${(dy - cy).toFixed(1)})`);
    });
    g.querySelectorAll('.fx-flash').forEach(n => {
      const at = +n.getAttribute('data-t');
      const dt = t - at;
      const o = dt >= 0 && dt < 0.45 ? (1 - dt / 0.45) * 0.92 : 0;
      n.setAttribute('opacity', o.toFixed(2));
    });
    g.querySelectorAll('.fx-fade').forEach(n => {
      const t0 = +n.getAttribute('data-t0'), t1 = +n.getAttribute('data-t1');
      const fi = +n.getAttribute('data-in'), fo = +n.getAttribute('data-out');
      let o = 0;
      if (t >= t0 && t <= t0 + fi) o = 1 - (t - t0) / fi;
      else if (t > t0 + fi && t < t1 - fo) o = 0;
      else if (t >= t1 - fo && t <= t1) o = (t - (t1 - fo)) / fo;
      else if (t > t1) o = 0;
      n.setAttribute('opacity', clamp(o, 0, 1).toFixed(2));
    });
    g.querySelectorAll('.fx-glow').forEach(n => {
      n.setAttribute('opacity', (0.45 + 0.25 * Math.sin(t * 1.5)).toFixed(2));
    });
  }

  NS.Scene = { createScene, camAt, W, H, el };
})(typeof window !== 'undefined' ? window : globalThis);
