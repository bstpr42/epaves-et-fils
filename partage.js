// Partage d'état entre joueurs. Chacun joue sur sa copie ; on n'échange que les différences.
// L'état est mis à plat (chemin -> valeur). Trois opérations : '+' ajoute à un nombre (argent, expérience), '=' remplace, '-' retire.
(function (g) {
'use strict';
const OBJ = '\u0001o', ARR = '\u0001a', HORS = new Set(['id', 'last', 'px', 'pz', 'yaw', 'hour', 'mute', 'wp', 'ordT', 'rivAt', 'sosT']);
const VOLE = new Set(['before', 'v', 'v0', 'steer', 'pit', 'rol', 'rpm', 'gear', 'gaz', 'freine', 'route', 'sq', 'bump', 'on', 'boil', 'pen']); // propre à celui qui conduit
const RANGS = new Set(['shelf', 'dug']); // listes où la place compte
const PLUS = /^(money|sold|profit|xp|rep|ordDone)$|^(cnt|loy|cpt)\||^poches\|[^|]+\|a$|^cars\|@[^|]+\|(spent$|fr\|)|^flags\|(washed|found|fitted)$/;
const estObj = v => v !== null && typeof v === 'object', pere = p => { const i = p.lastIndexOf('|'); return i < 0 ? '' : p.slice(0, i); };
const cle = o => o.id != null ? String(o.id) : o.car && o.car.id != null ? 'c' + o.car.id : o._k || (o._k = Math.random().toString(36).slice(2, 10));
const nettoie = (k, v) => k === 'before' ? undefined : v;
const pose = new Map(); // dernière place connue des voitures que quelqu'un conduit : elle ne change qu'à l'arrêt
function plat(S, conduites) {
  const m = new Map(); const va = (v, p, k) => {
    if (v === undefined || typeof v === 'function') return; if (!estObj(v)) { m.set(p, typeof v === 'number' ? !isFinite(v) ? null : k === 'left' || k === 'age' ? Math.round(v / 5) * 5 : k === 'temp' ? Math.round(v * 10) / 10 : v : v); return; }
    if (Array.isArray(v)) { if (RANGS.has(k)) { m.set(p, ARR); for (let i = 0; i < v.length; i++) if (v[i] != null) m.set(p + '|' + i, estObj(v[i]) ? '\u0002' + JSON.stringify(v[i]) : v[i]); return; } if (v.length && !v.every(o => estObj(o) && !Array.isArray(o))) { m.set(p, '\u0002' + JSON.stringify(v)); return; } m.set(p, ARR); for (const o of v) va(o, p + '|@' + cle(o), ''); return; }
    m.set(p, OBJ); const auto = v.parts && v.panels; let q = v; if (auto) { if (conduites && conduites.has(v.id)) q = pose.get(v.id) || v; else pose.set(v.id, {x: v.x, z: v.z, yaw: v.yaw}); }
    for (const c in v) { if (c === '_k' || c === 'before' || auto && VOLE.has(c)) continue; va(auto && (c === 'x' || c === 'z' || c === 'yaw') ? q[c] : v[c], p + '|' + c, c); } };
  for (const k in S) if (!HORS.has(k) && k !== 'v') va(S[k], k, k); return m;
}
const morceaux = p => p.split('|'), sur = s => s !== '__proto__' && s !== 'constructor' && s !== 'prototype';
function pas(o, s) { if (!estObj(o)) return undefined; if (s[0] === '@') return Array.isArray(o) ? o.find(e => estObj(e) && cle(e) === s.slice(1)) : undefined; return Object.prototype.hasOwnProperty.call(o, s) ? o[s] : undefined; }
function trouve(S, p) { let o = S; for (const s of morceaux(p)) if ((o = pas(o, s)) === undefined) return undefined; return o; }
const valeur = (S, p, v) => v === OBJ || v === ARR ? JSON.parse(JSON.stringify(trouve(S, p), nettoie)) : typeof v === 'string' && v[0] === '\u0002' ? JSON.parse(v.slice(1)) : v;
function ecarts(a, b, S) { // a : ce que l'autre connaît, b : l'état actuel mis à plat
  const r = []; let saut = null; for (const [p, v] of b) { if (saut !== null) { if (p.startsWith(saut)) continue; saut = null; } const w = a.get(p); if (w === v) continue; if (typeof v === 'number' && (typeof w === 'number' || w === undefined) && PLUS.test(p)) { r.push(['+', p, v - (w || 0)]); continue; } r.push(['=', p, valeur(S, p, v)]); if (v === OBJ || v === ARR) saut = p + '|'; }
  for (const p of a.keys()) if (!b.has(p)) { const q = pere(p), c = q === '' ? OBJ : b.get(q); if ((c === OBJ || c === ARR) && a.has(q || p)) r.push(['-', p]); } return r;
}
const nombre = v => typeof v === 'number' && isFinite(v);
function applique(S, op) { // vrai si l'opération a pu être posée ; les objets existants sont modifiés sur place
  const [t, p, v] = op, m = morceaux(p); if (!m.every(sur)) return false; const f = m.pop(); let o = S; for (const s of m) if ((o = pas(o, s)) === undefined) return false; if (!estObj(o)) return false; if (!m.length && HORS.has(f)) return false;
  if (f[0] === '@') { if (!Array.isArray(o)) return false; const i = o.findIndex(e => estObj(e) && cle(e) === f.slice(1)); if (t === '-') { if (i >= 0) o.splice(i, 1); return true; } if (t !== '=' || !estObj(v)) return false; if (i < 0) o.push(v); else { const w = o[i]; for (const k in w) if (!(k in v) && k !== 'before') delete w[k]; Object.assign(w, v); } return true; }
  if (t === '+') { if (!nombre(v)) return false; o[f] = (nombre(o[f]) ? o[f] : 0) + v; return true; } if (t === '-') { if (Array.isArray(o)) o[f] = null; else delete o[f]; return true; } if (t !== '=') return false; if (Array.isArray(o) && !/^\d{1,3}$/.test(f)) return false; o[f] = v; return true;
}
function note(m, op) { // la même opération, sur l'état mis à plat
  const [t, p, v] = op, h = pere(p), H = h === '' ? OBJ : m.get(h); if (H !== OBJ && H !== ARR) return; if (t === '+') { m.set(p, (nombre(m.get(p)) ? m.get(p) : 0) + v); return; } const d = p + '|'; if (m.get(p) === OBJ || m.get(p) === ARR) for (const k of [...m.keys()]) if (k.startsWith(d)) m.delete(k); if (t === '-') { m.delete(p); return; }
  if (!estObj(v)) { m.set(p, v); return; } const f = p.split('|'), S = {}; let o = S; for (let i = 0; i < f.length - 1; i++) { const n = f[i + 1][0] === '@' ? [] : {}; if (f[i][0] === '@') { const e = Object.assign(n, {_k: 'x'}); o.push(e); o = e; } else o = o[f[i]] = n; } const l = f[f.length - 1], base = RANGS.has(f[f.length - 2]); if (base) { m.set(p, '\u0002' + JSON.stringify(v)); return; }
  for (const [k, w] of sous(v, p, l)) m.set(k, w);
}
function sous(v, p, k) { const auto = v.parts && v.panels, garde = auto && pose.get(v.id), t = plat({[k[0] === '@' ? 'x' : k === 'id' ? 'x' : k]: v}), n = k[0] === '@' ? 'x' : k, r = []; if (auto) garde ? pose.set(v.id, garde) : pose.delete(v.id); for (const [q, w] of t) r.push([p + q.slice(n.length), w]); return r; }
const hache = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
function empreinte(m) { let h = 0; for (const [p, v] of m) h = (h + hache(p + '=' + (typeof v === 'number' ? Math.round(v * 10) : v))) >>> 0; return h; }
const touche = (q, p) => q === p || p.startsWith(q + '|');

// Côté invité : une liaison avec l'hôte
class Invite {
  constructor(S) { this.ombre = plat(S); this.n = 0; this.poses = []; }
  sortir(S, conduites) { const b = plat(S, conduites), o = ecarts(this.ombre, b, S); this.ombre = b; if (!o.length) return null; this.n++; for (const [t, p] of o) if (t !== '+') this.poses.push([this.n, p]); return {n: this.n, o}; }
  entrer(S, m) { this.poses = this.poses.filter(q => q[0] > m.r); const faits = []; for (const op of m.o) { if (this.poses.some(q => touche(q[1], op[1]))) continue; if (applique(S, op)) { note(this.ombre, op); faits.push(op); } } return faits; }
  get calme() { return !this.poses.length; }
}
// Côté hôte : ce que chaque invité connaît
class Hote {
  constructor(S, conduites) { this.ombre = plat(S, conduites); this.r = 0; }
  entrer(S, m, permis) { const faits = []; if (!Array.isArray(m.o) || m.o.length > 6000) return faits; this.r = m.n; for (const op of m.o) { if (!Array.isArray(op) || typeof op[1] !== 'string' || op[1].length > 200 || !['+', '=', '-'].includes(op[0]) || op[0] === '+' && !nombre(op[2])) continue; if (permis(op) && applique(S, op)) faits.push(op); note(this.ombre, op); } return faits; }
  sortir(S, b) { const o = ecarts(this.ombre, b, S); if (!o.length) return null; for (const op of o) note(this.ombre, op); return {r: this.r, o}; }
}
g.Partage = {plat, ecarts, applique, note, empreinte, trouve, Invite, Hote, nettoie};
})(typeof window === 'undefined' ? globalThis : window);
