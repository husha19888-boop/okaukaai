import * as THREE from 'three';
import { makeHuman } from './human.js';
import { glowSprite, sparks } from './props.js';
import { materials } from './materials.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import TIMING from '../timing.js';

export const DURATION = TIMING.total;
export const CAPTIONS = TIMING.caps;
const ST = TIMING.starts;
export const FADES = [];

// ---------------- helpers ----------------
const shadow = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.5, ...o });
const box = (w, h, d, mat, p = [0, 0, 0], r = [0, 0, 0]) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(...p); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; return m;
};
function rbox(w, h, d, r, mat) {
  const s = new THREE.Shape(); const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 3 });
  g.translate(0, 0, -d / 2);
  const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; return m;
}
function canvasTex(w, h) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, ctx: cv.getContext('2d'), tex };
}
const FONT = (s) => `700 ${s}px Cap, sans-serif`;

const STAND = { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07] };
function pose(h, t, extra = {}, seed = 0) {
  const p = { ...STAND, ...extra };
  const c = extra.chest || [0, 0, 0];
  p.chest = [c[0] + Math.sin(t * 1.6 + seed) * 0.015, c[1], c[2]];
  h.setPose(p);
}
const talk = (t, k = 1) => (Math.abs(Math.sin(t * 11)) * 0.55 + Math.abs(Math.sin(t * 4.3)) * 0.15) * k;
const HANDS_UP = (t, s = 0) => ({ lSh: [0, 0, 2.7 + Math.sin(t * 9 + s) * 0.12], rSh: [0, 0, -2.7 - Math.sin(t * 9 + s) * 0.12], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0] });
const SHRUG = { lSh: [-0.25, 0, 0.55], rSh: [-0.25, 0, -0.55], lEl: [-1.5, 0.3, 0], rEl: [-1.5, -0.3, 0], lWr: [0, 0, 0.6], rWr: [0, 0, -0.6], neck: [0, 0, 0.12] };

// ---------------- characters ----------------
function laslo() {
  const h = makeHuman('vest_none', { shirt: 0x3f8f5f, pants: 0xb59a6a, shoes: 0x4a3426, hair: 0x5a3a22 });
  const fm = std(0x151515, { roughness: 0.3, metalness: 0.4 });
  for (const s of [1, -1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.024, 0.0045, 10, 28), fm); r.position.set(s * 0.036, 0.11, 0.1); h.j.head.add(r); }
  h.j.head.add(box(0.026, 0.004, 0.004, fm, [0, 0.112, 0.103]));
  return h;
}
function jeremi() {
  const h = makeHuman('vest_none', { shirt: 0xd8452f, pants: 0x2a3550, shoes: 0xf2f2f2, hair: 0x1a120c, noBeard: true });
  h.root.scale.setScalar(0.92); h.j.head.scale.setScalar(1.12);
  const capM = std(0x1d5fbf);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.112, 32, 16, 0, Math.PI * 2, 0, 1.35), capM); cap.position.set(0, 0.13, 0); h.j.head.add(cap);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.012, 24, 1, false, -Math.PI / 2, Math.PI), capM); brim.position.set(0, 0.165, 0.07); h.j.head.add(brim);
  return h;
}

