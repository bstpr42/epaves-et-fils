"""Outils communs de l'atelier : tôlerie, tubes, tournage, export compact.
   Repère du jeu : avant = -z, droite = +x, haut = +y, en mètres."""
import bpy, bmesh, json, sys, math, base64
import numpy as np
from mathutils import Matrix, Vector
pi = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
lerp = lambda a, b, t: a + (b - a) * t
clip = lambda v, a=0., b=1.: max(a, min(b, v))
sst = lambda v: (lambda t: t * t * (3 - 2 * t))(clip(v))
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]

NOIR, CAOUT, CHROME, GRIS = '#17191b', '#0d0e0f', '#d9dde0', '#3b3f43'; RUB, PLA, CHR, BRI = (0, .85), (0, .5), (1, .12), (0, .22)
# ------------------------------------------------------------ objets -> triangles
CAGE = [None] # si présent : contraint les sommets (moteur sous le capot)
class Sac:
    def __init__(s): s.p, s.n, s.c, s.r = [], [], [], []
def cuire(sac, bm, col=None, mr=(0, .55), solide=0, biseau=0, seg=2, angle=40, mat=None, sub=0, lisse=True, dehors=None, plat=False):
    me = bpy.data.meshes.new('x'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if dehors is not None: # oriente la surface vers l'extérieur
        s = sum((f.normal.dot(Vector(dehors(f.calc_center_median()))) * f.calc_area() for f in bm.faces), 0.) if bm.faces else 0
        bm.normal_update(); s = sum(f.normal.dot(Vector(dehors(f.calc_center_median()))) * f.calc_area() for f in bm.faces)
        if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    elif dehors is None and not plat: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if mat is not None: bm.transform(mat)
    if CAGE[0]:
        for v in bm.verts: v.co = CAGE[0](v.co)
    if mat is not None and mat.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('x', me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = lisse
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    if solide: q = o.modifiers.new('e', 'SOLIDIFY'); q.thickness = solide; q.offset = -1; q.use_even_offset = False
    if biseau: q = o.modifiers.new('b', 'BEVEL'); q.width = biseau; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(angle); q.use_clamp_overlap = True; q.harden_normals = False
    if lisse: q = o.modifiers.new('w', 'WEIGHTED_NORMAL'); q.keep_sharp = True; q.weight = 60
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); t = e.to_mesh(); t.calc_loop_triangles(); v = np.empty(len(t.vertices) * 3, 'f'); t.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    cn = np.empty(len(t.loops) * 3, 'f'); t.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); lv = np.empty(len(t.loops), 'i'); t.loops.foreach_get('vertex_index', lv); lt = np.empty(len(t.loop_triangles) * 3, 'i'); t.loop_triangles.foreach_get('loops', lt)
    sac.p.append(v[lv[lt]]); sac.n.append(cn[lt]); n = len(lt); c = srgb(col) if col else (1, 1, 1); sac.c.append(np.tile(np.array(c, 'f'), (n, 1))); sac.r.append(np.tile(np.array(mr, 'f'), (n, 1)))
    e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def surf(faces_pts): # liste de grilles [[p..]..]
    bm = bmesh.new()
    for g in faces_pts:
        v = [[bm.verts.new(p) for p in r] for r in g]
        for i in range(len(v) - 1):
            for j in range(len(v[0]) - 1):
                q = [v[i][j], v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]]
                try: bm.faces.new(q)
                except ValueError: pass
    return bm
def nettoyer(bm):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); return bm
def M(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=(1, 1, 1)):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((*s, 1))
def boite(sac, col, x, y, z, a, b, c, rx=0, ry=0, rz=0, mr=(0, .55), r=None, seg=3, mat=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((a, b, c, 1))); r = min(a, b, c) * .16 if r is None else r; q = M(x, y, z, rx, ry, rz); cuire(sac, bm, col, mr, biseau=min(r, min(a, b, c) * .48), seg=seg, mat=(mat @ q) if mat is not None else q)
def tour(sac, col, profil, n=32, axe='x', x=0, y=0, z=0, mr=(0, .55), mat=None, f=None, ang=35): # révolution : profil [(long, rayon)]
    bm = bmesh.new(); an = []
    for i in range(n):
        a = i / n * 2 * pi; row = []
        for k, (h, r) in enumerate(profil):
            if f: r = f(k, i, r)
            row.append(bm.verts.new({'x': (h, r * math.cos(a), r * math.sin(a)), 'y': (r * math.cos(a), h, r * math.sin(a)), 'z': (r * math.cos(a), r * math.sin(a), h)}[axe]))
        an.append(row)
    for i in range(n):
        for k in range(len(profil) - 1): bm.faces.new([an[i][k], an[(i + 1) % n][k], an[(i + 1) % n][k + 1], an[i][k + 1]])
    nettoyer(bm); q = M(x, y, z); bm2 = bm; bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    for e in bm2.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang): e.smooth = False
    cuire(sac, bm2, col, mr, mat=(mat @ q) if mat is not None else q)
