/* LE MONDE SOUS NOS PIEDS - lecteur de film
   Rendu SVG image par image depuis src/story/film.json.
   Utilisable en direct (index.html) ou en rendu hors ligne (render.html +
   window.__renderFrame(i) piloté par Playwright). */
(function (root) {
  'use strict';
  const NS = root.LMSN;
  const W = 1920, H = 1080;

  function el(name, attrs, parent) {
    const n = document.createElementNS('http://www.w3.org/2000/svg', name);
    if (attrs) for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }

  // ---------- placement des personnages dans un plan ----------
  const CHAR_SCALE = 2.05;          // personnage ~300 unités -> ~615 px
  function layout(shot, scene) {
    const ids = shot.chars && shot.chars.length ? shot.chars : scene.cast.slice(0, 1);
    const n = ids.length;
    const kind = shot.kind || 'medium';
    const baseY = 985;
    const spread = kind === 'close' || kind === 'detail' ? 360 : kind === 'wide' || kind === 'vista' ? 520 : 430;
    return ids.map((id, i) => {
      const off = (i - (n - 1) / 2);
      let x = 960 + off * spread;
      let scale = CHAR_SCALE;
      let y = baseY;
      if (kind === 'close' || kind === 'detail') { scale *= 1.25; y = baseY + 40; }
      if (kind === 'wide' || kind === 'vista' || kind === 'aerial') { scale *= 0.8; y = baseY - 20; }
      if (id === 'soren') scale *= 1.06;
      if (id === 'elias') scale *= 0.97;
      // alternance : le personnage qui parle se tient légèrement en avant
      return { id, x, y, scale, depth: 0.8, flip: x < 960 };
    });
  }

  // état de jeu d'un plan (marche, assise, etc.)
  const BEAT_STATE = {
    action: 'run', run: 'run', walk: 'walk', climb: 'climb', descent: 'climb',
    storm: 'shield', creature: 'shield', volcano: 'run', boat: 'sit', cave: 'walk',
    crowd: 'talk', vista: 'idle', detail: 'talk', end: 'idle'
  };

  function shotAt(scene, t) {
    for (const s of scene.shots) if (t >= s.t0 && t < s.t1) return s;
    return scene.shots[scene.shots.length - 1];
  }

  function mouthFor(lineId, local, lips) {
    const seq = lips && lips[lineId];
    if (!seq) return 'X';
    for (const c of seq) if (local >= c.t0 && local < c.t1) return c.v;
    return 'X';
  }

  function createPlayer(svg, film) {
    const lips = film.lipsync || null;
    const cache = {};
    const api = {};
    api.film = film;
    api.sceneAt = function (t) {
      for (const sc of film.scenes) if (t >= sc.t0 && t < sc.t1) return sc;
      return film.scenes[film.scenes.length - 1];
    };
    api.lineAt = function (t) {
      for (const sc of film.scenes) {
        if (t < sc.t0 - 1 || t > sc.t1 + 1) continue;
        for (const sh of sc.shots) {
          for (const lid of sh.lines) {
            const l = film._lines[lid];
            if (l && t >= l.t && t < l.t + l.dur) return l;
          }
        }
      }
      return null;
    };
    api.render = function (t) {
      const scene = api.sceneAt(t);
      if (!cache.scene || cache.scene.id !== scene.id) {
        cache.scene = scene;
        cache.player = NS.Scene.createScene(svg, scene, { lipsync: lips });
      }
      const shot = cache.player.render(t);
      const line = api.lineAt(t);
      applyLayout(cache.player, shot, scene, t, line, lips);
      // fondu d'ouverture / fermeture
      let fade = 0;
      if (t < film.intro) fade = Math.max(fade, 1 - t / Math.max(0.5, film.intro - 2.5));
      if (t > film.duration - film.outro) fade = Math.max(fade, Math.min(1, (t - (film.duration - film.outro)) / 4));
      if (scene.startFade) fade = Math.max(fade, scene.startFade);
      let fadeEl = svg.querySelector('.film-fade');
      if (!fadeEl) {
        fadeEl = el('rect', { class: 'film-fade', x: 0, y: 0, width: W, height: H, fill: '#000', 'pointer-events': 'none' });
        svg.appendChild(fadeEl);
      }
      fadeEl.setAttribute('opacity', fade.toFixed(3));
      // cartons (ouverture, titres de séquence, fin)
      drawCards(svg, film, scene, t);
      return shot;
    };
    return api;
  }

  function applyLayout(player, shot, scene, t, line, lips) {
    const places = layout(shot, scene);
    const state = BEAT_STATE[shot.kind] || 'idle';
    places.forEach((p, i) => {
      const c = player.chars[p.id];
      if (!c) return;
      // position en unités du rig (pieds à y=0), avec mise en scène
      c.refs.g.setAttribute('transform', `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)}) scale(${(p.scale * (p.flip ? -1 : 1)).toFixed(3)} ${p.scale.toFixed(3)})`);
      const speaking = line && line.char === p.id;
      const mouth = speaking ? mouthFor(line.id, t - line.t, lips) : 'X';
      const expr = speaking ? line.emotion : (shot.kind === 'creature' ? 'afraid' : shot.kind === 'volcano' ? 'urgent' : (i === 0 ? 'neutral' : 'calm'));
      const st = speaking ? (state === 'idle' ? 'talk' : state) : state;
      c.update(t + i * 0.6, st, { expression: expr, mouth, look: speaking ? 0 : (i % 2 ? 1 : -1), emotion: expr });
    });
  }

  // ---------- cartons ----------
  function drawCards(svg, film, scene, t) {
    let g = svg.querySelector('.cards');
    if (!g) { g = el('g', { class: 'cards', 'pointer-events': 'none' }, svg); }
    const want = [];
    if (t < film.intro) {
      want.push({ key: 'title', type: 'title', o: Math.min(1, t / 1.5) * Math.min(1, (film.intro - t) / 1.2) });
    }
    if (t >= scene.t0 && t < scene.t0 + 5 && scene.id !== 'S1') {
      want.push({ key: 'seq_' + scene.id, type: 'seq', o: Math.min(1, (t - scene.t0) / 1) * Math.min(1, (scene.t0 + 5 - t) / 1.2), act: scene.act, id: scene.id, title: scene.title });
    }
    if (t > film.duration - film.outro + 3) {
      want.push({ key: 'end', type: 'end', o: Math.min(1, (t - (film.duration - film.outro + 3)) / 2) });
    }
    while (g.firstChild) g.removeChild(g.firstChild);
    want.forEach(w => {
      if (w.o <= 0.01) return;
      const gg = el('g', { opacity: w.o.toFixed(3) }, g);
      if (w.type === 'title') {
        el('text', { x: 960, y: 500, 'text-anchor': 'middle', 'font-family': 'Georgia, serif', 'font-size': 92, fill: '#f0e6d2', 'letter-spacing': 12 }, gg).textContent = 'LE MONDE';
        el('text', { x: 960, y: 600, 'text-anchor': 'middle', 'font-family': 'Georgia, serif', 'font-size': 92, fill: '#f0e6d2', 'letter-spacing': 12 }, gg).textContent = 'SOUS NOS PIEDS';
        el('text', { x: 960, y: 690, 'text-anchor': 'middle', 'font-family': 'Georgia, serif', 'font-size': 30, fill: '#c8b89a', 'letter-spacing': 6 }, gg).textContent = 'un film d\'animation · 1889';
      } else if (w.type === 'seq') {
        el('text', { x: 120, y: 120, 'font-family': 'Georgia, serif', 'font-size': 34, fill: '#e8dcc0', 'letter-spacing': 4 }, gg).textContent = `${w.id} · ACTE ${w.act}`;
        el('text', { x: 120, y: 168, 'font-family': 'Georgia, serif', 'font-size': 22, fill: '#a89878', 'letter-spacing': 3 }, gg).textContent = w.title.toUpperCase();
      } else {
        el('text', { x: 960, y: 520, 'text-anchor': 'middle', 'font-family': 'Georgia, serif', 'font-size': 64, fill: '#f0e6d2', 'letter-spacing': 8 }, gg).textContent = 'FIN';
        el('text', { x: 960, y: 600, 'text-anchor': 'middle', 'font-family': 'Georgia, serif', 'font-size': 26, fill: '#c8b89a', 'letter-spacing': 4 }, gg).textContent = 'LE MONDE SOUS NOS PIEDS';
      }
    });
  }

  NS.Player = { createPlayer };
})(typeof window !== 'undefined' ? window : globalThis);
