"""Atelier Blender d'Épaves & Fils : fabrique la carrosserie d'un modèle à partir de son plan.
   python atelier.py plans/<modele>.json ../modeles/<modele>.js   (module bpy requis)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from sieges import siege, TIS
P = json.load(open(sys.argv[1])); OUT = sys.argv[2]; ID = P['id']; m, inf, pos, ref = P['m'], P['info'], P['pos'], P['ref']
# ------------------------------------------------------------ style de chaque voiture
D = dict(corps='bicorps', tap=.108, tz=.55, cl=.085, ca=.06, rn=.11, dn=.06, cr=.008, bombe=.026, nerf=1, R0=.05, pod=0, cal='lames', deco='baguette', retro='noir', poignee='noir', carre=.05, fausse=0, vitres=1, coul='#22252a')
ST = dict(
    moustique=dict(badge='1.1'), familia=dict(badge='1.6 L', fausse=1, vitres=2, cal='lames', galerie='rails'),
    boulange=dict(badge='D', corps='van', cal='lames', bombe=.035), baroudeur=dict(badge='4x4', cal='fentes', fausse=1, vitres=2, deco='large', galerie='panier', secours=1, cr=.004, R0=.04),
    colosse=dict(badge='V8', cal='barres', fausse=1, vitres=2, deco='chrome', galerie='rails', R0=.06, bombe=.03, buffle=1, retro='caisse', poignee='chrome'),
    puce=dict(badge='600', cal='ovale', deco='jonc', retro='rond', poignee='chrome', tap=.09, cl=.16, ca=.10, rn=.16, dn=.08, cr=0, bombe=.05, nerf=0, R0=.07, carre=.07),
    mistral=dict(badge='GTI', cal='rouge', deco='baguette', retro='caisse', becquet='toit', bandes=1, anti=1, elargi=1),
    nomade=dict(badge='Camper', cal='rond', deco='bicolore', retro='rond', poignee='chrome', cl=.17, ca=.10, rn=.14, dn=.08, R0=.07, cr=0, nerf=0, vitres=2, camper=1, carre=.06),
    prefet=dict(badge='2.0', corps='malle', cal='chrome', fausse=1, deco='chrome', poignee='chrome'),
    ministre=dict(badge='V6', corps='malle', cal='verticale', fausse=1, deco='chrome', retro='caisse', poignee='chrome', R0=.06, sigle=1),
    coccina=dict(badge='1300', corps='malle', cal='nez', pod=1, deco='jonc', retro='rond', poignee='chrome', tap=.13, tz=.95, cl=.30, ca=.20, rn=.26, dn=.12, cr=0, bombe=.085, nerf=0, R0=.09, carre=.075, lun=.70),
    fleche=dict(badge='2000', corps='malle', cal='maille', deco='jonc', retro='rond', poignee='chrome', cl=.13, ca=.08, bombe=.035, cr=.010, levre=1, chromes=1),
    bison=dict(badge='V8', corps='malle', cal='large', deco='jonc', retro='rond', poignee='chrome', bandes=1, prise=1, levre=1, cr=.014, R0=.055, bombe=.03),
    comete=dict(badge='Turbo', corps='malle', cal='bas', deco='rien', retro='caisse', poignee='rien', aileron=1, persienne=1, ouie=1, cl=.14, ca=.08, bombe=.03, elargi=1, basdec=1, R0=.06),
    foudre=dict(badge='GT', corps='malle', cal='bas', deco='rien', retro='caisse', poignee='rien', aileron=1, persienne=1, ouie=1, bandes=1, prise=1, cl=.18, ca=.12, bombe=.04, nerf=0, cr=.016, R0=.085, elargi=1, basdec=1, carre=.045),
    riviera=dict(badge='Spider', corps='cabrio', cal='bouche', deco='jonc', retro='rond', poignee='chrome', cl=.20, ca=.13, rn=.18, dn=.09, bombe=.05, nerf=0, cr=.004, R0=.075),
    imperatrice=dict(badge='', corps='cabrio', cal='couronne', deco='lance', retro='rond', poignee='chrome', pod=2, tap=.10, tz=.8, cl=.24, ca=.15, rn=.2, dn=.09, bombe=.07, nerf=0, cr=0, R0=.085, ailettes=1, mascotte=1),
    fermier=dict(badge='4x4', corps='benne', cal='ferme', deco='jonc', retro='noir', poignee='noir', cr=.006, bombe=.03))
C = dict(D, **ST[ID]); K = C['corps']; RETRO = C['retro'] == 'rond'
L, W, H = m['L'], m['W'], m['H']; zF, zR, zA, zB, ra, gh, bl, zc = (inf[k] for k in ('zF', 'zR', 'zA', 'zB', 'ra', 'gh', 'bl', 'zc')); d1, d2 = inf['d1'], inf['d2']; RP = [.28, .31, .38, .31, .35, .35][5 if ID == 'imperatrice' else ref['pneu']]; rw = RP
z1, z2, zt = m['z1'] * L, m['z2'] * L, m['zt'] * L; arc = m.get('arc', 0); fl = m.get('flare', 0) + .02 * C.get('elargi', 0); tail = m['tail'] + (.14 if ID == 'coccina' else 0); MALLE = K in ('malle', 'cabrio')
if K == 'benne': z2 = zt - .03
Y = lambda y: gh + (y - .24) * (bl - gh) / .66 # hauteurs relatives, calées sur la Moustique
rf = H - .05; G1 = W / 2 - (.125 if K == 'van' or ID == 'nomade' else .205); R0 = C['R0']; gap = .0035
E, B = .013, .0032
def WZ(z):
    e = clip((abs(z) - (L / 2 - C['tz'])) / C['tz']); q = clip((abs(z) - (L / 2 - C['cl'])) / C['cl']); return W / 2 - .012 - C['tap'] * e ** 2.5 - C['ca'] * (1 - math.sqrt(max(0, 1 - q * q * .985)))
def X(y, z):
    x = WZ(z) - .016 * clip((y - Y(.5)) / .4) ** 2 - m.get('round', 0) * .8 * clip((y - Y(.5)) / (bl - Y(.5))) ** 2.2 - .85 * max(0, Y(.42) - y) ** 2 - C['cr'] * sst((y - Y(.665)) / .016)
    for c in (zA, zB):
        r = math.hypot(z - c, y - rw)
        if r > ra - .012:
            x += .015 * math.exp(-((r - ra) / .032) ** 2)
            if fl: x += fl * .62 * math.exp(-((r - ra) / (.20 if C['pod'] else .13)) ** 2)
    if C.get('ailettes') and z > .6: x += .02 * sst((z - .6) / 1.2) * sst((y - Y(.7)) / .1)
    return x
def YT(z):
    if z < zc: t = clip((z - zF) / (zc - zF)); y = lerp(m['nose'], bl, t ** max(.5, m.get('eh', .62) * 1.12)); q = clip((zF + C['rn'] - z) / C['rn']); return y - C['dn'] * (1 - math.sqrt(max(0, 1 - q * q * .985)))
    if K == 'benne': return bl
    if MALLE:
        if z <= zt: return bl
        t = clip((z - zt) / (zR - zt)); y = lerp(bl, tail, t ** m.get('et', 1.6)) + (.075 * sst((t - .35) / .6) if C.get('ailettes') else 0); q = clip((z - zR + C['rn']) / C['rn']); return y - C['dn'] * (1 - math.sqrt(max(0, 1 - q * q * .985)))
    if z > zt - .06: t = clip((z - zt + .06) / (zR - zt + .06)); return bl - .085 * t ** 1.8
    return bl
def RE(z): # rayon de l'épaule
    if z < zc: return R0
    return lerp(.028, R0, sst((z - zt - .02) / .12)) if MALLE else .028
def coupe(z, b, rebord=.05):
    yt = YT(z); r = RE(z); ys = yt - r; o = []
    for k in range(15): y = lerp(b, ys, k / 14); o.append((X(y, z), y, z))
    xs = X(ys, z)
    for k in range(1, 7): a = k / 6 * pi / 2; o.append((xs - r + r * math.cos(a), ys + r * math.sin(a), z))
    for k in (1, 2): o.append((xs - r - rebord * k / 2, yt + .0008 * k, z))
    return o
def colonnes(a, b, ax=None, n=16):
    zs = [lerp(a, b, k / n) for k in range(n + 1)]; rn = max(C['cl'], C['rn'])
    for e, s in ((-L / 2, 1), (L / 2, -1)):
        if min(abs(a - e), abs(b - e)) < .05: zs += [e + s * rn * q for q in (.03, .08, .16, .27, .4, .56, .76, 1)]
    if ax is not None: zs += [ax + math.cos(k / 24 * pi) * ra * .99995 for k in range(25)] + [ax - ra - .0008, ax + ra + .0008]
    zs = sorted(z for z in zs if a - 1e-6 <= z <= b + 1e-6); o = [zs[0]]
    for z in zs[1:]:
        if z - o[-1] > 5e-4: o.append(z)
    return o
def bas(z, ax):
    y0 = gh + .01
    if ax is not None and abs(z - ax) < ra: y0 = max(y0, rw + math.sqrt(max(0, ra * ra - (z - ax) ** 2)))
    e = clip((abs(z) - (L / 2 - .28)) / .28); return max(y0, gh + .01 + .07 * e * e)
tt = lambda y: clip((y - bl) / (rf - bl), -.2, 1.2)
xB = lambda z: X(bl - .028, min(max(z, zc), zR - .175)) - .03
GX = lambda y, z: lerp(xB(z), G1, tt(y)) + .018 * math.sin(pi * clip(tt(y))) * (1.6 if arc > .04 else 1)
zaF = lambda y: lerp(zc + .055, z1 + .02, tt(y)); zrB = (lambda y: lerp(zt - .075, z2 - .035, tt(y)))
dehx = lambda s: (lambda c: (s, .15, 0)); miroir = lambda g, s: [[(p[0] * s, p[1], p[2]) for p in r] for r in g]
pan = {k: Sac() for k in ('capot', 'toit', 'coffre', 'porteG', 'porteD', 'aileAVG', 'aileAVD', 'aileARG', 'aileARD')}; base, glace, doubl, mot, hab, capx = (Sac() for _ in range(6)); S1 = dict(solide=E, biseau=B, seg=1)
def tole(p, g, d, **k): cuire(pan[p], nettoyer(surf(g)), dehors=d, **dict(S1, **k))
AVA, ARR = (lambda c: (0, 0, -1)), (lambda c: (0, 0, 1))
def ruban(s, y0, y1, a, b, col, mr, ep=.004, n=14, sac=None, m2=4): # bande qui épouse le flanc
    f0 = y0 if callable(y0) else (lambda z: y0); f1 = y1 if callable(y1) else (lambda z: y1)
    if b - a > .04: cuire(sac or base, surf([miroir([[(X(lerp(f0(z), f1(z), k / m2), z) + ep, lerp(f0(z), f1(z), k / m2), z) for k in range(m2 + 1)] for z in np.linspace(a, b, n)], s)]), col, mr, solide=-(ep + .004) if ep > .002 else 0, biseau=.002 if ep > .002 else 0, seg=1, dehors=dehx(s))

# ------------------------------------------------------------ optiques : position et taille
lw, lh = {0: (.172, .172), 1: (.245, .165), 2: (.33, .165), 3: (.34, .1)}[ref['phare']]; rond = ref['phare'] == 0; ytF = YT(zF + .002); yl = gh + .105
if C['pod']: px = W / 2 - (.225 if C['pod'] == 1 else .25); py = m['nose'] + (.03 if C['pod'] == 1 else -.045); pz = zF + (.10 if C['pod'] == 1 else .03)
else: px = WZ(zF) - .085 - lw / 2; py = min(m['nose'] - .14 if lh > .12 else 9, ytF - .010 - lh / 2); pz = zF + (.0 if not rond else .012)
fw, fb, ft = {0: (.16, .084, .118), 1: (.19, .09, .09), 2: (.22, .075, .075), 3: (.25, .059, .059)}[ref['feu']]; ytR = YT(zR - .002); fx = WZ(zR) - .055 - fw / 2; fy = (ytR - .014 - ft) if K != 'bicorps' and K != 'van' else min(tail - .2, ytR - .036 - ft)
if K == 'benne': fy = bl - .16
npos = {'phareG': [-px, py, pz], 'phareD': [px, py, pz], 'feuG': [-fx, fy, zR], 'feuD': [fx, fy, zR]}
for k in ('roueAVG', 'roueAVD', 'roueARG', 'roueARD', 'freinAVG', 'freinAVD', 'freinARG', 'freinARD'): npos[k] = [pos[k][0], rw, pos[k][2]]
fmax = WZ(zF) - .02
def face_av(x, y): return (x, y, zF + .003 - .016 * (1 - min(1, abs(x) / fmax) ** 3) * (.4 + .6 * math.sin(pi * clip((y - Y(.3)) / .45))))
def contour(z, f, y0, r, x0): # bord extérieur d'une face, calé sur le flanc
    xe = lambda y: X(y, z) + .001; ys = YT(z) - r; return [(x0, y0)] + [(xe(y), y) for y in np.linspace(y0, ys, 7)] + [(xe(ys) - r + r * math.cos(a), ys + r * math.sin(a)) for a in (.3, .6, .9, 1.2, pi / 2)] + [(x0, ys + r)]
def cercle(x, y, r, n=28): return [np.array((x + math.cos(k / n * 2 * pi) * r, y + math.sin(k / n * 2 * pi) * r)) for k in range(n)]

# ------------------------------------------------------------ flancs
hy = rf - .024; F = lambda z, y: (GX(y, z), y, z); xi = px - lw / 2 - .012 if not C['pod'] else .02
def fenetre(a, b, r=None): # vitre entre deux bords obliques a(y), b(y)
    y0, y1 = bl + .03, hy - .035; r = r or C['carre']
    if b(y1) - a(y1) < .09: # vitre en pointe
        y = y1
        while y > y0 and b(y) - a(y) < .07: y -= .004
        if y < y0 + .05: return None
        return arrondi([(a(y0), y0), (b(y0), y0), (b(y), y), (a(y), y)], [r * .6, r * .7, .02, .02])
    return arrondi([(a(y0), y0), (b(y0), y0), (b(y1), y1), (a(y1), y1)], [r * .7, r * .8, r * 1.1, r])
for s, n in ((-1, 'G'), (1, 'D')):
    AV, PO, AR = 'aileAV' + n, 'porte' + n, 'aileAR' + n
    tole(AV, [miroir([coupe(z, bas(z, zA)) for z in colonnes(zF + .002, d1 - gap, zA)], s)], dehx(s))
    if not C['pod']:
        trou = cercle(px, py, .088) if rond else arrondi([(px - lw / 2, py - lh / 2), (px + lw / 2, py - lh / 2), (px + lw / 2, py + lh / 2), (px - lw / 2, py + lh / 2)], .02); tole(AV, [miroir(cadre(contour(zF + .002, face_av, yl, R0, xi), trou, face_av), s)], AVA)
    else:
        g = contour(zF + .002, face_av, yl, R0, 0); xs_ = [q for q in g[1:-1]]; tole(AV, [miroir([[face_av(x * k / 6, y) for k in range(7)] for x, y in xs_], s)], AVA)
        rr = .102; tour(pan[AV], None, [(-.018, rr - .012), (-.022, rr - .004), (-.012, rr), (.05, rr + .002), (.16, rr * .93), (.30, rr * .72), (.42, rr * .40), (.47, .01)], 40, 'z', s * px, py, pz, ang=80); tour(base, '#0c0d0e', [(-.012, .098), (.05, .09), (.05, 0)], 28, 'z', s * px, py, pz, mr=RUB)
    # portière
    lo = gh + .098; zs = colonnes(d1 + gap, d2 - gap, None, 14); lig = lambda z: [(X(lerp(lo, bl - .028, k / 14), z), lerp(lo, bl - .028, k / 14), z) for k in range(15)] + [(X(bl - .028, z) - .028 + .028 * math.cos(a), bl - .028 + .028 * math.sin(a), z) for a in (.4, .8, 1.2, pi / 2)] + [(xB(z) - .004, bl + .001, z)]
    tole(PO, [miroir([lig(z) for z in zs], s)], dehx(s)); vit = []
    if K != 'cabrio':
        q = lambda y, o: max(zaF(y) + o, d1 + gap + o - .034 if d1 > zaF(y) else -9); ylib = [y for y in np.linspace(bl + .004, hy, 9)]
        ext = [(q(bl + .004, .034), bl + .004), (d2 - gap, bl + .004), (d2 - gap, hy)] + [(q(y, .034), y) for y in ylib[::-1][:-1]]; v = fenetre(lambda y: q(y, .092), lambda y: d2 - .04); vit.append(v); cuire(pan[PO], nettoyer(surf([miroir(cadre(ext, v, F), s)])), solide=.022, biseau=B, seg=1, dehors=dehx(s))
        ycr = [y for y in np.linspace(bl + .004, hy, 13) if zaF(y) < d1 - .004]
        if d1 - zaF(bl) > .3: # petite vitre fixe devant la portière
            ext = [(zaF(bl + .004) + .02, bl + .004), (d1 - gap, bl + .004), (d1 - gap, hy), (zaF(hy) + .02, hy)]; v = fenetre(lambda y: zaF(y) + .075, lambda y: d1 - .04); vit.append(v); cuire(pan[AV], nettoyer(surf([miroir(cadre(ext, v, F), s)])), solide=.022, biseau=B, seg=1, dehors=dehx(s))
        elif len(ycr) > 1: cuire(pan[AV], nettoyer(surf([miroir([[F(lerp(zaF(y) + .01, d1 - gap, k / 3), y) for k in range(4)] for y in ycr], s)])), solide=.022, dehors=dehx(s))
    # aile arrière
    large = lambda z: .05 + (.09 * sst((z - (zt - .27)) / .2) if K in ('bicorps', 'van') else 0)
    if K == 'benne':
        yf = gh + .34; g = [coupe(z, bas(z, zB), .05) for z in colonnes(d2 + gap, zR - .002, zB)]; tole(AR, [miroir(g, s)], dehx(s)); xi_ = lambda z: X(bl - .028, z) - .078; tole(AR, [miroir([[(xi_(z), lerp(bl + .001, yf, k / 4), z) for k in range(5)] for z in np.linspace(zt + .03, zR - .012, 12)], s)], dehx(-s), solide=.008)
        boite(base, '#1a1c1e', s * (xi_(zB) - .07), yf + .06, zB, .16, .14, .62, mr=PLA, r=.03)
    else: tole(AR, [miroir([coupe(z, bas(z, zB), large(z)) for z in colonnes(d2 + gap, zR - .002, zB)], s)], dehx(s))
    tole(AR, [miroir([[(X(y, z) + (.004 if y < gh + .09 else 0), y, z) for y in (gh + .005, gh + .022, gh + .045, gh + .07, gh + .091)] for z in colonnes(zA + ra + .012, d2 + gap - .001, None, 10)], s)], dehx(s))
    if K != 'cabrio':
        ext = [(d2 + gap, bl + .004), (zrB(bl + .004), bl + .004)] + [(zrB(y), y) for y in np.linspace(bl + .03, hy, 5)] + [(d2 + gap, hy)]; mg = {'bicorps': .12, 'malle': .13}.get(K, .1); br = lambda y: zrB(y) - mg * (1 - .12 * tt(y))
        if K in ('van', 'benne') or (br(bl + .03) - d2 < .2): cuire(pan[AR], nettoyer(surf([miroir([[F(lerp(d2 + gap, zrB(y), k / 8), y) for k in range(9)] for y in np.linspace(bl + .004, hy, 8)], s)])), solide=.022, biseau=B, seg=1, dehors=dehx(s))
        else:
            zs_ = [d2 + gap]; zf_ = br(bl + .03); nb = C['vitres'] if zf_ - d2 > 1.0 else 1
            if nb == 2: zp = d2 + (zf_ - d2) * (.60 if ID != 'nomade' else .5); cells = [(lambda y: d2 + .042, lambda y: zp - .022, d2 + gap, zp), (lambda y: zp + .022, br, zp, None)]
            else: cells = [(lambda y: d2 + .042, br, d2 + gap, None)]
            for a, b, e0, e1 in cells:
                ex = [(e0, bl + .004), (e1, bl + .004), (e1, hy), (e0, hy)] if e1 else [(e0, bl + .004)] + ext[1:-1] + [(e0, hy)]; v = fenetre(a, b)
                if v: vit.append(v); cuire(pan[AR], nettoyer(surf([miroir(cadre(ex, v, F), s)])), solide=.022, biseau=B, seg=1, dehors=dehx(s))
                else: cuire(pan[AR], nettoyer(surf([miroir([[F(lerp(e0, zrB(y), k / 8), y) for k in range(9)] for y in np.linspace(bl + .004, hy, 8)], s)])), solide=.022, biseau=B, seg=1, dehors=dehx(s))
        rr = .055; cuire(pan[AR], nettoyer(surf([miroir([[(GX(y, zrB(y)) - rr + rr * math.cos(a), y, zrB(y) + rr * math.sin(a) * 1.05) for a in [k / 8 * pi / 2 for k in range(9)]] for y in [lerp(bl - .012, hy, k / 13) for k in range(14)]], s)])), dehors=lambda c: (s, 0, 1), **S1)
    # face arrière autour du feu
    FR = lambda x, y: (x, y, zR - .003 + .004 * (1 - min(1, x / WZ(zR)) ** 2)); tr = arrondi([(fx - fw / 2 + .0005, fy - fb), (fx + fw / 2 - .0005, fy - fb), (fx + fw / 2 - .0005, fy + ft), (fx - fw / 2 + .0005, fy + ft)], .012); ex = contour(zR - .002, FR, yl, R0 if MALLE else .028, fx - fw / 2 - .0185); tole(AR, [miroir(cadre(ex, tr, FR), s)], ARR)
    for v in vit:
        cuire(glace, nettoyer(surf([miroir(vitre(v, lambda z, y: (GX(y, z) - .010, y, z)), s)])), dehors=dehx(s)); tube(base, CHROME if RETRO else CAOUT, [(s * (GX(p[1], p[0]) - .004), p[1], p[0]) for p in dense(v, .05)], .0065, 6, True, CHR if RETRO else RUB)
    if K != 'cabrio':
        tube(pan['toit'], None, [(s * (GX(y, zaF(y)) - .012), y, zaF(y) + .004) for y in [lerp(bl - .03, rf - .012, k / 10) for k in range(11)]], .025, 14, False, plat=.85)
        tube(base, CHROME if RETRO else NOIR, [(s * (GX(hy, z) + .003), hy + .002, z) for z in [lerp(z1 + .02, z2 - .03, k / 12) for k in range(13)]], .0055, 6, False, CHR if RETRO else RUB)
    # habillage du flanc
    a1, a2 = zA + ra + .03, zB - ra - .03; de = C['deco']; ym = Y(.545)
    seg3 = ((a1, d1 - .02), (d1 + .02, d2 - .02), (d2 + .02, a2))
    if de in ('baguette', 'large'):
        h_ = .022 if de == 'baguette' else .06
        for a, b in seg3: ruban(s, ym - h_, ym + h_, a, b, NOIR, PLA, .008)
    if de == 'chrome':
        for a, b in seg3: ruban(s, ym - .014, ym + .014, a, b, NOIR, PLA, .006); ruban(s, ym + .004, ym + .010, a, b, CHROME, CHR, .009)
    if de == 'jonc':
        for a, b in ((zF + .25, zA - ra - .03),) + seg3 + ((zB + ra + .03, zR - .2),): ruban(s, Y(.62), Y(.62) + .010, a, b, CHROME, CHR, .006, m2=2)
    if de == 'lance': # flèche chromée des années 50
        yy = lambda z: Y(.63) - .05 * math.sin(clip((z - zF) / L) * pi); 
        for a, b in ((zF + .3, zA - ra * .2), (zA + ra * .2, d1 - .01), (d1 + .01, d2 - .01), (d2 + .01, zR - .28)): ruban(s, lambda z: yy(z) + .06, lambda z: yy(z) + .075 + .018 * clip((z - zF) / L), a, b, CHROME, CHR, .009, 24)
        ruban(s, gh + .02, gh + .075, a1, d2, CHROME, CHR, .007)
    if de == 'bicolore': # deux tons du van
        for a, b in ((zF + .16, d1 - .01), (d1 + .01, d2 - .01), (d2 + .01, zR - .2)): ruban(s, bl - .26, bl - .20, a, b, '#efe9da', (0, .25), .0015, 26); ruban(s, bl - .195, bl - .185, a, b, CHROME, CHR, .005, 26, m2=2)
    if C['fausse']: # ligne de la porte arrière
        zp = min(zB - ra * .28, z2 + .35 if MALLE else 9); pts = [(X(y, zp), y, zp) for y in np.linspace(bl - .03, rw + math.sqrt(max(.001, (ra + .02) ** 2 - (zp - zB) ** 2)), 9)]; y9 = pts[-1][1]; th = math.atan2(y9 - rw, zp - zB)
        for k in range(1, 9): t = lerp(th, pi - .02, k / 8); z_, y_ = zB + math.cos(t) * (ra + .02), rw + math.sin(t) * (ra + .02); pts.append((X(y_, z_), max(gh + .1, y_), z_))
        tube(base, '#050505', [(s * (p[0] - .0008), p[1], p[2]) for p in pts], .0022, 5, mr=RUB)
    def poignee(zp):
        yp = bl - .115; hx = X(yp, zp)
        if C['poignee'] == 'noir': boite(base, '#0b0c0d', s * (hx - .003), yp, zp, .016, .05, .15, mr=PLA, r=.006); boite(base, NOIR, s * (hx + .011), yp + .005, zp + .005, .014, .026, .125, mr=PLA, r=.006)
        elif C['poignee'] == 'chrome': tube(base, CHROME, [(s * hx, yp, zp - .07), (s * (hx + .024), yp + .002, zp - .055), (s * (hx + .027), yp + .002, zp), (s * (hx + .024), yp + .002, zp + .055), (s * hx, yp, zp + .07)], .0085, 8, mr=CHR, plat=.7); boite(base, CHROME, s * (hx + .001), yp, zp + .062, .006, .03, .03, mr=CHR, r=.003)
        else: boite(base, '#0a0b0c', s * (hx - .002), yp + .06, zp + .02, .01, .02, .1, mr=PLA, r=.004)
    poignee(d2 - .13)
    if C['fausse']: poignee(min(zB - ra * .28, z2 + .35 if MALLE else 9) - .12)
    boite(base, NOIR, s * (X(bl - .175, d2 - .1) + .001), bl - .175, d2 - .1, .004, .016, .016, mr=CHR, r=.001)
    # rétroviseur
    rz, ry = max(zc + .235, d1 + .12 if d1 - zc < .3 else zc + .2), bl + .075; gx = GX(bl + .03, rz) if K != 'cabrio' else X(bl - .03, rz) - .01
    if RETRO:
        tube(base, CHROME, [(s * (gx - .01), bl + .005, rz + .02), (s * (gx + .05), bl + .05, rz + .01), (s * (gx + .10), ry + .005, rz)], .007, 8, mr=CHR); tour(base, CHROME, [(-.045, .0), (-.04, .022), (-.02, .046), (.004, .056), (.010, .053)], 28, 'z', s * (gx + .125), ry + .02, rz, mr=CHR); tour(base, '#c5d2d8', [(.007, .052), (.008, 0)], 28, 'z', s * (gx + .125), ry + .02, rz, mr=(1, .03))
    else:
        tube(base, NOIR, [(s * (gx - .01), bl + .03, rz + .01), (s * (gx + .05), bl + .045, rz), (s * (gx + .1), ry, rz)], .012, 8, mr=PLA); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); big = 1.25 if gh > .35 else 1
        for v in bm.verts: v.co = Vector((math.copysign(abs(v.co.x) ** .6, v.co.x) * .078 * big, math.copysign(abs(v.co.y) ** .6, v.co.y) * .055 * big, min(v.co.z, .25) * .062))
        cuire(pan[PO] if C['retro'] == 'caisse' else base, bm, None if C['retro'] == 'caisse' else NOIR, PLA, mat=M(s * (gx + .135), ry + .012, rz)); boite(base, '#c5d2d8', s * (gx + .135), ry + .012, rz + .016, .126 * big, .086 * big, .003, mr=(1, .03), r=.001, seg=1)
    yk = min(Y(.6), YT(zF + .3) - R0 - .03)
    if not RETRO: boite(base, '#e07b12', s * (X(yk, zF + .3) + .002), yk, zF + .3, .01, .032, .075, mr=(0, .15), r=.004)
    elif not C['pod']: tour(base, CHROME, [(-.0, .034), (-.012, .032), (-.016, .026)], 24, 'z', s * px, max(yl + .05, py - .15) if py - .15 > yl + .03 else yl + .035, zF + .002, mr=CHR); tour(base, '#e07b12', [(-.012, .027), (-.022, .018), (-.024, 0)], 24, 'z', s * px, max(yl + .05, py - .15) if py - .15 > yl + .03 else yl + .035, zF + .002, mr=(0, .12))
    # passages de roue
    for z in (zA, zB):
        if gh > .3 or C.get('chromes') or ID in ('mistral', 'bison'): # contour d'aile
            hc = ID in ('fleche', 'bison'); q0, q1 = (.0, .014) if hc else (.0, .042); cuire(base, surf([miroir([[(X(rw + math.sin(t) * (ra + r_), z + math.cos(t) * (ra + r_)) + (.004 if hc else .010) * (1 - k * .5), rw + math.sin(t) * (ra + r_), z + math.cos(t) * (ra + r_)) for k, r_ in enumerate((q0 + .0005, (q0 + q1) / 2, q1))] for t in np.linspace(.0 if gh < .3 else .06, pi - (.0 if gh < .3 else .06), 33)], s)]), CHROME if hc else '#1c1e20', CHR if hc else (0, .6), solide=-.014, biseau=.003, seg=1, dehors=dehx(s))
        cuire(base, surf([miroir([[(lerp(X(rw + ra, z) - .016, W / 2 - .36, v), rw + math.sin(t) * (ra - .004), z + math.cos(t) * (ra - .004)) for v in (0, .3, .7, 1)] for t in np.linspace(-.07, pi + .07, 27)], s)]), '#0e0f10', RUB, plat=True); cuire(base, surf([miroir([[(W / 2 - .36, rw + math.sin(t) * ra * q, z + math.cos(t) * ra * q) for q in (0.01, .5, 1)] for t in np.linspace(-.07, pi + .07, 27)], s)]), '#0e0f10', RUB, plat=True)
    if C.get('ouie') and zB - ra - .04 - d2 > .1: # prises d'air latérales
        a, b = d2 + .025, zB - ra - .035; y0, y1 = Y(.44), Y(.74); f = lambda z, y: (X(y, z) + .007, y, z); q = arrondi([(a, y0), (b, y0 + .02), (b, y1), (a, y1 - .03)], .02); cuire(base, nettoyer(surf([miroir(vitre(q, f, 14), s)])), '#060707', RUB, dehors=dehx(s)); tube(base, NOIR, [(s * f(*p)[0], p[1], p[0]) for p in dense(q, .04)], .005, 6, True, PLA)
        for i in range(5): y = lerp(y0 + .03, y1 - .04, i / 4); boite(base, NOIR, s * (X(y, (a + b) / 2) + .011), y, (a + b) / 2, .016, .012, b - a - .02, ry=-s * math.atan2(X(y, b - .02) - X(y, a + .02), b - a - .04) * -1, rz=s * .4, mr=PLA, r=.003, seg=1)
    if C.get('basdec'): ruban(s, gh + .012, gh + .07, a1, a2, '#141517', (0, .4), .014, 10)

# ------------------------------------------------------------ capot
def xc(z): r = RE(z); return X(YT(z) - r, z) - r - .05 - gap
def capot(u, z):
    a = abs(u); y = YT(z) + C['bombe'] * (1 - u * u) * sst((z - zF) / .3 + .15)
    if C['nerf']: y += .0075 * sst((.66 - a) / .05) * sst((z - zF - .1) / .12) * sst((zc - .06 - z) / .1)
    if ID == 'bison': y += .02 * sst((.36 - a) / .08) * sst((z - zF - .3) / .25) * sst((zc - .1 - z) / .2)
    if ID in ('coccina', 'imperatrice', 'riviera'): y += .006 * math.exp(-(u / .035) ** 2) * sst((z - zF - .1) / .2)
    return (u * xc(z), y, z)
zs = colonnes(zF + .006, zc + .012, None, 22); us_ = np.linspace(-1, 1, 41); g = [[capot(u, z) for u in us_] for z in zs]; g.insert(0, [(p[0], p[1] - .022, p[2] - .003) for p in g[0]]); TR = Matrix.Translation((0, -bl, -zc)); tole('capot', [g], lambda c: (0, 1, 0), mat=TR)
cuire(doubl, surf([[[(p[0] * .9, p[1] - .024 - .006 * (i % 4 == 0), p[2]) for i, p in enumerate(r)] for r in g[4:-3]]]), '#1b1c1e', (0, .95), dehors=lambda c: (0, -1, 0), mat=TR)
sur = lambda f, d: (lambda u, v: (lambda p: (p[0], p[1] + d, p[2]))(f(u, v)))
if C.get('bandes') and m.get('stripe'):
    for s in (-1, 1): cuire(capx, surf([[[sur(capot, .0032)(s * u, z) for u in np.linspace(.07, .24, 5)] for z in colonnes(zF + .03, zc + .004, None, 30)]]), m['stripe'], (0, .2), dehors=lambda c: (0, 1, 0), mat=TR)
if C.get('prise'):
    zz = lerp(zF, zc, .52); y = capot(0, zz)[1]; pe = math.atan2(capot(0, zz - .2)[1] - capot(0, zz + .2)[1], .4); boite(capx, '#141517', 0, y + .016, zz, .40, .06, .46, rx=pe, mr=(0, .45), r=.025, mat=TR); boite(capx, '#040404', 0, y + .022 + math.sin(pe) * .228, zz - .226, .34, .032, .012, mr=RUB, r=.008, mat=TR)
if C.get('mascotte'): tube(capx, CHROME, [(0, capot(0, z)[1] + .006 + .02 * sst((zF + .5 - z) / .3), z) for z in np.linspace(zF + .12, zc - .1, 12)], .009, 8, mr=CHR, mat=TR); tour(capx, CHROME, [(-.07, .002), (-.04, .014), (.02, .018), (.07, .004)], 20, 'z', 0, capot(0, zF + .15)[1] + .05, zF + .15, mr=CHR, mat=TR); [boite(capx, CHROME, s * .035, capot(0, zF + .15)[1] + .055, zF + .18, .06, .006, .05, ry=-s * .5, rz=s * .3, mr=CHR, r=.002, mat=TR) for s in (-1, 1)]
if C['sigle'] if 'sigle' in C else 0: y = capot(0, zF + .05)[1]; tube(capx, CHROME, [(math.cos(k / 24 * 2 * pi) * .026, y + .045 + math.sin(k / 24 * 2 * pi) * .026, zF + .05) for k in range(24)], .003, 6, True, CHR, TR); boite(capx, CHROME, 0, y + .012, zF + .05, .006, .03, .006, mr=CHR, r=.002, mat=TR)
if ID in ('coccina',): boite(capx, CHROME, 0, capot(0, zF + .1)[1] + .012, zF + .11, .1, .016, .03, mr=CHR, r=.006, mat=TR)

# ------------------------------------------------------------ pavillon ou capote
def toitf(u, v):
    z = lerp(z1 - .004, z2 + .004, v); a = abs(u); fl_ = .86; xr = G1; e = abs(2 * v - 1); bow = -.045 * (1 - u * u) if v < .5 else .02 * (1 - u * u); z += bow * sst(e * 1.6 - .6); yb = H - .004 - .03 * e ** 6 - .010 * e ** 2 + arc * (1 - e ** 2.4) * (1 - .55 * u * u)
    if a < fl_: q = a / fl_; return (math.copysign(xr - .05, u) * q, yb - .016 * q * q, z)
    an = (a - fl_) / (1 - fl_) * pi / 2; h = yb - .016 - (rf - .02); return (math.copysign(xr - .05 + .056 * math.sin(an), u), rf - .02 + h * math.cos(an), z)
if K != 'cabrio':
    us = sorted(set([round(x, 5) for x in np.linspace(-.86, .86, 19)] + [k * (.86 + .14 * i / 7) for i in range(8) for k in (-1, 1)])); vs = sorted(set(np.linspace(0, 1, 20)) | {.01, .025, .975, .99}); cuire(pan['toit'], nettoyer(surf([[[toitf(u, v) for u in us] for v in vs]])), solide=.018, biseau=.004, seg=1, dehors=lambda c: (0, 1, 0))
    cuire(hab, surf([[[(lambda p: (p[0] * .965, p[1] - .03, p[2]))(toitf(u, v)) for u in np.linspace(-.97, .97, 13)] for v in np.linspace(.02, .98, 10)]]), '#b9b09c', (0, .95), dehors=lambda c: (0, -1, 0))
    if C.get('bandes') and m.get('stripe'):
        for s in (-1, 1): cuire(base, surf([[[sur(toitf, .0022)(s * u, v) for u in np.linspace(.07, .24, 5)] for v in np.linspace(.02, .98, 16)]]), m['stripe'], (0, .2), dehors=lambda c: (0, 1, 0))
else: cuire(pan['toit'], nettoyer(surf([[[((u * (xB(zt) - .05)), bl + .012 + math.sin(clip(v) * pi) ** .7 * .12 * (1 - abs(u) ** 6 * .6) + .006 * math.sin(v * 5 * pi), lerp(zt - .26, zt + .03, v)) for u in np.linspace(-1, 1, 25)] for v in np.linspace(0, 1, 21)]])), dehors=lambda c: (0, 1, 0), **S1)
# ------------------------------------------------------------ pare-brise, lunette
def PB(u, y): w = GX(y, zaF(y)) - .03; return (u * w, y, zaF(y) - .062 * (1 - u * u) - .002)
def ell(poly, r, sx): return [np.array((q[0] / sx, q[1])) for q in arrondi([(a * sx, b) for a, b in poly], r)]
def etend(poly, sx, pas=.05): return [np.array((q[0] / sx, q[1])) for q in dense([np.array((a * sx, b)) for a, b in poly], pas)]
def dalle(poly, f, sx, n=9): t = etend(poly, sx); c = np.mean(np.array(t), 0); g = [[f(*(c + (q - c) * k / n)) for k in range(n + 1)] for q in t]; g.append(g[0]); return g
wv = ell([(-.985, bl + .012), (.985, bl + .012), (.985, rf - .012), (-.985, rf - .012)], .05 if not RETRO else .075, .62)
cuire(glace, nettoyer(surf([dalle(wv, PB, .62)])), dehors=lambda c: (0, .4, -1)); tube(base, CAOUT, [PB(*q) for q in etend(wv, .62)], .012, 8, True, RUB)
if RETRO or K == 'cabrio': tube(base, CHROME, [tuple(Vector(PB(*q)) + Vector((0, .003, -.008))) for q in etend(wv, .62)], .0065 if K != 'cabrio' else .014, 8, True, CHR)
def HY(y): return zrB(y) + .055 * 1.05
def LN(u, y): w = GX(y, zrB(y)) - .062; return (u * w, y + (.018 * (1 - u * u) * math.sin(pi * clip(tt(y))) if K == 'malle' else 0), HY(y) + .028 * (1 - u * u))
if K != 'cabrio':
    PL = 'coffre' if K in ('bicorps', 'van') else 'toit'; y0, y1 = bl + .008, rf - .012; ext = [(-1, y0), (1, y0), (1, y1), (-1, y1)]; mu = .9 if K != 'benne' else .86; e0 = .052 if K != 'benne' else .06; e0 = min(e0, (rf - bl) * .16); lun = ell([(-mu * C.get('lun', 1), bl + e0), (mu * C.get('lun', 1), bl + e0), ((mu - .015) * C.get('lun', 1), rf - .055), (-(mu - .015) * C.get('lun', 1), rf - .055)], .05 if K != 'malle' or not RETRO else .065, .58); SX = .58
    cuire(pan[PL], nettoyer(surf([cadre([(a * SX, b) for a, b in ext], [(q[0] * SX, q[1]) for q in lun], lambda a, y: LN(a / SX, y))])), solide=.02, biseau=B, seg=1, dehors=lambda c: (0, .5, 1))
    cuire(glace, nettoyer(surf([dalle(lun, lambda u, y: (lambda p: (p[0], p[1] - .004, p[2] - .008))(LN(u, y)), .58)])), dehors=lambda c: (0, .4, 1)); tube(base, CHROME if RETRO else CAOUT, [LN(*q) for q in etend(lun, .58)], .0075, 8, True, CHR if RETRO else RUB)
    if C.get('persienne'):
        for i in range(7):
            y = lerp(rf - .05, bl + .06, i / 6); cuire(base, surf([[[(lambda p: (p[0] * .93, p[1] + .012 + .006 * v, p[2] + .012 + (.085 if z2 < zt - .5 else .03) * (v - .5)))(LN(u, y)) for u in np.linspace(-1, 1, 11)] for v in (1, 0)]]), '#131416', (0, .4), solide=.008, biseau=.002, seg=1, dehors=lambda c: (0, 1, .3))
fxx = fx - fw / 2 - .0185 - gap; relief = lambda y: .006 * sst((y - Y(.62)) / .03) - .02 * sst((Y(.46) - y) / .1)
if K in ('bicorps', 'van'):
    ybf = gh + .16; prof = [(bl + .008, HY(bl + .008)), (bl - .012, HY(bl) + .012), (bl - .03, zt + .012), (bl - .055, zR - .02), (bl - .075, zR - .009), (bl - .10, zR - .004)]; tole('coffre', [[[(u * (GX(bl, zt) - .07 if i < 3 else lerp(GX(bl, zt) - .07, min(WZ(zR) - .03, GX(bl, zt)), (i - 2) / 3)), y, z + .02 * (1 - u * u)) for u in np.linspace(-1, 1, 23)] for i, (y, z) in enumerate(prof)]], lambda c: (0, .4, 1))
    tole('coffre', [[[(u * fxx, y, zR - .004 + .012 * (1 - u * u) + relief(y)) for u in np.linspace(-1, 1, 17)] for y in np.linspace(bl - .105, ybf, 20)]], ARR)
    if K == 'van': tube(base, '#050505', [(0, y, (HY(y) + .029 if y > bl else zR + .009)) for y in [bl + e0, bl + .01]] + [(0, y, zR + .010 + relief(y)) for y in np.linspace(bl - .10, ybf, 8)], .0025, 5, mr=RUB); boite(base, NOIR, .05, bl - .2, zR + .018, .06, .022, .022, mr=PLA, r=.006)
    else: boite(base, CHROME if RETRO else NOIR, 0, tail - .155, zR + .014, .2, .026, .02, mr=CHR if RETRO else PLA, r=.006)
elif MALLE:
    ybf = gh + .16
    def malle(u, z): return (u * xc(z), YT(z) + (.022 if not arc else .06) * (1 - u * u) * sst((zR - z) / .25 + .2), z)
    zs = colonnes(zt + (.012 if K == 'malle' else .035), zR - .006, None, 18); g = [[malle(u, z) for u in np.linspace(-1, 1, 33)] for z in zs]; g.append([(p[0], p[1] - .022, p[2] + .003) for p in g[-1]]); tole('coffre', [g], lambda c: (0, 1, 0))
    tole('coffre', [[[(u * fxx, y, zR - .004 + .012 * (1 - u * u) + relief(y) * .7) for u in np.linspace(-1, 1, 17)] for y in np.linspace(ytR - .016, ybf, 16)]], ARR)
    if C.get('bandes') and m.get('stripe'):
        for s in (-1, 1): cuire(base, surf([[[sur(malle, .0032)(s * u, z) for u in np.linspace(.07, .24, 5)] for z in colonnes(zt + .02, zR - .03, None, 18)]]), m['stripe'], (0, .2), dehors=lambda c: (0, 1, 0))
    if C.get('levre'): cuire(base, surf([[[(u * xc(zR - .1) * 1.04, YT(zR - .09) + (.024 * (1 - u * u)) + h_, zR - .11 + w_) for u in np.linspace(-1, 1, 17)] for h_, w_ in ((-.004, -.06), (.022, .0), (.045, .06), (.03, .062), (-.02, .05))]]), '#17181a', (0, .4), biseau=.004, seg=1, plat=False)
    if RETRO: boite(base, CHROME, 0, ytR - .06, zR + .012, .12, .02, .024, mr=CHR, r=.006)
else: # benne et ridelle
    yf = gh + .34; ybf = gh + .16; xw = X(bl - .028, zR - .2) - .078; tole('coffre', [[[(u * fxx, y, zR + .004 * (1 - u * u) - .010 * sst((.8 - abs(u)) / .05) * sst((y - Y(.52)) / .02) * sst((bl - .05 - y) / .02)) for u in np.linspace(-1, 1, 41)] for y in np.linspace(bl + .002, ybf, 26)]], ARR); tole('coffre', [[[(u * xw, y, zR - .045) for u in (-1, 0, 1)] for y in (bl + .002, yf)]], AVA, solide=.006); tole('coffre', [[[(u * fxx, bl + .003, z) for u in (-1, 0, 1)] for z in (zR - .046, zR - .002)]], lambda c: (0, 1, 0), solide=.006)
    cuire(base, surf([[[(u * xw, yf + .006 * (1 if int((u + 1) * 12) % 2 else 0), z) for u in np.linspace(-1, 1, 49)] for z in (zt + .03, zR - .05)]]), '#1a1c1e', (0, .8), dehors=lambda c: (0, 1, 0)); cuire(base, surf([[[(u * xw, y, zt + .03) for u in (-1, 0, 1)] for y in (yf, bl)]]), '#1a1c1e', (0, .8), dehors=ARR); boite(base, NOIR, 0, bl - .07, zR + .006, .16, .03, .022, mr=PLA, r=.006)
    for s in (-1, 1): tube(base, '#202326', [(s * (xw - .03), yf, zt + .1), (s * (xw - .03), bl + .1, zt + .1), (s * (xw - .09), rf + .02, zt + .1), (0, rf + .045, zt + .1)], .026, 12, mr=(0, .4)); tube(base, '#202326', [(s * (xw - .05), rf - .08, zt + .1), (s * (xw - .03), bl + .04, zt + .55)], .022, 10, mr=(0, .4))
    for y, z, h_ in ((yf + .13, zR - .5, 0), (yf + .13, zR - .5, 1)):
        for k in range(3): boite(base, '#8a6a45', .22, yf + .05 + k * .085, zR - .32 - h_ * .4, .56, .06, .018, mr=(0, .85), r=.003)
        if not h_:
            for sx in (-1, 1):
                for k in range(3): boite(base, '#7d5f3d', .22 + sx * .28, yf + .05 + k * .085, zR - .52, .018, .06, .4, mr=(0, .85), r=.003)
cuire(base, surf([[[(u * (WZ(zR) - .05), lerp(ybf + .012, gh + .005, v), zR - .03 - .05 * v) for u in np.linspace(-1, 1, 9)] for v in (0, .5, 1)]]), '#141517', PLA, solide=.01, dehors=ARR)

# ------------------------------------------------------------ calandre
cal = C['cal']; y0b, y1b = yl, ytF - .012; hf = y1b - y0b
def carre(w, y0, y1, r=.012): return arrondi([(-w / 2, y0), (w / 2, y0), (w / 2, y1), (-w / 2, y1)], r)
def ovale(w, y0, y1, n=36): cy, ry = (y0 + y1) / 2, (y1 - y0) / 2; return [np.array((math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * w / 2, cy + math.copysign(abs(math.sin(t)) ** .75, math.sin(t)) * ry)) for t in np.linspace(0, 2 * pi, n + 1)[:-1]]
gmax = 2 * xi - .016 if not C['pod'] else .5; g1 = min(py + lh / 2, y1b - .008) if not C['pod'] else y1b - .02; g0 = max(yl + .02, py - lh / 2 - .01) if not C['pod'] else yl + .02
trou = {'lames': lambda: carre(gmax, g0, g1), 'rouge': lambda: carre(gmax, g0, g1), 'chrome': lambda: carre(min(gmax, .78), g0, g1), 'verticale': lambda: carre(min(gmax, .58), g0 - .03, g1 + .003, .03), 'fentes': lambda: carre(min(gmax, .78), g0, g1), 'barres': lambda: carre(min(gmax, .86), g0 - .06, g1, .04), 'ovale': lambda: ovale(min(gmax, .30), g0 + .04, g1 - .02), 'large': lambda: carre(gmax, g0 - .02, g1, .02), 'maille': lambda: carre(gmax, g0 + .015, g1 - .01, .03), 'bouche': lambda: ovale(min(gmax, .74), g0 - .015, g1 - .015), 'couronne': lambda: ovale(.80, yl + .03, y1b - .03), 'ferme': lambda: carre(gmax, g0, g1), 'bas': None, 'nez': None, 'rond': None}[cal]
FC = lambda x, y: face_av(x, y); xe_ = xi if not C['pod'] else 0
def fond(t, prof=.03, col='#070808'): cuire(base, nettoyer(surf([vitre(t, lambda x, y: (x, y, zF + prof))])), col, RUB, dehors=AVA)
def cerne(t, col, r, mr): tube(base, col, [FC(*q) for q in dense(t, .05)], r, 8, True, mr)
if not C['pod']:
    ext = [(-xi + .001, y0b), (0, y0b), (xi - .001, y0b), (xi - .001, YT(zF + .002)), (0, YT(zF + .002)), (-xi + .001, YT(zF + .002))]
    if trou: tole('aileAVG', [cadre(ext, trou(), FC)], AVA)
    else: tole('aileAVG', [[[FC(u * (xi - .001), y) for u in np.linspace(-1, 1, 17)] for y in np.linspace(y0b, YT(zF + .002), 8)]], AVA)
dans = lambda t, y: max([abs(p[0]) for p in dense(t, .01) if abs(p[1] - y) < .012] or [0])
if trou:
    t = trou(); yy = [p[1] for p in t]; a, b = min(yy), max(yy); w = max(p[0] for p in t) * 2; fond(t, .03 if not C['pod'] else -.002); av = .0 if not C['pod'] else -.012
    if cal in ('lames', 'rouge', 'maille', 'large', 'ferme'):
        n = {'lames': 6, 'rouge': 6, 'maille': 5, 'large': 9, 'ferme': 5}[cal]
        for i in range(n): boite(base, NOIR if cal != 'ferme' else '#c3c9cc', 0, lerp(a + .018, b - .018, i / (n - 1)), zF + .010, w - .012, .012 if cal != 'large' else .006, .026, rx=.35, mr=(0, .38) if cal != 'ferme' else CHR, r=.004, seg=1)
        if cal in ('maille', 'large'):
            for i in range(int(w / .035)): boite(base, NOIR, -w / 2 + .02 + i * .035, (a + b) / 2, zF + .014, .004, b - a - .014, .014, mr=PLA, r=.001, seg=1)
        cerne(t, {'rouge': '#c22418', 'lames': NOIR}.get(cal, CHROME), .008 if cal != 'rouge' else .006, {'rouge': BRI, 'lames': (0, .35)}.get(cal, CHR))
    elif cal == 'chrome':
        for i in range(7): boite(base, CHROME, 0, lerp(a + .014, b - .014, i / 6), zF + .008, w - .01, .009, .022, mr=CHR, r=.003, seg=1)
        boite(base, CHROME, 0, (a + b) / 2, zF + .004, .014, b - a - .01, .02, mr=CHR, r=.004); cerne(t, CHROME, .010, CHR)
    elif cal in ('verticale', 'couronne'):
        n = 23 if cal == 'verticale' else 27
        for i in range(n):
            x = lerp(-w / 2 + .02, w / 2 - .02, i / (n - 1)); ys = [p[1] for p in dense(t, .008) if abs(p[0] - x) < .009]
            if ys and max(ys) - min(ys) > .02: boite(base, CHROME, x, (max(ys) + min(ys)) / 2, zF + .008 + av, .008, max(ys) - min(ys) - .008, .024, mr=CHR, r=.003, seg=1)
        cerne(t, CHROME, .016, CHR)
        if cal == 'verticale': boite(base, CHROME, 0, (a + b) / 2, zF + .002, .016, b - a, .022, mr=CHR, r=.005)
    elif cal == 'fentes':
        for i in range(8): x = lerp(-w / 2, w / 2, (i + .0) / 7); boite(pan['aileAVG'], None, x * .985, (a + b) / 2, zF + .008, .045, b - a + .01, .024, r=.01)
    elif cal == 'barres':
        for i in range(3): boite(base, CHROME, 0, lerp(a + .035, b - .035, i / 2), zF + .002, w - .02, .042, .03, mr=CHR, r=.012)
        cerne(t, CHROME, .013, CHR)
    elif cal in ('ovale', 'bouche'):
        for i in range(5 if cal == 'ovale' else 6): y = lerp(a + .02, b - .02, i / (4 if cal == 'ovale' else 5)); ww = dans(t, y); boite(base, CHROME, 0, y, zF + .010, max(.02, ww * 2 - .01), .006, .016, mr=CHR, r=.002, seg=1)
        if cal == 'bouche':
            for i in range(17): x = lerp(-w / 2 + .03, w / 2 - .03, i / 16); ys = [p[1] for p in dense(t, .008) if abs(p[0] - x) < .009]; boite(base, CHROME, x, (max(ys) + min(ys)) / 2, zF + .014, .005, max(ys) - min(ys) - .006, .012, mr=CHR, r=.002, seg=1)
        cerne(t, CHROME, .010, CHR)
    ec = {'rouge': '#c22418', 'lames': '#c22418', 'large': '#1f4fa0', 'ferme': '#1c6b3a', 'maille': '#e0b020', 'chrome': '#1f4fa0', 'barres': '#101214'}.get(cal)
    if ec: boite(base, CHROME, 0, (a + b) / 2, zF - .012, .062, .036, .012, mr=CHR, r=.005); boite(base, ec, 0, (a + b) / 2, zF - .0185, .048, .024, .004, mr=BRI, r=.002)
yec = lambda y: FC(0, y)[2]
if cal == 'rond': ye = (yl + ytF) / 2 + .06; tour(base, CHROME, [(.004, .135), (-.010, .132), (-.014, .120), (-.008, .112)], 40, 'z', 0, ye, yec(ye), mr=CHR); [tube(base, CHROME, [(sx * .085, ye + .068, yec(ye) - .008), (sx * .02, ye - .085, yec(ye) - .010)], .009, 8, mr=CHR) for sx in (-1, 1)]; tube(base, CHROME, [(-.075, ye + .02, yec(ye) - .010), (.075, ye + .02, yec(ye) - .010)], .008, 8, mr=CHR); [boite(base, '#0a0b0c', 0, yl + .03 + i * .024, yec(yl + .03 + i * .024) + .0, .62, .010, .012, mr=PLA, r=.003) for i in range(4)]
if cal in ('bas', 'nez'): ye = ytF - .045; tour(base, CHROME, [(.002, .032), (-.006, .031), (-.008, .025)], 28, 'z', 0, ye, yec(ye), mr=CHR); tour(base, '#c22418' if cal == 'nez' else '#e0b020', [(-.006, .026), (-.008, 0)], 24, 'z', 0, ye, yec(ye), mr=BRI)
if cal == 'nez': [[boite(base, CHROME, sx * .24, yl + .035 + i * .014, yec(yl + .05) - .002, .11, .006, .012, mr=CHR, r=.002, seg=1) for i in range(4)] for sx in (-1, 1)]
# jupe avant
jw = WZ(zF) - .035; cuire(base if not C['pod'] else pan['aileAVG'], surf([[[(u * jw, lerp(yl + .015, gh - .005, v), zF + .012 + .05 * v + .03 * u * u) for u in np.linspace(-1, 1, 11)] for v in np.linspace(0, 1, 4)]]), None if C['pod'] else NOIR, PLA, solide=.01, biseau=.003, seg=1, dehors=AVA)
if not C['pod']: [boite(base, '#060606', (i - 2) * .16 * jw / .57, gh + .05, zF + .024, .13 * jw / .57, .03, .02, mr=PLA, r=.006) for i in range(5)]
if cal == 'bas': # bouclier plongeant : lame et entrées d'air
    cuire(base, surf([[[(u * (WZ(zF + .1) + .01), gh - .035 + .012 * v, zF - .10 + .16 * abs(u) ** 3 + .12 * v) for u in np.linspace(-1, 1, 21)] for v in (0, .5, 1)]]), '#121315', (0, .35), solide=.014, biseau=.004, seg=1, dehors=lambda c: (0, 1, 0))
# baie de pare-brise et essuie-glaces
cuire(base, surf([[[(lambda p: (p[0], lerp(bl - .012, bl + .012, v), lerp(zc + .014, p[2] + .012, v)))(PB(u, bl + .01)) for u in np.linspace(-1, 1, 21)] for v in (0, .5, 1)]]), NOIR, PLA, solide=.012, biseau=.003, seg=1, dehors=lambda c: (0, 1, 0))
for x0, x1 in ((.12, -.46), (.55, -.02)):
    x0, x1 = x0 * W / 1.56, x1 * W / 1.56; hw_ = W / 2 - .1; hh = min(.045, (rf - bl) * .1); q0 = PB(x0 / hw_, bl + .015); b0 = [Vector(PB(lerp(x0 - .04, x1, k / 8) / hw_, bl + hh + .012 * math.sin(k / 8 * pi))) + Vector((0, .014, -.014)) for k in range(9)]; cE = CHROME if RETRO else NOIR; tube(base, cE, [(x0, bl + .012, q0[2] - .02), tuple(lerp(Vector((x0, bl + .012, q0[2] - .02)), b0[4], .5) + Vector((0, .012, -.008))), tuple(b0[4])], .0055, 6, mr=CHR if RETRO else PLA); tube(base, CAOUT, [tuple(b) for b in b0], .0055, 6, mr=RUB)
# monogrammes
nom = m['name'].split(' ')[0]
if K == 'benne': texte(pan['coffre'], 'FERMIER', .13, M(0, Y(.70), zR + .0005), None, ep=.007)
else:
    yn = {'bicorps': tail - .125, 'van': bl - .19}.get(K, ytR - .055); xn = min(.24, fxx - .10); texte(base, nom, .048, M(-xn, yn, zR + .0135 + relief(yn) - .003)); 
    if C['badge']: texte(base, C['badge'], .038, M(xn + .02, yn, zR + .0135 + relief(yn) - .003))
if K != 'cabrio' and not RETRO: tube(base, NOIR, [(-.27 * W, H - .012 + arc * .1, z1 + .06), (-.275 * W, H + .10, z1 + .18), (-.28 * W, H + .22, z1 + .3)], .0028, 5, mr=PLA); boite(base, NOIR, -.27 * W, H - .012 + arc * .1, z1 + .06, .03, .018, .045, mr=PLA, r=.006)
if RETRO: x = X(bl - .06, zc - .12) - .06; tube(base, CHROME, [(x, YT(zc - .12), zc - .12), (x + .02, bl + .5, zc + .06)], .0025, 5, mr=CHR)

# ------------------------------------------------------------ accessoires
if C.get('galerie') == 'rails':
    for s in (-1, 1):
        tube(base, NOIR if ID == 'familia' else '#b9c0c4', [(s * (G1 - .075), H + .045, z) for z in np.linspace(z1 + .12, z2 - .1, 8)], .014, 10, mr=PLA if ID == 'familia' else (1, .3))
        for z in (z1 + .14, (z1 + z2) / 2, z2 - .12): boite(base, NOIR, s * (G1 - .075), H + .012, z, .03, .06, .06, mr=PLA, r=.01)
if C.get('galerie') == 'panier':
    y = H + .075; xx = G1 - .05; a, b = z1 + .15, z2 - .12
    tube(base, '#1b1d1f', [(p[0], y, p[1]) for p in dense(arrondi([(-xx, a), (xx, a), (xx, b), (-xx, b)], .06), .12)], .012, 8, True, PLA); tube(base, '#1b1d1f', [(p[0], y + .07, p[1]) for p in dense(arrondi([(-xx, a), (xx, a), (xx, b), (-xx, b)], .06), .12)], .010, 8, True, PLA)
    for i in range(7): z = lerp(a, b, i / 6); tube(base, '#1b1d1f', [(-xx, y + .07, z), (-xx, y, z), (0, y - .002, z), (xx, y, z), (xx, y + .07, z)], .008, 6, mr=PLA)
    for s in (-1, 1): [boite(base, '#1b1d1f', s * xx, H + .025, z, .03, .09, .05, mr=PLA, r=.008) for z in (a + .1, b - .1)]
if C.get('secours'):
    z, y = zR + .125, bl - .20; f = lambda q: .20 + (q - .172) / .108 * .15; tour(base, '#17181a', [(k_ * .95, f(r_)) for k_, r_ in [(-.060, .172), (-.0735, .205), (-.071, .247), (-.052, .2745), (-.03, .279), (.03, .279), (.052, .2745), (.071, .247), (.0735, .205), (.060, .172)]], 56, 'z', 0, y, z, mr=(0, .88)); tour(base, '#c3c9cc', [(.055, .2), (.03, .17), (.045, .09), (.05, 0)], 40, 'z', 0, y, z, mr=(1, .3)); tour(base, '#22262a', [(-.13, .06), (.0, .06)], 20, 'z', 0, y, z)
if C.get('buffle'):
    zz = zF - .165
    for s in (-1, 1): tube(base, '#b9c0c4', [(s * .36, gh + .05, zF - .02), (s * .36, gh + .12, zz), (s * .36, gh + .62, zz), (s * .30, gh + .74, zz + .01), (0, gh + .76, zz + .01)], .027, 12, mr=(1, .2)); tube(base, '#b9c0c4', [(s * .36, gh + .5, zz), (s * .62, gh + .44, zz + .03), (s * .66, gh + .28, zz + .06)], .02, 10, mr=(1, .2)); tour(base, NOIR, [(.05, .02), (.03, .085), (-.012, .092), (-.02, .085)], 28, 'z', s * .17, gh + .62, zz - .03, mr=PLA); tour(base, '#fff1b8', [(-.016, .084), (-.026, .05), (-.028, 0)], 28, 'z', s * .17, gh + .62, zz - .03, mr=(0, .1)); tube(base, '#1a1c1e', [(s * (W / 2 + .03), gh - .01, z) for z in np.linspace(zA + ra + .08, zB - ra - .08, 8)], .042, 12, mr=PLA, plat=.7)
    tube(base, '#b9c0c4', [(-.36, gh + .34, zz), (.36, gh + .34, zz)], .022, 12, mr=(1, .2)); boite(base, '#141618', 0, H + .055, z1 + .12, G1 * 1.5, .075, .08, mr=PLA, r=.015); [boite(base, '#fff1b8', (i - 2.5) * G1 * .24, H + .055, z1 + .078, G1 * .21, .055, .012, mr=(0, .1), r=.006) for i in range(6)]
if C.get('becquet') == 'toit': cuire(base, surf([[[(u * (G1 - .02), H - .012 + h_ - .01 * u * u, z2 + w_) for u in np.linspace(-1, 1, 15)] for h_, w_ in ((-.01, -.05), (.006, .03), (.0, .17), (-.018, .165), (-.03, .02))]]), '#17181a', (0, .4), biseau=.004, seg=1)
if C.get('anti'):
    for s in (-1, 1): tour(base, NOIR, [(.04, .02), (.02, .068), (-.016, .074), (-.022, .068)], 28, 'z', s * .32, gh + .20, zF - .135, mr=PLA); tour(base, '#ffe58a', [(-.018, .067), (-.028, .04), (-.03, 0)], 28, 'z', s * .32, gh + .20, zF - .135, mr=(0, .1))
if C.get('aileron'):
    ya = YT(zR - .15) + .155; hw_ = W / 2 - .08; bm = surf([[[(u * hw_, ya + h_ - .03 * abs(u) ** 6, zR - .13 + w_) for u in np.linspace(-1, 1, 21)] for h_, w_ in ((.0, -.15), (.022, -.09), (.030, .0), (.034, .12), (.018, .12), (.004, .0), (-.008, -.09), (.0, -.15))]]); cuire(base, bm, '#141517', (0, .3))
    for s in (-1, 1): boite(base, '#141517', s * hw_, ya + .0, zR - .14, .018, .11, .31, mr=(0, .3), r=.008); cuire(base, surf([[[(s * (hw_ * .62 + .012 * q), y, lerp(zR - .20, zR - .11, k) + .05 * (y - ya + .2) * 1.5) for k in (0, .5, 1)] for y in np.linspace(YT(zR - .15) - .02, ya + .015, 5)] for q in (-1, 1)]), '#141517', (0, .3), plat=True, solide=.006)
if C.get('camper'):
    yc = H + arc + .0; [boite(base, c_, 0, yc + h_, (z1 + z2) / 2 + .15, G1 * 1.7 * k_, e_, 2.1 * k_, mr=(0, .5), r=.04) for c_, h_, e_, k_ in (('#e9e4d4', .035, .11, 1), ('#dcd5c0', .10, .04, .93))]; tube(base, CHROME, [(-X(bl, -.0) - .0, bl + .0, .0), (-X(bl, 0) - .0, bl, .01)], .002, 4, mr=CHR); boite(base, '#2f6f7a', -(G1 + .06), H - .03, .55, .09, .09, 1.9, mr=(0, .8), r=.03)
if ID == 'comete' or ID == 'foudre': # diffuseur, sorties
    for i in range(6): boite(base, '#0d0e0f', (i - 2.5) * .16, gh + .02, zR + .02, .012, .10, .16, mr=PLA, r=.003)
    for s in (-1, 1): tour(base, CHROME, [(-.05, .04), (.05, .042), (.054, .038), (.05, .034), (-.05, .032)], 28, 'z', s * .16, gh + .075, zR + .11, mr=CHR); tour(base, '#050505', [(.03, .033), (.03, 0)], 24, 'z', s * .16, gh + .075, zR + .11, mr=RUB)
if ID == 'riviera' or ID == 'imperatrice': boite(base, '#6b3a20', 0, bl - .02, zt - .30, 2 * xB(zt) - .06, .03, .16, mr=(0, .5), r=.012)

# ------------------------------------------------------------ mécanique, limitée au volume disponible sous le capot
def cage(v):
    if v.z < zc + .02:
        lim = X(min(max(v.y, gh + .1), YT(v.z) - R0), max(v.z, zF)) - .03; x = max(-lim, min(lim, v.x)); y = min(v.y, YT(max(v.z, zF)) - (.028 if abs(x) > xc(max(v.z, zF)) * .8 else .012)) if v.y > gh + .3 else v.y; return Vector((x, y, max(v.z, zF + .045)))
    return v
dedans = lambda r: r['m'][14] < zc + .05 and r['m'][13] > gh + .06 or r['t'] == 'TubeGeometry'
CAGE[0] = cage; prims(base, P['base'], lambda r: r['sk'] == 0 and not dedans(r)); prims(mot, P['base'], lambda r: r['sk'] == 0 and dedans(r)); CAGE[0] = None
# ------------------------------------------------------------ pare-chocs : une bande qui enveloppe la caisse
rp = ref['parechoc']; q = Sac(); zp0 = zF - .02; dep = .118; rec = max(.05, min(.235, zA - ra - zF + .02 - .035, zR - zB - ra + .02 - .035)); chro = rp == 1; hw = max(X(gh + .1, zF + rec - .02), X(gh + .1, zR - rec + .02)) + .014; n_ = 5.2 if C['ca'] < .1 else 3.4; pl = []
for k in range(57):
    t = k / 56 * pi; c, s_ = math.cos(t), math.sin(t); pl.append((math.copysign(abs(c) ** (2 / n_), c) * hw, rec - (rec + dep) * abs(s_) ** (2 / n_)))
pl = [p for i, p in enumerate(pl) if i == 0 or math.hypot(p[0] - pl[i - 1][0], p[1] - pl[i - 1][1]) > .004]
if chro: prf = [(-.02, -.052), (-.006, -.05), (.004, -.034), (.008, -.012), (.004, .0), (.008, .012), (.006, .034), (-.004, .05), (-.02, .053), (-.026, .044), (-.016, .0), (-.026, -.044), (-.02, -.052)]
elif rp == 3 and gh < .3: prf = [(-.02, -.078), (.004, -.084), (.012, -.07), (.002, -.045), (-.002, .0), (-.006, .04), (-.02, .062), (-.06, .068), (-.075, .06), (-.075, -.07), (-.02, -.078)]
else: prf = [(-.012, -.078), (-.004, -.082), (.0, -.074), (.0, -.022), (-.003, -.018), (-.006, -.018), (-.006, .018), (-.003, .018), (.0, .022), (-.001, .058), (-.006, .072), (-.018, .08), (-.055, .083), (-.075, .08), (-.075, -.07), (-.012, -.078)]
if gh > .35: prf = [(d, y * 1.35) for d, y in prf]
def balaye(prf, pl):
    g = []
    for i, (x, z) in enumerate(pl):
        a, b_ = pl[max(0, i - 1)], pl[min(len(pl) - 1, i + 1)]; t = np.array([b_[0] - a[0], b_[1] - a[1]]); t = t / (np.linalg.norm(t) + 1e-9); nn = (t[1], -t[0]); s = 1 if nn[0] * x + nn[1] * (z - rec) > 0 else -1; g.append([(x + nn[0] * s * d, y, z + nn[1] * s * d) for d, y in prf])
    return g
cb, mb = (CHROME, CHR) if chro else (('#1b1d1f', (0, .32)) if rp == 3 else ('#23262a', (0, .55)) if rp == 2 else (GRIS, (0, .62))); cuire(q, surf([balaye(prf, pl)]), cb, mb)
if not chro and not (rp == 3 and gh < .3): cuire(q, surf([balaye([(-.006, -.0165), (.0035, -.013), (.0035, .013), (-.006, .0165)], pl[2:-2])]), CHROME if rp == 3 else CAOUT, CHR if rp == 3 else (0, .5))
for i in (0, -1): e = balaye(prf, pl)[i]; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in e[:-1]]); cuire(q, bm, cb, mb, plat=True)
if chro:
    for s in (-1, 1): boite(q, CHROME, s * .36, .012, -dep - .010, .045, .15, .045, mr=CHR, r=.018); boite(q, CAOUT, s * .36, .012, -dep - .034, .02, .10, .008, mr=RUB, r=.004); boite(q, '#2b2f33', s * .3, 0, -.03, .05, .05, .16, mr=PLA, r=.006)
# ------------------------------------------------------------ habitacle
ps = pos['siege']; rs = ref['siege']; T, T2 = TIS[rs]; msg = (0, .42) if rs == 3 else (0, .9); dy = bl - .9; siege(hab, rs, M(-ps[0], ps[1], ps[2])); zq = min(zB - .3, z2 - .42) if K != 'benne' else 0; zq = zq if K not in ('van', 'benne', 'cabrio') and zq - ps[2] > .55 else None; yf0 = min(gh + .03, ps[1] - .085)
if zq is not None:
    wb = min(W - .46, 2 * X(gh + .4, zq) - .3, W - .78 if zq + .3 > zB - ra else 9); coussin(hab, T, 0, ps[1], zq, wb, .16, .46, mr=msg); coussin(hab, T, 0, ps[1] + .26, zq + .25, wb, .5, .13, .18, mr=msg)
zfin = {'cabrio': zt - .2, 'benne': zt - .02}.get(K, min(zB + .1, zR - .5)); zm = min(zfin, zB - ra - .02); boite(hab, '#2b2926', 0, yf0, (zc + .2 + zm) / 2, W - .13, .03, zm - zc - .2, mr=(0, .95), r=.005, seg=1)
if zfin > zm + .02: boite(hab, '#2b2926', 0, yf0, (zm + zfin) / 2, W - .75, .03, zfin - zm, mr=(0, .95), r=.005, seg=1)
if K == 'malle' or K == 'bicorps': za_ = (zq + .33) if zq is not None else ps[2] + .45; zb_ = zt - .03 if K == 'malle' else zR - .12; boite(hab, '#33302b', 0, bl - .06, (za_ + zb_) / 2, 2 * X(bl - .1, zb_) - .16, .02, max(.1, zb_ - za_), mr=(0, .9), r=.006, seg=1); boite(hab, '#2b2926', 0, (yf0 + bl) / 2 - .03, za_, W - .34, bl - yf0 - .06, .02, mr=(0, .95), r=.005, seg=1)
if K in ('van',): boite(hab, '#8b8f92', 0, (yf0 + rf) / 2, d2 + .12, 2 * G1 - .02, rf - yf0 - .06, .02, mr=(0, .6), r=.005, seg=1)
if K in ('cabrio', 'benne'): boite(hab, '#2b2926', 0, (yf0 + bl) / 2, zfin, 2 * X(bl - .2, zfin) - .1, bl - yf0, .02, mr=(0, .95), r=.005, seg=1)
if ID == 'nomade': boite(hab, '#a9855a', .27, .75, 1.35, .45, .75, .9, mr=(0, .6), r=.01); boite(hab, '#d8d2c4', .27, 1.135, 1.35, .47, .025, .92, mr=(0, .4), r=.008); [boite(hab, '#e6dcc4', sx * .62, 1.45, 1.8, .3, .4, .02, mr=(0, .95), r=.004) for sx in (-1, 1)]
pt = [(.52, .30), (.60, .37), (.72, .40), (.80, .385), (.838, .34), (.85, .26), (.862, .08)]; bois = RETRO and m['tier'] > 2; cdash = '#24221f' if not RETRO else '#2a2622'
cuire(hab, surf([[[(u * (X(y + dy, zc + .3) - .07), y + dy, zc + z + .05 * u * u) for u in np.linspace(-1, 1, 15)] for y, z in pt]]), cdash, (0, .7), solide=.012, biseau=.004, seg=1, dehors=lambda c: (0, .5, 1))
if bois or rs == 3: cuire(hab, surf([[[(u * (X(y + dy, zc + .3) - .12), y + dy, zc + z + .006 + .05 * u * u) for u in np.linspace(-1, 1, 15)] for y, z in ((.68, .397), (.72, .402), (.76, .398))]]), '#5a3218', (0, .25), dehors=ARR)
wx = P['wheel'][0]; coussin(hab, '#1b1a18', wx, .855 + dy, zc + .265, .36, .13, .2, e=.4, mr=(0, .65)); boite(hab, '#1b1a18', .05, .69 + dy, zc + .4, .2, .2, .03, mr=PLA, r=.01); boite(hab, '#0a0b0c', .05, .74 + dy, zc + .418, .17, .05, .006, mr=(0, .3), r=.003)
for i in range(3): tour(hab, CHROME if RETRO else '#0e0f10', [(0, 0), (0, .016), (.012, .014), (.012, 0)], 16, 'z', .0 + i * .05, .66 + dy, zc + .415, mr=CHR if RETRO else PLA)
yl_ = yf0 + .13; boite(hab, '#1b1a18', 0, yl_, zc + .62, .15, .14, .34, mr=PLA, r=.02); tube(hab, CHROME, [(0, yl_ + .06, zc + .6), (.005, yl_ + .2, zc + .63)], .007, 8, mr=CHR); coussin(hab, '#e8e2d0' if RETRO else NOIR, .005, yl_ + .22, zc + .635, .045, .055, .045, e=.8, mr=(0, .3))
for s in (-1, 1): cuire(hab, surf([miroir([[(X(y, z) - .035 - .03 * (y < Y(.62)), y, z) for y in np.linspace(gh + .11, bl - .01, 9)] for z in np.linspace(d1 + .02, d2 - .02, 8)], s)]), {0: '#4a4439', 1: '#2b3a57', 2: '#1d1e20', 3: '#6b3f22'}[rs], (0, .8), dehors=dehx(-s)); boite(hab, '#24221f', s * (X(Y(.66), (d1 + d2) / 2) - .09), Y(.66), (d1 + d2) / 2 + .1, .05, .045, .34, mr=PLA, r=.012)
boite(hab, NOIR, 0, H - .13 if K != 'cabrio' else H - .10, z1 + .03, .19, .055, .025, mr=PLA, r=.01)
vol = Sac(); fin = RETRO; cv, mv = ('#e4dcc6', (0, .3)) if ID in ('imperatrice', 'nomade', 'coccina') else ('#5a2f15', (0, .25)) if RETRO and m['tier'] > 2 else ('#141516', (0, .6)); tube(vol, cv, [(math.cos(k / 48 * 2 * pi) * .185, math.sin(k / 48 * 2 * pi) * .185, 0) for k in range(48)], .0095 if fin else .0145, 10, True, mv)
if fin:
    for t in (0, pi, -pi / 2): tube(vol, CHROME, [(0, 0, -.02), (math.cos(t) * .09, math.sin(t) * .09, -.012), (math.cos(t) * .184, math.sin(t) * .184, 0)], .009, 8, mr=CHR, plat=.4)
    tour(vol, CHROME, [(-.03, .05), (-.008, .046), (.0, .03), (.003, 0)], 28, 'z', mr=CHR)
else:
    coussin(vol, '#141516', 0, 0, -.012, .13, .11, .05, e=.5, mr=(0, .6))
    for t in (.15, pi - .15) + ((-pi / 2,) if m['tier'] > 2 else ()): tube(vol, '#141516', [(math.cos(t) * .05, math.sin(t) * .05 - .01, -.01), (math.cos(t) * .12, math.sin(t) * .1, -.006), (math.cos(t) * .184, math.sin(t) * .184, 0)], .015, 10, mr=(0, .6), plat=.5)

o = {'pos': {k: [round(float(x), 4) for x in v] for k, v in npos.items()}, 'pan': {k: paquet(v, False) for k, v in pan.items()}, 'glace': paquet(glace, False), 'base': paquet(base), 'moteur': paquet(mot), 'hab': paquet(hab), 'doubl': paquet(doubl), 'volant': paquet(vol), 'parechoc': paquet(q)}
if capx.p: o['capx'] = paquet(capx)
open(OUT, 'w').write('// Fabriqué par blender/atelier.py, ne pas modifier à la main\nCars.recu(%s, %s);\n' % (json.dumps(ID), json.dumps(o, separators=(',', ':'))))
print(ID.ljust(12), 'caisse', sum(v['t'] for v in o['pan'].values()), 'chassis', o['base']['t'], 'habitacle', o['hab']['t'], 'moteur', o['moteur']['t'], 'verre', o['glace']['t'], 'Mo %.2f' % (os.path.getsize(OUT) / 1e6))