def tube(sac, col, pts, r, n=8, ferme=False, mr=(0, .7), mat=None, plat=1.):
    p = [Vector(q) for q in pts]; N = len(p); bm = bmesh.new(); rg = []; up = None
    for i in range(N):
        a = p[(i - 1) % N] if ferme or i else p[0]; b = p[(i + 1) % N] if ferme or i < N - 1 else p[-1]; t = (b - a).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up); rg.append([bm.verts.new(p[i] + up * math.cos(k / n * 2 * pi) * r + s * math.sin(k / n * 2 * pi) * r * plat) for k in range(n)])
    for i in range(N if ferme else N - 1):
        A, B = rg[i], rg[(i + 1) % N]; dec = 0
        if ferme and i == N - 1: dec = min(range(n), key=lambda d: (A[0].co - B[d].co).length)
        for k in range(n): bm.faces.new([A[k], A[(k + 1) % n], B[(k + 1 + dec) % n], B[(k + dec) % n]])
    if not ferme: bm.faces.new(rg[0]); bm.faces.new(rg[-1])
    cuire(sac, bm, col, mr, mat=mat)
def arrondi(poly, r, n=5): # polygone (a,b) à coins arrondis
    out = []; K = len(poly); r = r if isinstance(r, (list, tuple)) else [r] * K
    for i in range(K):
        p, a, b = np.array(poly[i], float), np.array(poly[i - 1], float), np.array(poly[(i + 1) % K], float); u, v = (a - p), (b - p); lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r[i], lu * .45, lv * .45); s, e = p + u / lu * k, p + v / lv * k
        for j in range(n + 1): t = j / n; out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e)
    return out
def dense(l, pas=.06):
    o = []
    for i in range(len(l)):
        a, b = np.array(l[i]), np.array(l[(i + 1) % len(l)]); k = max(1, int(np.linalg.norm(b - a) / pas + .5)); o += [a + (b - a) * j / k for j in range(k)]
    return o
def rayon(poly, c, d): # intersection d'un rayon parti de c avec le contour
    best = None
    for i in range(len(poly)):
        a, b = np.array(poly[i], float), np.array(poly[(i + 1) % len(poly)], float); e = b - a; det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) < 1e-12: continue
        q = a - c; t = (q[0] * -e[1] + q[1] * e[0]) / det; s = (d[0] * q[1] - d[1] * q[0]) / det
        if t > 0 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t > best): best = t
    return c + np.array(d) * best
def cadre(ext, trou, f, n=3): # anneau entre un contour extérieur et un trou, plaqué sur la surface f(a,b)
    t = dense(trou, .035); c = np.mean(np.array(t), 0); angs = sorted([(math.atan2(*(q - c)[::-1]), 0) for q in map(np.array, t)] + [(math.atan2(*(np.array(q, float) - c)[::-1]), 1) for q in ext]); pts = []
    for a, _ in angs:
        d = (math.cos(a), math.sin(a)); pts.append((rayon(ext, c, d), rayon(trou, c, d)))
    g = [[f(*(o + (i - o) * k / n)) for k in range(n + 1)] for o, i in pts]; g.append(g[0]); return g
def vitre(trou, f, n=6):
    t = dense(trou, .05); c = np.mean(np.array(t), 0); g = [[f(*(c + (q - c) * k / n)) for k in range(n + 1)] for q in t]; g.append(g[0]); return g