// ---------------- props ----------------
let _coinTex = null;
function coinTex() {
  if (_coinTex) return _coinTex;
  const t = canvasTex(256, 256), c = t.ctx;
  const g = c.createRadialGradient(110, 100, 10, 128, 128, 128); g.addColorStop(0, '#ffe58a'); g.addColorStop(1, '#e39a12');
  c.fillStyle = g; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill();
  c.strokeStyle = '#b8740a'; c.lineWidth = 10; c.beginPath(); c.arc(128, 128, 104, 0, 7); c.stroke();
  c.fillStyle = '#fff6d8'; c.font = FONT(150); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('B', 132, 136);
  c.fillRect(108, 46, 12, 30); c.fillRect(134, 46, 12, 30); c.fillRect(108, 196, 12, 30); c.fillRect(134, 196, 12, 30);
  t.tex.needsUpdate = true; return (_coinTex = t.tex);
}
function coin(r = 0.07) {
  const side = std(0xe7a51c, { metalness: 0.85, roughness: 0.25 });
  const face = new THREE.MeshStandardMaterial({ map: coinTex(), metalness: 0.6, roughness: 0.3 });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.16, 40), [side, face, face]);
  m.castShadow = true; return m;
}
function coinPile(n, R, seed = 1) {
  const g = new THREE.Group(); let s = seed;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const geo = new THREE.CylinderGeometry(0.07, 0.07, 0.012, 24);
  const mats = [std(0xe7a51c, { metalness: 0.85, roughness: 0.25 }), new THREE.MeshStandardMaterial({ map: coinTex(), metalness: 0.6, roughness: 0.3 })];
  const im = new THREE.InstancedMesh(geo, [mats[0], mats[1], mats[1]], n); const d = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    const a = rnd() * 6.283, r = Math.sqrt(rnd()) * R; const hgt = (1 - r / R) * R * 0.8;
    d.position.set(Math.cos(a) * r, Math.max(0.006, rnd() * hgt), Math.sin(a) * r);
    d.rotation.set((rnd() - 0.5) * 1.2, rnd() * 6, (rnd() - 0.5) * 1.2); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
  }
  im.castShadow = im.receiveShadow = true; g.add(im); return g;
}
function label(text, { w = 1.2, h = 0.34, bg = '#ffffff', fg = '#1b2a44', size = 120, border = null } = {}) {
  const W = 1024, H = Math.round(1024 * h / w); const t = canvasTex(W, H), c = t.ctx;
  const draw = (txt, b = bg, f = fg) => {
    c.clearRect(0, 0, W, H); c.fillStyle = b; c.beginPath(); c.roundRect(6, 6, W - 12, H - 12, 40); c.fill();
    if (border) { c.strokeStyle = border; c.lineWidth = 14; c.stroke(); }
    c.fillStyle = f; c.font = FONT(size); c.textAlign = 'center'; c.textBaseline = 'middle';
    const lines = txt.split('\n'); lines.forEach((l, i) => c.fillText(l, W / 2, H / 2 + (i - (lines.length - 1) / 2) * size * 1.1 + 6));
    t.tex.needsUpdate = true;
  };
  draw(text);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t.tex, transparent: true, toneMapped: false, side: THREE.DoubleSide }));
  m.userData.draw = draw; return m;
}
function pizzaBox() {
  const g = new THREE.Group();
  const card = std(0xf4ecd8, { roughness: 0.9 });
  g.add(box(0.42, 0.06, 0.42, card, [0, 0.03, 0]));
  const t = canvasTex(256, 256); { const c = t.ctx; c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#d0342c'; c.beginPath(); c.arc(128, 110, 60, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = FONT(46); c.textAlign = 'center'; c.fillText('PITSA', 128, 125); c.fillStyle = '#d0342c'; c.font = FONT(30); c.fillText('HOT • HOT', 128, 210); t.tex.needsUpdate = true; }
  const top = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.4), new THREE.MeshStandardMaterial({ map: t.tex, roughness: 0.9 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.062; g.add(top);
  return shadow(g);
}
function pizza(r = 0.18) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.02, 40), std(0xe0a75a, { roughness: 0.8 })));
  const ch = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.88, r * 0.88, 0.024, 40), std(0xffcf4a, { roughness: 0.6 })); g.add(ch);
  for (let i = 0; i < 9; i++) { const a = i * 2.4, rr = r * (0.25 + 0.5 * ((i * 37) % 10) / 10); const p = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.13, r * 0.13, 0.03, 20), std(0xc0302a)); p.position.set(Math.cos(a) * rr, 0.004, Math.sin(a) * rr); g.add(p); }
  return shadow(g);
}
function slice() {
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(-0.07, 0.2); s.quadraticCurveTo(0, 0.23, 0.07, 0.2); s.lineTo(0, 0);
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.018, bevelEnabled: false }), std(0xffcf4a, { roughness: 0.6 })); g.add(m);
  const crust = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.012, 8, 20, 1.1), std(0xd89a4a)); crust.position.set(0, 0.13, 0.009); crust.rotation.z = Math.PI / 2 - 0.55; g.add(crust);
  for (const [x, y] of [[0, 0.07], [-0.025, 0.14], [0.03, 0.15]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.017, 0.01, 14), std(0xc0302a)); p.rotation.x = Math.PI / 2; p.position.set(x, y, 0.02); g.add(p); }
  return shadow(g);
}
function computerDesk() {
  const g = new THREE.Group();
  g.add(box(1.4, 0.06, 0.7, std(0x8a5a36, { roughness: 0.6 }), [0, 0.76, 0]));
  for (const x of [-0.64, 0.64]) for (const z of [-0.3, 0.3]) g.add(box(0.05, 0.76, 0.05, std(0x5a3a22), [x, 0.38, z]));
  g.add(box(0.7, 0.44, 0.04, std(0x1c1f26, { roughness: 0.4 }), [0, 1.13, -0.18]));
  g.add(box(0.06, 0.16, 0.06, std(0x2a2d35), [0, 0.87, -0.2]));
  g.add(box(0.5, 0.02, 0.17, std(0x2a2d35), [0, 0.8, 0.12]));
  const scr = canvasTex(1024, 620);
  const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.64, 0.39), new THREE.MeshBasicMaterial({ map: scr.tex, toneMapped: false })); sm.position.set(0, 1.13, -0.158); g.add(sm);
  g.userData.scr = scr; shadow(g); return g;
}
function drawForum(scr, k) {
  const c = scr.ctx, W = 1024, H = 620;
  c.fillStyle = '#eef2f7'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#2f5d9e'; c.fillRect(0, 0, W, 90); c.fillStyle = '#fff'; c.font = FONT(46); c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('FORUM · 2010', 34, 47);
  c.fillStyle = '#fff'; c.fillRect(30, 120, W - 60, 470); c.strokeStyle = '#c9d3e0'; c.lineWidth = 4; c.strokeRect(30, 120, W - 60, 470);
  const lines = ['Pitsa kerak!', 'Kim 2 ta pitsa olib kelsa,', '10 000 BITKOIN beraman.'];
  const total = lines.join('').length; let n = Math.floor(k * total);
  c.fillStyle = '#1b2a44'; c.font = FONT(64);
  lines.forEach((l, i) => { const s = l.slice(0, Math.max(0, Math.min(l.length, n))); n -= l.length; c.fillStyle = i === 2 ? '#d98a00' : '#1b2a44'; c.fillText(s, 70, 210 + i * 120); });
  if (Math.floor(k * 20) % 2 === 0 && k < 1) { c.fillStyle = '#1b2a44'; c.fillRect(72 + 10, 480, 30, 6); }
  scr.tex.needsUpdate = true;
}
function door() {
  const g = new THREE.Group();
  g.add(box(2.4, 2.6, 0.2, std(0xf1e3cf, { roughness: 0.9 }), [0, 1.3, -0.1]));
  const d = new THREE.Group(); d.position.set(-0.45, 0, 0.01);
  d.add(box(0.9, 2.05, 0.06, std(0x8a4b2a, { roughness: 0.6 }), [0.45, 1.025, 0]));
  const kn = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), std(0xd4b04a, { metalness: 0.9, roughness: 0.2 })); kn.position.set(0.8, 1.0, 0.05); d.add(kn);
  g.add(d); g.userData.door = d;
  const num = label('22', { w: 0.24, h: 0.14, bg: '#1b2a44', fg: '#fff', size: 300 }); num.position.set(0.75, 2.2, 0.02); g.add(num);
  return shadow(g);
}
function suitcase() {
  const g = new THREE.Group();
  g.add(rbox(0.42, 0.55, 0.2, 0.05, std(0x1d8fbf, { roughness: 0.5 }))); g.children[0].position.y = 0.3;
  const hdl = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 8, 20, Math.PI), std(0x222222)); hdl.position.set(0, 0.6, 0); g.add(hdl);
  const st = label('✈', { w: 0.16, h: 0.16, bg: '#ffd43a', fg: '#1b2a44', size: 700 }); st.position.set(0.08, 0.36, 0.106); g.add(st);
  return shadow(g);
}
// coin rain: n coins falling with t (deterministic)
function coinRain(scene, n, area = [1.6, 1.0], seed = 3) {
  const cs = []; let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const c = coin(0.06); c.userData = { x: (rnd() - 0.5) * area[0], z: (rnd() - 0.5) * area[1], d: rnd() * 2, sp: 1.6 + rnd(), r: rnd() * 6 }; scene.add(c); cs.push(c); }
  return (t, y0 = 3, y1 = 0.02) => cs.forEach(c => { const u = c.userData; const y = Math.max(y1, y0 - Math.max(0, t - u.d * 0.5) * u.sp * (1 + Math.max(0, t - u.d * 0.5))); c.position.set(u.x, y, u.z); c.rotation.set(u.r + t * 4 * (y > y1 ? 1 : 0), u.r, u.r * 0.5); });
}
const THUMB = { rSh: [-1.0, 0, -0.35], rEl: [-1.4, 0, 0], rWr: [0, 0, -1.2] };
const WAVE = t => ({ rSh: [0, 0, -2.4], rEl: [-0.4 + Math.sin(t * 10) * 0.5, 0, 0] });

