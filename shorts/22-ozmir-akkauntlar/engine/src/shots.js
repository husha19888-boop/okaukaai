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

function phone(text = '', bg = '#1b2a44') {
  const g = new THREE.Group(); g.add(rbox(0.09, 0.18, 0.012, 0.012, std(0x111111, { roughness: 0.3 })));
  const t = canvasTex(180, 360); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.16), new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false }));
  scr.position.z = 0.0215; g.add(scr);
  g.userData.draw = (s, b = bg) => { const c = t.ctx; c.fillStyle = b; c.fillRect(0, 0, 180, 360); c.fillStyle = '#fff'; c.font = FONT(34); c.textAlign = 'center'; { const ls = s.split('\n'); ls.forEach((l, i) => c.fillText(l, 90, 195 - (ls.length - 1) * 23 + i * 46)); } t.tex.needsUpdate = true; };
  g.userData.draw(text); return shadow(g);
}
function bigPhone(lines, bg) { const p = phone(); p.scale.setScalar(6); p.userData.draw(lines, bg); return p; }
function tv() {
  const g = new THREE.Group(); g.add(box(1.1, 0.66, 0.05, std(0x111111, { roughness: 0.2 }), [0, 1.05, 0]));
  const t = canvasTex(512, 300); const c = t.ctx; const gr = c.createLinearGradient(0, 0, 512, 300); gr.addColorStop(0, '#2f6fd0'); gr.addColorStop(1, '#22c5a0'); c.fillStyle = gr; c.fillRect(0, 0, 512, 300); t.tex.needsUpdate = true;
  const s = new THREE.Mesh(new THREE.PlaneGeometry(1.02, 0.58), new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false })); s.position.set(0, 1.05, 0.03); g.add(s);
  g.add(box(0.08, 0.3, 0.08, std(0x222222), [0, 0.6, 0])); g.add(box(0.5, 0.04, 0.3, std(0x222222), [0, 0.45, 0]));
  g.add(box(1.4, 0.45, 0.45, std(0x8a5a36, { roughness: 0.6 }), [0, 0.225, 0]));
  return shadow(g);
}
function ac() { const g = new THREE.Group(); g.add(rbox(0.9, 0.3, 0.22, 0.06, std(0xf4f6f8, { roughness: 0.3 }))); g.add(box(0.7, 0.02, 0.02, std(0x9aa3ad), [0, -0.1, 0.11])); return shadow(g); }
function laptop(text) {
  const g = new THREE.Group(); g.add(box(0.5, 0.02, 0.34, std(0x9aa3ad, { metalness: 0.6, roughness: 0.3 })));
  const lid = new THREE.Group(); lid.position.set(0, 0.01, -0.17); lid.rotation.x = -0.25; g.add(lid);
  lid.add(box(0.5, 0.32, 0.015, std(0x9aa3ad, { metalness: 0.6, roughness: 0.3 }), [0, 0.16, 0]));
  const t = canvasTex(400, 256); const c = t.ctx; c.fillStyle = '#0f172a'; c.fillRect(0, 0, 400, 256); c.fillStyle = '#ffd43a'; c.font = FONT(52); c.textAlign = 'center'; c.fillText(text, 200, 120); c.fillStyle = '#5cf08c'; c.font = FONT(28); c.fillText('online', 200, 180); t.tex.needsUpdate = true;
  const s = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.29), new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false })); s.position.set(0, 0.16, 0.009); lid.add(s);
  return shadow(g);
}
function table() { const g = new THREE.Group(); g.add(box(1.3, 0.06, 0.7, std(0x6d4428, { roughness: 0.6 }), [0, 0.76, 0])); for (const x of [-0.6, 0.6]) for (const z of [-0.3, 0.3]) g.add(box(0.05, 0.76, 0.05, std(0x4a2e1a), [x, 0.38, z])); return shadow(g); }
function headset(h) { const m = std(0x111111); const band = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.01, 8, 24, Math.PI), m); band.position.set(0, 0.1, 0); h.j.head.add(band); for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 16), m); e.rotation.z = Math.PI / 2; e.position.set(s * 0.115, 0.08, 0); h.j.head.add(e); } h.j.head.add(box(0.008, 0.008, 0.1, m, [-0.1, 0.03, 0.07], [0, 0.4, 0])); }
function bankCard() { const t = canvasTex(342, 216); const c = t.ctx; const gr = c.createLinearGradient(0, 0, 342, 216); gr.addColorStop(0, '#1d5fbf'); gr.addColorStop(1, '#6c2fbf'); c.fillStyle = gr; c.fillRect(0, 0, 342, 216); c.fillStyle = '#f0b429'; c.fillRect(30, 70, 50, 38); c.fillStyle = '#fff'; c.font = FONT(26); c.fillText('8600 •••• •••• 1234', 30, 165); t.tex.needsUpdate = true; return new THREE.Mesh(new THREE.BoxGeometry(0.43, 0.27, 0.01), new THREE.MeshStandardMaterial({ map: t.tex, roughness: 0.3 })); }
function bill() { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.08), new THREE.MeshStandardMaterial({ color: 0x5fbf6a, side: THREE.DoubleSide, roughness: 0.7 })); m.castShadow = true; return m; }
function room(makeStage) {
  const scene = makeStage({ shadowSize: 4 });
  scene.add(box(6, 3, 0.1, std(0xefe6d8, { roughness: 0.9 }), [0, 1.5, -1.4]));
  const w = box(0.9, 0.7, 0.05, std(0x9cc8ee, { roughness: 0.15 }), [1.3, 1.6, -1.33]); scene.add(w);
  scene.add(box(6, 0.02, 4, std(0xc9a37a, { roughness: 0.8 }), [0, 0.01, 0.6]));
  return scene;
}
const PHONE_EAR = (h, side = 'r') => { h.root.updateMatrixWorld(true); const p = new THREE.Vector3(); h.j.head.getWorldPosition(p); return p; };
function holdPhone(h, ph, t) {
  const hp = PHONE_EAR(h); const s = new THREE.Vector3(-0.12, -0.02, 0.04).applyQuaternion(h.root.quaternion); const tgt = hp.clone().add(s);
  ikArm(h, 'r', tgt, V(-1, -1, -0.3), V(0, 1, 0)); ph.position.copy(tgt); ph.quaternion.copy(h.root.quaternion); ph.rotateY(-1.3);
}

