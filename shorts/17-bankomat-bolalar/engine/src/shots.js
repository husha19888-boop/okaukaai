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

// ---------------- characters ----------------
const KS = 0.74; // kid scale
function kid(shirt, pants, hair = 0x2a1a10) {
  const h = makeHuman('vest_none', { shirt, pants, noBeard: true, shoes: 0xf2f2f2, hair });
  h.root.scale.setScalar(KS);
  h.j.head.scale.setScalar(1.28);
  return h;
}
function banker() {
  const h = makeHuman('vest_none', { shirt: 0xeef1f5, pants: 0x2b3240, shoes: 0x1a1a1a, hair: 0x6b6b6b });
  const tie = box(0.05, 0.3, 0.02, std(0xc0282d), [0, 0.12, 0.118]); h.j.chest.add(tie);
  const knot = box(0.06, 0.05, 0.03, std(0xc0282d), [0, 0.285, 0.112]); h.j.chest.add(knot);
  const jacket = std(0x2b3240, { roughness: 0.8 });
  for (const s of [1, -1]) { const l = box(0.12, 0.42, 0.03, jacket, [s * 0.11, 0.08, 0.108], [0, s * 0.25, 0]); h.j.chest.add(l); }
  return h;
}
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

// ---------------- ATM ----------------
function atm() {
  const g = new THREE.Group();
  const body = std(0x2f6fd0, { roughness: 0.35, metalness: 0.2 });
  const dark = std(0x1b2430, { roughness: 0.4 });
  const steel = materials().steelBright;
  const b = rbox(0.72, 1.7, 0.5, 0.06, body); b.position.y = 0.85; g.add(b);
  g.add(box(0.74, 0.18, 0.52, std(0xffffff, { roughness: 0.3 }), [0, 1.62, 0]));
  const logo = canvasTex(512, 128);
  { const c = logo.ctx; c.fillStyle = '#ffffff'; c.fillRect(0, 0, 512, 128); c.fillStyle = '#2f6fd0'; c.font = FONT(78); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('BANKOMAT', 256, 68); logo.tex.needsUpdate = true; }
  const lp = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.165), new THREE.MeshBasicMaterial({ map: logo.tex, toneMapped: false })); lp.position.set(0, 1.62, 0.263); g.add(lp);
  // screen bezel + screen
  const bez = box(0.56, 0.44, 0.06, dark, [0, 1.25, 0.25], [-0.18, 0, 0]); g.add(bez);
  const scr = canvasTex(640, 480);
  const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.36), new THREE.MeshBasicMaterial({ map: scr.tex, toneMapped: false }));
  sm.position.set(0, 1.25, 0.285); sm.rotation.x = -0.18; g.add(sm);
  // keypad shelf
  const shelf = box(0.6, 0.05, 0.26, dark, [0, 0.93, 0.33], [0.25, 0, 0]); g.add(shelf);
  const keys = [];
  const kmat = steel;
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) {
    const k = box(0.06, 0.02, 0.045, kmat, [-0.09 + c * 0.075, 0.965 - r * 0.0, 0.27 + r * 0.055], [0.25, 0, 0]);
    k.position.y = 0.958 - r * 0.0135; g.add(k); keys.push(k);
  }
  for (let r = 0; r < 3; r++) g.add(box(0.07, 0.02, 0.045, std([0xd23b3b, 0xe8b923, 0x2fa84f][r], { roughness: 0.4 }), [0.19, 0.958 - r * 0.0135, 0.27 + r * 0.055], [0.25, 0, 0]));
  // card slot, cash slot, receipt slot
  g.add(box(0.16, 0.03, 0.03, dark, [0.18, 1.04, 0.265]));
  const cash = box(0.4, 0.06, 0.04, dark, [0, 0.72, 0.26]); g.add(cash);
  g.add(box(0.36, 0.012, 0.01, std(0x000000), [0, 0.72, 0.282]));
  g.add(box(0.14, 0.02, 0.03, dark, [0.2, 0.84, 0.265]));
  shadow(g);
  g.userData = { scr, sm, keys, receiptAt: V(0.2, 0.83, 0.29) };
  return g;
}
// screen states
function drawScreen(scr, mode, t = 0) {
  const c = scr.ctx, W = 640, H = 480;
  const bg = { welcome: '#0e3a78', pin: '#0e3a78', admin: '#7a0d12', ok: '#0d6a35', lock: '#1a1a1a', print: '#0d6a35' }[mode];
  c.fillStyle = bg; c.fillRect(0, 0, W, H);
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(255,255,255,0.18)'); g.addColorStop(1, 'rgba(0,0,0,0.25)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff';
  if (mode === 'welcome') { c.font = FONT(56); c.fillText('XUSH KELIBSIZ', W / 2, 190); c.font = FONT(34); c.fillText('Kartani kiriting', W / 2, 290); }
  if (mode === 'pin') {
    c.font = FONT(44); c.fillText('XIZMAT PAROLI', W / 2, 150);
    const n = Math.min(6, Math.floor(t));
    c.fillStyle = 'rgba(255,255,255,0.15)'; c.fillRect(110, 230, 420, 100); c.fillStyle = '#fff'; c.font = FONT(80);
    c.fillText('●'.repeat(n) + '○'.repeat(6 - n), W / 2, 285);
  }
  if (mode === 'admin') {
    const on = Math.floor(t * 4) % 2 === 0;
    c.fillStyle = on ? '#ffffff' : '#ffd23d'; c.font = FONT(70); c.fillText('ADMIN', W / 2, 160); c.fillText('MENYU', W / 2, 245);
    c.font = FONT(34); c.fillStyle = '#ffd9d9'; c.fillText('Kirish ruxsat etildi', W / 2, 340);
  }
  if (mode === 'ok' || mode === 'print') {
    c.font = FONT(120); c.fillText('✓', W / 2, 150);
    c.font = FONT(52); c.fillText(mode === 'ok' ? 'MAXFIY MENYU' : 'CHOP ETILMOQDA', W / 2, 290);
    c.font = FONT(30); c.fillText(mode === 'ok' ? 'Zavod paroli qabul qilindi' : 'Hisobot...', W / 2, 360);
  }
  if (mode === 'lock') { c.fillStyle = '#ffd23d'; c.font = FONT(54); c.fillText('PAROLNI', W / 2, 190); c.fillText('ALMASHTIRING', W / 2, 270); }
  // scanlines
  c.fillStyle = 'rgba(0,0,0,0.08)'; for (let y = 0; y < H; y += 4) c.fillRect(0, y, W, 1);
  scr.tex.needsUpdate = true;
}

