"""Fabrique toutes les pièces détachées, une par référence.  python pieces.py plans/_pieces.json ../pieces.js"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
P = json.load(open(sys.argv[1])); part = {}
for k in P:
    if not k.startswith(('pneu', 'frein', 'phare', 'feu', 'siege')): part[k] = Sac(); prims(part[k], P[k])
for ri in range(4):
    z = 1 + ri * .12; b = part['batterie%d' % ri]
    for i in range(9):
        for s in (-1, 1): boite(b, '#15181b', (-.1 + i * .025) * z, -.045, s * .081, .008, .075, .006, mr=PLA, r=.002, seg=1)
    for i in range(6): tour(b, '#0f1113', [(0, 0), (0, .011), (.005, .011), (.005, 0)], 12, 'y', (-.055 + i * .022) * z, .11, -.03, mr=PLA)
    a = part['alternateur%d' % ri]
    for i in range(14): boite(a, '#aab1b6', 0, math.cos(i / 14 * 2 * pi) * .084 * z, math.sin(i / 14 * 2 * pi) * .084 * z, .1, .012, .006, rx=i / 14 * 2 * pi, mr=(1, .35), r=.002, seg=1)

# ------------------------------------------------------------ roues
PR = [(-.060, .172), (-.0665, .180), (-.0735, .205), (-.0745, .225), (-.071, .247), (-.0635, .264), (-.052, .2745), (-.038, .2785), (-.0365, .2725), (-.032, .2725), (-.0305, .2795), (-.0075, .28), (-.006, .2735), (.006, .2735), (.0075, .28), (.0305, .2795), (.032, .2725), (.0365, .2725), (.038, .2785), (.052, .2745), (.0635, .264), (.071, .247), (.0745, .225), (.0735, .205), (.0665, .180), (.060, .172)]
def roue(ri, R, w, J, style):
    r = part['pneu%d' % ri] = Sac(); k = w / .15; f = lambda q: J + (q - .172) / .108 * (R - J); crampon = style == 'fentes'
    def scul(i, a, q):
        if i in (4, 5, 6, 19, 20, 21): return q - ((.007 if crampon else .0028) if a % 3 == 0 else 0)
        if i in (7, 10, 11, 14, 15, 18): return q - ((.009 if crampon else .0025) if (a + i) % 4 == 0 else 0)
        return q
    tour(r, '#17181a', [(x * k, f(q)) for x, q in PR], 72, 'x', mr=(0, .88), f=scul, ang=28); h = w / 2
    lip = lambda s, col, mr, fond: tour(r, col, [(s * (h - .017), J + .004), (s * (h - .007), J + .005), (s * (h - .005), J), (s * (h - .011), J - .006), (s * (h - fond), J - .012)], 48, 'x', mr=mr, ang=50)
    tour(r, '#3a3f43', [(-h + .015, J - .002), (-h * .4, J - .022), (h * .4, J - .022), (h - .015, J - .002)], 40, 'x', mr=(.6, .5))
    if style not in ('tole',): tour(r, '#0b0c0d', [(-.004, 0), (-.004, J - .02), (.004, J - .02), (.004, 0)], 32, 'x', mr=RUB)
    for s in (-1, 1):
        F = h - .014 # plan de la face
        if style == 'tole':
            tour(r, '#c4c9cc', [(s * (h - .017), J + .004), (s * (h - .007), J + .005), (s * (h - .005), J), (s * (h - .011), J - .006), (s * (h - .031), J - .012), (s * (h - .035), J - .022), (s * (h - .025), J - .044), (s * (h - .020), J - .064), (s * (h - .025), J - .092), (s * (h - .023), .060), (s * (h - .015), .050), (s * (h - .014), 0)], 48, 'x', mr=(.55, .34), ang=50)
            for i in range(10):
                t = i / 10 * 2 * pi; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=.0165, radius2=.0165, depth=.004); cuire(r, bm, '#050505', RUB, mat=M(s * (h - .0238), math.cos(t) * (J - .048), math.sin(t) * (J - .048), rx=t) @ Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Diagonal((1, .72, 1, 1)))
            tour(r, CHROME, [(s * (h - .02), .049), (s * (h - .007), .046), (s * (h - .001), .034), (s * (h + .001), .018), (s * (h + .001), 0)], 28, 'x', mr=CHR); ne, re = 4, .066
        elif style == 'enjoliveur': # enjoliveur chromé à ailettes
            lip(s, '#b9bfc3', (.6, .34), .02); tour(r, '#c9ced1', [(s * (h - .022), J - .010), (s * (h - .010), J - .016), (s * (h - .008), J - .024), (s * (h - .014), J - .034), (s * (h - .020), .098), (s * (h - .012), .088), (s * (h - .004), .066), (s * (h + .002), .038), (s * (h + .003), 0)], 44, 'x', mr=(1, .16), ang=50)
            for i in range(18): t = i / 18 * 2 * pi; boite(r, '#24282b', s * (h - .0165), math.cos(t) * (J + .06) / 2, math.sin(t) * (J + .06) / 2, .006, J - .142, .012, rx=t, mr=PLA, r=.002, seg=1)
            tour(r, '#8c1b16', [(s * (h + .002), .022), (s * (h + .005), .02), (s * (h + .005), 0)], 24, 'x', mr=BRI); ne = 0
        elif style == 'fentes': # jante alu à cinq fentes, gros crampons
            lip(s, '#d3d8db', (1, .18), .05); tour(r, '#c3c9cc', [(s * (h - .055), J - .010), (s * (h - .058), J - .022), (s * (h - .040), J - .055), (s * (h - .030), .100), (s * (h - .022), .070), (s * (h - .010), .055), (s * (h - .008), 0)], 48, 'x', mr=(1, .26), ang=50)
            for i in range(5):
                t = i / 5 * 2 * pi; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=1, radius2=1, depth=.006); cuire(r, bm, '#060707', RUB, mat=M(s * (h - .0375), math.cos(t) * .128, math.sin(t) * .128, rx=t) @ Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Diagonal((.034, .021, 1, 1)))
            tour(r, '#33383c', [(s * (h - .01), .040), (s * (h + .004), .036), (s * (h + .006), .0)], 24, 'x', mr=(.4, .4)); ne, re = 5, .062
        elif style in ('etoile', 'double'):
            lip(s, '#d3d8db', (1, .16), .03); n, c = (5, '#c6ccd0') if style == 'etoile' else (5, '#aeb5ba')
            for i in range(n):
                t = i / n * 2 * pi
                for d in ((0,) if style == 'etoile' else (-.115, .115)):
                    a = t + d; e = .034 if style == 'etoile' else .0135; A = Vector((s * (h - .024), math.cos(t + d * 2.2) * .036, math.sin(t + d * 2.2) * .036)); B = Vector((s * (h - .013), math.cos(a) * (J - .008), math.sin(a) * (J - .008))); dd = B - A; bm = bmesh.new(); u = Vector((0, -math.sin(a), math.cos(a)))
                    q = []
                    for v, ee in ((0, e * 1.15), (.35, e * .85), (.7, e * .8), (1, e * 1.35)): p = A + dd * v - Vector((s * .010 * math.sin(v * pi), 0, 0)); q.append([bm.verts.new(p + u * ee * x + Vector((s * y, 0, 0))) for x, y in ((-1, -.022), (-1, -.004), (-.55, .002), (.55, .002), (1, -.004), (1, -.022))])
                    for x in range(3):
                        for y in range(5): bm.faces.new([q[x][y], q[x + 1][y], q[x + 1][y + 1], q[x][y + 1]])
                    cuire(r, bm, c, (1, .22), dehors=lambda c_, s=s: (s, 0, 0))
            tour(r, c, [(s * (h - .045), .058), (s * (h - .024), .056), (s * (h - .017), .044), (s * (h - .014), .026), (s * (h - .013), 0)], 32, 'x', mr=(1, .22)); tour(r, '#17191b', [(s * (h - .014), .024), (s * (h - .010), .022), (s * (h - .009), 0)], 24, 'x', mr=PLA); ne, re = 5, .040
        else: # flanc blanc et rayons
            tour(r, '#ece7da', [(s * (h - .004), J + .020), (s * (h + .0012), J + .030), (s * (h + .0008), J + .062), (s * (h - .0045), J + .070)], 64, 'x', mr=(0, .6)); lip(s, CHROME, CHR, .045)
            for i in range(32): t = i / 32 * 2 * pi; g = t + (.20 if i % 2 else -.20); tube(r, '#d5dadd', [(s * (h - (.012 if i % 4 < 2 else .03)), math.cos(g) * .045, math.sin(g) * .045), (s * (h - .040), math.cos(t) * (J - .012), math.sin(t) * (J - .012))], .0026, 5, mr=(1, .2))
            tour(r, CHROME, [(s * (h - .045), .050), (s * (h - .010), .048), (s * (h + .004), .038), (s * (h + .012), .020), (s * (h + .014), 0)], 32, 'x', mr=CHR); ne = 0
        for i in range(ne): t = i / ne * 2 * pi + .4; tour(r, '#a9afb3', [(s * (h - .025), 0), (s * (h - .025), .008), (s * (h - .013), .008), (s * (h - .010), .005), (s * (h - .010), 0)], 6, 'x', 0, math.cos(t) * re, math.sin(t) * re, mr=(1, .3))
        boite(r, '#8d9296', s * (h - .006), J + .0015, .02, .012, .012, .03, mr=(1, .4), r=.002, seg=1)
roue(0, .28, .15, .172, 'tole'); roue(1, .31, .17, .198, 'enjoliveur'); roue(2, .38, .22, .212, 'fentes'); roue(3, .31, .19, .206, 'etoile'); roue(4, .35, .25, .256, 'double'); roue(5, .35, .19, .208, 'blanc')

# ------------------------------------------------------------ freins
for ri in range(4):
    z = 1 + ri * .12; q = part['frein%d' % ri] = Sac(); R = .125 * z
    tour(q, '#a5abae', [(-.010, .045), (-.010, R - .002), (-.008, R), (-.003, R), (-.003, R - .007), (.003, R - .007), (.003, R), (.008, R), (.010, R - .002), (.010, .045)], 44, 'x', mr=(1, .24)); tour(q, '#5d6367', [(-.03, 0), (-.03, .03), (-.024, .058), (.024, .058), (.03, .03), (.03, 0)], 26, 'x', mr=(.8, .5)); c = ('#7e4a36', '#5a5f63', '#2f3438', '#b8281c')[ri]; y, zz = .062 * z, .088 * z
    boite(q, c, 0, y, zz, .075, .115 * z, .062, mr=(.4, .45), r=.012); boite(q, '#5f6569', .03, y, zz, .03, .05, .075, mr=(.8, .45), r=.008)
    for i in range(5): t = i / 5 * 2 * pi; tour(q, '#c9ced1', [(-.045, 0), (-.045, .006), (.045, .006), (.045, 0)], 10, 'x', 0, math.cos(t) * .042, math.sin(t) * .042, mr=(1, .3))
    if ri > 1:
        for i in range(18):
            for s in (-1, 1): t = i / 18 * 2 * pi; tour(q, '#1a1c1e', [(s * .0102, .0055), (s * .0106, .005), (s * .0106, 0)], 8, 'x', 0, math.cos(t) * (R - .02 - .022 * (i % 3)), math.sin(t) * (R - .02 - .022 * (i % 3)), mr=RUB)

# ------------------------------------------------------------ phares : cuvelage, réflecteur, glace
q = part['phare0'] = Sac(); tour(q, CHROME, [(.03, .078), (.0, .086), (-.018, .094), (-.028, .092), (-.031, .084), (-.027, .079)], 48, 'z', mr=CHR); tour(q, '#9aa1a6', [(-.02, .08), (.02, .074), (.055, .05), (.07, .015), (.071, 0)], 32, 'z', mr=(.9, .25))
bm = bmesh.new(); g = [[bm.verts.new((math.cos(a) * r, math.sin(a) * r, -.026 - .020 * (1 - (r / .08) ** 2) + (.0011 * math.cos(math.cos(a) * r * 2 * pi / .0115) if r > 0 else 0))) for a in np.linspace(0, 2 * pi, 57)[:-1]] for r in (.0015, .012, .024, .036, .048, .06, .071, .08)]
for i in range(7):
    for j in range(56): bm.faces.new([g[i][j], g[i + 1][j], g[i + 1][(j + 1) % 56], g[i][(j + 1) % 56]])
bm.faces.new(g[0]); cuire(q, bm, '#e6edf0', (.25, .06), dehors=lambda c: (0, 0, -1))
def phare(ri, lw, lh, strie, col):
    q = part['phare%d' % ri] = Sac(); lens = lambda a, b: (a, b, -.022 - .012 * (1 - (a / lw * 2) ** 2) * (1 - (b / lh * 2) ** 2) + (.0011 * math.cos(a * 2 * pi / .0125) if strie else 0)); ct = arrondi([(-lw / 2 + .006, -lh / 2 + .006), (lw / 2 - .006, -lh / 2 + .006), (lw / 2 - .006, lh / 2 - .006), (-lw / 2 + .006, lh / 2 - .006)], .018)
    tube(q, col, [(p[0], p[1], -.016) for p in dense(ct, .05)], .0065, 8, True, CHR if col == CHROME else PLA)
    if strie: cuire(q, surf([[[lens(u * (lw / 2 - .012), v * (lh / 2 - .012)) for u in np.linspace(-1, 1, int(lw / .0032))] for v in np.linspace(-1, 1, 9)]]), '#e6edf0', (.25, .06), dehors=lambda c: (0, 0, -1))
    k = [(1, -.018), (1, .03), (.7, .055), (.1, .062)]; cuire(q, surf([[[(u * (lw / 2 - .008) * a, v * (lh / 2 - .008) * a, z) for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for a, z in k]]), '#9aa1a6' if strie else '#1d2023', (.8, .3), plat=True)
    if not strie: # bloc moderne : deux lentilles et un trait de lumière
        for x in (-.07, .07): tour(q, CHROME, [(.02, .042), (-.012, .043), (-.016, .04), (-.012, .036)], 32, 'z', x, .004, 0, mr=CHR); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=.036); [setattr(v, 'co', Vector((v.co.x, v.co.y, v.co.z * .55))) for v in bm.verts]; cuire(q, bm, '#dfeaf2', (.3, .05), mat=M(x, .004, -.004))
        boite(q, '#f4f8fa', 0, -lh / 2 + .014, -.018, lw - .05, .008, .008, mr=(0, .1), r=.003); boite(q, '#e07b12', lw / 2 - .02, .004, -.014, .014, lh - .04, .01, mr=(0, .1), r=.003)
phare(1, .245, .165, True, NOIR); phare(2, .33, .165, True, CHROME); phare(3, .34, .1, False, NOIR)
boite(part['phare2'], NOIR, .0, 0, -.03, .006, .15, .02, mr=PLA, r=.002)

# ------------------------------------------------------------ feux arrière
def lampe(q, col, x, y, w, h, st=.008): cuire(q, surf([[[(x + u * w / 2, y + v * h / 2, .021 + .006 * (1 - abs(u) ** 6) * (1 - abs(v) ** 6) + .0009 * math.cos((y + v * h / 2) * 2 * pi / st)) for u in np.linspace(-1, 1, 11)] for v in np.linspace(-1, 1, max(4, int(h / .0023)))]]), col, (0, .1), dehors=lambda c: (0, 0, 1))
R_, O_, B_ = '#a80d10', '#e07b12', '#f3ede0'
q = part['feu0'] = Sac(); boite(q, NOIR, 0, .017, .002, .16, .204, .03, mr=PLA, r=.012); lampe(q, B_, 0, .1, .144, .028); lampe(q, R_, 0, .042, .144, .078); lampe(q, O_, 0, -.033, .144, .06)
q = part['feu1'] = Sac(); boite(q, NOIR, 0, 0, .002, .19, .18, .03, mr=PLA, r=.012); lampe(q, O_, .055, 0, .062, .16); lampe(q, R_, -.034, .042, .104, .074); lampe(q, B_, -.034, -.024, .104, .044); lampe(q, R_, -.034, -.066, .104, .028)
q = part['feu2'] = Sac(); boite(q, CHROME, 0, 0, .002, .22, .15, .03, mr=CHR, r=.012)
for i in range(3): lampe(q, R_ if i < 2 else O_, -.068 + i * .068, 0, .058, .13)
q = part['feu3'] = Sac(); boite(q, '#0c0d0e', 0, 0, .0, .25, .118, .03, mr=(0, .2), r=.016)
for x, c in ((-.062, R_), (.062, R_)):
    tour(q, CHROME, [(.014, .052), (.022, .053), (.026, .050), (.022, .046)], 36, 'z', x, 0, 0, mr=CHR); tour(q, c, [(.016, .047), (.026, .042), (.029, .028)], 32, 'z', x, 0, 0, mr=(0, .1)); tour(q, O_, [(.029, .028), (.032, .024), (.034, 0)], 28, 'z', x, 0, 0, mr=(0, .1))

# ------------------------------------------------------------ sièges
TIS = [('#5b5346', '#3e3a33'), ('#33486e', '#24324d'), ('#8a1d18', '#191a1c'), ('#7d4a27', '#5c3519')]
if __name__ == '__main__':
    from sieges import siege
    for ri in range(4): part['siege%d' % ri] = Sac(); siege(part['siege%d' % ri], ri)
    o = {k: paquet(v) for k, v in part.items()}; open(sys.argv[2], 'w').write('// Fabriqué par blender/pieces.py, ne pas modifier à la main\nwindow.PIECES = %s;\n' % json.dumps(o, separators=(',', ':')))
    print({k: v['t'] for k, v in o.items()}, sum(v['t'] for v in o.values()))
