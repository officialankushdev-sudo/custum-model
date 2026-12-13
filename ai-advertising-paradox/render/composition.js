/* The AI Advertising Paradox — deterministic motion-graphics composition.
   window.renderFrame(t) draws the frame at video time t (seconds). Narration time n = t - OFF. */
'use strict';
const W = 1080, H = 1920, FPS = 30, OFF = 0.15, DURATION = 60.0;
const C = { bg: '#101114', iv: '#F2EFE7', gold: '#D8B66A', red: '#E31B23', purp: '#47247B', purpL: '#9B7BD6', grey: '#92949B', ink: '#17181C' };
const F = { SG: '"Space Grotesk"', IN: '"Inter"', MO: '"IBM Plex Mono"', PF: '"Playfair Display"' };
window.COUNTS = window.COUNTS || {};

/* ---------- math ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, p) => a + (b - a) * p;
const E = {
  lin: p => p,
  out: p => 1 - Math.pow(1 - p, 3),
  in: p => p * p * p,
  io: p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  quint: p => 1 - Math.pow(1 - p, 5),
  expo: p => (p >= 1 ? 1 : 1 - Math.pow(2, -10 * p)),
  back: p => { const c1 = 1.25, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  sine: p => -(Math.cos(Math.PI * p) - 1) / 2,
};
const R = (t, a, b, e = E.out) => e(clamp((t - a) / (b - a)));
const LR = (r1, r2, p) => ({ x: lerp(r1.x, r2.x, p), y: lerp(r1.y, r2.y, p), w: lerp(r1.w, r2.w, p), h: lerp(r1.h, r2.h, p) });
const FULL = { x: 0, y: 0, w: W, h: H };
function rng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
function hash(i) { let x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

/* ---------- keyed DOM pool (immediate-mode) ---------- */
const stage = document.getElementById('stage');
const pool = new Map(); const used = new Set(); let pending = [];
function node(key, tag = 'div', parent = stage) {
  let e = pool.get(key);
  if (!e) {
    e = tag === 'svg' ? document.createElementNS('http://www.w3.org/2000/svg', 'svg') : document.createElement(tag);
    (typeof parent === 'string' ? node(parent) : parent).appendChild(e);
    pool.set(key, e);
  }
  used.add(key);
  return e;
}
function css(e, s) { if (e._css !== s) { e.setAttribute('style', s); e._css = s; } return e; }
function html(e, h) { if (e._h !== h) { e.innerHTML = h; e._h = h; } return e; }
function endFrame() {
  for (const [k, e] of pool) if (!used.has(k) && e._css !== 'display:none') { e.setAttribute('style', 'display:none'); e._css = 'display:none'; }
  used.clear();
}
function group(key, s = '', parent = stage) { return css(node(key, 'div', parent), `left:0;top:0;width:${W}px;height:${H}px;${s}`); }

/* ---------- footage ---------- */
function framePath(clip, lt, thumb) {
  const n = window.COUNTS[clip] || 1;
  const i = clamp(Math.floor(lt * FPS + 1e-4), 0, n - 1);
  return `frames/${thumb ? 'thumb' : 'full'}/${clip}/${String(i).padStart(4, '0')}.jpg`;
}
function footage(key, r, o = {}, parent = stage) {
  const { clip, lt = 0, posx = 50, posy = 50, zoom = 1, thumb = false, filter = 'none', radius = 0, opacity = 1, rot = 0, z = 2, frame = 0, shadow = 0, extra = '', clipPath = '' } = o;
  const e = node(key, 'div', parent);
  const sh = [];
  if (frame > 0) sh.push(`0 0 0 2px rgba(242,239,231,${0.20 * frame})`);
  if (shadow > 0) sh.push(`0 ${28 * shadow}px ${70 * shadow}px rgba(0,0,0,${0.55 * shadow})`);
  css(e, `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;overflow:hidden;opacity:${opacity};transform:rotate(${rot}deg);z-index:${z};border-radius:${radius}px;background:#000;${sh.length ? 'box-shadow:' + sh.join(',') + ';' : ''}${clipPath ? 'clip-path:' + clipPath + ';' : ''}${extra}`);
  const im = node(key + '/img', 'img', e);
  const src = framePath(clip, lt, thumb);
  if (im._src !== src) { im._src = src; im.src = src; pending.push(im); }
  css(im, `left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:${posx}% ${posy}%;transform:scale(${zoom});transform-origin:${posx}% ${posy}%;filter:${filter};`);
  return e;
}
// playlist: [[startN, clip, inOffset]] -> {clip, lt}
function track(list, n) {
  let cur = list[0];
  for (const s of list) if (n >= s[0]) cur = s;
  return { clip: cur[1], lt: n - cur[0] + (cur[2] || 0) };
}

/* ---------- typography ---------- */
const mctx = document.createElement('canvas').getContext('2d');
const mcache = new Map();
function measure(txt, font, weight, size, ls = 0) {
  const k = txt + font + weight + size + ls;
  if (!mcache.has(k)) { mctx.font = `${weight} ${size}px ${font}`; mcache.set(k, mctx.measureText(txt).width + ls * size * txt.length); }
  return mcache.get(k);
}
function fit(txt, font, weight, size, maxW, ls = 0) { const w = measure(txt, font, weight, size, ls); return w > maxW ? Math.floor(size * maxW / w) : size; }
// text block. o: x,y,size,font,weight,color,ls,align,w,opacity,tx,ty,scale,z,extra,lh
function text(key, o, content, parent = stage) {
  const { x = 0, y = 0, size = 40, font = F.SG, weight = 700, color = C.iv, ls = 0, align = 'left', w = null, opacity = 1, tx = 0, ty = 0, scale = 1, z = 10, extra = '', lh = 1.05, origin = 'left top', italic = false } = o;
  const e = node(key, 'div', parent);
  css(e, `left:${x}px;top:${y}px;${w ? 'width:' + w + 'px;' : 'white-space:nowrap;'}font-family:${font};font-weight:${weight};${italic ? 'font-style:italic;' : ''}font-size:${size}px;line-height:${lh};letter-spacing:${ls}em;color:${color};text-align:${align};opacity:${opacity};transform:translate(${tx}px,${ty}px) scale(${scale});transform-origin:${origin};z-index:${z};${extra}`);
  html(e, content);
  return e;
}
// mask reveal: line slides up from below inside a clipping box. p in [0,1] enter, q in [0,1] exit (slides up and out)
function maskText(key, o, content, p, q = 0, parent = stage) {
  const size = o.size || 40, lh = o.lh || 1.05;
  const hgt = Math.ceil(size * lh * 1.18);
  const wrap = node(key, 'div', parent);
  css(wrap, `left:${o.x || 0}px;top:${(o.y || 0) - size * 0.1}px;width:${o.boxW || 1080}px;height:${hgt}px;overflow:hidden;z-index:${o.z || 10};opacity:${o.opacity === undefined ? 1 : o.opacity};${o.wrapExtra || ''}`);
  const dy = (1 - p) * hgt * 1.05 - q * hgt * 1.05;
  return text(key + '/t', { ...o, x: o.innerX || 0, y: size * 0.1, ty: dy, z: 1, opacity: 1 }, content, wrap);
}
function rect(key, r, s, parent = stage) { return css(node(key, 'div', parent), `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;${s}`); }
// straight line segment drawn from (x1,y1) towards (x2,y2) by p
function seg(key, x1, y1, x2, y2, p, color = C.gold, wdt = 2, z = 6, opacity = 1, parent = stage) {
  const len = Math.hypot(x2 - x1, y2 - y1) * p, ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;
  return css(node(key, 'div', parent), `left:${x1}px;top:${y1 - wdt / 2}px;width:${len}px;height:${wdt}px;background:${color};transform-origin:0 50%;transform:rotate(${ang}deg);z-index:${z};opacity:${opacity};`);
}
function svg(key, r, inner, s = '', parent = stage) {
  const e = node(key, 'svg', parent);
  if (e._vb !== `${r.w}x${r.h}`) { e.setAttribute('viewBox', `0 0 ${r.w} ${r.h}`); e.setAttribute('width', r.w); e.setAttribute('height', r.h); e._vb = `${r.w}x${r.h}`; }
  css(e, `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;${s}`);
  html(e, inner);
  return e;
}
const mono = (key, o, content, parent) => text(key, { font: F.MO, weight: 500, size: 30, color: C.grey, ls: 0.06, ...o }, content, parent);

