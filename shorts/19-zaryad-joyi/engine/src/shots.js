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

// ---------------- characters ----------------
const owner = () => makeHuman('vest_none', { shirt: 0x2f7fd0, pants: 0x3a3a46, shoes: 0x222222, hair: 0x1e140c, noBeard: true });
function inspector() {
  const h = makeHuman('vest_none', { shirt: 0xe8a320, pants: 0x2a3550, shoes: 0x222222, hair: 0x2a1a10 });
  const capM = std(0xf2f2f2);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.115, 32, 16, 0, Math.PI * 2, 0, 1.4), capM); cap.position.set(0, 0.13, 0); h.j.head.add(cap);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.012, 32), capM); brim.position.set(0, 0.15, 0); h.j.head.add(brim);
  return h;
}
const biz = () => makeHuman('vest_none', { shirt: 0x333a48, pants: 0x232833, shoes: 0x111111, hair: 0x3a2616 });
const neighbor = (c, hair = 0x2a1a10) => makeHuman('vest_none', { shirt: c, pants: 0x4a4a52, shoes: 0x333333, hair, noBeard: true });

// ---------------- props ----------------
function building(floors = 9, wide = 3.2) {
  const g = new THREE.Group(); const fh = 0.62, H = floors * fh + 0.3;
  g.add(box(wide, H, 1.6, std(0xe9e1d2, { roughness: 0.8 }), [0, H / 2, -1.6]));
  const win = std(0x9cc8ee, { roughness: 0.15, metalness: 0.3 }), fr = std(0xffffff);
  for (let f = 0; f < floors; f++) for (let k = 0; k < 4; k++) {
    const x = -wide / 2 + 0.45 + k * (wide - 0.9) / 3, y = 0.55 + f * fh;
    g.add(box(0.46, 0.36, 0.04, fr, [x, y, -0.79])); g.add(box(0.4, 0.3, 0.05, win, [x, y, -0.78]));
  }
  g.add(box(0.7, 0.9, 0.05, std(0x6b4a30), [0, 0.45, -0.78]));
  return shadow(g);
}
function car(color = 0xf2f4f7) {
  const g = new THREE.Group(); const body = std(color, { roughness: 0.25, metalness: 0.3 });
  const b = rbox(1.9, 0.42, 0.9, 0.16, body); b.position.y = 0.42; g.add(b);
  const cab = rbox(1.05, 0.36, 0.78, 0.15, std(0x1b2433, { roughness: 0.1, metalness: 0.5 })); cab.position.set(-0.1, 0.78, 0); g.add(cab);
  const tyre = std(0x151515, { roughness: 0.8 }), rim = std(0xbfc6cf, { metalness: 0.8, roughness: 0.3 });
  for (const x of [-0.62, 0.62]) for (const z of [-0.43, 0.43]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.14, 28), tyre); w.rotation.x = Math.PI / 2; w.position.set(x, 0.2, z); g.add(w);
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.15, 20), rim); r.rotation.x = Math.PI / 2; r.position.set(x, 0.2, z); g.add(r);
  }
  for (const z of [-0.3, 0.3]) g.add(box(0.03, 0.06, 0.16, new THREE.MeshBasicMaterial({ color: 0xfff6d0 }), [0.95, 0.5, z]));
  const port = box(0.04, 0.1, 0.12, std(0x2fbf6a), [-0.88, 0.6, 0.38]); g.add(port);
  return shadow(g);
}
function charger() {
  const g = new THREE.Group();
  g.add(box(0.36, 1.25, 0.22, std(0x2a8f5a, { roughness: 0.4 }), [0, 0.625, 0]));
  g.add(box(0.4, 0.06, 0.26, std(0x1d1d1d), [0, 1.28, 0]));
  const s = canvasTex(256, 192);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.2), new THREE.MeshBasicMaterial({ map: s.tex, toneMapped: false }));
  scr.position.set(0, 1.0, 0.112); g.add(scr);
  g.userData.setState = (on) => {
    const c = s.ctx; c.fillStyle = on ? '#1fc46a' : '#d92f2f'; c.fillRect(0, 0, 256, 192);
    c.fillStyle = '#fff'; c.font = FONT(on ? 120 : 130); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(on ? '⚡' : 'X', 128, 100); s.tex.needsUpdate = true;
  };
  g.userData.setState(true);
  return shadow(g);
}
function cable(points, color = 0x111111, r = 0.025) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => V(...p)));
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, 60, r, 8), std(color, { roughness: 0.6 })); m.castShadow = true; return m;
}
function clipboard() {
  const g = new THREE.Group(); g.add(box(0.24, 0.32, 0.015, std(0x8a5a36)));
  const p = canvasTex(128, 170); const c = p.ctx; c.fillStyle = '#fbfaf4'; c.fillRect(0, 0, 128, 170); c.fillStyle = '#888'; for (let i = 0; i < 7; i++) c.fillRect(14, 20 + i * 20, 100 - (i % 3) * 18, 6); p.tex.needsUpdate = true;
  const pp = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), new THREE.MeshStandardMaterial({ map: p.tex })); pp.position.z = 0.009; g.add(pp);
  g.add(box(0.08, 0.03, 0.02, std(0xbfc6cf, { metalness: 0.8 }), [0, 0.16, 0.012]));
  return shadow(g);
}
function docSheet(kind) {
  const p = canvasTex(256, 340); const c = p.ctx; c.fillStyle = '#fbfaf4'; c.fillRect(0, 0, 256, 340);
  c.fillStyle = '#333'; c.font = FONT(30); c.textAlign = 'center'; c.fillText(kind, 128, 50);
  c.fillStyle = '#999'; for (let i = 0; i < 8; i++) c.fillRect(24, 90 + i * 26, 208 - (i % 3) * 30, 8);
  p.tex.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.66), new THREE.MeshStandardMaterial({ map: p.tex, roughness: 0.9, side: THREE.DoubleSide })); m.castShadow = true; return m;
}
function bigX(s = 0.5) {
  const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0xe02828, toneMapped: false });
  g.add(box(s, s * 0.16, 0.04, m, [0, 0, 0], [0, 0, Math.PI / 4])); g.add(box(s, s * 0.16, 0.04, m, [0, 0, 0], [0, 0, -Math.PI / 4])); return g;
}
function check(s = 0.5) {
  const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0x22c55e, toneMapped: false });
  g.add(box(s * 0.45, s * 0.16, 0.04, m, [-s * 0.22, -s * 0.05, 0], [0, 0, -Math.PI / 4])); g.add(box(s * 0.9, s * 0.16, 0.04, m, [s * 0.15, s * 0.12, 0], [0, 0, Math.PI / 3.6])); return g;
}
function gavel() {
  const g = new THREE.Group(); const w = std(0x6d3f1e, { roughness: 0.5 });
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.26, 24), w); head.rotation.z = Math.PI / 2; head.position.y = 0.34; g.add(head);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.36, 12), w); h.position.y = 0.17; g.add(h);
  return shadow(g);
}
function podium() {
  const g = new THREE.Group(); g.add(box(0.9, 1.0, 0.5, std(0x8a5a36, { roughness: 0.6 }), [0, 0.5, 0]));
  const s = label('AUKSION', { w: 0.7, h: 0.18, bg: '#1b2a44', fg: '#ffd43a', size: 120 }); s.position.set(0, 0.65, 0.255); g.add(s);
  return shadow(g);
}
function scales() {
  const g = new THREE.Group(); const gold = new THREE.MeshPhysicalMaterial({ color: 0xf0b429, metalness: 1, roughness: 0.25 });
  g.add(box(0.06, 0.9, 0.06, gold, [0, 0.45, 0])); g.add(box(0.36, 0.04, 0.28, gold, [0, 0.02, 0]));
  const beam = new THREE.Group(); beam.position.y = 0.9; g.add(beam); beam.add(box(1.0, 0.04, 0.04, gold));
  for (const s of [-1, 1]) {
    const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.1, 0.05, 28), gold); pan.position.set(s * 0.48, -0.32, 0); beam.add(pan);
    beam.add(box(0.01, 0.3, 0.01, gold, [s * 0.48, -0.15, 0]));
  }
  g.userData.beam = beam; return shadow(g);
}
function meterBox() {
  const g = new THREE.Group(); g.add(box(0.36, 0.5, 0.16, std(0xdfe3e8, { roughness: 0.4 })));
  const t = canvasTex(256, 96); const c = t.ctx; c.fillStyle = '#10261a'; c.fillRect(0, 0, 256, 96); c.fillStyle = '#5cf08c'; c.font = FONT(64); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('0482.7', 128, 52); t.tex.needsUpdate = true;
  const s = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.09), new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false })); s.position.set(0, 0.08, 0.082); g.add(s);
  return shadow(g);
}
function pole() { const g = new THREE.Group(); g.add(box(0.12, 3.2, 0.12, std(0x8c8f94), [0, 1.6, 0])); g.add(box(0.8, 0.06, 0.06, std(0x5c5f64), [0, 3.0, 0])); return shadow(g); }
function bolt(s = 0.5, color = 0xffd43a) {
  const sh = new THREE.Shape(); const p = [[0.1, 1], [-0.35, 0.05], [-0.02, 0.05], [-0.15, -1], [0.35, 0.15], [0.02, 0.15], [0.1, 1]];
  sh.moveTo(p[0][0] * s, p[0][1] * s); p.slice(1).forEach(q => sh.lineTo(q[0] * s, q[1] * s));
  return new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelEnabled: false }), new THREE.MeshBasicMaterial({ color, toneMapped: false }));
}