// ============ shots ============
// A1: hook — pizza slice close-up, coins raining behind
function shotA1({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const L = laslo(); scene.add(L.root); L.root.rotation.y = 0.15;
  const sl = slice(); scene.add(sl);
  const rain = coinRain(scene, 70, [2.4, 1.2], 5); const pile = coinPile(400, 0.9, 3); pile.position.set(0.3, 0, -1.0); scene.add(pile);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    pose(L, t, { neck: [0.05, -0.1, 0] }); L.setMouth(talk(t, 0.6));
    L.root.updateMatrixWorld(true);
    const hp = V(0.26, 1.22, 0.3); ikArm(L, 'r', hp, V(1, -1, 0.5), V(0, 1, 0)); sl.position.copy(hp).add(V(0.0, 0.02, 0.03)); sl.rotation.set(0, 0, -0.4);
    rain(t, 3.2, 0.02);
    pile.scale.setScalar(lerp(0.4, 1.0, easeOut(range(t, 0, 2.4))));
    const k = easeOut(range(t, 0, 2.6)), s = shake(t, 0.6);
    place(c, [lerp(0.5, 0.3, k) + s[0], 1.5 + s[1], lerp(2.6, 2.0, k)], [0.1, 1.42, 0.1]);
    return { dof: { focus: 2.0, aperture: 0.004, maxblur: 0.008 }, bloom: 0.7 };
  } };
}
// A2: wide — Laslo next to huge coin mountain + price sign
function shotA2({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const L = laslo(); L.root.position.set(-0.35, 0, 0.7); L.root.rotation.y = 0.2; scene.add(L.root);
  const p = pizza(); p.position.set(-0.25, 1.05, 1.05); scene.add(p);
  const pile = coinPile(1400, 1.4, 9); pile.position.set(0.45, 0, -0.7); scene.add(pile);
  const sign = label('$ 800 000 000', { w: 1.25, h: 0.3, bg: '#1b2a44', fg: '#ffd43a', size: 112, border: '#ffd43a' }); sign.position.set(0.05, 2.2, 0); scene.add(sign);
  const gl = glowSprite(0xffd060, 2.2); gl.position.set(0.45, 0.8, -0.6); scene.add(gl);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    pose(L, t, { neck: [0.1, -0.5, 0] }); L.setMouth(0.85);
    ikArm(L, 'l', V(-0.38, 1.0, 1.05), V(-1, -1, 0.5), V(0, 1, 0));
    ikArm(L, 'r', V(-0.12, 1.0, 1.08), V(1, -1, 0.5), V(0, 1, 0));
    const pop = easeOut(range(t, 0.1, 0.6)); sign.scale.setScalar(Math.max(0.01, pop * (1 + 0.04 * Math.sin(t * 8))));
    gl.material.opacity = 0.5 + 0.2 * Math.sin(t * 5);
    const k = easeInOut(range(t, 0, 2.6));
    place(c, [lerp(-0.3, 0.2, k), lerp(1.5, 1.55, k), lerp(5.0, 4.6, k)], [0.05, 1.35, 0]);
    return { dof: { focus: 4.3, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.8 };
  } };
}
// B: shrug, smiling — "no regrets. Why?"
function shotB({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const L = laslo(); L.root.rotation.y = 0.1; scene.add(L.root);
  const q = label('?', { w: 0.4, h: 0.4, bg: '#e0473c', fg: '#fff', size: 700 }); q.position.set(0.3, 1.95, 0); scene.add(q);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const kk = easeOut(range(t, 0.2, 0.7));
    pose(L, t, { lSh: [lerp(0.05, -0.25, kk), 0, lerp(0.16, 0.55, kk)], rSh: [lerp(0.05, -0.25, kk), 0, lerp(-0.16, -0.55, kk)], lEl: [lerp(-0.25, -1.5, kk), 0, 0], rEl: [lerp(-0.25, -1.5, kk), 0, 0], neck: [0, 0, 0.14 * kk] });
    L.setMouth(talk(t, 0.6));
    q.scale.setScalar(Math.max(0.01, easeOut(range(t, 1.2, 1.6)))); q.rotation.z = Math.sin(t * 3) * 0.1;
    const k = easeInOut(range(t, 0, 2.6));
    place(c, [lerp(-0.3, 0.2, k), 1.5, lerp(2.6, 2.3, k)], [0.1, 1.45, 0]);
    return { dof: { focus: 2.2, aperture: 0.003, maxblur: 0.007 }, bloom: 0.4 };
  } };
}
// C: wave to camera (subscribe)
function shotC({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const L = laslo(); L.root.position.x = -0.35; scene.add(L.root);
  const J = jeremi(); J.root.position.set(0.4, 0, 0.1); J.root.rotation.y = -0.15; scene.add(J.root);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    pose(L, t, WAVE(t)); L.setMouth(talk(t, 0.6));
    pose(J, t, { lSh: [0, 0, 2.4], lEl: [-0.4 + Math.sin(t * 10 + 1) * 0.5, 0, 0] }, 1); J.setMouth(0.5);
    const k = easeInOut(range(t, 0, 2.7));
    place(c, [0, 1.4, lerp(3.8, 3.4, k)], [0, 1.35, 0]);
    return { dof: { focus: 3.0, aperture: 0.002, maxblur: 0.006 }, bloom: 0.4 };
  } };
}
// D1: Laslo typing at computer
function deskScene(makeStage) {
  const scene = makeStage({ shadowSize: 3 });
  const d = computerDesk(); scene.add(d);
  const L = laslo(); L.root.position.set(0, 0, 0.55); L.root.rotation.y = Math.PI; scene.add(L.root);
  return { scene, d, L };
}
function typing(L, t) {
  pose(L, t, { neck: [0.15, 0, 0], chest: [0.12, 0, 0] });
  ikArm(L, 'l', V(-0.12, 0.83 + Math.abs(Math.sin(t * 13)) * 0.02, 0.12), V(-1, -1, 1), V(0, 1, 0));
  ikArm(L, 'r', V(0.12, 0.83 + Math.abs(Math.sin(t * 11 + 1)) * 0.02, 0.12), V(1, -1, 1), V(0, 1, 0));
}
function shotD1({ makeStage }) {
  const { scene, d, L } = deskScene(makeStage);
  const yr = label('2010 · AMERIKA', { w: 1.1, h: 0.24, bg: '#ffd43a', fg: '#1b2a44', size: 120 }); yr.position.set(0.15, 1.85, -0.3); yr.rotation.y = -0.35; scene.add(yr);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    typing(L, t); L.setMouth(0.15);
    drawForum(d.userData.scr, range(t, 0.6, 3.6));
    const k = easeInOut(range(t, 0, 3.7));
    place(c, [lerp(1.9, 1.6, k), lerp(1.75, 1.65, k), lerp(2.3, 2.0, k)], [0, 1.2, 0.1]);
    return { dof: { focus: 2.3, aperture: 0.002, maxblur: 0.006 }, bloom: 0.45 };
  } };
}
// D2: over-the-shoulder close on the screen, coin pops
function shotD2({ makeStage }) {
  const { scene, d, L } = deskScene(makeStage);
  const cn = coin(0.09); scene.add(cn);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    typing(L, t); drawForum(d.userData.scr, 0.75 + range(t, 0, 1.6) * 0.25);
    const pop = easeOut(range(t, 1.6, 2.2));
    cn.position.set(0.22, 1.1 + pop * 0.28, -0.1 + pop * 0.25); cn.rotation.set(Math.PI / 2, 0, t * 4); cn.scale.setScalar(Math.max(0.01, pop));
    const k = easeOut(range(t, 0, 3.8));
    place(c, [lerp(0.6, 0.45, k), 1.3, lerp(0.85, 0.65, k)], [-0.08, 1.13, -0.16]);
    return { dof: { focus: 0.95, aperture: 0.003, maxblur: 0.007 }, bloom: 0.7 };
  } };
}
// E: 10 000 coins = $41
function shotE({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  const pile = coinPile(900, 0.9, 4); pile.position.set(-0.25, 0, -0.2); scene.add(pile);
  const s1 = label('10 000 BITKOIN', { w: 1.0, h: 0.2, bg: '#ffd43a', fg: '#1b2a44', size: 110 }); s1.position.set(-0.1, 1.95, 0); scene.add(s1);
  const s2 = label('= $41', { w: 0.7, h: 0.26, bg: '#ffffff', fg: '#1a8a4a', size: 220, border: '#1a8a4a' }); s2.position.set(-0.1, 1.62, 0.05); scene.add(s2);
  const L = laslo(); L.root.position.set(0.5, 0, 0.45); L.root.rotation.y = -0.35; scene.add(L.root);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const kk = easeOut(range(t, 2.5, 3.0));
    pose(L, t, { lSh: [lerp(0.05, -0.25, kk), 0, lerp(0.16, 0.55, kk)], rSh: [lerp(0.05, -0.25, kk), 0, lerp(-0.16, -0.55, kk)], lEl: [lerp(-0.25, -1.5, kk), 0, 0], rEl: [lerp(-0.25, -1.5, kk), 0, 0], neck: [0, 0.3, 0.14 * kk] });
    L.setMouth(talk(t, 0.5));
    s2.scale.setScalar(Math.max(0.01, easeOut(range(t, 1.4, 1.9)) * (1 + 0.05 * Math.sin(t * 7))));
    const k = easeInOut(range(t, 0, 5.6));
    place(c, [lerp(-0.7, 0.5, k), lerp(1.6, 1.5, k), lerp(4.6, 4.4, k)], [0.1, 1.2, 0]);
    return { dof: { focus: 4.3, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.7 };
  } };
}
// F: Jeremi delivers pizza at the door
function doorScene(makeStage) {
  const scene = makeStage({ shadowSize: 3.5 });
  const dr = door(); scene.add(dr);
  const L = laslo(); L.root.position.set(-0.1, 0, 0.15); scene.add(L.root);
  const J = jeremi(); scene.add(J.root);
  const pb = [pizzaBox(), pizzaBox()]; pb.forEach(b => scene.add(b));
  return { scene, dr, L, J, pb };
}
function shotF1({ makeStage }) {
  const { scene, dr, L, J, pb } = doorScene(makeStage);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const w = easeInOut(range(t, 0, 2.2));
    J.root.position.set(lerp(2.2, 0.55, w), 0, 0.9); J.root.rotation.y = lerp(-Math.PI / 2, -2.6, easeOut(range(t, 1.8, 2.4)));
    const stride = Math.sin(t * 9) * 0.45 * (w < 1 ? 1 : 0);
    pose(J, t, { lHip: [stride, 0, 0.07], rHip: [-stride, 0, -0.07], lKn: [Math.max(0, -stride) * 0.8, 0, 0], rKn: [Math.max(0, stride) * 0.8, 0, 0], lSh: [-1.2, 0, 0.25], rSh: [-1.2, 0, -0.25], lEl: [-0.6, 0, 0], rEl: [-0.6, 0, 0] }, 1);
    J.root.updateMatrixWorld(true);
    const hand = J.j.lWr.getWorldPosition(new THREE.Vector3()).add(J.j.rWr.getWorldPosition(new THREE.Vector3())).multiplyScalar(0.5);
    pb[0].position.copy(hand).add(V(0, 0.02, 0)); pb[1].position.copy(hand).add(V(0, 0.085, 0)); pb.forEach(b => b.rotation.y = J.root.rotation.y);
    J.setMouth(t > 2.3 ? talk(t, 0.6) : 0.2);
    const op = easeOut(range(t, 1.6, 2.4)); dr.userData.door.rotation.y = lerp(0, 1.4, op);
    L.root.position.z = lerp(-0.4, 0.2, op); L.root.rotation.y = 0.5; pose(L, t, { neck: [0, 0.3, 0] }); L.setMouth(0.6 * op);
    const k = easeInOut(range(t, 0, 2.7));
    c.fov = 38; place(c, [lerp(2.9, 2.6, k), 1.5, lerp(2.4, 2.2, k)], [0.3, 1.15, 0.4]);
    return { dof: { focus: 3.0, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.4 };
  } };
}
// F2: handover — coins fly from Laslo to Jeremi
function shotF2({ makeStage }) {
  const { scene, dr, L, J, pb } = doorScene(makeStage);
  dr.userData.door.rotation.y = 1.4; L.root.position.set(-0.05, 0, 0.35); L.root.rotation.y = 0.55;
  J.root.position.set(0.6, 0, 0.95); J.root.rotation.y = -2.5;
  const cs = []; for (let i = 0; i < 18; i++) { const c0 = coin(0.05); scene.add(c0); cs.push(c0); }
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const give = easeInOut(range(t, 0.2, 1.4));
    const mid = V(lerp(0.4, 0.15, give), 1.05, lerp(0.75, 0.55, give));
    pb[0].position.copy(mid); pb[1].position.copy(mid).add(V(0, 0.065, 0)); pb.forEach(b => b.rotation.y = -0.6);
    pose(J, t, {}, 1); ikArm(J, 'l', mid.clone().add(V(0.12, -0.02, 0.1)), V(0, -1, 1), V(0, 1, 0)); ikArm(J, 'r', mid.clone().add(V(0.18, -0.02, -0.08)), V(0, -1, 1), V(0, 1, 0));
    pose(L, t, { neck: [0.1, 0, 0] }); ikArm(L, 'l', mid.clone().add(V(-0.12, -0.02, 0.05)), V(0, -1, 1), V(0, 1, 0)); ikArm(L, 'r', mid.clone().add(V(-0.08, -0.02, -0.12)), V(0, -1, 1), V(0, 1, 0));
    L.setMouth(talk(t, 0.5) * (t > 1.4 ? 1 : 0.3)); J.setMouth(t > 2.3 ? 0.8 : 0.3);
    cs.forEach((c0, i) => { const u = range(t, 1.8 + i * 0.09, 2.6 + i * 0.09); const a = V(-0.1, 1.5, 0.4), b = V(0.6, 1.4, 0.95); c0.position.lerpVectors(a, b, u); c0.position.y += Math.sin(u * Math.PI) * 0.35; c0.rotation.set(t * 6 + i, i, 0); c0.visible = u > 0 && u < 1; });
    if (t > 3.6) J.root.position.y = Math.abs(Math.sin((t - 3.6) * 6)) * 0.08;
    const k = easeInOut(range(t, 0, 5.2));
    place(c, [lerp(-1.5, -1.8, k), lerp(1.5, 1.55, k), lerp(3.4, 3.7, k)], [0.25, 1.2, 0.6]);
    return { dof: { focus: 3.6, aperture: 0.002, maxblur: 0.006 }, bloom: 0.6 };
  } };
}
// G: celebration — "22 MAY · BITKOIN PITSA KUNI"
function shotG({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  const L = laslo(); L.root.position.set(-0.45, 0, 0.3); L.root.rotation.y = 0.25; scene.add(L.root);
  const J = jeremi(); J.root.position.set(0.45, 0, 0.3); J.root.rotation.y = -0.25; scene.add(J.root);
  const p = pizza(0.22); scene.add(p);
  const s = label('22-MAY\nBITKOIN PITSA KUNI', { w: 1.2, h: 0.46, bg: '#e0473c', fg: '#fff', size: 92 }); s.position.set(0, 2.25, -0.2); scene.add(s);
  const sp = sparks(160, { speed: 1.4, spread: 2.4, gravity: -1.5, life: 1.6, size: 0.018, seed: 4, color: [1, 0.85, 0.3], dir: V(0, 1, 0.3) }); sp.position.set(0, 2.1, 0); scene.add(sp);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    pose(L, t, { ...HANDS_UP(t), neck: [-0.15, 0, 0] }); pose(J, t, { ...HANDS_UP(t, 1), neck: [-0.15, 0, 0] }, 1);
    L.root.position.y = Math.abs(Math.sin(t * 5)) * 0.08; J.root.position.y = Math.abs(Math.sin(t * 5 + 1)) * 0.1;
    L.setMouth(0.85); J.setMouth(0.9);
    p.position.set(0, 1.1 + Math.sin(t * 2) * 0.04, 0.6); p.rotation.set(1.1, t * 0.8, 0);
    s.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.1, 0.6)))); sp.update(t % 2.2);
    const k = easeInOut(range(t, 0, 6.6));
    place(c, [lerp(-0.5, 0.5, k), lerp(1.55, 1.6, k), lerp(4.8, 4.5, k)], [0, 1.4, 0]);
    return { dof: { focus: 4.5, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.75 };
  } };
}
// H1: Jeremi spends coins on travel
function shotH1({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  const J = jeremi(); J.root.rotation.y = 0.3; scene.add(J.root);
  const sc = suitcase(); sc.position.set(0.45, 0, 0.2); scene.add(sc);
  const sign = label('SAYOHAT', { w: 0.8, h: 0.22, bg: '#1d8fbf', fg: '#fff', size: 130 }); sign.position.set(-0.1, 2.0, -0.3); scene.add(sign);
  const cs = []; for (let i = 0; i < 26; i++) { const c0 = coin(0.05); scene.add(c0); cs.push(c0); }
  const c = cam(36);
  return { scene, camera: c, update(t) {
    pose(J, t, { lSh: [-0.9, 0, 0.6], lEl: [-1.0, 0, 0], neck: [-0.1, 0, 0] }, 1); J.setMouth(0.7);
    ikArm(J, 'r', V(0.43, 0.62, 0.2), V(1, -1, 0.5), V(0, 1, 0));
    J.root.updateMatrixWorld(true); const hp = J.j.lWr.getWorldPosition(new THREE.Vector3());
    cs.forEach((c0, i) => { const u = ((t * 0.9 + i * 0.13) % 1.6) / 1.6; c0.position.set(hp.x - 0.6 * u - 0.2 * Math.sin(i), hp.y + u * 1.0 + Math.sin(u * 3 + i) * 0.1, hp.z + 0.3 * Math.cos(i) * u); c0.rotation.set(t * 5 + i, i, 0); c0.scale.setScalar(1 - u * 0.6); });
    const k = easeInOut(range(t, 0, 4));
    place(c, [lerp(0.5, 0.2, k), 1.5, lerp(3.5, 3.2, k)], [0, 1.3, 0]);
    return { dof: { focus: 2.7, aperture: 0.002, maxblur: 0.006 }, bloom: 0.6 };
  } };
}
// H2: Laslo calm, thumbs up, no regrets
function shotH2({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const L = laslo(); L.root.rotation.y = 0.15; scene.add(L.root);
  const sl = slice(); scene.add(sl);
  const ok = label('AFSUS YO\'Q', { w: 0.85, h: 0.22, bg: '#1a8a4a', fg: '#fff', size: 120 }); ok.position.set(0.05, 1.98, -0.2); scene.add(ok);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    pose(L, t, { ...THUMB, neck: [0.05, -0.1, Math.sin(t * 2) * 0.05] }); L.setMouth(talk(t, 0.6));
    const hp = V(-0.2, 1.3, 0.3); ikArm(L, 'l', hp, V(-1, -1, 0.5), V(0, 1, 0)); sl.position.copy(hp).add(V(0, 0.02, 0.03)); sl.rotation.set(0, 0, -0.3);
    ok.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.8, 1.3))));
    const k = easeInOut(range(t, 0, 4.5));
    place(c, [lerp(0.3, -0.1, k), 1.55, lerp(2.8, 2.5, k)], [0.05, 1.5, 0]);
    return { dof: { focus: 2.0, aperture: 0.003, maxblur: 0.007 }, bloom: 0.45 };
  } };
}
// I: question — pizza or coin?
function shotI({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  const L = laslo(); L.root.position.set(-0.75, 0, 0.45); L.root.rotation.y = 0.5; scene.add(L.root);
  const J = jeremi(); J.root.position.set(0.75, 0, 0.45); J.root.rotation.y = -0.5; scene.add(J.root);
  const ped = (x) => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.3, 0.9, 32), std(0xf2f2f2)); g.position.set(x, 0.45, 0); g.castShadow = g.receiveShadow = true; scene.add(g); };
  ped(-0.35); ped(0.35);
  const p = pizza(0.2); scene.add(p); const cn = coin(0.16); scene.add(cn);
  const q = label('PITSA yoki BITKOIN?', { w: 1.3, h: 0.24, bg: '#1b2a44', fg: '#ffd43a', size: 96 }); q.position.set(0, 2.05, -0.2); scene.add(q);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    p.position.set(-0.35, 1.08 + Math.sin(t * 2) * 0.03, 0); p.rotation.set(0.5, t, 0);
    cn.position.set(0.35, 1.15 + Math.sin(t * 2 + 1) * 0.03, 0); cn.rotation.set(Math.PI / 2, 0, t * 1.5);
    pose(L, t, { rSh: [-1.3, 0.3, -0.2], rEl: [-0.2, 0, 0], neck: [0, 0.2, 0] }); pose(J, t, { lSh: [-1.3, -0.3, 0.2], lEl: [-0.2, 0, 0], neck: [0, -0.2, 0] }, 1);
    L.setMouth(talk(t, 0.5)); J.setMouth(talk(t + 1, 0.5));
    q.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.2, 0.7))));
    const k = easeInOut(range(t, 0, 7));
    place(c, [0, lerp(1.6, 1.5, k), lerp(5.6, 5.2, k)], [0, 1.3, 0]);
    return { dof: { focus: 5.2, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.6 };
  } };
}

export const SHOTS = [
  { start: 0, end: 2.4, build: shotA1 },
  { start: 2.4, end: ST[1], build: shotA2 },
  { start: ST[1], end: ST[2], build: shotB },
  { start: ST[2], end: ST[3], build: shotC },
  { start: ST[3], end: ST[3] + 3.7, build: shotD1 },
  { start: ST[3] + 3.7, end: ST[4], build: shotD2 },
  { start: ST[4], end: ST[5], build: shotE },
  { start: ST[5], end: ST[5] + 2.7, build: shotF1 },
  { start: ST[5] + 2.7, end: ST[6], build: shotF2 },
  { start: ST[6], end: ST[7], build: shotG },
  { start: ST[7], end: ST[7] + 4.0, build: shotH1 },
  { start: ST[7] + 4.0, end: ST[8], build: shotH2 },
  { start: ST[8], end: DURATION + 1, build: shotI },
];