// ---------------- other props ----------------
function paperTex(kind) {
  const p = canvasTex(256, kind === 'receipt' ? 1024 : 340);
  const c = p.ctx, W = p.cv.width, H = p.cv.height;
  c.fillStyle = '#fbfaf4'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#333'; c.textAlign = 'center';
  if (kind === 'manual') {
    c.fillStyle = '#2f6fd0'; c.fillRect(0, 0, W, 70); c.fillStyle = '#fff'; c.font = FONT(30); c.fillText("QO'LLANMA", W / 2, 46);
    c.fillStyle = '#999'; for (let i = 0; i < 9; i++) c.fillRect(24, 100 + i * 24, W - 48 - (i % 3) * 30, 8);
    c.strokeStyle = '#2f6fd0'; c.lineWidth = 4; c.strokeRect(70, 255, 116, 60);
  } else if (kind === 'receipt') {
    c.font = FONT(26); c.fillText('HISOBOT', W / 2, 50);
    c.fillStyle = '#888'; for (let i = 0; i < 34; i++) { c.fillRect(20, 90 + i * 27, 130 - (i * 37 % 60), 7); c.fillRect(170, 90 + i * 27, 60, 7); }
  } else {
    c.font = FONT(24); c.fillText('UZR XATI', W / 2, 46);
    c.strokeStyle = '#3a5a9a'; c.lineWidth = 3; for (let i = 0; i < 7; i++) { c.beginPath(); c.moveTo(24, 90 + i * 30); for (let x = 24; x < W - 24; x += 12) c.lineTo(x, 90 + i * 30 + Math.sin(x * 0.3 + i) * 3); c.stroke(); }
    c.strokeStyle = '#c0282d'; c.beginPath(); c.arc(190, 300, 24, 0, 7); c.stroke();
  }
  p.tex.needsUpdate = true;
  return p.tex;
}
function sheet(w, h, kind) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: paperTex(kind), roughness: 0.9, side: THREE.DoubleSide }));
  m.castShadow = true; return m;
}
function padlock() {
  const g = new THREE.Group();
  const gold = new THREE.MeshPhysicalMaterial({ color: 0xf0b429, metalness: 1, roughness: 0.25, clearcoat: 0.6 });
  const body = rbox(0.5, 0.42, 0.16, 0.06, gold); g.add(body);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.04, 24), std(0x2a1a05)); hole.position.set(0, -0.02, 0.095); g.add(hole);
  g.add(box(0.03, 0.08, 0.01, std(0x2a1a05), [0, -0.08, 0.093]));
  const sh = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.035, 16, 48, Math.PI), materials().steelBright);
  const shg = new THREE.Group(); shg.add(sh); sh.position.y = 0.21; g.add(shg);
  for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.12, 16), materials().steelBright); leg.position.set(s * 0.16, 0.15, 0); shg.add(leg); }
  shadow(g); g.userData.shackle = shg; return g;
}
function desk() {
  const g = new THREE.Group();
  g.add(box(1.3, 0.08, 0.6, std(0x8a5a36, { roughness: 0.6 }), [0, 0.78, 0]));
  g.add(box(1.26, 0.72, 0.04, std(0x6d4428, { roughness: 0.7 }), [0, 0.38, 0.27]));
  const sign = canvasTex(512, 128); { const c = sign.ctx; c.fillStyle = '#2f6fd0'; c.fillRect(0, 0, 512, 128); c.fillStyle = '#fff'; c.font = FONT(70); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('BANK', 256, 68); sign.tex.needsUpdate = true; }
  const s = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.15), new THREE.MeshBasicMaterial({ map: sign.tex, toneMapped: false })); s.position.set(0, 0.5, 0.295); g.add(s);
  return shadow(g);
}