/* ---------- textures ---------- */
const GRAIN = [];
(function makeGrain() {
  for (let k = 0; k < 8; k++) {
    const cv = document.createElement('canvas'); cv.width = 360; cv.height = 640;
    const cx = cv.getContext('2d'); const img = cx.createImageData(360, 640); const r = rng(1000 + k);
    for (let i = 0; i < img.data.length; i += 4) { const v = 128 + (r() + r() + r() - 1.5) * 120; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
    cx.putImageData(img, 0, 0); GRAIN.push(cv.toDataURL('image/png'));
  }
})();
const PAPER = (function makePaper() {
  const cv = document.createElement('canvas'); cv.width = 540; cv.height = 960; const cx = cv.getContext('2d');
  cx.fillStyle = '#EEEADF'; cx.fillRect(0, 0, 540, 960); const r = rng(77);
  for (let i = 0; i < 9000; i++) { cx.fillStyle = `rgba(${r() < 0.5 ? '90,80,60' : '255,255,250'},${0.03 + r() * 0.05})`; cx.fillRect(r() * 540, r() * 960, 1 + r() * 2.5, 0.6 + r() * 1.2); }
  const g = cx.createRadialGradient(270, 430, 100, 270, 480, 700); g.addColorStop(0, 'rgba(255,255,255,0.10)'); g.addColorStop(1, 'rgba(120,100,70,0.16)');
  cx.fillStyle = g; cx.fillRect(0, 0, 540, 960); return cv.toDataURL('image/jpeg', 0.92);
})();
function overlays(t) {
  if (window.ALPHA) return;
  const gi = Math.floor(t * FPS) % GRAIN.length;
  css(node('ov_grain'), `left:0;top:0;width:${W}px;height:${H}px;z-index:90;pointer-events:none;background-image:url(${GRAIN[gi]});background-size:${W}px ${H}px;mix-blend-mode:overlay;opacity:0.10;`);
  css(node('ov_vig'), `left:0;top:0;width:${W}px;height:${H}px;z-index:89;background:radial-gradient(ellipse 85% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%);`);
}
function bg(color, extra = '') { if (window.ALPHA) { css(node('bg'), 'display:none'); return; } css(node('bg'), `left:0;top:0;width:${W}px;height:${H}px;z-index:0;background:${color};${extra}`); }
function boardGrid(key, op, parent = stage) {
  css(node(key, 'div', parent), `left:0;top:0;width:${W}px;height:${H}px;z-index:1;opacity:${op};background-image:linear-gradient(rgba(242,239,231,0.045) 1px, transparent 1px),linear-gradient(90deg, rgba(242,239,231,0.045) 1px, transparent 1px);background-size:90px 90px;background-position:0 30px;`);
}
function crosshair(key, x, y, op, color = C.grey, parent = stage) {
  return svg(key, { x: x - 14, y: y - 14, w: 28, h: 28 }, `<path d="M14 0V28M0 14H28" stroke="${color}" stroke-width="1.5"/>`, `z-index:7;opacity:${op};`, parent);
}
function tagLabel(key, x, y, color, label, op, parent = stage, size = 26) {
  rect(key + '_sq', { x, y: y + size * 0.22, w: size * 0.62, h: size * 0.62 }, `background:${color};z-index:12;opacity:${op};`, parent);
  return mono(key, { x: x + size * 1.05, y, size, color: C.iv, opacity: op, z: 12 }, label, parent);
}
const gradTop = (key, a, h = 620, parent = stage) => rect(key, { x: 0, y: 0, w: W, h }, `z-index:4;background:linear-gradient(rgba(10,10,12,${a}),rgba(10,10,12,0));`, parent);
const gradBot = (key, a, col = '10,10,12', h = 820, parent = stage) => rect(key, { x: 0, y: H - h, w: W, h }, `z-index:4;background:linear-gradient(rgba(${col},0),rgba(${col},${a}));`, parent);

/* ---------- icons ---------- */
const GLYPH = {
  clothing: '<path d="M78 58 l8 -6 l8 6 M86 52 v-4 a3 3 0 1 1 3 -3 M70 70 l16 -12 l16 12 z"/>',
  footwear: '<path d="M68 82 v-14 l10 2 q6 8 16 9 q8 1 8 6 v2 h-34 z"/>',
  optician: '<circle cx="76" cy="72" r="8"/><circle cx="96" cy="72" r="8"/><path d="M84 71 q2 -3 4 0 M68 70 l-4 -6 M104 70 l4 -6"/>',
  electronics: '<rect x="78" y="55" width="18" height="32" rx="3"/><path d="M84 82 h6"/>',
  kirana: '<path d="M68 88 q-2 -18 8 -22 q-4 -6 4 -6 q8 0 4 6 q10 4 8 22 z M92 88 v-20 h12 v20 z M92 74 h12"/>',
};
function storefront(color, glyph, lit) {
  const fillA = lit ? 'rgba(216,182,106,0.16)' : 'rgba(242,239,231,0.03)';
  return `<g fill="none" stroke="${color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
    <path d="M6 30 L16 8 H124 L134 30 Z" fill="${fillA}"/>
    <path d="M6 30 q9 10 18 0 q9 10 18 0 q9 10 18 0 q9 10 18 0 q9 10 18 0 q9 10 18 0 q8 10 20 0"/>
    <rect x="14" y="40" width="112" height="62" fill="${fillA}"/>
    <rect x="24" y="54" width="28" height="48"/><path d="M46 78 v4"/>
    ${GLYPH[glyph]}
    <path d="M30 8 L24 30 M54 8 L50 30 M86 8 L90 30 M110 8 L116 30" stroke-width="1.5"/>
  </g>`;
}
function house(color, lit) {
  return `<g fill="${lit ? 'rgba(216,182,106,0.35)' : 'none'}" stroke="${color}" stroke-width="2.2" stroke-linejoin="round"><path d="M3 14 L15 4 L27 14 V27 H3 Z"/><path d="M12 27 V19 H18 V27"/></g>`;
}

/* ================= SCENES (n = narration time) ================= */
const COKE_A = { x: 70, y: 520, w: 690, h: 388 };
const CAD_A = { x: 320, y: 940, w: 690, h: 388 };
const COKE_B = { x: 70, y: 470, w: 620, h: 349 };
const CAD_B = { x: 70, y: 930, w: 620, h: 349 };
const COKE24 = [[2.3, 'c24_trucks'], [4.85, 'c24_bridge'], [7.5, 'c24_town'], [9.4, 'c24_disc']];

// S01 + S02 — the immediate comparison / the unanswered question
function sOpening(n) {
  bg(C.bg);
  const g = group('g01', 'z-index:5;');
  // board grid + markers (S02)
  const board = R(n, 3.0, 3.7) * (1 - R(n, 5.6, 6.1));
  boardGrid('o_grid', board, g);
  [[50, 440], [1030, 440], [50, 1330], [1030, 1330]].forEach((c, i) => crosshair('o_x' + i, c[0], c[1], board * R(n, 3.1 + i * 0.08, 3.4 + i * 0.08), C.grey, g));

  // HOOK: full-bleed Coca-Cola
  if (n < 1.2) {
    footage('o_hook', FULL, { clip: 'c24_bottle', lt: n + OFF, posx: 52, zoom: 1.07 - 0.05 * R(n, -0.15, 1.2, E.lin), z: 3 }, g);
    gradBot('o_hookgb', 0.5, '10,10,12', 700, g);
    tagLabel('o_hooktag', 70, 150, C.red, 'COCA-COLA · AI AD · 2024', R(n, 0.1, 0.4), g, 28);
  }
  // Cadbury: full-bleed hard cut at 1.2 then retract
  if (n >= 1.2 && n < 6.4) {
    const p1 = R(n, 1.85, 2.55, E.io), p2 = R(n, 3.05, 3.9, E.io), out = 1 - R(n, 5.6, 6.0);
    let r = LR(FULL, CAD_A, p1); r = LR(r, CAD_B, p2);
    footage('o_cad', r, { clip: 'cb_close', lt: n - 1.2, posx: lerp(80, 50, p1), zoom: lerp(1.04, 1, p1), frame: p1, shadow: p1, opacity: out, z: 3 }, g);
    if (p1 < 1) tagLabel('o_cadtag0', 70, 150, C.purp, 'CADBURY · AI AD', R(n, 1.3, 1.5) * (1 - p1), g, 28);
  }
  // Coca-Cola panel: mask-wipes in at 1.9, then to board, then expands to full
  if (n >= 2.3) {
    const pin = R(n, 2.3, 2.8, E.io), p2 = R(n, 3.05, 3.9, E.io), p3 = R(n, 5.75, 6.6, E.io);
    let r = LR(COKE_A, COKE_B, p2); r = LR(r, FULL, p3);
    const tr = track(COKE24, n);
    footage('o_coke', r, { clip: tr.clip, lt: tr.lt, posx: lerp(50, 48, p3), frame: 1 - p3, shadow: 1 - p3, z: 4, clipPath: `inset(0 ${(1 - pin) * 100}% 0 0)` }, g);
  }
  // S01 labels next to the diagonal panels
  const l1 = R(n, 2.6, 2.9) * (1 - R(n, 2.95, 3.2));
  tagLabel('o_l1', 785, 530, C.red, 'COCA-COLA', l1, g, 28);
  mono('o_l1b', { x: 785, y: 572, size: 24, opacity: l1 }, '01', g);
  tagLabel('o_l2', 70, 1290, C.purp, 'CADBURY', R(n, 2.3, 2.6) * (1 - R(n, 2.95, 3.2)), g, 28);
  mono('o_l2b', { x: 870, y: 1342, size: 24, opacity: l1 }, '02', g);

  // headline S01 -> S02
  const hOut = R(n, 3.8, 4.15, E.io);
  maskText('o_h1', { x: 70, y: 170, size: 112, boxW: 1000 }, 'TWO BRANDS.', R(n, 2.2, 2.65, E.quint), hOut, g);
  const s2 = fit('SAME TECHNOLOGY.', F.SG, 700, 96, 940);
  maskText('o_h2', { x: 70, y: 300, size: s2, boxW: 1000 }, `<span style="color:${C.gold}">SAME</span> TECHNOLOGY.`, R(n, 2.55, 3.0, E.quint), hOut, g);
  if (n > 3.8) {
    const fade = 1 - R(n, 5.55, 5.95);
    maskText('o_h3', { x: 70, y: 170, size: 112, boxW: 1000, opacity: fade }, 'DIFFERENT', R(n, 3.95, 4.4, E.quint), 0, g);
    maskText('o_h4', { x: 70, y: 292, size: 112, boxW: 1000, opacity: fade }, 'REACTIONS.', R(n, 4.08, 4.55, E.quint), 0, g);
    const wR = measure('REACTIONS.', F.SG, 700, 112);
    rect('o_ul', { x: 70, y: 412, w: wR * R(n, 4.5, 5.0, E.io), h: 5 }, `background:${C.gold};z-index:11;opacity:${fade};`, g);
  }
  // S02 annotations column
  const ann = (i, y, col, ex, brand, l1t, l2t, t0) => {
    const a = R(n, t0, t0 + 0.35) * (1 - R(n, 5.55, 5.9));
    const ax = 730;
    seg('o_an_ln' + i, 690, y + 40, 722, y + 40, R(n, t0 - 0.1, t0 + 0.15), col, 2, 8, a, g);
    rect('o_an_dot' + i, { x: 686, y: y + 36, w: 9, h: 9 }, `background:${col};border-radius:50%;z-index:9;opacity:${a};`, g);
    mono('o_an_ex' + i, { x: ax, y: y + 22, size: 24, color: C.gold, opacity: a, tx: (1 - a) * 20 }, ex, g);
    text('o_an_b' + i, { x: ax, y: y + 60, size: 42, opacity: a, tx: (1 - a) * 24 }, brand, g);
    mono('o_an_1' + i, { x: ax, y: y + 120, size: 22, opacity: a * 0.95 }, l1t, g);
    mono('o_an_2' + i, { x: ax, y: y + 152, size: 22, opacity: a * 0.95 }, l2t, g);
    const q = R(n, t0 + 0.5, t0 + 0.8) * (1 - R(n, 5.55, 5.9));
    rect('o_an_qb' + i, { x: ax, y: y + 206, w: 250, h: 52 }, `border:1.5px solid ${col};z-index:9;opacity:${q};`, g);
    mono('o_an_q' + i, { x: ax + 16, y: y + 216, size: 24, color: C.iv, opacity: q }, 'REACTION&nbsp;&nbsp;?', g);
  };
  ann(1, 470, C.red, 'EXHIBIT 01', 'COCA-COLA', 'AI-GENERATED', 'HOLIDAY ADS', 3.45);
  ann(2, 930, C.purpL, 'EXHIBIT 02', 'CADBURY', 'AI-PERSONALISED', 'DIWALI AD', 3.65);
  // vertical connector between exhibits with VS marker
  const vc = R(n, 3.8, 4.3, E.io) * (1 - R(n, 5.55, 5.9));
  seg('o_vc', 380, 828, 380, 922, vc, C.grey, 1.5, 6, 1, g);
  mono('o_vs', { x: 400, y: 858, size: 22, opacity: vc }, 'VS', g);
  // panel number chips
  const chip = R(n, 3.4, 3.7) * (1 - R(n, 5.55, 5.8));
  mono('o_c1', { x: 84, y: 484, size: 22, color: C.iv, opacity: chip, extra: 'background:rgba(16,17,20,0.85);padding:4px 10px;' }, '01', g);
  mono('o_c2', { x: 84, y: 944, size: 22, color: C.iv, opacity: chip, extra: 'background:rgba(16,17,20,0.85);padding:4px 10px;' }, '02', g);
}

// S03 — Coca-Cola's first attempt (full-bleed)
function sCoke1(n) {
  bg(C.bg);
  const g = group('g03', 'z-index:5;');
  const tr = track(COKE24, n);
  footage('c1_f', FULL, { clip: tr.clip, lt: tr.lt, posx: 48, z: 2 }, g);
  gradTop('c1_gt', 0.6, 620, g); gradBot('c1_gb', 0.55, '10,10,12', 700, g);
  rect('c1_bar', { x: 70, y: 168, w: 8, h: 150 * R(n, 6.7, 7.0, E.io) }, `background:${C.red};z-index:11;`, g);
  maskText('c1_t', { x: 100, y: 160, size: 78, boxW: 900 }, 'COCA-COLA', R(n, 6.78, 7.15, E.quint), 0, g);
  maskText('c1_s', { x: 100, y: 256, size: 32, font: F.MO, weight: 500, color: C.gold, ls: 0.12, boxW: 900 }, 'CASE STUDY 01', R(n, 6.95, 7.3, E.quint), 0, g);
  mono('c1_s2', { x: 100, y: 300, size: 24, opacity: R(n, 7.15, 7.5) }, 'AI-GENERATED HOLIDAY AD · 2024', g);
}

// S04 — two attempts (timeline)
const PA = { x: 70, y: 330, w: 640, h: 360 }, PB = { x: 370, y: 880, w: 640, h: 360 };
const COKE25 = [[9.3, 'c25_truck']];
function yearSlot(key, x, y, size, year, p, g) {
  // mechanical drop-and-lock
  const wrap = rect(key, { x, y, w: 330, h: size * 1.05 }, 'overflow:hidden;z-index:12;', g);
  text(key + '/t', { x: 0, y: 0, size, ty: (1 - E.back(clamp(p))) * -size * 1.1 }, year, wrap);
}
function sTimeline(n, freezeAt = null) {
  bg(C.bg);
  const g = group('g04', 'z-index:5;');
  boardGrid('t_grid', R(n, 8.5, 9.0) * 0.8, g);
  const nn = freezeAt === null ? n : Math.min(n, freezeAt);
  const p = R(n, 8.5, 9.0, E.io);
  const tA = track(COKE24, nn);
  footage('t_a', LR(FULL, PA, p), { clip: tA.clip, lt: tA.lt, posx: lerp(48, 50, p), frame: p, shadow: p, z: 3 }, g);
  yearSlot('t_y1', 745, 345, 116, '2024', R(n, 8.72, 9.0, E.lin), g);
  mono('t_y1l', { x: 748, y: 478, size: 24, color: C.gold, opacity: R(n, 8.9, 9.15) }, '— AI CHRISTMAS AD', g);
  // red timeline line + nodes
  const lp = R(n, 9.0, 9.4, E.io);
  seg('t_line', 390, 690, 390, 880, lp, C.red, 3, 6, 1, g);
  rect('t_n1', { x: 383, y: 683, w: 14, h: 14 }, `background:${C.red};border-radius:50%;z-index:7;opacity:${R(n, 8.95, 9.05)};`, g);
  rect('t_n2', { x: 383, y: 873, w: 14, h: 14 }, `background:${C.red};border-radius:50%;z-index:7;opacity:${R(n, 9.35, 9.45)};`, g);
  const pb = R(n, 9.25, 9.8, E.quint);
  if (n >= 9.25) {
    const tB = track(COKE25, nn);
    footage('t_b', { ...PB, x: lerp(1150, PB.x, pb) }, { clip: tB.clip, lt: tB.lt, frame: 1, shadow: 1, z: 3 }, g);
  }
  yearSlot('t_y2', 70, 900, 100, '2025', R(n, 9.55, 9.82, E.lin), g);
  mono('t_y2l', { x: 72, y: 1015, size: 22, color: C.gold, opacity: R(n, 9.7, 9.95), w: 280, lh: 1.35 }, '— AI CHRISTMAS<br>&nbsp;&nbsp;AD', g);
  const q = R(n, 9.95, 10.25);
  mono('t_q', { x: 430, y: 768, size: 26, color: C.iv, opacity: q }, `OUTCOME <span style="color:${C.red}">→ ?</span>`, g);
  return g;
}

// S05 — the controversy: freeze to printed photographs + sourced headlines
const SLIPS = [
  { src: 'NBC NEWS · NOV 18, 2024', hl: 'Coca-Cola causes <mark>controversy</mark> with AI-made ad', x: 50, y: 770, rot: -2.2, from: [-900, 60], t0: 11.0 },
  { src: 'TODAY.COM · NOV 19, 2024', hl: 'Coca-Cola’s AI-generated holiday ad <mark>falls flat</mark> with consumers', x: 330, y: 945, rot: 1.6, from: [900, 40], t0: 11.22 },
  { src: 'VNEXPRESS INTERNATIONAL · NOV 5, 2025', hl: 'Coca-Cola slammed again for ‘<mark>soulless</mark>’ AI-generated Christmas ad', x: 70, y: 1135, rot: -0.8, from: [0, 900], t0: 11.44 },
];
function sControversy(n) {
  bg('#141518');
  const ex = R(n, 12.62, 12.95, E.in);
  const g = group('g05', `z-index:5;transform:scale(${1 - 0.75 * ex});transform-origin:50% 45%;opacity:${1 - ex};`);
  const fz = R(n, 10.8, 11.25, E.io);
  const fA = track(COKE24, 10.8), fB = track(COKE25, 10.8);
  const photo = (key, r0, r1, rot, f) => {
    const r = LR(r0, r1, fz);
    footage(key, r, { clip: f.clip, lt: f.lt, rot: rot * fz, z: 3, filter: `saturate(${1 - 0.15 * fz}) contrast(${1 + 0.05 * fz})`, extra: `box-shadow:0 0 0 ${16 * fz}px #F2EFE7, 0 ${30 * fz}px 60px rgba(0,0,0,0.6);` }, g);
  };
  photo('cv_a', PA, { x: 85, y: 285, w: 560, h: 315 }, -4, fA);
  photo('cv_b', PB, { x: 440, y: 430, w: 560, h: 315 }, 3.2, fB);
  mono('cv_la', { x: 110, y: 625, size: 22, color: C.iv, opacity: R(n, 11.2, 11.4), extra: 'transform:rotate(-4deg);' }, '2024', g);
  mono('cv_lb', { x: 900, y: 760, size: 22, color: C.iv, opacity: R(n, 11.3, 11.5), extra: 'transform:rotate(3.2deg);' }, '2025', g);
  SLIPS.forEach((s, i) => {
    const p = R(n, s.t0, s.t0 + 0.38, E.quint);
    const hlP = R(n, s.t0 + 0.4, s.t0 + 0.75, E.io);
    const e = rect('cv_s' + i, { x: s.x + s.from[0] * (1 - p), y: s.y + s.from[1] * (1 - p), w: 700, h: 'auto' },
      `z-index:${8 + i};background:#F5F2EA;padding:22px 30px 26px;transform:rotate(${s.rot + (1 - p) * 6}deg);box-shadow:0 18px 40px rgba(0,0,0,0.55);opacity:${p > 0 ? 1 : 0};`, g);
    const hl = s.hl.replace(/<mark>(.*?)<\/mark>/, `<span style="background:linear-gradient(${C.gold},${C.gold}) no-repeat 0 85%/${hlP * 100}% 42%;">$1</span>`);
    html(e, `<div style="position:static;font-family:${F.MO.replace(/"/g, "'")};font-weight:500;font-size:21px;letter-spacing:0.08em;color:#6E6F76;margin-bottom:10px;">${s.src}</div><div style="position:static;font-family:${F.PF.replace(/"/g, "'")};font-weight:700;font-size:40px;line-height:1.16;color:#141414;">${hl}</div>`);
  });
  rect('cv_hb', { x: 70, y: 138, w: 14, h: 14 }, `background:${C.red};z-index:12;opacity:${R(n, 11.55, 11.7)};`, g);
  maskText('cv_h', { x: 100, y: 112, size: 74, boxW: 960 }, 'PUBLIC CRITICISM', R(n, 11.6, 12.0, E.quint), 0, g);
  mono('cv_note', { x: 70, y: 210, size: 20, opacity: R(n, 11.9, 12.2) * 0.9 }, 'PUBLISHED HEADLINES, TYPESET · SOURCES IN CREDITS', g);
}

// S06 — WHY?
function sWhy(n) {
  bg(C.bg);
  const g = group('g06', 'z-index:5;');
  const p = R(n, 12.97, 13.22, E.quint);
  const size = 330, wt = measure('WHY?', F.SG, 700, size);
  text('w_t', { x: (W - wt) / 2, y: 760, size, opacity: p, scale: lerp(1.04, 1, p), origin: '50% 50%' }, `WHY<span style="color:${C.gold}">?</span>`, g);
}

// S07 — challenging the obvious answer (ivory paper)
function sSlop(n) {
  bg('#EEEADF', `background-image:url(${PAPER});background-size:${W}px ${H}px;`);
  const g = group('g07', 'z-index:5;');
  const up = R(n, 16.25, 16.8, E.io);
  const sz = fit('AI SLOP?', F.SG, 700, 210, 920);
  const gs = group('g07s', `z-index:6;transform:translate(0px,${-330 * up}px) scale(${1 - 0.5 * up});transform-origin:80px 700px;opacity:${1 - 0.62 * up};`, g);
  mono('sl_k', { x: 84, y: 620, size: 30, color: '#6E6F76', opacity: R(n, 13.88, 14.2) * (1 - up) }, 'THE OBVIOUS ANSWER?', gs);
  maskText('sl_a', { x: 78, y: 690, size: sz, color: C.ink, boxW: 1000 }, 'AI', R(n, 14.45, 14.8, E.quint), 0, gs);
  const wAI = measure('AI ', F.SG, 700, sz);
  maskText('sl_b', { x: 78 + wAI, y: 690, size: sz, color: C.ink, boxW: 900 }, 'SLOP?', R(n, 14.88, 15.25, E.quint), 0, gs);
  // red editorial strike-through on "No"
  const sp = R(n, 15.7, 15.95, E.out), wAll = measure('AI SLOP?', F.SG, 700, sz);
  const L = wAll + 60;
  svg('sl_strike', { x: 50, y: 760, w: L, h: 90 }, `<path d="M4 58 C ${L * 0.3} 40, ${L * 0.6} 36, ${L - 6} 30" fill="none" stroke="${C.red}" stroke-width="20" stroke-linecap="round" stroke-dasharray="${L * 1.05}" stroke-dashoffset="${L * 1.05 * (1 - sp)}"/>`, 'z-index:8;', gs);
  const lines = [['THAT’S', 16.4], [`<span style="color:${C.red}">NOT</span> THE`, 16.55], ['WHOLE STORY.', 16.7]];
  const s2 = fit('WHOLE STORY.', F.SG, 700, 136, 920);
  lines.forEach((l, i) => maskText('sl_n' + i, { x: 78, y: 720 + i * s2 * 1.04, size: s2, color: C.ink, boxW: 1000 }, l[0], R(n, l[1], l[1] + 0.45, E.quint), 0, g));
  rect('sl_rule', { x: 84, y: 720 + 3 * s2 * 1.04 + 26, w: 300 * R(n, 17.1, 17.5, E.io), h: 4 }, `background:${C.ink};z-index:8;`, g);
}
// red -> purple diagonal wipe; returns clip-path polygon for the incoming scene
function wipeRP(n) {
  const k = 520; // diagonal slant
  const edge = (p) => lerp(-k - 60, W + 60, p);
  const rL = edge(R(n, 17.5, 17.95, E.io)), rT = edge(R(n, 17.68, 18.12, E.io));
  const pL = edge(R(n, 17.62, 18.06, E.io)), pT = edge(R(n, 17.8, 18.3, E.io));
  const poly = (L, T) => `polygon(${T + k}px 0, ${L + k}px 0, ${L}px ${H}px, ${T}px ${H}px)`;
  if (n > 17.45 && n < 18.35) {
    css(node('wp_red'), `left:0;top:0;width:${W}px;height:${H}px;z-index:60;background:${C.red};clip-path:${poly(rL, rT)};`);
    css(node('wp_pur'), `left:0;top:0;width:${W}px;height:${H}px;z-index:61;background:${C.purp};clip-path:${poly(pL, pT)};`);
  }
  return `polygon(-600px 0, ${pT + k}px 0, ${pT}px ${H}px, -600px ${H}px)`;
}

// S08 — the unexpected second case
function sCadIntro(n, clipPath) {
  const g = group('g08', `z-index:20;${clipPath ? 'clip-path:' + clipPath + ';' : ''}`);
  rect('ci_bg', FULL, `background:${C.purp};z-index:0;`, g);
  const tr = track([[17.85, 'cb_walk'], [21.2, 'cb_arms']], n);
  footage('ci_f', FULL, { clip: tr.clip, lt: tr.lt, posx: tr.clip === 'cb_walk' ? 43 : 46, posy: 20, zoom: 1.15 + 0.02 * R(n, 17.85, 23.75, E.lin), filter: 'saturate(1.06) contrast(1.03) sepia(0.06)', z: 1 }, g);
  gradTop('ci_gt', 0.55, 520, g);
  gradBot('ci_gb', 0.78, '43,20,78', 980, g);
  rect('ci_bar', { x: 70, y: 172, w: 8, h: 52 * R(n, 18.4, 18.7, E.io) }, `background:${C.purpL};z-index:11;`, g);
  maskText('ci_k', { x: 96, y: 172, size: 34, font: F.MO, weight: 500, color: C.gold, ls: 0.12, boxW: 900 }, 'CASE STUDY 02', R(n, 18.45, 18.8, E.quint), 0, g);
  mono('ci_k2', { x: 96, y: 220, size: 24, color: C.iv, opacity: R(n, 18.7, 19.0) }, 'ANOTHER BRAND · ALSO AI', g);
  maskText('ci_h1', { x: 70, y: 1090, size: 118, boxW: 1000 }, 'DIFFERENT', R(n, 21.35, 21.75, E.quint), 0, g);
  maskText('ci_h2', { x: 70, y: 1210, size: 118, boxW: 1000 }, `APPROACH<span style="color:${C.gold}">.</span>`, R(n, 21.5, 21.9, E.quint), 0, g);
}

// S09 + S10 — Cadbury reveal, personalisation for local stores
const PURPLE_FIELD = `linear-gradient(165deg, #4B2683 0%, #2D1656 55%, #1A0F30 100%)`;
const STORES = [
  { name: 'FASHINOVA<br>EMPORIUM', cat: 'CLOTHING', glyph: 'clothing', x: 250, y: 395 },
  { name: 'EMPIRE<br>FOOTWEAR', cat: 'FOOTWEAR', glyph: 'footwear', x: 830, y: 395 },
  { name: 'HEAVEN EYE<br>OPTICIAN', cat: 'OPTICIAN', glyph: 'optician', x: 180, y: 1150 },
  { name: 'SIDDHIVINAYAK<br>ELECTRONICS', cat: 'ELECTRONICS', glyph: 'electronics', x: 900, y: 1150 },
  { name: 'ROSHAN<br>KIRANA', cat: 'KIRANA · GROCERY', glyph: 'kirana', x: 540, y: 1170 },
];
const CARD_C = { x: 240, y: 640, w: 600, h: 338 };
function sCadbury(n) {
  bg(PURPLE_FIELD);
  const g = group('g09', 'z-index:5;');
  boardGrid('cb_grid', 0.5, g);
  const PAN = { x: 70, y: 560, w: 940, h: 529 }, PAN2 = { x: 70, y: 330, w: 940, h: 529 };
  const p1 = R(n, 24.15, 24.65, E.io), p2 = R(n, 25.3, 25.75, E.io), p3 = R(n, 27.75, 28.4, E.io);
  let r = LR(FULL, PAN, p1); r = LR(r, PAN2, p2); r = LR(r, CARD_C, p3);
  const tr = track([[23.75, 'cb_box'], [25.28, 'cb_card', 0.2], [27.9, 'cb_kirana'], [30.3, 'cb_hug']], Math.min(n, 31.9));
  const glow = R(n, 30.3, 31.0);
  const frz = R(n, 31.9, 32.1);
  footage('cb_f', r, { clip: tr.clip, lt: tr.lt, posx: 50, posy: 20, zoom: lerp(1.15, 1, p1), frame: p1, shadow: p1, z: 4, filter: `saturate(${1 - 0.45 * frz})`, extra: glow > 0 ? `box-shadow:0 0 0 2px rgba(216,182,106,${0.8 * glow}),0 0 ${60 * glow}px rgba(216,182,106,${0.45 * glow}),0 28px 70px rgba(0,0,0,0.5);` : '' }, g);
  // CADBURY title (S09)
  const tOut = R(n, 25.2, 25.5);
  mono('cb_k', { x: 74, y: 250, size: 30, color: C.gold, ls: 0.12, opacity: R(n, 24.3, 24.6) * (1 - tOut) }, 'CASE STUDY 02', g);
  maskText('cb_t', { x: 66, y: 300, size: 188, boxW: 1000, opacity: 1 - tOut }, 'CADBURY', R(n, 24.6, 25.0, E.quint), 0, g);
  rect('cb_rule', { x: 74, y: 1120, w: 936 * R(n, 24.85, 25.3, E.io), h: 3 }, `background:${C.gold};z-index:9;opacity:${1 - tOut};`, g);
  mono('cb_sub', { x: 74, y: 1144, size: 26, color: C.iv, opacity: R(n, 24.9, 25.2) * (1 - tOut) }, 'CELEBRATIONS · DIWALI CAMPAIGN', g);
  // persistent kicker
  const kk = R(n, 25.3, 25.6) * (1 - R(n, 31.95, 32.15));
  tagLabel('cb_kk', 70, 190, C.purpL, 'CADBURY · CASE STUDY 02', kk, g, 26);
  // quote of on-screen text (S10a)
  const qOut = R(n, 27.6, 27.9);
  const Q = ['“The stores mentioned in this ad', 'are part of thousands of local stores', 'that Cadbury is promoting this Diwali.”'];
  Q.forEach((l, i) => maskText('cb_q' + i, { x: 74, y: 905 + i * 64, size: 46, font: F.PF, weight: 400, italic: true, boxW: 960, opacity: 1 - qOut }, l, R(n, 25.65 + i * 0.16, 26.1 + i * 0.16, E.quint), 0, g));
  mono('cb_qs', { x: 76, y: 1112, size: 22, color: C.gold, opacity: R(n, 26.3, 26.6) * (1 - qOut) }, 'ON-SCREEN TEXT, CADBURY CELEBRATIONS AD', g);
  // network of stores named in the ad (S10b)
  if (n > 27.8) {
    const nf = 1 - R(n, 31.95, 32.3);
    mono('cb_net_l', { x: 70, y: 240, size: 22, opacity: R(n, 28.0, 28.3) * nf }, 'STORES NAMED IN THIS VERSION OF THE AD', g);
    const cx = CARD_C.x + CARD_C.w / 2, cy = CARD_C.y + CARD_C.h / 2;
    const order = [0, 1, 2, 3, 4];
    order.forEach((si, k) => {
      const s = STORES[si];
      const t0 = 28.3 + k * 0.22 + (si === 4 ? 0.3 : 0);
      const lp = R(n, t0, t0 + 0.4, E.io);
      // line from card edge toward store
      const ang = Math.atan2(s.y - cy, s.x - cx);
      const ex = cx + Math.cos(ang) * Math.min(CARD_C.w / 2 / Math.abs(Math.cos(ang) || 1e-6), CARD_C.h / 2 / Math.abs(Math.sin(ang) || 1e-6));
      const ey = cy + Math.sin(ang) * Math.min(CARD_C.w / 2 / Math.abs(Math.cos(ang) || 1e-6), CARD_C.h / 2 / Math.abs(Math.sin(ang) || 1e-6));
      const sx = s.x, sy = s.y + (s.y < cy ? 146 : -62);
      seg('cb_ln' + si, ex, ey, sx, sy, lp, C.gold, 2, 3, 0.85 * nf, g);
      // travelling pulse
      if (lp >= 1) {
        const ph = ((n - t0) * 0.9) % 1;
        rect('cb_pl' + si, { x: lerp(ex, sx, ph) - 5, y: lerp(ey, sy, ph) - 5, w: 10, h: 10 }, `background:${C.gold};border-radius:50%;z-index:6;box-shadow:0 0 12px ${C.gold};opacity:${nf};`, g);
      }
      const lit = lp >= 1;
      const ap = R(n, t0 - 0.15, t0 + 0.15);
      const emph = si === 4 ? R(n, 29.1, 29.35) * (1 - R(n, 29.7, 30.1)) : 0;
      svg('cb_ic' + si, { x: s.x - 70, y: s.y - 55, w: 140, h: 110 }, storefront(lit ? C.gold : 'rgba(242,239,231,0.55)', s.glyph, lit), `z-index:7;opacity:${ap * nf};transform:scale(${lerp(0.85, 1, ap) * (1 + 0.14 * emph)});transform-origin:50% 50%;${lit ? 'filter:drop-shadow(0 0 10px rgba(216,182,106,0.45));' : ''}`, g);
      const ty = s.y < cy ? s.y + 64 : s.y + 64;
      mono('cb_nm' + si, { x: s.x - 150, y: ty, w: 300, align: 'center', size: 21, color: C.iv, lh: 1.25, opacity: ap * nf }, s.name, g);
      mono('cb_ct' + si, { x: s.x - 150, y: ty + 56, w: 300, align: 'center', size: 17, color: C.gold, opacity: ap * nf }, s.cat, g);
      if (emph > 0) rect('cb_ring', { x: s.x - 95 - 40 * emph, y: s.y - 95 - 40 * emph, w: 190 + 80 * emph, h: 190 + 80 * emph }, `border:2px solid ${C.gold};border-radius:50%;z-index:6;opacity:${(1 - emph) * 0.8 + 0.1};`, g);
    });
    // fix label positions for top row (names above icons would collide with card)
  }
}

// S11 + S12 — "But wait..." same AI? / what was different?
const C11 = { x: 200, y: 280, w: 680, h: 382 }, D11 = { x: 200, y: 968, w: 680, h: 382 };
const C12 = { x: 70, y: 150, w: 560, h: 315 }, D12 = { x: 450, y: 1230, w: 560, h: 315 };
function sSameAI(n) {
  bg(C.bg);
  const g = group('g11', 'z-index:5;');
  boardGrid('sa_grid', 0.6 * R(n, 32.0, 32.5) * (1 - R(n, 35.1, 35.5)), g);
  const pm = R(n, 32.1, 32.75, E.io), p12 = R(n, 35.15, 35.95, E.io);
  // Cadbury card (frozen then resumes)
  let rd = LR(CARD_C, D11, pm); rd = LR(rd, D12, p12);
  const cadT = n < 32.75 ? { clip: 'cb_hug', lt: 1.6 } : { clip: 'cb_sofa', lt: n - 32.75 };
  footage('sa_d', rd, { clip: cadT.clip, lt: cadT.lt, frame: 1, shadow: 1, z: 4, filter: n < 32.75 ? 'saturate(0.55)' : 'none' }, g);
  // Coca-Cola pulled back into frame from above
  let rc = LR({ ...C11, y: -460 }, C11, R(n, 32.2, 32.85, E.quint)); rc = LR(rc, C12, p12);
  footage('sa_c', rc, { clip: 'c25_squirrel', lt: n - 32.2, frame: 1, shadow: 1, z: 4 }, g);
  const tagA = R(n, 32.8, 33.1);
  tagLabel('sa_tc', rc.x + 16, rc.y + 14, C.red, 'COCA-COLA · AI', tagA, g, 22);
  tagLabel('sa_td', rd.x + 16, rd.y + 14, C.purpL, 'CADBURY · AI', tagA, g, 22);
  // central AI element
  const out = 1 - R(n, 35.1, 35.4);
  const cx = 540, cy = 815, rad = 78;
  const cp = R(n, 33.25, 33.7, E.io);
  svg('sa_circ', { x: cx - 100, y: cy - 100, w: 200, h: 200 }, `<circle cx="100" cy="100" r="${rad}" fill="rgba(216,182,106,0.06)" stroke="${C.gold}" stroke-width="2.5" stroke-dasharray="${2 * Math.PI * rad}" stroke-dashoffset="${2 * Math.PI * rad * (1 - cp)}" transform="rotate(-90 100 100)"/>`, `z-index:8;opacity:${out};`, g);
  const ai = R(n, 33.45, 33.8);
  const wAI = measure('AI', F.SG, 700, 84);
  text('sa_ai', { x: cx - wAI / 2, y: cy - 46, size: 84, color: C.gold, opacity: ai * out }, 'AI', g);
  const lp = R(n, 33.7, 34.3, E.io);
  seg('sa_l1', cx, 662, cx, cy - rad, lp, C.gold, 2.5, 7, out, g);
  seg('sa_l2', cx, 968, cx, cy + rad, lp, C.gold, 2.5, 7, out, g);
  // pulse ring
  const pr = R(n, 34.3, 34.9, E.out);
  if (n > 34.3 && pr < 1) rect('sa_pulse', { x: cx - rad - 70 * pr, y: cy - rad - 70 * pr, w: 2 * (rad + 70 * pr), h: 2 * (rad + 70 * pr) }, `border:2px solid ${C.gold};border-radius:50%;z-index:7;opacity:${1 - pr};`, g);
  const sm = R(n, 34.4, 34.75, E.quint);
  const wS = measure('SAME', F.SG, 700, 92);
  text('sa_same', { x: cx - rad - 36 - wS, y: cy - 50, size: 92, opacity: sm * out, tx: (1 - sm) * 40 }, 'SAME', g);
  text('sa_q', { x: cx + rad + 36, y: cy - 50, size: 92, color: C.gold, opacity: sm * out, tx: -(1 - sm) * 40 }, '?', g);
  // S12 headline
  if (n > 35.3) {
    const sz = fit('DIFFERENT?', F.SG, 700, 150, 940);
    maskText('sa_w1', { x: 70, y: 640, size: sz * 0.62, color: C.grey, boxW: 1000 }, 'WHAT', R(n, 35.7, 36.3, E.sine), 0, g);
    const w1 = measure('WHAT ', F.SG, 700, sz * 0.62);
    maskText('sa_w2', { x: 70 + w1, y: 640, size: sz * 0.62, color: C.grey, boxW: 800 }, 'WAS', R(n, 35.92, 36.5, E.sine), 0, g);
    maskText('sa_w3', { x: 70, y: 640 + sz * 0.72, size: sz, boxW: 1000 }, `DIFFERENT<span style="color:${C.gold}">?</span>`, R(n, 36.15, 36.85, E.sine), 0, g);
  }
}

// S13 + S14 — psychology of nostalgia -> perceived efficiency
const STRIP = ['h_hug', 'c24_faces', 'h_bottle', 'c25_bear', 'h_drink', 'c24_town', 'h_table', 'c25_santa'];
const GATE = { x: 90, y: 250, w: 900, h: 506 };
function filmGate(key, r, op, g) {
  // dark film border with sprocket holes
  const pad = 46;
  const outer = { x: r.x - 26, y: r.y - pad, w: r.w + 52, h: r.h + pad * 2 };
  rect(key + '_o', outer, `background:#0B0908;z-index:3;opacity:${op};box-shadow:0 30px 70px rgba(0,0,0,0.6);`, g);
  let holes = '';
  for (let i = 0; i < 18; i++) { const x = 14 + i * (outer.w - 28) / 17.6; holes += `<rect x="${x}" y="12" width="22" height="16" rx="3"/><rect x="${x}" y="${outer.h - 28}" width="22" height="16" rx="3"/>`; }
  svg(key + '_h', outer, `<g fill="rgba(242,232,210,0.16)">${holes}</g>`, `z-index:4;opacity:${op};`, g);
}
function sMemory(n) {
  const cool = R(n, 41.55, 42.4, E.io);
  bg(`linear-gradient(180deg, rgb(${Math.round(lerp(26, 14, cool))},${Math.round(lerp(21, 17, cool))},${Math.round(lerp(18, 22, cool))}) 0%, rgb(${Math.round(lerp(18, 13, cool))},${Math.round(lerp(15, 15, cool))},${Math.round(lerp(13, 19, cool))}) 100%)`);
  const g = group('g13', 'z-index:5;');
  const gOut = R(n, 41.45, 41.75, E.in);
  const go = 1 - gOut;
  // film gate with AI (2024) then live-action human footage
  const weave = Math.sin(n * 37) * 1.2;
  const fl = 1 + (hash(Math.floor(n * 30)) - 0.5) * 0.06;
  const gr = { ...GATE, y: GATE.y + weave, x: GATE.x + gOut * 0, w: GATE.w, h: GATE.h };
  const sc = 1 - 0.1 * gOut;
  const gg = group('g13g', `z-index:3;opacity:${go * R(n, 37.15, 37.35)};transform:scale(${sc});transform-origin:50% 25%;`, g);
  filmGate('mg', gr, 1, gg);
  const tr = track([[37.15, 'c24_faces'], [38.72, 'h_table']], n);
  footage('mg_f', gr, { clip: tr.clip, lt: tr.lt, z: 5, filter: `brightness(${fl}) sepia(${tr.clip === 'h_table' ? 0.12 : 0.05}) contrast(1.04)` }, gg);
  // light leak + dissolve flash at the cut
  const flash = Math.max(0, 1 - Math.abs(n - 38.72) / 0.18);
  const leakX = lerp(-300, 900, R(n, 37.3, 41.5, E.lin));
  rect('mg_leak', gr, `z-index:6;mix-blend-mode:screen;background:radial-gradient(circle at ${leakX}px 40%, rgba(255,150,70,${0.28 + 0.5 * flash}) 0%, rgba(255,120,40,0) 55%);`, gg);
  rect('mg_flash', gr, `z-index:7;background:rgba(255,235,200,${0.55 * flash});`, gg);
  const isAI = n < 38.72;
  mono('mg_ann', { x: 92, y: 818, size: 22, color: isAI ? C.grey : C.gold, opacity: R(n, 37.3, 37.6) * go }, isAI ? '▸ AI-GENERATED · COCA-COLA 2024' : '▸ LIVE-ACTION · HUMAN-MADE COCA-COLA AD', g);
  // moving filmstrip (S13) -> detaches into grid (S14)
  const stripY = 880, fw = 232, fh = 130, gap = 14;
  const so = R(n, 37.5, 37.95) * (1 - R(n, 41.55, 41.8));
  rect('ms_band', { x: 0, y: stripY - 20, w: W, h: fh + 40 }, `background:#0B0908;z-index:3;opacity:${so};`, g);
  // grid geometry
  const GC = 6, tw = 150, th = 84, gx = 66, gy = 470, ggap = 12, period = 7 * (fw + gap);
  const slotX = (i, tt) => ((((i * (fw + gap) + -(tt - 37.15) * 70) % period) + period) % period) - fw * 0.5;
  const AIF = 'saturate(0.35) hue-rotate(-8deg) brightness(0.92)';
  for (let i = 0; i < 24; i++) {
    const col = i % GC, row = Math.floor(i / GC);
    const tx = gx + col * (tw + ggap), ty = gy + row * (th + ggap);
    const startT = 41.6 + i * 0.034 * (1 - i / 60);
    const pg = R(n, startT, startT + 0.28, E.quint);
    if (i < 7) {
      const r0 = { x: slotX(i, Math.min(n, 41.6)), y: stripY, w: fw, h: fh };
      const r = i < 6 ? LR(r0, { x: tx, y: ty, w: tw, h: th }, pg) : r0;
      const same = i < 6 && pg > 0.5;
      const vis = n < 41.6 ? so : (i < 6 ? 1 : so);
      footage('ms_t' + i, r, { clip: same ? 'c25_truck' : STRIP[i % STRIP.length], lt: same ? 1.2 : 0.8, thumb: true, z: 4, opacity: vis, filter: same ? AIF : 'sepia(0.15)', extra: `outline:1px solid rgba(242,239,231,${0.15 * pg});` }, g);
    } else if (n > 41.5) {
      footage('ms_t' + i, { x: tx, y: ty - (1 - pg) * 30, w: tw, h: th }, { clip: 'c25_truck', lt: 1.2, thumb: true, z: 4, opacity: pg, filter: AIF, extra: 'outline:1px solid rgba(242,239,231,0.15);' }, g);
    }
  }
  // words (S13)
  const words = [['01', 'FAMILIARITY', 38.25], ['02', 'NOSTALGIA', 39.05], ['03', 'EMOTIONAL CONNECTION', 40.4]];
  words.forEach((w, i) => {
    const p = R(n, w[2], w[2] + 0.45, E.quint), fo = 1 - R(n, 41.45, 41.7);
    const y = 1100 + i * 78;
    mono('mw_i' + i, { x: 72, y: y + 18, size: 24, color: C.gold, opacity: p * fo }, w[0], g);
    const wrap = rect('mw_w' + i, { x: 130, y, w: 900 * p, h: 80 }, `overflow:hidden;z-index:10;opacity:${fo};`, g);
    text('mw_t' + i, { x: 0, y: 0, size: 64, opacity: 1 }, w[1], wrap);
  });
  // S14 cost graphic
  if (n > 41.9) {
    const icons = [
      ['cam', 130, '<rect x="6" y="22" width="70" height="50" rx="6"/><path d="M76 38 L104 24 V70 L76 56"/><circle cx="26" cy="12" r="10"/><circle cx="54" cy="12" r="10"/>', 'PRODUCTION', 42.25],
      ['dup', 460, '<rect x="18" y="4" width="60" height="44" rx="3"/><rect x="30" y="16" width="60" height="44" rx="3"/><rect x="42" y="28" width="60" height="44" rx="3"/>', 'DUPLICATION', 42.5],
      ['cost', 790, '<circle cx="50" cy="38" r="34"/><path d="M50 18 V58 M36 46 L50 60 L64 46"/>', 'COST', 42.75],
    ];
    icons.forEach((ic, i) => {
      const p = R(n, ic[4], ic[4] + 0.3, E.quint);
      svg('ci_' + ic[0], { x: ic[1], y: 250, w: 110, h: 80 }, `<g fill="none" stroke="${i === 2 ? C.gold : C.iv}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">${ic[2]}</g>`, `z-index:8;opacity:${p};transform:translateY(${(1 - p) * 16}px);`, g);
      mono('ci_l' + i, { x: ic[1] - 45, y: 350, w: 200, align: 'center', size: 20, color: i === 2 ? C.gold : C.grey, opacity: p }, ic[3], g);
      if (i < 2) seg('ci_a' + i, ic[1] + 135, 290, ic[1] + 300, 290, R(n, ic[4] + 0.15, ic[4] + 0.45, E.io), 'rgba(242,239,231,0.5)', 2, 7, 1, g);
    });
    maskText('pc_k', { x: 70, y: 1000, size: 38, font: F.MO, weight: 500, color: C.gold, ls: 0.14, boxW: 900 }, 'PERCEIVED', R(n, 42.6, 42.95, E.quint), 0, g);
    const sz = fit('COST CUTTING', F.SG, 700, 124, 940);
    maskText('pc_h', { x: 66, y: 1048, size: sz, boxW: 1000 }, 'COST CUTTING', R(n, 42.85, 43.25, E.quint), 0, g);
    mono('pc_disc2', { x: 70, y: 1048 + sz * 1.18 + 14, size: 22, color: C.iv, opacity: R(n, 43.2, 43.5) * 0.85 }, 'AUDIENCE INTERPRETATION —<br>NOT A CONFIRMED COMPANY MOTIVE', g);
  }
}

// S15 + S16 — hero: one ad -> many personalised versions -> local businesses -> network
const CATS = ['GROCERY', 'CLOTHING', 'FOOTWEAR', 'ELECTRONICS', 'OPTICIAN', 'SWEETS', 'HARDWARE', 'PHARMACY', 'STATIONERY', 'BAKERY', 'TAILOR', 'MOBILES'];
const CBCLIPS = ['cb_close', 'cb_seat', 'cb_eye', 'cb_sofa', 'cb_kirana', 'cb_walk', 'cb_arms', 'cb_hug'];
const CARDS = (() => {
  const arr = [];
  const SX = 540, SY = 310;
  for (let j = -8; j <= 7; j++) for (let i = -6; i <= 5; i++) {
    const x = (i + 0.5) * SX, y = (j + 0.5) * SY;
    const d = Math.hypot(x / SX, y / SY);
    arr.push({ x, y, d, k: arr.length });
  }
  arr.sort((a, b) => a.d - b.d || a.k - b.k);
  const dmax = arr[arr.length - 1].d;
  arr.forEach((c, idx) => { c.rank = idx; c.dn = c.d / dmax; c.clip = CBCLIPS[(c.k * 5 + 3) % CBCLIPS.length]; c.cat = CATS[(c.k * 7 + 1) % CATS.length]; });
  return arr;
})();
const NODES = (() => {
  const r = rng(42); const out = [];
  const hs = [440, 600, 760, 920, 1080], vs = [140, 340, 540, 740, 940];
  while (out.length < 30) {
    const onH = r() < 0.5;
    const x = onH ? 110 + r() * 860 : vs[Math.floor(r() * 5)] + (r() < 0.5 ? -26 : 26);
    const y = onH ? hs[Math.floor(r() * 5)] + (r() < 0.5 ? -26 : 26) : 420 + r() * 680;
    if (Math.hypot(x - 540, y - 760) < 110) continue;
    if (out.some(o => Math.hypot(o.x - x, o.y - y) < 70)) continue;
    out.push({ x, y, d: Math.hypot(x - 540, y - 760) });
  }
  out.sort((a, b) => a.d - b.d);
  return out;
})();
function sScale(n) {
  bg(PURPLE_FIELD);
  const g = group('g15', 'z-index:5;');
  // purple rise transition from previous scene
  boardGrid('sc_grid', 0.45, g);
  // stage header
  const hd = 1 - R(n, 48.3, 48.6);
  const steps = [['ONE ADVERTISEMENT', 44.45], ['MANY PERSONALISED VERSIONS', 46.05], ['LOCAL BUSINESSES', 47.35]];
  steps.forEach((s, i) => {
    const p = R(n, s[1], s[1] + 0.3);
    const active = n >= s[1] && (i === 2 || n < steps[i + 1][1]);
    const y = 140 + i * 52;
    if (i > 0) mono('sc_ar' + i, { x: 70, y, size: 26, color: C.grey, opacity: p * hd }, '↓', g);
    mono('sc_st' + i, { x: i > 0 ? 108 : 70, y, size: 28, color: active ? C.gold : 'rgba(242,239,231,0.55)', opacity: p * hd, tx: (1 - p) * 18 }, s[0], g);
  });
  // camera
  const camS = lerp(1, 0.165, R(n, 46.85, 48.25, E.io));
  const CX = 540, CY = 790;
  const toScreen = (x, y) => ({ x: CX + x * camS, y: CY + y * camS });
  const collapse = R(n, 48.3, 48.75, E.io);
  const mapOn = n > 48.3;
  // the single card (phase A) and 4 split (phase B) and multiplication (phase C)
  const split = R(n, 46.0, 46.6, E.io);
  const gc = group('g15c', `z-index:4;clip-path:${n > 46.8 && !mapOn ? 'inset(300px 0 600px 0)' : 'none'};`, g);
  CARDS.forEach((c, idx) => {
    let appear, from;
    if (idx < 4) { appear = 1; from = { x: 0, y: 0 }; } else {
      const ta = 46.95 + 1.15 * Math.pow(c.dn, 0.62);
      appear = R(n, ta, ta + 0.3, E.quint); from = { x: c.x * 0.8, y: c.y * 0.8 };
      if (appear <= 0) return;
    }
    // world rect
    let wx = c.x, wy = c.y, ww = 500, wh = 281;
    if (idx < 4) { wx = lerp(0, c.x, split); wy = lerp(0, c.y, split); ww = lerp(720, 500, split); wh = lerp(405, 281, split); }
    else { wx = lerp(from.x, c.x, appear); wy = lerp(from.y, c.y, appear); }
    const s = toScreen(wx, wy);
    let r = { x: s.x - ww * camS / 2, y: s.y - wh * camS / 2, w: ww * camS, h: wh * camS };
    let op = idx < 4 ? (idx === 0 ? R(n, 44.25, 44.6) : split > 0 ? 1 : 0) : appear;
    if (r.x > W + 20 || r.x + r.w < -20 || r.y > H || r.y + r.h < 0) return;
    // collapse into network nodes
    const ni = idx < NODES.length ? idx : -1;
    if (mapOn) {
      if (ni >= 0) { const nd = NODES[ni]; r = LR(r, { x: nd.x - 6, y: nd.y - 6, w: 12, h: 12 }, collapse); op *= 1 - R(n, 48.6, 48.8); }
      else op *= 1 - R(n, 48.3, 48.55);
    }
    if (op <= 0.001) return;
    const enterY = idx === 0 ? (1 - R(n, 44.25, 44.75, E.quint)) * 160 : 0;
    const big = camS > 0.5 && !mapOn;
    const clip = idx === 0 && split <= 0 ? 'cb_close' : c.clip;
    const lt = idx === 0 && split <= 0 ? n - 44.25 + 1.0 : ((n - 44.25) * 1 + (c.k % 5) * 0.4) % 2.4;
    const e = footage('sc_c' + idx, { ...r, y: r.y + enterY }, { clip, lt, thumb: !big || idx >= 4, z: 4 + (idx < 4 ? 2 : 0), opacity: op, radius: 6 * camS + 2, extra: `box-shadow:0 0 0 ${Math.max(1, 2 * camS)}px rgba(242,239,231,0.22), 0 ${20 * camS}px ${50 * camS}px rgba(0,0,0,0.45);` }, gc);
    // category label strip
    const lab = idx < 4 ? R(n, 46.35 + idx * 0.06, 46.6 + idx * 0.06) : appear;
    if (lab > 0 && !mapOn) {
      const fs = 22 * camS;
      if (fs > 3) css(node('sc_c' + idx + '/lab', 'div', e), `left:0;bottom:0;width:100%;height:${38 * camS}px;background:rgba(43,20,80,0.9);font-family:${F.MO};font-weight:500;font-size:${fs}px;line-height:${38 * camS}px;letter-spacing:0.08em;color:${C.gold};padding-left:${14 * camS}px;opacity:${lab};white-space:nowrap;`), html(node('sc_c' + idx + '/lab', 'div', e), (idx < 4 ? ['GROCERY', 'CLOTHING', 'FOOTWEAR', 'ELECTRONICS'][idx] : c.cat) + ' · LOCAL VERSION');
    }
  });
  if (!mapOn) {
    mono('sc_note', { x: 70, y: 1332, size: 21, opacity: R(n, 47.5, 47.8) }, 'ILLUSTRATIVE · EACH TILE = ONE PERSONALISED LOCAL VERSION', g);
    mono('sc_one', { x: 70, y: 1300, size: 21, opacity: R(n, 44.6, 44.9) * (1 - R(n, 45.9, 46.1)) }, 'SHAH RUKH KHAN · ORIGINAL CADBURY FOOTAGE', g);
  }
  // S16 network
  if (mapOn) {
    const mp = R(n, 48.4, 48.8);
    const hs = [440, 600, 760, 920, 1080], vs = [140, 340, 540, 740, 940];
    hs.forEach((y, i) => rect('nm_h' + i, { x: 90, y, w: 900 * R(n, 48.35 + i * 0.03, 48.75 + i * 0.03, E.io), h: 1.5 }, 'background:rgba(242,239,231,0.13);z-index:3;', g));
    vs.forEach((x, i) => rect('nm_v' + i, { x, y: 400, w: 1.5, h: 720 * R(n, 48.4 + i * 0.03, 48.8 + i * 0.03, E.io) }, 'background:rgba(242,239,231,0.13);z-index:3;', g));
    const cx = 540, cy = 760;
    NODES.forEach((nd, i) => {
      const t0 = 48.6 + 0.85 * (nd.d / NODES[NODES.length - 1].d);
      const lp = R(n, t0 - 0.25, t0, E.io);
      seg('nm_l' + i, cx, cy, nd.x, nd.y, lp, C.gold, 1.5, 5, 0.7, g);
      const lit = n >= t0;
      const flash = lit ? 1 - R(n, t0, t0 + 0.4) : 0;
      svg('nm_n' + i, { x: nd.x - 15, y: nd.y - 16, w: 30, h: 30 }, house(lit ? C.gold : 'rgba(242,239,231,0.5)', lit), `z-index:7;opacity:${mp};transform:scale(${1 + 0.35 * flash});${lit ? 'filter:drop-shadow(0 0 8px rgba(216,182,106,0.7));' : ''}`, g);
    });
    // central ad node
    const cp = R(n, 48.45, 48.75, E.back);
    rect('nm_c', { x: cx - 38, y: cy - 38, w: 76, h: 76 }, `border-radius:50%;background:${C.gold};z-index:8;transform:scale(${cp});box-shadow:0 0 40px rgba(216,182,106,0.6);`, g);
    svg('nm_cp', { x: cx - 14, y: cy - 16, w: 32, h: 32 }, `<path d="M4 2 L28 16 L4 30 Z" fill="${C.purp}"/>`, `z-index:9;transform:scale(${cp});`, g);
    mono('nm_cl', { x: cx - 120, y: cy + 50, w: 240, align: 'center', size: 18, color: C.gold, opacity: mp }, 'ONE AD', g);
    mono('nm_lab', { x: 70, y: 260, size: 21, opacity: mp }, 'ILLUSTRATIVE NEIGHBOURHOOD MAP', g);
    maskText('nm_h1', { x: 70, y: 1150, size: fit('PERSONALISATION', F.SG, 700, 100, 940), boxW: 1000 }, 'PERSONALISATION', R(n, 48.75, 49.15, E.quint), 0, g);
    maskText('nm_h2', { x: 70, y: 1252, size: 100, boxW: 1000, color: C.gold }, 'AT SCALE', R(n, 48.9, 49.3, E.quint), 0, g);
  }
}

// S17 — the comparison payoff
function sPayoff(n) {
  bg(C.bg);
  const g = group('g17', 'z-index:5;');
  const pa = R(n, 49.85, 50.3, E.quint), pb = R(n, 50.0, 50.45, E.quint);
  const TA = { x: 70, y: 200, w: 940, h: 330 }, TB = { x: 70, y: 790, w: 940, h: 330 };
  footage('po_a', TA, { clip: 'c25_truck2', lt: n - 49.85, posy: 45, frame: 1, shadow: 1, z: 3, clipPath: `inset(0 ${(1 - pa) * 100}% 0 0)` }, g);
  footage('po_b', TB, { clip: 'cb_hug', lt: n - 49.85, posy: 35, frame: 1, shadow: 1, z: 3, clipPath: `inset(0 0 0 ${(1 - pb) * 100}%)` }, g);
  tagLabel('po_ta', 70, 552, C.red, 'COCA-COLA', R(n, 50.1, 50.3), g, 24);
  tagLabel('po_tb', 70, 1142, C.purpL, 'CADBURY', R(n, 50.4, 50.6), g, 24);
  const sz = fit('EXISTING EXPERIENCE', F.SG, 700, 66, 940);
  maskText('po_a1', { x: 70, y: 596, size: sz, boxW: 1000 }, 'RECREATE AN', R(n, 50.12, 50.5, E.quint), 0, g);
  maskText('po_a2', { x: 70, y: 596 + sz * 1.08, size: sz, boxW: 1000 }, 'EXISTING EXPERIENCE', R(n, 50.2, 50.58, E.quint), 0, g);
  maskText('po_b1', { x: 70, y: 1186, size: sz, boxW: 1000 }, 'ENABLE A', R(n, 50.45, 50.83, E.quint), 0, g);
  maskText('po_b2', { x: 70, y: 1186 + sz * 1.08, size: sz, color: C.gold, boxW: 1000 }, 'NEW EXPERIENCE', R(n, 50.53, 50.9, E.quint), 0, g);
  rect('po_div', { x: 70, y: 755, w: 940 * R(n, 50.3, 50.8, E.io), h: 1.5 }, `background:${C.gold};z-index:8;opacity:0.7;`, g);
}

// S18 — the final message
function sFinal(n) {
  bg(C.bg);
  const g = group('g18', 'z-index:5;');
  const ex = R(n, 53.82, 54.06, E.in);
  const sz = fit('WHAT PEOPLE LOVE.', F.SG, 700, 124, 920);
  const A = [['DON’T USE AI', 51.5], [`TO <span style="color:${C.red}">REPLACE</span>`, 52.45], ['WHAT PEOPLE LOVE.', 53.12]];
  A.forEach((l, i) => maskText('fi_a' + i, { x: 80, y: 640 + i * sz * 1.12, size: sz, boxW: 1000 }, l[0], R(n, l[1], l[1] + 0.42, E.quint), ex, g));
  const wRep = measure('REPLACE', F.SG, 700, sz), wTo = measure('TO ', F.SG, 700, sz);
  rect('fi_rep', { x: 80 + wTo, y: 640 + sz * 1.12 + sz * 1.02, w: wRep * R(n, 52.75, 53.05, E.io), h: 6 }, `background:${C.red};z-index:11;opacity:${1 - R(n, 53.8, 53.92)};`, g);
  // gold resolution
  const sz2 = fit('POSSIBLE BEFORE.', F.SG, 700, 124, 920);
  const emph = R(n, 55.25, 55.6, E.out);
  const B = [[`USE AI TO <span style="color:${C.gold}">CREATE</span>`, 54.1], ['WHAT WASN’T', 56.08], ['POSSIBLE BEFORE.', 56.62]];
  const fadeEnd = 1 - R(n, 59.25, 59.85, E.in);
  B.forEach((l, i) => maskText('fi_b' + i, { x: 80, y: 640 + i * sz2 * 1.12, size: sz2, boxW: 1000, opacity: fadeEnd }, l[0], R(n, l[1], l[1] + 0.5, E.quint), 0, g));
  const wUse = measure('USE AI TO ', F.SG, 700, sz2), wCr = measure('CREATE', F.SG, 700, sz2);
  rect('fi_cr', { x: 80 + wUse, y: 640 + sz2 * 1.02, w: wCr * emph, h: 7 }, `background:${C.gold};z-index:11;opacity:${fadeEnd};box-shadow:0 0 ${18 * emph}px rgba(216,182,106,0.5);`, g);
  css(node('fi_glow', 'div', g), `left:${80 + wUse - 60}px;top:${560}px;width:${wCr + 120}px;height:${sz2 * 1.6}px;z-index:2;background:radial-gradient(ellipse at 50% 55%, rgba(216,182,106,${0.16 * emph * fadeEnd}) 0%, rgba(216,182,106,0) 70%);`);
  mono('fi_sig', { x: 82, y: 1180, size: 24, color: C.grey, ls: 0.16, opacity: R(n, 57.8, 58.3) * fadeEnd }, 'THE AI ADVERTISING PARADOX', g);
}

/* ---------- master timeline ---------- */
const SCENES = [
  [-1, 6.6, sOpening],
  [6.6, 8.5, sCoke1],
  [8.5, 10.8, (n) => sTimeline(n)],
  [10.8, 12.97, sControversy],
  [12.95, 13.8, sWhy],
  [13.8, 18.2, sSlop],
  [23.75, 31.95, sCadbury],
  [31.95, 37.15, sSameAI],
  [37.15, 44.25, sMemory],
  [44.25, 49.85, sScale],
  [49.85, 51.45, sPayoff],
  [51.45, 61, sFinal],
];
function drawScenes(n) {
  for (const [a, b, fn] of SCENES) if (n >= a && n < b) fn(n);
  if (n >= 17.4 && n < 23.75) {
    const cp = n < 18.35 ? wipeRP(n) : '';
    sCadIntro(n, cp);
  }
  // purple rise from memory grid into the hero
  if (n >= 44.0 && n < 44.6) {
    const p = R(n, 44.0, 44.4, E.io);
    css(node('tr_purple'), `left:0;top:${H * (1 - p)}px;width:${W}px;height:${H}px;z-index:70;background:${PURPLE_FIELD};opacity:${1 - R(n, 44.3, 44.6)};`);
  }
}
window.renderFrame = async function (t) {
  const n = t - OFF;
  drawScenes(n);
  overlays(t);
  endFrame();
  const list = pending; pending = [];
  await Promise.all(list.map(im => (im.complete && im.naturalWidth ? Promise.resolve() : im.decode().catch(() => {}))));
  return true;
};
window.DURATION = DURATION; window.FPS = FPS;
window.ready = (async () => {
  const fams = ['700 20px "Space Grotesk"', '500 20px "IBM Plex Mono"', '700 20px "Playfair Display"', 'italic 400 20px "Playfair Display"', '600 20px "Inter"'];
  await Promise.all(fams.map(f => document.fonts.load(f)));
  await document.fonts.ready;
  mcache.clear();
  return true;
})();