// ---------------- shots ----------------
function scamDesk(makeStage) {
  const scene = room(makeStage);
  const Tb = table(); Tb.position.set(0, 0, 0.2); scene.add(Tb);
  const Lp = laptop('XARIDOR'); Lp.position.set(0.05, 0.8, 0.25); Lp.rotation.y = Math.PI; scene.add(Lp);
  const S = biz(); S.root.position.set(0, 0, -0.35); scene.add(S.root);
  return { scene, S, Lp };
}
function sofa() { const g = new THREE.Group(); const m = std(0x3d7a5c, { roughness: 0.85 }); g.add(box(1.6, 0.4, 0.75, m, [0, 0.3, 0])); g.add(box(1.6, 0.55, 0.18, m, [0, 0.72, -0.3])); for (const s of [-1, 1]) g.add(box(0.16, 0.6, 0.75, m, [s * 0.8, 0.4, 0])); return shadow(g); }
function sellerHome(makeStage) {
  const scene = room(makeStage);
  const So = sofa(); So.position.set(-0.75, 0, -0.75); scene.add(So);
  const O = owner(); O.root.position.set(0.45, 0, 0.6); O.root.rotation.y = -0.2; scene.add(O.root);
  const ph = phone('', '#1b2a44'); scene.add(ph);
  return { scene, O, ph, So };
}
const pop = (L, t, a) => L.scale.setScalar(Math.max(0.01, easeOut(range(t, a, a + 0.35))));
const teen = () => neighbor(0x6c2fbf, 0x1a1008);
function teenDesk(makeStage) {
  const scene = room(makeStage);
  const Tb = table(); Tb.position.set(0, 0, 0.2); scene.add(Tb);
  const Lp = laptop('ONLINE'); Lp.position.set(0.05, 0.8, 0.25); Lp.rotation.y = Math.PI; scene.add(Lp);
  const K = teen(); K.root.position.set(0, 0, -0.35); scene.add(K.root);
  return { scene, K, Lp };
}
function phoneWall(scene, txt, bg, rows = 4, cols = 6) { const P = []; for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) { const p = phone(); p.userData.draw(txt, bg); p.scale.setScalar(2.4); p.position.set(-1.25 + k * 0.5, 0.9 + r * 0.5, -r * 0.3); scene.add(p); P.push(p); } return P; }
function shotA({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 });
  const P = phoneWall(scene, 'BTC\nYUBORING\nx2', '#f0b429');
  const L = label('MASHHUR AKKAUNTLAR', { w: 1.2, h: 0.2, bg: '#1b2a44', fg: '#ffd43a', size: 70 }); L.position.set(0, 3.0, 0.3); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    P.forEach((p, i) => { p.visible = t > i * 0.08; p.rotation.z = Math.sin(t * 40 + i) * 0.06; });
    pop(L, t, 3.2);
    place(c, [0, 1.9, lerp(4.4, 3.9, easeInOut(range(t, 0, 7)))], [0, 1.85, 0]);
    return { dof: { focus: 4.0, aperture: 0.001, maxblur: 0.004 }, bloom: 0.8 };
  } };
}
function shotB({ makeStage }) {
  const { scene, K } = teenDesk(makeStage);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(K, t, { rSh: [0, 0, -2.6 - Math.sin(t * 8) * 0.25], rEl: [-0.3, 0, 0] }); K.setMouth(talk(t, 0.6));
    place(c, [0.3, 1.7, lerp(3.6, 3.2, easeInOut(range(t, 0, 3)))], [0, 1.4, 0]);
    return { dof: { focus: 3.2, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotC({ makeStage }) {
  const { scene, K } = teenDesk(makeStage);
  const L = label('17 YOSH', { w: 0.8, h: 0.26, bg: '#d92f2f', fg: '#fff', size: 150 }); L.position.set(0, 2.3, 0.3); scene.add(L);
  const L2 = label('XAKERLAR GURUHI EMAS', { w: 1.15, h: 0.18, bg: '#ffffff', fg: '#1b2a44', size: 64 }); L2.position.set(0, 2.05, 0.35); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(K, t, { lSh: [-0.9, 0, 0.2], rSh: [-0.9, 0, -0.2], lEl: [-1.0, 0, 0], rEl: [-1.0, 0, 0], neck: [0.15, 0, 0] }); K.setMouth(0.05);
    pop(L2, t, 0.3); pop(L, t, 2.0);
    place(c, [lerp(-0.6, 0.5, easeInOut(range(t, 0, 4.4))), 1.75, 3.5], [0, 1.5, 0]);
    return { dof: { focus: 3.4, aperture: 0.0015, maxblur: 0.005 }, bloom: 0.5 };
  } };
}
function shotD({ makeStage }) {
  const { scene, K } = teenDesk(makeStage);
  const ph = phone('', '#1fc46a'); scene.add(ph);
  const L = label("MEN IT BO'LIMIDANMAN", { w: 1.15, h: 0.2, bg: '#1d5fbf', fg: '#fff', size: 68 }); L.position.set(0, 2.3, 0.3); scene.add(L);
  const L2 = label('KOD YO\'Q - FAQAT QO\'NG\'IROQ', { w: 1.15, h: 0.17, bg: '#ffffff', fg: '#d92f2f', size: 54 }); L2.position.set(0, 2.07, 0.35); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(K, t, { neck: [0.05, -0.2, 0] }); K.setMouth(talk(t, 0.7)); holdPhone(K, ph, t);
    pop(L2, t, 0.3); pop(L, t, 2.6);
    place(c, [0.2, 1.75, lerp(3.6, 3.3, easeInOut(range(t, 0, 6)))], [0, 1.55, 0]);
    return { dof: { focus: 3.3, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotE({ makeStage }) {
  const { scene, S } = scamDesk(makeStage); headset(S);
  const L = label('ISHONDI...', { w: 0.8, h: 0.22, bg: '#22c55e', fg: '#fff', size: 120 }); L.position.set(0, 2.3, 0.3); scene.add(L);
  const L2 = label('IJTIMOIY MUHANDISLIK', { w: 1.15, h: 0.18, bg: '#1b2a44', fg: '#ffd43a', size: 64 }); L2.position.set(0, 2.06, 0.35); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(S, t, { neck: [0.2 + Math.sin(t * 6) * 0.12, 0, 0], lSh: [-0.9, 0, 0.2], rSh: [-0.9, 0, -0.2], lEl: [-1.0, 0, 0], rEl: [-1.0, 0, 0] }); S.setMouth(talk(t, 0.4));
    pop(L, t, 0.3); pop(L2, t, 1.8);
    place(c, [lerp(0.5, -0.3, easeInOut(range(t, 0, 4.3))), 1.75, 3.5], [0, 1.5, 0]);
    return { dof: { focus: 3.4, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotF({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 });
  const P = phoneWall(scene, 'BTC\nx2', '#d92f2f');
  const L1 = label('130 AKKAUNT', { w: 1.0, h: 0.24, bg: '#ffffff', fg: '#1b2a44', size: 120 }); L1.position.set(0, 3.05, 0.3); scene.add(L1);
  const L2 = label('45 SOXTA POST', { w: 1.0, h: 0.22, bg: '#d92f2f', fg: '#fff', size: 110 }); L2.position.set(0, 2.78, 0.35); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    P.forEach((p, i) => { p.rotation.z = Math.sin(t * 30 + i) * 0.05; });
    pop(L1, t, 0.3); pop(L2, t, 2.4);
    place(c, [0, 1.95, lerp(4.4, 4.0, easeInOut(range(t, 0, 5)))], [0, 1.95, 0]);
    return { dof: { focus: 4.0, aperture: 0.001, maxblur: 0.004 }, bloom: 0.7 };
  } };
}
function shotG({ makeStage }) {
  const { scene, K } = teenDesk(makeStage);
  const coins = []; for (let i = 0; i < 20; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.012, 24), std(0xf0b429, { metalness: 0.8, roughness: 0.25 })); m.castShadow = true; scene.add(m); coins.push(m); }
  const L = label('$117 000', { w: 0.9, h: 0.26, bg: '#f0b429', fg: '#1b2a44', size: 140 }); L.position.set(0, 2.3, 0.3); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(K, t, HANDS_UP(t)); K.setMouth(0.6);
    coins.forEach((m, i) => { const k = ((t * 0.6 + i / 20) % 1); m.position.set(Math.sin(i * 2.3) * 0.8, 2.6 - k * 1.8, 0.4 + Math.cos(i) * 0.3); m.rotation.set(t * 3 + i, 0, t + i); });
    pop(L, t, 0.4);
    place(c, [0, 1.75, 3.6], [0, 1.55, 0]);
    return { dof: { focus: 3.4, aperture: 0.001, maxblur: 0.004 }, bloom: 0.7 };
  } };
}
function shotH({ makeStage }) {
  const { scene, K } = teenDesk(makeStage);
  const Pol = inspector(); Pol.root.position.set(0.7, 0, 0.55); Pol.root.rotation.y = -0.8; scene.add(Pol.root);
  const L1 = label("QO'LGA OLINDI", { w: 1.0, h: 0.22, bg: '#1d5fbf', fg: '#fff', size: 110 }); L1.position.set(0, 2.55, 0.3); scene.add(L1);
  const L2 = label('3 YIL QAMOQ', { w: 0.9, h: 0.22, bg: '#d92f2f', fg: '#fff', size: 115 }); L2.position.set(0, 2.3, 0.3); scene.add(L2);
  const red = new THREE.PointLight(0xff2020, 0, 6), blue = new THREE.PointLight(0x2040ff, 0, 6); red.position.set(-1.5, 2.2, 1.5); blue.position.set(1.5, 2.2, 1.5); scene.add(red, blue);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(K, t, HANDS_UP(t)); K.setMouth(0.6);
    pose(Pol, t, { lSh: [-1.3, -0.3, 0.2], lEl: [-0.2, 0, 0] }, 1); Pol.setMouth(talk(t, 0.4));
    const ph = Math.sin(t * 12) > 0; red.intensity = ph ? 6 : 0; blue.intensity = ph ? 0 : 6;
    pop(L1, t, 0.3); pop(L2, t, 2.6);
    place(c, [0.35, 1.85, lerp(4.2, 3.9, easeInOut(range(t, 0, 6)))], [0.3, 1.65, 0]);
    return { dof: { focus: 3.6, aperture: 0.001, maxblur: 0.004 } };
  } };
}
function shotI({ makeStage }) {
  const { scene, O, ph } = sellerHome(makeStage); ph.visible = false;
  const N = neighbor(0xc0392b); N.root.position.set(-0.6, 0, 0.6); N.root.rotation.y = 0.35; scene.add(N.root); O.root.position.set(0.55, 0, 0.6); O.root.rotation.y = -0.35;
  const q1 = label("PAROLNI AYTMANG!", { w: 1.0, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 84 }); q1.position.set(0, 2.4, 0.5); scene.add(q1);
  const q = label('SIZ NIMA\nQILARDINGIZ?', { w: 1.1, h: 0.36, bg: '#1b2a44', fg: '#ffd43a', size: 105 }); q.position.set(0, 2.05, 0.5); scene.add(q);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { ...SHRUG, neck: [0, 0.3, 0.1] }); O.setMouth(talk(t, 0.5));
    pose(N, t, { lSh: [-1.3, -0.3, 0.2], lEl: [-0.2, 0, 0], neck: [0, -0.3, 0] }, 1); N.setMouth(talk(t + 1, 0.5));
    pop(q1, t, 0.2); pop(q, t, 3.0);
    place(c, [0, 1.7, lerp(3.9, 3.6, easeInOut(range(t, 0, 8)))], [0, 1.6, 0.5]);
    return { dof: { focus: 3.1, aperture: 0.0012, maxblur: 0.004 } };
  } };
}

export const SHOTS = [
  { start: 0, end: ST[1], build: shotA },
  { start: ST[1], end: ST[2], build: shotB },
  { start: ST[2], end: ST[3], build: shotC },
  { start: ST[3], end: ST[4], build: shotD },
  { start: ST[4], end: ST[5], build: shotE },
  { start: ST[5], end: ST[6], build: shotF },
  { start: ST[6], end: ST[7], build: shotG },
  { start: ST[7], end: ST[8], build: shotH },
  { start: ST[8], end: DURATION + 1, build: shotI },
];
