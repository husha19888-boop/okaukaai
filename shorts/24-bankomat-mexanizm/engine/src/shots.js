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
function atm(screenTxt = 'XUSH\nKELIBSIZ') {
  const g = new THREE.Group(); const body = std(0x2b5fa8, { roughness: 0.4, metalness: 0.3 });
  g.add(box(0.9, 1.9, 0.6, body, [0, 0.95, 0]));
  g.add(box(0.8, 0.12, 0.5, std(0x1b2a44), [0, 1.95, 0.05]));
  const t = canvasTex(320, 240); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.36), new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false })); scr.position.set(0, 1.5, 0.305); g.add(scr);
  g.userData.draw = (s, b = '#0f3a6e') => { const c = t.ctx; c.fillStyle = b; c.fillRect(0, 0, 320, 240); c.fillStyle = '#fff'; c.font = FONT(44); c.textAlign = 'center'; const ls = s.split('\n'); ls.forEach((l, i) => c.fillText(l, 160, 135 - (ls.length - 1) * 26 + i * 52)); t.tex.needsUpdate = true; };
  g.userData.draw(screenTxt);
  g.add(box(0.7, 0.05, 0.25, std(0x1b2a44), [0, 1.22, 0.38], [0.5, 0, 0]));
  for (let r = 0; r < 4; r++) for (let k = 0; k < 3; k++) g.add(box(0.07, 0.015, 0.06, std(0xdfe4ea), [-0.1 + k * 0.1, 1.24 + r * -0.03, 0.34 + r * 0.055], [0.5, 0, 0]));
  g.add(box(0.14, 0.02, 0.03, std(0x111111), [0.27, 1.3, 0.31]));
  g.add(box(0.36, 0.04, 0.03, std(0x111111), [0, 1.05, 0.31]));
  return shadow(g);
}
function safeCut() {
  const g = new THREE.Group();
  g.add(box(1.6, 0.06, 0.8, std(0x555b66, { metalness: 0.6, roughness: 0.4 }), [0, 0.03, 0]));
  g.add(box(1.6, 1.3, 0.06, std(0x555b66, { metalness: 0.6, roughness: 0.4 }), [0, 0.65, -0.4]));
  const cols = [0x5fbf6a, 0x4aa3df, 0xe8a33a, 0xb56ad6]; const cas = [];
  cols.forEach((c, i) => { const k = box(0.32, 0.36, 0.55, std(0x2a2f38, { roughness: 0.5 }), [-0.55 + i * 0.37, 0.24, 0]); g.add(k); const top = box(0.28, 0.2, 0.5, std(c, { roughness: 0.7 }), [-0.55 + i * 0.37, 0.43, 0]); g.add(top); cas.push(top); });
  const rol = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.5, 20), std(0x222222, { roughness: 0.6 })); r.rotation.x = Math.PI / 2; r.position.set(-0.55 + i * 0.37, 0.62, 0); g.add(r); rol.push(r); }
  g.add(box(1.6, 0.03, 0.3, std(0x9aa3ad, { metalness: 0.5 }), [0, 0.82, 0]));
  g.userData = { cas, rol };
  return shadow(g);
}
function billM(color = 0x5fbf6a) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.008, 0.15), new THREE.MeshStandardMaterial({ color, roughness: 0.7 })); m.castShadow = true; return m; }
function bank() { const g = new THREE.Group(); g.add(box(1.2, 0.9, 0.8, std(0xf3efe6), [0, 0.45, 0])); for (let i = 0; i < 5; i++) g.add(box(0.1, 0.7, 0.1, std(0xffffff), [-0.48 + i * 0.24, 0.45, 0.42])); g.add(new THREE.Mesh(new THREE.ConeGeometry(0.8, 0.35, 4), std(0xc9a46a))).position.set(0, 1.07, 0); g.children[g.children.length - 1].rotation.y = Math.PI / 4; return shadow(g); }
function atmScene(makeStage, txt) { const scene = room(makeStage); const A = atm(txt); A.position.set(-0.35, 0, -0.6); scene.add(A); const O = owner(); O.root.position.set(0.45, 0, 0.35); O.root.rotation.y = -0.6; scene.add(O.root); return { scene, A, O }; }
// ---- detailed mechanism (front plane z=0, ATM local coords) ----
const PATH = [[-0.2, 0.58], [-0.3, 0.72], [-0.3, 1.12], [-0.05, 1.28], [0.14, 1.28]];
const DIVERT = [[-0.3, 1.12], [-0.33, 1.36], [-0.3, 1.5]];
function segAt(pts, u) { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; } let s = Math.min(Math.max(u, 0), 1) * tot; for (let i = 0; i < L.length; i++) { if (s <= L[i] || i === L.length - 1) { const k = L[i] ? s / L[i] : 0; const a = pts[i], b = pts[i + 1]; return { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), ang: Math.atan2(b[1] - a[1], b[0] - a[0]) }; } s -= L[i]; } }
function mbill(c = 0x5fbf6a) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.008, 0.12), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, emissive: c, emissiveIntensity: 0.15 })); m.castShadow = true; return m; }
function roller(r = 0.035, len = 0.16, c = 0x1d1f24) { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 24), std(c, { roughness: 0.5 })); m.rotation.x = Math.PI / 2; g.add(m); const s = new THREE.Mesh(new THREE.BoxGeometry(r * 1.9, 0.008, len + 0.004), std(0xf0b429, { metalness: 0.6 })); g.add(s); return g; }
function mech() {
  const g = new THREE.Group(); const ud = { rollers: [], bills: [] };
  const steel = std(0x8d96a3, { metalness: 0.7, roughness: 0.35 });
  g.add(box(0.82, 0.62, 0.22, std(0x3a3f48, { metalness: 0.5, roughness: 0.5, transparent: true, opacity: 0.55 }), [0, 0.33, 0]));
  [[-0.2, 0x5fbf6a], [0.2, 0x4aa3df]].forEach(([x, c]) => { g.add(box(0.34, 0.4, 0.18, std(0x20242b), [x, 0.33, 0])); for (let i = 0; i < 10; i++) g.add(box(0.3, 0.008, 0.13, std(c, { roughness: 0.7 }), [x, 0.32 + i * 0.018, 0])); });
  const pick = roller(0.045); pick.position.set(-0.2, 0.6, 0); g.add(pick); ud.rollers.push([pick, 1]); ud.pick = pick;
  const ctr = roller(0.028, 0.16, 0xd92f2f); ctr.position.set(-0.29, 0.66, 0); g.add(ctr); ud.rollers.push([ctr, -1]); ud.ctr = ctr;
  for (let i = 1; i < PATH.length; i++) { const a = PATH[i - 1], b = PATH[i]; const len = Math.hypot(b[0] - a[0], b[1] - a[1]); const belt = box(len, 0.006, 0.05, std(0x111111), [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -0.035], [0, 0, Math.atan2(b[1] - a[1], b[0] - a[0])]); g.add(belt); const belt2 = belt.clone(); belt2.position.z = 0.035; g.add(belt2); }
  PATH.forEach(([x, y], i) => { if (i === 0) return; const r = roller(0.022, 0.13); r.position.set(x, y, 0); g.add(r); ud.rollers.push([r, i % 2 ? 1 : -1]); });
  const sens = new THREE.Group(); sens.add(box(0.05, 0.06, 0.16, std(0x1b2a44), [0.045, 0, 0])); sens.add(box(0.05, 0.06, 0.16, std(0x1b2a44), [-0.045, 0, 0]));
  const beam = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.006, 0.006), new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false })); sens.add(beam); sens.position.set(-0.3, 0.95, 0); g.add(sens); ud.beam = beam;
  const gate = box(0.1, 0.01, 0.14, std(0xf0b429, { metalness: 0.5 }), [0.05, 0, 0]); const gp = new THREE.Group(); gp.add(gate); gp.position.set(-0.3, 1.12, 0); g.add(gp); ud.gate = gp;
  const rej = box(0.16, 0.14, 0.16, std(0xd92f2f, { roughness: 0.6 }), [-0.3, 1.56, 0]); g.add(rej);
  const wheel = new THREE.Group(); wheel.add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.12, 24), steel)).rotation.x = Math.PI / 2; for (let i = 0; i < 6; i++) { const f = box(0.05, 0.006, 0.12, steel, [Math.cos(i) * 0.07, Math.sin(i) * 0.07, 0], [0, 0, i + 0.9]); wheel.add(f); } wheel.position.set(0.2, 1.28, 0); g.add(wheel); ud.wheel = wheel;
  const stack = new THREE.Group(); stack.position.set(0.2, 1.17, 0); g.add(stack); ud.stack = stack; for (let i = 0; i < 8; i++) { const b = mbill(); b.position.y = i * 0.01; b.visible = false; stack.add(b); }
  const sh = box(0.2, 0.05, 0.01, steel, [0.2, 1.05, 0.29]); g.add(sh); ud.shutter = sh;
  for (let i = 0; i < 5; i++) { const b = mbill(); g.add(b); ud.bills.push(b); }
  ud.d1 = mbill(0x5fbf6a); ud.d2 = mbill(0x4fb35a); g.add(ud.d1, ud.d2); ud.d1.visible = ud.d2.visible = false;
  g.userData = ud;
  g.userData.spin = (t, sp = 1) => ud.rollers.forEach(([r, d]) => { r.rotation.z = -t * 9 * sp * d; });
  g.userData.flow = (t, sp = 1, n = 5) => ud.bills.forEach((b, i) => { const u = ((t * 0.45 * sp + i / n) % 1); const p = segAt(PATH, u); b.position.set(p.x, p.y + 0.006, 0); b.rotation.set(0, 0, p.ang); b.visible = i < n; });
  return shadow(g);
}
function shellAtm() {
  const g = new THREE.Group(); const mat = std(0x2b5fa8, { roughness: 0.4, metalness: 0.3, transparent: true, opacity: 1 });
  const front = box(0.9, 1.9, 0.04, mat, [0, 0.95, 0.3]); g.add(front); g.add(box(0.9, 1.9, 0.04, mat, [0, 0.95, -0.3])); g.add(box(0.04, 1.9, 0.6, mat, [-0.45, 0.95, 0])); g.add(box(0.04, 1.9, 0.6, mat, [0.45, 0.95, 0])); g.add(box(0.9, 0.12, 0.6, std(0x1b2a44), [0, 1.96, 0]));
  const t = canvasTex(320, 240); const c = t.ctx; c.fillStyle = '#0f3a6e'; c.fillRect(0, 0, 320, 240); c.fillStyle = '#fff'; c.font = FONT(44); c.textAlign = 'center'; c.fillText('PUL', 160, 105); c.fillText("QO'YING", 160, 160); t.tex.needsUpdate = true;
  const scrM = new THREE.MeshBasicMaterial({ map: t.tex, toneMapped: false, transparent: true }); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.36), scrM); scr.position.set(0, 1.55, 0.325); g.add(scr);
  g.userData.fade = (o) => { mat.opacity = o; scrM.opacity = Math.max(o, 0.0); front.visible = o > 0.02; };
  return shadow(g);
}
function shotA({ makeStage }) {
  const scene = room(makeStage);
  const M = mech(); M.position.set(0, 0, -0.6); scene.add(M);
  const Sh = shellAtm(); Sh.position.set(0, 0, -0.6); scene.add(Sh);
  const L = label("QAYTARIB OLSA BO'LADIMI?", { w: 1.15, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 70 }); L.position.set(0, 2.25, -0.2); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    M.userData.spin(t, 1.3); M.userData.flow(t, 1.3);
    const f = easeInOut(range(t, 1.4, 3.2)); Sh.userData.fade(1 - f * 0.92);
    pop(L, t, 0.3);
    const k = easeInOut(range(t, 0.2, 5.0)), s = shake(t, 0.2);
    place(c, [lerp(0.6, 0.2, k) + s[0], lerp(1.6, 1.2, k) + s[1], lerp(3.6, 1.0, k)], [0, lerp(1.35, 1.0, k), -0.6]);
    return { dof: { focus: lerp(3.5, 1.6, k), aperture: 0.0015, maxblur: 0.006 }, bloom: 0.7 };
  } };
}
function shotB({ makeStage }) {
  const { scene, A, O } = atmScene(makeStage); O.root.rotation.y = -0.2;
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { rSh: [0, 0, -2.6 - Math.sin(t * 8) * 0.25], rEl: [-0.3, 0, 0] }); O.setMouth(talk(t, 0.6));
    place(c, [0.4, 1.6, lerp(3.4, 3.0, easeInOut(range(t, 0, 3)))], [0.3, 1.4, 0.2]);
    return { dof: { focus: 2.8, aperture: 0.0015, maxblur: 0.005 } };
  } };
}
function shotC({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const R = []; for (let i = 0; i < 7; i++) for (const y of [1.205, 1.275]) { const r = roller(0.03, 0.3); r.position.set(-0.9 + i * 0.3, y, 0); scene.add(r); R.push([r, y > 1.24 ? 1 : -1]); }
  const rays = [[-0.5, 0x9b5cff, 'UV'], [-0.15, 0xff4d4d, 'IR'], [0.2, 0x3da5ff, 'MAGNIT']].map(([x, col, nm]) => { const r = new THREE.Mesh(new THREE.PlaneGeometry(0.04, 0.5), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.5, toneMapped: false })); r.position.set(x + 0.15, 1.5, 0.02); scene.add(r); scene.add(box(0.16, 0.07, 0.3, std(0x1b2a44), [x + 0.15, 1.77, 0])); const L = label(nm, { w: 0.3, h: 0.12, bg: '#' + col.toString(16).padStart(6, '0'), fg: '#fff', size: 80 }); L.position.set(x + 0.15, 1.92, 0.05); scene.add(L); return { r, L, x: x + 0.15 }; });
  const b = mbill(); b.scale.set(1.8, 1, 1.8); scene.add(b);
  const L = label('SKANER', { w: 0.7, h: 0.18, bg: '#1b2a44', fg: '#ffd43a', size: 100 }); L.position.set(0, 2.15, 0.05); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    R.forEach(([r, d]) => r.rotation.z = -t * 8 * d);
    const u = range(t, 0.2, 5.8); b.position.set(lerp(-1.0, 1.0, u), 1.24, 0);
    rays.forEach(({ r, L, x }, i) => { r.material.opacity = Math.abs(b.position.x - x) < 0.18 ? 1 : 0.3; pop(L, t, 0.8 + i * 1.0); });
    pop(L, t, 0.2);
    place(c, [lerp(-0.25, 0.25, u), 1.6, 2.4], [lerp(-0.1, 0.15, u), 1.5, 0]);
    return { dof: { focus: 2.5, aperture: 0.002, maxblur: 0.006 }, bloom: 1.0 };
  } };
}
function shotD({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  const A = atm("500 000\nSO'M\nTASDIQ?"); A.position.set(0, 0, 0); scene.add(A);
  const K = check(0.25); K.position.set(0.3, 1.55, 0.4); scene.add(K);
  const L = label('TEKSHIRING!', { w: 0.8, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 100 }); L.position.set(0, 2.15, 0.3); scene.add(L);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    K.scale.setScalar(Math.max(0.01, easeOut(range(t, 3.0, 3.3))));
    if (t > 3.2) A.userData.draw("QABUL\nQILINDI", '#1b7a3e');
    pop(L, t, 0.8);
    const k = easeInOut(range(t, 0, 5.8));
    place(c, [lerp(0.15, 0, k), lerp(1.6, 1.65, k), lerp(2.2, 2.6, k)], [0, 1.55, 0]);
    return { dof: { focus: 1.5, aperture: 0.002, maxblur: 0.006 }, bloom: 0.6 };
  } };
}
function mechScene(makeStage) { const scene = makeStage({ shadowSize: 3 }); const M = mech(); scene.add(M); const bg = box(1.2, 1.9, 0.02, std(0xe9edf2, { roughness: 0.9 }), [0, 0.95, -0.2]); scene.add(bg); return { scene, M }; }
function shotE({ makeStage }) {
  const { scene, M } = mechScene(makeStage); const ud = M.userData;
  const top = mbill(), sec = mbill(0x4fb35a); scene.add(top, sec);
  const L1 = label('PICK-ROLIK', { w: 0.5, h: 0.1, bg: '#1b2a44', fg: '#ffd43a', size: 70 }); L1.position.set(-0.2, 0.92, 0.1); scene.add(L1);
  const L2 = label('QARSHI ROLIK', { w: 0.55, h: 0.1, bg: '#d92f2f', fg: '#fff', size: 66 }); L2.position.set(-0.2, 0.8, 0.1); scene.add(L2);
  const L3 = label('BITTADAN!', { w: 0.45, h: 0.11, bg: '#22c55e', fg: '#fff', size: 80 }); L3.position.set(-0.2, 1.04, 0.1); scene.add(L3);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    ud.spin(t, 0.7); ud.bills.forEach(b => b.visible = false);
    const u = ((t * 0.35) % 1); const p = segAt(PATH.slice(0, 3), u * 0.9); top.position.set(p.x, p.y + 0.006, 0); top.rotation.set(0, 0, p.ang);
    const w = Math.min(u * 3, 1) * 0.04; sec.position.set(-0.2 - w * 0.5, 0.515 + 0.01, 0); sec.rotation.set(0, 0, 0.5 * Math.min(u * 3, 1));
    pop(L1, t, 0.5); pop(L2, t, 2.5); pop(L3, t, 4.2);
    place(c, [lerp(0.15, 0.0, easeInOut(range(t, 0, 6))), 0.85, lerp(1.7, 1.45, easeInOut(range(t, 0, 6)))], [-0.2, 0.8, 0]);
    return { dof: { focus: 1.5, aperture: 0.003, maxblur: 0.008 }, bloom: 0.5 };
  } };
}
function shotF({ makeStage }) {
  const { scene, M } = mechScene(makeStage); const ud = M.userData;
  const L = label('QALINLIK DATCHIGI', { w: 0.7, h: 0.1, bg: '#1b2a44', fg: '#fff', size: 66 }); L.position.set(-0.15, 1.42, 0.12); scene.add(L);
  const L2 = label('2 TA = ALOHIDA QUTI', { w: 0.75, h: 0.1, bg: '#d92f2f', fg: '#fff', size: 62 }); L2.position.set(-0.15, 1.3, 0.12); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    const slow = t > 3.2 && t < 5.6 ? 0.25 : 1; const tt = t < 3.2 ? t : t < 5.6 ? 3.2 + (t - 3.2) * 0.25 : 3.8 + (t - 5.6);
    ud.spin(tt, 1); ud.flow(tt, 1, t < 3.0 ? 5 : 0);
    const u = range(tt, 3.0, 3.9), v = range(tt, 3.9, 4.6);
    for (const [b, o] of [[ud.d1, 0], [ud.d2, 0.011]]) { b.visible = tt > 3.0; const p = u < 1 ? segAt(PATH.slice(0, 3), 0.35 + u * 0.65) : segAt(DIVERT, v); b.position.set(p.x + o * 0.3, p.y + o, 0); b.rotation.set(0, 0, p.ang); }
    const alarm = tt > 3.4 && tt < 4.2; ud.beam.material.color.setHex(alarm ? 0xffd000 : 0xff3030); ud.beam.scale.set(1, alarm ? 3 : 1, alarm ? 3 : 1);
    ud.gate.rotation.z = lerp(0, 1.2, easeInOut(range(tt, 3.6, 3.9))) * (1 - range(tt, 4.6, 4.9));
    pop(L, t, 0.4); pop(L2, t, 4.0);
    place(c, [lerp(0.2, 0.05, easeInOut(range(t, 0, 7.6))), 1.15, lerp(2.0, 1.7, easeInOut(range(t, 0, 7.6)))], [-0.15, 1.15, 0]);
    return { dof: { focus: 1.8, aperture: 0.0025, maxblur: 0.007 }, bloom: 0.8 };
  } };
}
function shotG({ makeStage }) {
  const { scene, M } = mechScene(makeStage); const ud = M.userData;
  const L = label('TAXLOVCHI G\'ILDIRAK', { w: 0.75, h: 0.1, bg: '#1b2a44', fg: '#ffd43a', size: 62 }); L.position.set(0.1, 1.62, 0.12); scene.add(L);
  const L2 = label('OLMASANGIZ - QAYTADI', { w: 0.8, h: 0.1, bg: '#d92f2f', fg: '#fff', size: 60 }); L2.position.set(0.1, 1.5, 0.12); scene.add(L2);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    ud.spin(t, 1); ud.flow(t, 1, t < 3.5 ? 5 : 0); ud.wheel.rotation.z = -t * 6;
    const n = Math.min(8, Math.floor(t * 2.3)); ud.stack.children.forEach((b, i) => b.visible = i < n);
    const out = easeInOut(range(t, 3.6, 4.6)), back = easeInOut(range(t, 5.6, 6.6));
    ud.stack.position.set(0.2, 1.17 - out * 0.12 + back * 0.12, out * 0.33 - back * 0.33);
    ud.shutter.position.y = 1.05 + (out - back) * 0.06 + 0.0;
    pop(L, t, 0.4); pop(L2, t, 5.2);
    place(c, [lerp(0.5, 0.35, easeInOut(range(t, 0, 7.2))), 1.35, lerp(1.8, 1.55, easeInOut(range(t, 0, 7.2)))], [0.1, 1.25, 0.05]);
    return { dof: { focus: 1.6, aperture: 0.0025, maxblur: 0.007 }, bloom: 0.6 };
  } };
}
function shotH({ makeStage }) {
  const { scene, A, O } = atmScene(makeStage);
  const N = neighbor(0xc0392b); N.root.position.set(1.1, 0, 0.2); N.root.rotation.y = -0.8; scene.add(N.root);
  const L1 = label("O'ZI QAYTARMAYDI", { w: 1.0, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 86 }); L1.position.set(0.1, 2.5, 0.3); scene.add(L1);
  const L2 = label('XATO? FAQAT BANK ORQALI', { w: 1.15, h: 0.18, bg: '#1d5fbf', fg: '#fff', size: 64 }); L2.position.set(0.1, 2.27, 0.35); scene.add(L2);
  const L3 = label('KEYINGI MIJOZGA', { w: 0.95, h: 0.18, bg: '#1b2a44', fg: '#ffd43a', size: 80 }); L3.position.set(0.1, 2.05, 0.4); scene.add(L3);
  const bills = []; for (let i = 0; i < 5; i++) { const b = billM(); scene.add(b); bills.push(b); }
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { ...SHRUG, neck: [0, 0.3, 0.1] }); O.setMouth(talk(t, 0.5));
    pose(N, t, { lSh: [-1.0, 0.3, 0.2], lEl: [-0.4, 0, 0] }, 1); N.setMouth(t > 5.5 ? 0.6 : 0.1);
    bills.forEach((b, i) => { const k = easeOut(range(t, 5.4 + i * 0.12, 6.2 + i * 0.12)); b.position.set(-0.35 + k * 0.05, 1.05 - i * 0.004, -0.29 + k * 0.2); b.visible = t > 5.4 + i * 0.12; });
    pop(L1, t, 0.3); pop(L2, t, 2.4); pop(L3, t, 5.4);
    place(c, [0.3, 1.85, lerp(4.3, 4.0, easeInOut(range(t, 0, 8)))], [0.2, 1.6, 0]);
    return { dof: { focus: 4.0, aperture: 0.001, maxblur: 0.004 } };
  } };
}
function shotI({ makeStage }) {
  const { scene, A, O } = atmScene(makeStage, "SUMMANI\nTEKSHIRING");
  const N = neighbor(0xc0392b); N.root.position.set(-0.2, 0, 0.6); N.root.rotation.y = 0.5; scene.add(N.root); O.root.position.set(0.6, 0, 0.55); O.root.rotation.y = -0.4;
  const q1 = label("PUL QO'YGANMISIZ?", { w: 1.05, h: 0.2, bg: '#d92f2f', fg: '#fff', size: 80 }); q1.position.set(0.15, 2.45, 0.5); scene.add(q1);
  const q = label('FIKRINGIZNI\nYOZING!', { w: 1.0, h: 0.36, bg: '#1b2a44', fg: '#ffd43a', size: 100 }); q.position.set(0.15, 2.08, 0.5); scene.add(q);
  const c = cam(50);
  return { scene, camera: c, update(t) {
    pose(O, t, { ...SHRUG, neck: [0, 0.3, 0.1] }); O.setMouth(talk(t, 0.5));
    pose(N, t, { lSh: [-1.3, -0.3, 0.2], lEl: [-0.2, 0, 0], neck: [0, -0.3, 0] }, 1); N.setMouth(talk(t + 1, 0.5));
    pop(q1, t, 2.8); pop(q, t, 5.0);
    place(c, [0.15, 1.7, lerp(3.9, 3.6, easeInOut(range(t, 0, 9)))], [0.15, 1.6, 0.4]);
    return { dof: { focus: 3.2, aperture: 0.0012, maxblur: 0.004 } };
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