// scene: building + car + charger + owner
function yard(makeStage, o = {}) {
  const scene = makeStage({ shadowSize: 4 });
  const B = building(); B.position.set(0, 0, -0.6); scene.add(B);
  const C = car(o.carColor || 0xf2f4f7); C.position.set(0.15, 0, 0.3); scene.add(C);
  const Q = charger(); Q.position.set(-1.25, 0, 0.0); scene.add(Q);
  const cb = cable([[-1.25, 1.05, 0.12], [-1.1, 0.5, 0.45], [-0.85, 0.4, 0.6], [-0.73, 0.6, 0.68]]); scene.add(cb);
  return { scene, B, C, Q, cb };
}

// ---------------- shots ----------------
function shotA1({ makeStage }) {
  const { scene, C, Q, cb } = yard(makeStage);
  const O = owner(); O.root.position.set(1.15, 0, 1.0); O.root.rotation.y = -0.6; scene.add(O.root);
  const sp = sparks(90, { speed: 2.2, life: 0.7, dir: V(0, 1, 1), size: 0.05 }); sp.position.set(-1.25, 1.1, 0.15); scene.add(sp);
  const b = bolt(0.3); b.position.set(-1.25, 1.75, 0.1); scene.add(b);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    const off = t > 1.1; Q.userData.setState(!off); b.visible = !off || Math.sin(t * 40) > 0.6 && t < 1.4;
    sp.update(t - 1.1); cb.visible = true;
    pose(O, t, off ? { ...HANDS_UP(t), neck: [-0.1, 0.4, 0] } : { neck: [0, 0.3, 0] }); O.setMouth(off ? 0.8 : 0.1);
    const s = shake(t, off ? 5 : 0.6), k = easeOut(range(t, 0, 2.4));
    place(c, [lerp(0.3, 0.1, k) + s[0], 1.7 + s[1], lerp(6.0, 5.4, k)], [0.1, 1.3, 0]);
    return { dof: { focus: 5.5, aperture: 0.001, maxblur: 0.004 }, bloom: 0.7 };
  } };
}
function shotA2({ makeStage }) {
  const { scene, Q } = yard(makeStage); Q.userData.setState(false);
  const O = owner(); O.root.position.set(-0.6, 0, 0.9); O.root.rotation.y = 0.3; scene.add(O.root);
  const q = label('NEGA?', { w: 0.9, h: 0.3, bg: '#d92f2f', fg: '#ffffff', size: 170 }); q.position.set(-0.7, 2.05, 0.6); scene.add(q);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { ...SHRUG, neck: [0, 0.5, 0.12] }); O.setMouth(talk(t, 0.5));
    q.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.1, 0.5))) * (1 + 0.04 * Math.sin(t * 8)));
    const k = easeInOut(range(t, 0, 2.5));
    place(c, [lerp(-0.2, -0.5, k), 1.6, lerp(4.4, 4.0, k)], [-0.7, 1.35, 0.3]);
    return { dof: { focus: 3.6, aperture: 0.002, maxblur: 0.006 } };
  } };
}
function shotB({ makeStage }) {
  const { scene } = yard(makeStage);
  const O = owner(); O.root.position.set(0.9, 0, 1.0); O.root.rotation.y = -0.3; scene.add(O.root);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { rSh: [0, 0, -2.6 - Math.sin(t * 8) * 0.25], rEl: [-0.3, 0, 0], neck: [0, -0.1, 0] }); O.setMouth(talk(t, 0.6));
    place(c, [0.6, 1.5, lerp(3.9, 3.5, easeInOut(range(t, 0, 3)))], [0.6, 1.35, 0.6]);
    return { dof: { focus: 2.7, aperture: 0.002, maxblur: 0.006 } };
  } };
}
function shotC({ makeStage }) {
  const scene = makeStage({ shadowSize: 7 });
  const Qs = []; for (let r = 0; r < 4; r++) for (let k = 0; k < 6; k++) { const q = charger(); q.position.set(-2.5 + k * 1.0, 0, -r * 1.3); scene.add(q); Qs.push(q); }
  const L = label('101 TA STANSIYA', { w: 1.2, h: 0.22, bg: '#1b2a44', fg: '#ffd43a', size: 110 }); L.position.set(0, 2.25, 0.6); scene.add(L);
  const L2 = label("ELEKTRDAN UZILDI", { w: 1.2, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 100 }); L2.position.set(0, 1.98, 0.6); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    Qs.forEach((q, i) => q.userData.setState(t < 0.8 + i * 0.12));
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.2, 0.6)))); L2.scale.setScalar(Math.max(0.01, easeOut(range(t, 2.0, 2.4))));
    const k = easeInOut(range(t, 0, 5));
    place(c, [lerp(-0.6, 0.6, k), 2.0, 4.6], [0, 1.2, -1.6]);
    return { dof: { focus: 5.0, aperture: 0.0008, maxblur: 0.003 }, bloom: 0.6 };
  } };
}
function shotD1({ makeStage }) {
  const { scene, Q } = yard(makeStage);
  const I = inspector(); I.root.position.set(-0.55, 0, 0.75); I.root.rotation.y = -0.6; scene.add(I.root);
  const cb = clipboard(); scene.add(cb);
  const L = label('HUJJATLAR?', { w: 1.0, h: 0.24, bg: '#ffffff', fg: '#1b2a44', size: 130 }); L.position.set(-0.6, 2.2, 0.6); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    Q.userData.setState(t < 2.0);
    pose(I, t, { neck: [0.15, -0.3, 0] }); I.setMouth(talk(t, 0.5)); I.root.updateMatrixWorld(true);
    const hp = V(-0.55, 1.15, 1.05); ikArm(I, 'l', hp, V(-1, -1, 0.5), V(0, 1, 0)); cb.position.copy(hp).add(V(0.02, 0.06, 0.04)); cb.rotation.set(-0.6, -0.5, 0);
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.3, 0.7))));
    place(c, [0.9, 1.6, 4.0], [-0.8, 1.35, 0.3]);
    return { dof: { focus: 3.8, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotD2({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const d = docSheet('SHARTNOMA'); d.position.set(0, 1.25, 0); scene.add(d);
  const x = bigX(0.7); x.position.set(0, 1.25, 0.06); scene.add(x);
  const L = label("62 TASIDA YO'Q", { w: 1.0, h: 0.22, bg: '#d92f2f', fg: '#fff', size: 120 }); L.position.set(0, 1.85, 0); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    d.rotation.set(0, Math.sin(t * 0.8) * 0.15, 0); x.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.6, 0.85)) * (1 + 0.3 * Math.exp(-(t - 0.85) * 6))));
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.1, 0.45))));
    place(c, [0, 1.45, lerp(2.9, 2.6, easeInOut(range(t, 0, 3)))], [0, 1.45, 0]);
    return { dof: { focus: 2.7, aperture: 0.002, maxblur: 0.006 } };
  } };
}
function shotE({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const P = podium(); P.position.set(-0.6, 0, 0); scene.add(P);
  const G = gavel(); scene.add(G);
  const I = inspector(); I.root.position.set(-0.6, 0, -0.45); scene.add(I.root);
  const plot = box(1.2, 0.04, 1.0, std(0x6fbf5a, { roughness: 0.9 }), [0.9, 0.02, 0.2]); scene.add(plot);
  const Q = charger(); Q.position.set(0.9, 0, 0.1); scene.add(Q);
  const L = label("JOY UCHUN PUL", { w: 1.0, h: 0.22, bg: '#1b2a44', fg: '#ffd43a', size: 110 }); L.position.set(0.3, 2.0, 0.4); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(I, t, { neck: [0.1, 0, 0] }); I.setMouth(talk(t, 0.4));
    const hit = (t % 1.6) / 1.6; const a = hit < 0.25 ? -1.2 * (hit / 0.25) : -1.2 + 1.2 * easeOut((hit - 0.25) / 0.15);
    G.position.set(-0.45, 1.02, 0.05); G.rotation.set(0, 0, Math.min(0, a) - 0.1);
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 2.8, 3.2))));
    Q.visible = t > 2.4; Q.scale.setScalar(Math.max(0.01, easeOut(range(t, 2.4, 2.8))));
    const k = easeInOut(range(t, 0, 6));
    place(c, [lerp(-0.2, 0.3, k), 1.7, 4.4], [0.1, 1.15, 0]);
    return { dof: { focus: 4.4, aperture: 0.001, maxblur: 0.004 } };
  } };
}
function shotF1({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  const Bz = biz(); Bz.root.position.set(-0.6, 0, 0.3); Bz.root.rotation.y = 0.7; scene.add(Bz.root);
  const I = inspector(); I.root.position.set(0.6, 0, 0.3); I.root.rotation.y = -0.7; scene.add(I.root);
  const d = docSheet('IJARA'); scene.add(d);
  const L = label("QOIDASI YO'Q!", { w: 1.0, h: 0.22, bg: '#ffffff', fg: '#d92f2f', size: 120 }); L.position.set(0, 2.25, 0.2); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(Bz, t, { rSh: [-1.2, 0.4, -0.2], rEl: [-0.4, 0, 0], neck: [0, 0.2, 0] }); Bz.setMouth(talk(t, 0.8));
    pose(I, t, { lSh: [-0.25, 0, 0.55], rSh: [-0.25, 0, -0.55], lEl: [-1.5, 0.3, 0], rEl: [-1.5, -0.3, 0] }, 1); I.setMouth(0.1);
    Bz.root.updateMatrixWorld(true); const hp = V(-0.22, 1.3, 0.62); ikArm(Bz, 'r', hp, V(1, -1, 0.5), V(0, 1, 0)); d.position.copy(hp).add(V(0.05, 0.12, 0.03)); d.scale.setScalar(0.55); d.rotation.set(0, 0.3, 0);
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 1.0, 1.4))));
    place(c, [0, 1.6, lerp(4.0, 3.7, easeInOut(range(t, 0, 4)))], [0, 1.4, 0.2]);
    return { dof: { focus: 3.6, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotF2({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const S = scales(); S.position.set(0, 0.6, 0); scene.add(S);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.35, 0.6, 32), std(0xf2f2f2)); ped.position.y = 0.3; ped.castShadow = ped.receiveShadow = true; scene.add(ped);
  const Q = charger(); Q.scale.setScalar(0.22); scene.add(Q); const dd = docSheet('QONUN'); dd.scale.setScalar(0.4); scene.add(dd);
  const L = label('QONUNGA ZIDMI?', { w: 1.0, h: 0.22, bg: '#1b2a44', fg: '#ffd43a', size: 110 }); L.position.set(0, 2.05, 0); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    const a = Math.sin(t * 1.6) * 0.18; S.userData.beam.rotation.z = a;
    const lp = V(-0.48 * Math.cos(a), 1.5 - 0.32 - 0.48 * Math.sin(a), 0), rp = V(0.48 * Math.cos(a), 1.5 - 0.32 + 0.48 * Math.sin(a), 0);
    Q.position.copy(lp).add(V(0, 0.03, 0)); dd.position.copy(rp).add(V(0, 0.15, 0));
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.3, 0.7))));
    place(c, [0, 1.6, lerp(3.2, 2.9, easeInOut(range(t, 0, 4)))], [0, 1.45, 0]);
    return { dof: { focus: 3.0, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.5 };
  } };
}
function shotG({ makeStage }) {
  const { scene } = yard(makeStage);
  const O = owner(); O.root.position.set(0.0, 0, 1.3); scene.add(O.root);
  const Ns = [[neighbor(0xc0392b), -1.0, 1.0, 0.6], [neighbor(0x8e44ad, 0x111111), 1.0, 1.0, -0.6], [inspector(), 1.6, 0.5, -0.9]];
  Ns.forEach(([h, x, z, r]) => { h.root.position.set(x, 0, z); h.root.rotation.y = r; scene.add(h.root); });
  const labs = [["QO'SHNILAR", 2.95], ['BOSHQARUV KOMPANIYASI', 2.66], ["ELEKTR TARMOG'I", 2.37]].map(([s, y]) => { const l = label(s, { w: 1.3, h: 0.22, bg: '#ffffff', fg: '#1b2a44', size: 68 }); l.position.set(0.3, y, 0.6); scene.add(l); return l; });
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { neck: [0, Math.sin(t * 0.9) * 0.5, 0] }); O.setMouth(talk(t, 0.3));
    Ns.forEach(([h], i) => { pose(h, t, i === 0 ? { lSh: [0, 0, 0.6], lEl: [-1.4, 0, 0] } : {}, i); h.setMouth(talk(t + i, 0.4)); });
    labs.forEach((l, i) => l.scale.setScalar(Math.max(0.01, easeOut(range(t, 1.0 + i * 0.9, 1.4 + i * 0.9)))));
    const k = easeInOut(range(t, 0, 6));
    place(c, [lerp(0.1, 0.4, k), 2.0, lerp(6.6, 6.2, k)], [0.3, 1.8, 0.6]);
    return { dof: { focus: 5.2, aperture: 0.0008, maxblur: 0.003 } };
  } };
}
function shotH1({ makeStage }) {
  const { scene, Q } = yard(makeStage);
  const Pl = pole(); Pl.position.set(-2.4, 0, -0.3); scene.add(Pl);
  const M = meterBox(); M.position.set(-1.85, 1.1, -0.05); scene.add(M);
  const line = cable([[-2.4, 3.0, -0.3], [-2.1, 2.2, -0.2], [-1.85, 1.36, -0.05]], 0x222222, 0.02); scene.add(line);
  const line2 = cable([[-1.85, 0.85, -0.05], [-1.6, 0.05, 0], [-1.25, 0.3, 0]], 0x222222, 0.02); scene.add(line2);
  const ck = check(0.5); ck.position.set(-1.2, 1.75, 0.5); scene.add(ck);
  const L = label("ALOHIDA\nHISOBLAGICH", { w: 1.0, h: 0.32, bg: '#22c55e', fg: '#fff', size: 92 }); L.position.set(-1.2, 2.3, 0.5); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    Q.userData.setState(true);
    ck.scale.setScalar(Math.max(0.01, easeOut(range(t, 1.2, 1.5)) * (1 + 0.25 * Math.exp(-(t - 1.5) * 6))));
    L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.3, 0.7))));
    place(c, [lerp(-0.9, -1.1, easeInOut(range(t, 0, 3))), 1.8, 4.6], [-1.3, 1.5, 0]);
    return { dof: { focus: 4.3, aperture: 0.001, maxblur: 0.004 }, bloom: 0.6 };
  } };
}
function shotH2({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const B = building(); B.position.set(0, 0, -0.6); scene.add(B);
  const C = car(0xd8452f); C.position.set(0.4, 0, 0.6); C.rotation.y = 0.2; scene.add(C);
  const cb = cable([[-0.4, 2.47, -1.35], [-0.5, 1.6, -1.2], [-0.45, 0.4, -0.5], [-0.3, 0.05, 0.3], [-0.45, 0.6, 0.95]], 0xff8a1c, 0.02); scene.add(cb);
  const sp = sparks(80, { speed: 1.8, life: 0.5, dir: V(0, 1, 1), size: 0.045, seed: 4 }); sp.position.set(-0.3, 0.08, 0.3); scene.add(sp);
  const x = bigX(0.55); x.position.set(-0.45, 2.05, 0.6); scene.add(x);
  const L = label('XAVFLI!', { w: 0.9, h: 0.26, bg: '#d92f2f', fg: '#fff', size: 150 }); L.position.set(0.45, 2.05, 0.6); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    sp.update((t % 1.3) - 0.2);
    x.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.6, 0.9)))); L.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.9, 1.2)) * (1 + 0.04 * Math.sin(t * 9))));
    const s = shake(t, 1.5);
    place(c, [0.2 + s[0], 1.7 + s[1], 4.6], [0.0, 1.35, 0]);
    return { dof: { focus: 5.0, aperture: 0.001, maxblur: 0.004 }, bloom: 0.8 };
  } };
}
function shotI({ makeStage }) {
  const { scene, Q } = yard(makeStage);
  const O = owner(); O.root.position.set(-0.55, 0, 1.0); O.root.rotation.y = 0.35; scene.add(O.root);
  const N = neighbor(0xc0392b); N.root.position.set(0.6, 0, 1.0); N.root.rotation.y = -0.35; scene.add(N.root);
  const q = label('SIZ NIMA\nQILARDINGIZ?', { w: 1.2, h: 0.4, bg: '#1b2a44', fg: '#ffd43a', size: 110 }); q.position.set(0, 2.2, 0.8); scene.add(q);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    Q.userData.setState(Math.sin(t * 3) > 0);
    pose(O, t, { ...SHRUG, neck: [0, 0.3, 0.1] }); O.setMouth(talk(t, 0.5));
    pose(N, t, { lSh: [-1.3, -0.3, 0.2], lEl: [-0.2, 0, 0], neck: [0, -0.3, 0] }, 1); N.setMouth(talk(t + 1, 0.5));
    q.scale.setScalar(Math.max(0.01, easeOut(range(t, 0.2, 0.6))));
    place(c, [0, 1.65, lerp(4.4, 4.0, easeInOut(range(t, 0, 7)))], [0, 1.55, 0.6]);
    return { dof: { focus: 3.4, aperture: 0.0012, maxblur: 0.004 } };
  } };
}

export const SHOTS = [
  { start: 0, end: 2.4, build: shotA1 },
  { start: 2.4, end: ST[1], build: shotA2 },
  { start: ST[1], end: ST[2], build: shotB },
  { start: ST[2], end: ST[3], build: shotC },
  { start: ST[3], end: ST[3] + 2.4, build: shotD1 },
  { start: ST[3] + 2.4, end: ST[4], build: shotD2 },
  { start: ST[4], end: ST[5], build: shotE },
  { start: ST[5], end: ST[5] + 4.2, build: shotF1 },
  { start: ST[5] + 4.2, end: ST[6], build: shotF2 },
  { start: ST[6], end: ST[7], build: shotG },
  { start: ST[7], end: ST[7] + 3.4, build: shotH1 },
  { start: ST[7] + 3.4, end: ST[8], build: shotH2 },
  { start: ST[8], end: DURATION + 1, build: shotI },
];