MR = {'#b9c0c4': (1, .3), '#c3c9cc': (1, .22), '#aeb5ba': (1, .3), '#8f979d': (.9, .38), '#9aa1a6': (1, .3), '#6f767c': (.75, .5), '#575e64': (.75, .5), '#8c9398': (.85, .38), '#7d848a': (.8, .4), '#4d5358': (.6, .55), '#5f666c': (.6, .5), '#8c5a3c': (.6, .7), '#454c53': (.4, .5), '#9a9fa3': (1, .28), '#6c7277': (.85, .45), '#7c8388': (.9, .45), '#8d9499': (.9, .42), '#d5dadd': (1, .12), '#777e84': (.9, .4), '#fff6d6': (0, .12), '#ffffff': (0, .1), '#dcd6c2': (0, .35), '#202327': (0, .8), '#1b1d20': (0, .5)}
def prims(sac, rec, garde=lambda r: True):
    for r in rec:
        if not garde(r): continue
        mt = Matrix([[r['m'][c * 4 + l] for c in range(4)] for l in range(4)]); q = r['p']; col = r['col'] if r['col'] != '#fff' else '#ffffff'; mr = MR.get(col, (0, .55)); bm = bmesh.new()
        if r['raw']:
            a = np.array(r['raw']).reshape(-1, 3)
            for i in range(0, len(a), 3):
                try: bm.faces.new([bm.verts.new(a[i + k]) for k in range(3)])
                except ValueError: pass
            cuire(sac, nettoyer(bm), col, mr, mat=mt, plat=True); continue
        if r['t'] == 'BoxGeometry': d = [q['width'], q['height'], q['depth']]; bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*d, 1))); cuire(sac, bm, col, mr, biseau=clip(min(d) * .2, .0008, .009), seg=2, mat=mt)
        elif r['t'] == 'CylinderGeometry':
            n = max(12, min(28, int(q['radialSegments'] * 1.6))); h, a, b = q['height'], q['radiusTop'], q['radiusBottom']; e = min(a, b, h) * .14; tour(sac, col, [(-h / 2, 0), (-h / 2, b - e), (-h / 2 + e, b), (h / 2 - e, a), (h / 2, a - e), (h / 2, 0)], n, 'y', mr=mr, mat=mt, ang=50)
        elif r['t'] == 'SphereGeometry': bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=q['radius']); cuire(sac, bm, col, mr, mat=mt)
        elif r['t'] == 'TorusGeometry': R, t = q['radius'], q['tube']; tube(sac, col, [(math.cos(k / 36 * 2 * pi) * R, math.sin(k / 36 * 2 * pi) * R, 0) for k in range(36)], t, 9, True, mr, mt)
def coussin(sac, col, x, y, z, a, b, c, rx=0, e=.55, mat=None, mr=(0, .9)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1)
    for v in bm.verts: v.co = Vector([math.copysign(abs(k) ** e, k) * d for k, d in zip(v.co, (a / 2, b / 2, c / 2))])
    q = M(x, y, z, rx); cuire(sac, bm, col, mr, mat=(mat @ q) if mat else q)
def paquet(s, couleur=True):
    p, n, c, r = (np.concatenate(x) for x in (s.p, s.n, s.c, s.r)); lo, hi = p.min(0), p.max(0); k = np.maximum(hi - lo, 1e-6); q = np.round((p - lo) / k * 65535).astype('<u2'); ni = np.round(np.clip(n, -1, 1) * 127).astype('i1'); ci = np.round(np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype('u1'); ri = np.round(np.clip(r, 0.004, 1) * 255).astype('u1')
    cle = np.concatenate([q.view('u1').reshape(len(q), -1), ni.view('u1').reshape(len(q), -1), ci, ri], 1); u, i, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); t = inv.reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; b6 = lambda a: base64.b64encode(a.tobytes()).decode()
    o = {'lo': [round(float(x), 5) for x in lo], 'k': [round(float(x), 6) for x in k], 'p': b6(q[i]), 'n': b6(ni[i]), 'i': b6(t.astype('<u4' if len(i) > 65535 else '<u2')), 'w': 4 if len(i) > 65535 else 2, 'v': len(i), 't': len(t)}
    if couleur: o['c'] = b6(ci[i]); o['r'] = b6(ri[i])
    return o
def texte(sac, t, taille, mat, col=CHROME, mr=CHR, ep=.0035):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = taille; c.extrude = ep; c.bevel_depth = .0007; c.align_x = 'CENTER'; c.shear = .18; c.resolution_u = 3; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); cuire(sac, bm, col, mr, mat=mat, lisse=False); bpy.data.objects.remove(o)