// scene with ATM + two kids at standard places
function atmScene(makeStage) {
  const scene = makeStage({ shadowSize: 2.5 });
  const a = atm(); scene.add(a);
  const k1 = kid(0xf2b82c, 0x2a4f8a); k1.root.position.set(0.62, 0, 0.55); k1.root.rotation.y = -1.05; scene.add(k1.root);
  const k2 = kid(0xe0473c, 0x3a3a44, 0x111111); k2.root.position.set(0.95, 0, 0.95); k2.root.rotation.y = -0.85; scene.add(k2.root);
  return { scene, a, k1, k2 };
}
const keyPos = (a, i) => { a.updateMatrixWorld(true); return a.userData.keys[i].getWorldPosition(new THREE.Vector3()); };

// ============ shots ============
// A: hook — finger on keypad, screen flashes ADMIN
function shotA({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    pose(k1, t, { neck: [0.3, 0, 0] }); pose(k2, t, { neck: [0.25, 0.2, 0] }, 1);
    k1.setMouth(0.7); k2.setMouth(0.8);
    const key = keyPos(a, [4, 7, 1][Math.floor(t * 3) % 3]);
    const press = Math.abs(Math.sin(t * 9.4)) * 0.03;
    ikArm(k1, 'r', key.clone().add(V(0.0, 0.05 + press, 0.04)), V(1.2, 0.6, 0.8), V(-1, 0, 0), 0.3 * KS, 0.335 * KS);
    drawScreen(a.userData.scr, t < 0.7 ? 'pin' : 'admin', t < 0.7 ? t * 9 : t);
    const k = easeOut(range(t, 0, 2.2)); const s = shake(t, 1.5);
    place(c, [lerp(0.55, 0.38, k) + s[0], lerp(1.35, 1.3, k) + s[1], lerp(1.55, 1.15, k)], [0.05, 1.12, 0.2]);
    return { dof: { focus: 1.05, aperture: 0.004, maxblur: 0.008 }, bloom: 0.7 };
  } };
}
// B: high five, wide
function shotB({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, 'admin', t + 2);
    const j = Math.max(0, Math.sin(range(t, 0.2, 1.0) * Math.PI)) * 0.12;
    pose(k1, t, { ...HANDS_UP(t), neck: [-0.15, 0, 0], drop: 0 }); pose(k2, t, { ...HANDS_UP(t, 1), neck: [-0.1, 0, 0] }, 1);
    k1.root.position.y = j; k2.root.position.y = Math.max(0, Math.sin(range(t, 0.35, 1.15) * Math.PI)) * 0.12;
    k1.setMouth(0.9); k2.setMouth(0.9);
    const k = easeInOut(range(t, 0, 2.2));
    c.fov = 38; place(c, [lerp(0.2, 0.5, k), 1.1, lerp(3.6, 3.3, k)], [0.5, 1.0, 0.5]);
    return { dof: { focus: 2.6, aperture: 0.002, maxblur: 0.006 }, bloom: 0.5 };
  } };
}
// C: cash slot empty -> kids shrug
function shotC({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, 'admin', t);
    if (false) {
      const k = easeOut(range(t, 0, 1.2));
      place(c, [0.1, 0.76, lerp(0.75, 0.62, k)], [0, 0.72, 0.26]);
      return { dof: { focus: 0.4, aperture: 0.02, maxblur: 0.012 }, bloom: 0.4 };
    }
    const kk = easeOut(range(t, 0.25, 0.7));
    const sh = { lSh: [lerp(0.05, -0.25, kk), 0, lerp(0.16, 0.55, kk)], rSh: [lerp(0.05, -0.25, kk), 0, lerp(-0.16, -0.55, kk)], lEl: [lerp(-0.25, -1.5, kk), 0, 0], rEl: [lerp(-0.25, -1.5, kk), 0, 0], neck: [0, 0, 0.14 * kk] };
    pose(k1, t, sh); pose(k2, t, { ...sh, neck: [0, 0, -0.14 * kk] }, 1);
    k1.root.rotation.y = lerp(-1.05, -0.4, kk); k2.root.rotation.y = lerp(-0.85, -0.3, kk);
    k1.setMouth(0.25); k2.setMouth(0.3);
    const k = easeInOut(range(t, 0, 3.0));
    place(c, [lerp(0.4, 0.6, k), 1.05, lerp(3.1, 2.8, k)], [0.78, 0.95, 0.75]);
    return { dof: { focus: 1.6, aperture: 0.003, maxblur: 0.007 }, bloom: 0.4 };
  } };
}
// D: kids wave at camera (subscribe reminder)
function shotD({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  k1.root.rotation.y = -0.25; k2.root.rotation.y = -0.15;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, 'welcome', t);
    const wv = (tt) => ({ lSh: [0, 0, 2.3], lEl: [-0.4 + Math.sin(tt * 10) * 0.5, 0, 0], neck: [0, 0, Math.sin(tt * 3) * 0.06] });
    pose(k1, t, wv(t)); pose(k2, t, { rSh: [0, 0, -2.3], rEl: [-0.4 + Math.sin(t * 10 + 1) * 0.5, 0, 0] }, 1);
    k1.setMouth(talk(t, 0.7)); k2.setMouth(0.5);
    const k = easeInOut(range(t, 0, 3.2));
    place(c, [lerp(0.7, 0.8, k), 1.05, lerp(3.2, 2.9, k)], [0.8, 0.98, 0.7]);
    return { dof: { focus: 1.7, aperture: 0.003, maxblur: 0.007 }, bloom: 0.4 };
  } };
}
// E: kids read the manual
function shotE({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  k1.root.position.set(0.55, 0, 0.9); k1.root.rotation.y = -0.2;
  k2.root.position.set(0.98, 0, 0.92); k2.root.rotation.y = -0.6;
  const book = new THREE.Group(); scene.add(book);
  const pL = sheet(0.2, 0.27, 'manual'); pL.position.x = -0.1; pL.rotation.y = 0.18; book.add(pL);
  const pR = sheet(0.2, 0.27, 'manual'); pR.position.x = 0.1; pR.rotation.y = -0.18; book.add(pR);
  const glow = glowSprite(0x8fc7ff, 0.6); scene.add(glow);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, 'welcome', t);
    pose(k1, t, { neck: [0.45, 0, 0], chest: [0.1, 0, 0] }); pose(k2, t, { neck: [0.35, -0.3, 0], chest: [0.15, -0.2, 0] }, 1);
    k1.setMouth(talk(t, 0.5) * (t > 2.5 ? 1 : 0.2)); k2.setMouth(0.15);
    const bp = V(0.55, 0.88, 1.22); book.position.copy(bp); book.rotation.set(-0.9, 0.1, 0);
    book.updateMatrixWorld(true);
    ikArm(k1, 'l', bp.clone().add(V(0.15, -0.02, -0.02)), V(1, -1, 0), V(0, 1, 0), 0.3 * KS, 0.335 * KS);
    ikArm(k1, 'r', bp.clone().add(V(-0.15, -0.02, -0.02)), V(-1, -1, 0), V(0, 1, 0), 0.3 * KS, 0.335 * KS);
    ikArm(k2, 'r', bp.clone().add(V(0.12, 0.1, 0.04)), V(1, -0.5, 0), V(-1, 0, 0), 0.3 * KS, 0.335 * KS);
    glow.position.copy(bp).add(V(0, 0.05, 0.05)); glow.material.opacity = 0.25 + 0.1 * Math.sin(t * 3);
    let p, l;
    if (t < 2.5) { const k = easeInOut(range(t, 0, 2.5)); p = [lerp(0.4, 0.55, k), lerp(1.05, 1.0, k), lerp(2.6, 2.25, k)]; l = [0.75, 0.85, 0.9]; }
    else { const k = easeOut(range(t, 2.5, 6.3)); p = [lerp(0.6, 0.56, k), lerp(1.25, 1.18, k), lerp(1.65, 1.5, k)]; l = [0.56, 0.88, 1.2]; }
    place(c, p, l);
    return { dof: { focus: c.position.distanceTo(bp), aperture: 0.004, maxblur: 0.009 }, bloom: 0.45 };
  } };
}
// F1: entering the default password on keypad
function shotF1({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const c = cam(28);
  return { scene, camera: c, update(t) {
    pose(k1, t, { neck: [0.4, 0, 0] }); pose(k2, t, { neck: [0.3, 0.2, 0] }, 1); k1.setMouth(0); k2.setMouth(0.2);
    const seq = [0, 4, 8, 2, 6, 10]; const i = Math.min(5, Math.floor(t / 0.5)); const ph = (t % 0.5) / 0.5;
    const kp = keyPos(a, seq[i]);
    ikArm(k1, 'r', kp.clone().add(V(0, 0.045 + Math.abs(Math.cos(ph * Math.PI)) * 0.03, 0.035)), V(1.2, 0.6, 0.8), V(-1, 0, 0), 0.3 * KS, 0.335 * KS);
    for (const [j, k] of a.userData.keys.entries()) k.position.y = 0.958 - Math.floor(j / 3) * 0.0135 - (j === seq[i] && ph < 0.4 ? 0.006 : 0);
    drawScreen(a.userData.scr, 'pin', t / 0.5);
    const k = easeInOut(range(t, 0, 3.2));
    place(c, [lerp(0.32, 0.26, k), lerp(1.18, 1.15, k), lerp(1.05, 0.95, k)], [0.0, 1.07, 0.3]);
    return { dof: { focus: 0.72, aperture: 0.012, maxblur: 0.012 }, bloom: 0.5 };
  } };
}
// F2: screen goes green, kids amazed
function shotF2({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const sp = sparks(90, { speed: 0.5, spread: 1.4, gravity: -0.6, life: 1.2, size: 0.012, seed: 5, color: [0.4, 1, 0.6], dir: V(0, 0.3, 1) });
  sp.position.set(0, 1.25, 0.3); scene.add(sp);
  const glow = glowSprite(0x6dff9b, 1.2); glow.position.set(0, 1.25, 0.35); scene.add(glow);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, t < 0.3 ? 'pin' : 'ok', 6);
    sp.update(t - 0.3); glow.material.opacity = t > 0.3 ? 0.35 * Math.exp(-(t - 0.3) * 1.5) + 0.12 : 0;
    const kk = easeOut(range(t, 0.4, 0.8));
    pose(k1, t, { neck: [0.1, 0, 0], lSh: [-0.6 * kk, 0, 0.3], lEl: [-1.8 * kk, 0, 0], rSh: [-0.6 * kk, 0, -0.3], rEl: [-1.8 * kk, 0, 0] });
    pose(k2, t, { neck: [0.05, 0.2, 0], lSh: [-0.7 * kk, 0, 0.3], lEl: [-2.0 * kk, 0, 0], rSh: [-0.7 * kk, 0, -0.3], rEl: [-2.0 * kk, 0, 0] }, 1);
    k1.setMouth(kk); k2.setMouth(kk * 0.9);
    let p, l;
    if (t < 2.2) { const k = easeOut(range(t, 0, 2.2)); p = [0.08, 1.27, lerp(0.95, 0.75, k)]; l = [0, 1.25, 0.28]; }
    else { const k = easeInOut(range(t, 2.2, 6.5)); p = [lerp(-0.3, -0.45, k), 1.05, lerp(2.1, 1.9, k)]; l = [0.6, 0.95, 0.65]; }
    const s = shake(t, 0.8); place(c, [p[0] + s[0], p[1] + s[1], p[2]], l);
    return { dof: { focus: c.position.distanceTo(V(l[0], l[1], l[2])), aperture: 0.004, maxblur: 0.009 }, bloom: 0.8 };
  } };
}
// G: bank, banker doesn't believe
function bankScene(makeStage) {
  const scene = makeStage({ shadowSize: 2.5 });
  const d = desk(); scene.add(d);
  const b = banker(); b.root.position.set(0, 0, -0.45); scene.add(b.root);
  const k1 = kid(0xf2b82c, 0x2a4f8a); k1.root.position.set(-0.25, 0, 0.75); k1.root.rotation.y = Math.PI + 0.55; scene.add(k1.root);
  const k2 = kid(0xe0473c, 0x3a3a44, 0x111111); k2.root.position.set(0.3, 0, 0.85); k2.root.rotation.y = Math.PI + 0.35; scene.add(k2.root);
  return { scene, d, b, k1, k2 };
}
function crossArms(h) {
  h.root.updateMatrixWorld(true);
  const c = h.j.chest.localToWorld(V(0, 0.12, 0.22));
  const side = h.j.chest.localToWorld(V(0.1, 0.12, 0.22)).sub(c);
  ikArm(h, 'l', c.clone().sub(side), h.j.chest.localToWorld(V(0.5, -0.2, 0)), h.j.chest.localToWorld(V(0, 1, 0)).sub(h.j.chest.localToWorld(V(0, 0, 0))));
  ikArm(h, 'r', c.clone().add(side).add(V(0, 0.03, 0)), h.j.chest.localToWorld(V(-0.5, -0.2, 0)), h.j.chest.localToWorld(V(0, 1, 0)).sub(h.j.chest.localToWorld(V(0, 0, 0))));
}
function shotG({ makeStage }) {
  const { scene, b, k1, k2 } = bankScene(makeStage);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    pose(k1, t, { lSh: [-0.8, 0, 0.4], lEl: [-0.9, 0, 0], neck: [-0.25, 0, 0] }); pose(k2, t, { neck: [-0.25, 0.1, 0], rSh: [-0.9 + Math.sin(t * 6) * 0.2, 0, -0.3], rEl: [-1.0, 0, 0] }, 1);
    k1.setMouth(talk(t)); k2.setMouth(talk(t + 0.4, 0.8));
    const no = t > 2.4;
    pose(b, t, { neck: [0.25, no ? Math.sin(t * 9) * 0.35 : 0, 0] }, 2);
    crossArms(b);
    b.setMouth(no ? 0.15 : 0);
    let p, l;
    if (t < 2.4) { const k = easeInOut(range(t, 0, 2.4)); p = [lerp(-3.1, -2.8, k), 1.3, lerp(1.7, 1.5, k)]; l = [0, 1.05, 0.15]; }
    else { const k = easeOut(range(t, 2.4, 4.3)); p = [lerp(-0.25, -0.2, k), 1.62, lerp(0.85, 0.7, k)]; l = [0, 1.6, -0.45]; }
    place(c, p, l);
    return { dof: { focus: c.position.distanceTo(V(l[0], l[1], l[2])), aperture: 0.004, maxblur: 0.008 }, bloom: 0.4 };
  } };
}
// H1: ATM prints long receipt
function shotH1({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const rc = sheet(0.11, 1, 'receipt'); scene.add(rc);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, 'print', t);
    const L = 0.02 + easeIn(range(t, 0.2, 3.4)) * 0.0 + range(t, 0.2, 3.4) * 0.75;
    const at = a.userData.receiptAt;
    rc.scale.y = L; rc.position.set(at.x, at.y - L / 2 + 0.01, at.z + 0.02 + L * 0.06); rc.rotation.x = -0.08;
    pose(k1, t, { neck: [0.35, 0, 0] }); pose(k2, t, { neck: [0.3, 0.2, 0] }, 1); k1.setMouth(0.4); k2.setMouth(0.6);
    if (t > 2.6) ikArm(k1, 'r', V(at.x + 0.03, at.y - L * 0.75, at.z + 0.08), V(1, -0.2, 1), V(-1, 0, 0), 0.3 * KS, 0.335 * KS);
    let p, l;
    if (t < 99) { const k = easeInOut(range(t, 0, 3.6)); p = [lerp(0.5, 0.6, k), lerp(0.95, 0.85, k), lerp(1.0, 1.25, k)]; l = [0.2, lerp(0.8, 0.6, k), 0.3]; }
    else { const k = easeInOut(range(t, 3.4, 6.7)); p = [lerp(0.2, 0.0, k), 0.95, lerp(2.4, 2.2, k)]; l = [0.45, 0.8, 0.5]; }
    place(c, p, l);
    return { dof: { focus: c.position.distanceTo(V(l[0], l[1], l[2])), aperture: 0.004, maxblur: 0.008 }, bloom: 0.45 };
  } };
}
// H2: banker reads receipt, shocked
function shotH2({ makeStage }) {
  const { scene, b, k1, k2 } = bankScene(makeStage);
  const rc = sheet(0.11, 0.7, 'receipt'); scene.add(rc);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    pose(k1, t, { handsHip: 1, neck: [-0.25, 0, 0] }); pose(k2, t, { neck: [-0.25, 0.1, 0] }, 1); k1.setMouth(0.1); k2.setMouth(0.1);
    const shock = easeOut(range(t, 0.8, 1.1));
    pose(b, t, { neck: [0.35 - shock * 0.45, 0, 0], chest: [-0.1 * shock, 0, 0] }, 2);
    b.root.updateMatrixWorld(true);
    const hp = b.j.chest.localToWorld(V(0, -0.02, 0.38));
    rc.position.copy(hp).add(V(0, -0.1, 0.02)); rc.rotation.set(-0.35, 0, 0);
    ikArm(b, 'l', hp.clone().add(V(0.07, 0.24, 0)), V(1, -1, 0), V(0, 0, 1));
    ikArm(b, 'r', hp.clone().add(V(-0.07, 0.24, 0)), V(-1, -1, 0), V(0, 0, 1));
    b.setMouth(shock * 1.0);
    const k = easeOut(range(t, 0, 3));
    const s = shake(t, shock * 1.5);
    place(c, [lerp(0.35, 0.3, k) + s[0], 1.62 + s[1], lerp(0.95, 0.7, k)], [0, 1.6, -0.45]);
    return { dof: { focus: c.position.distanceTo(V(0, 1.6, -0.45)), aperture: 0.004, maxblur: 0.009 }, bloom: 0.45 };
  } };
}
// I: banker hands note, kids celebrate
function shotI({ makeStage }) {
  const { scene, b, k1, k2 } = bankScene(makeStage);
  const note = sheet(0.18, 0.24, 'note'); scene.add(note);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const give = easeInOut(range(t, 0.4, 2.0));
    pose(b, t, { neck: [0.3, 0.1, 0] }, 2); b.setMouth(talk(t, 0.5) * (t < 2.4 ? 1 : 0));
    const np = V(lerp(0, -0.22, give), lerp(1.0, 0.95, give), lerp(-0.05, 0.32, give));
    note.position.copy(np); note.rotation.set(-1.2, 0, 0.1);
    ikArm(b, 'r', np.clone().add(V(0.0, 0.03, -0.05)), V(-1, -1, -0.5), V(0, 1, 0));
    pose(b, t, { neck: [0.3, 0.1, 0], lSh: [0.05, 0, 0.16], lEl: [-0.25, 0, 0] }, 2); ikArm(b, 'r', np.clone().add(V(0.0, 0.03, -0.05)), V(-1, -1, -0.5), V(0, 1, 0));
    if (t < 2.4) { pose(k1, t, { neck: [-0.2, 0, 0] }); if (give > 0.6) ikArm(k1, 'r', np.clone().add(V(0.02, 0.03, 0.06)), V(-1, -1, 1), V(0, 1, 0), 0.3 * KS, 0.335 * KS); pose(k2, t, { neck: [-0.2, 0.1, 0] }, 1); k1.setMouth(0.3); k2.setMouth(0.3); k1.root.position.y = 0; k2.root.position.y = 0; }
    else {
      pose(k1, t, { ...HANDS_UP(t), neck: [-0.3, 0, 0] }); pose(k2, t, { ...HANDS_UP(t, 1), neck: [-0.3, 0, 0] }, 1);
      k1.root.position.y = Math.abs(Math.sin((t - 2.4) * 5)) * 0.12; k2.root.position.y = Math.abs(Math.sin((t - 2.4) * 5 + 1)) * 0.12; k1.setMouth(0.9); k2.setMouth(0.9);
      note.position.copy(k1.j.rWr.getWorldPosition(new THREE.Vector3()).add(V(0, 0.08, 0)));
    }
    const k = easeInOut(range(t, 0, 5.4));
    c.fov = 36; place(c, [lerp(-3.2, -2.9, k), lerp(1.3, 1.2, k), lerp(1.8, 2.1, k)], [0.0, 1.0, 0.15]);
    return { dof: { focus: 2.2, aperture: 0.002, maxblur: 0.006 }, bloom: 0.45 };
  } };
}
// J: lesson — golden padlock locks the ATM
function shotJ({ makeStage }) {
  const { scene, a, k1, k2 } = atmScene(makeStage);
  const lk = padlock(); scene.add(lk);
  const sp = sparks(120, { speed: 0.7, spread: 1.6, gravity: -1.2, life: 1.0, size: 0.014, seed: 8, color: [1, 0.8, 0.3], dir: V(0, 0.5, 1) });
  scene.add(sp);
  const glow = glowSprite(0xffd060, 1.4); scene.add(glow);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    drawScreen(a.userData.scr, t < 1.4 ? 'admin' : 'lock', t);
    const drop = easeOut(range(t, 0, 0.9));
    lk.position.set(0, lerp(2.2, 1.18, drop) + Math.sin(range(t, 0.9, 1.4) * Math.PI) * 0.04, 0.5); lk.rotation.y = lerp(1.2, 0, drop) + Math.sin(t * 1.2) * 0.08;
    lk.userData.shackle.position.y = lerp(0.12, 0, easeIn(range(t, 1.1, 1.4)));
    sp.position.set(0, 1.4, 0.55); sp.update(t - 1.4);
    glow.position.set(0, 1.25, 0.6); glow.material.opacity = t > 1.4 ? 0.6 * Math.exp(-(t - 1.4) * 2) : 0;
    pose(k1, t, { neck: [0.0, 0, 0] }); pose(k2, t, { neck: [0.0, 0.1, 0] }, 1);
    k1.setMouth(t > 1.5 ? 0.5 : 0.1); k2.setMouth(t > 1.5 ? 0.5 : 0.1);
    if (t > 2.2) { const th = { lSh: [-1.2, 0, 0.2], lEl: [-1.6, 0, 0], neck: [0, 0, 0] }; pose(k1, t, th); pose(k2, t, { rSh: [-1.2, 0, -0.2], rEl: [-1.6, 0, 0] }, 1); }
    const k = easeInOut(range(t, 0, 8.5)); const s = shake(t, t > 1.4 && t < 1.8 ? 3 : 0.5);
    c.fov = 38; place(c, [lerp(-0.6, 0.4, k) + s[0], lerp(1.35, 1.25, k) + s[1], lerp(3.3, 3.6, k)], [0.3, 1.05, 0.45]);
    return { dof: { focus: c.position.distanceTo(V(0, 1.2, 0.5)), aperture: 0.003, maxblur: 0.008 }, bloom: 0.75 };
  } };
}

export const SHOTS = [
  { start: 0, end: 2.25, build: shotA },
  { start: 2.25, end: ST[1], build: shotB },
  { start: ST[1], end: ST[2], build: shotC },
  { start: ST[2], end: ST[3], build: shotD },
  { start: ST[3], end: ST[4], build: shotE },
  { start: ST[4], end: ST[4] + 3.2, build: shotF1 },
  { start: ST[4] + 3.2, end: ST[5], build: shotF2 },
  { start: ST[5], end: ST[6], build: shotG },
  { start: ST[6], end: ST[6] + 3.6, build: shotH1 },
  { start: ST[6] + 3.6, end: ST[7], build: shotH2 },
  { start: ST[7], end: ST[8], build: shotI },
  { start: ST[8], end: DURATION + 1, build: shotJ },
];
