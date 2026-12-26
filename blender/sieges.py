"""Sièges : tissu, velours, baquet, cuir."""
from outils import *
TIS = [('#5b5346', '#3e3a33'), ('#33486e', '#24324d'), ('#8a1d18', '#191a1c'), ('#7d4a27', '#5c3519')]
def siege(sac, ri, mat=None):
    T, T2 = TIS[ri]; mr = (0, .42) if ri == 3 else (0, .9)
    if ri == 2: # baquet : coque et bourrelets hauts
        coussin(sac, T, 0, .02, -.01, .30, .11, .46, mat=mat, mr=mr); [coussin(sac, T2, s * .195, .06, 0, .10, .22, .45, mat=mat, mr=mr) for s in (-1, 1)]; coussin(sac, T, 0, .38, .235, .29, .66, .10, .16, mat=mat, mr=mr); [coussin(sac, T2, s * .19, .33, .20, .11, .52, .20, .16, mat=mat, mr=mr) for s in (-1, 1)]; coussin(sac, T2, 0, .70, .30, .25, .16, .10, .14, mat=mat, mr=mr)
        for k in (-.07, .07): boite(sac, '#0b0b0c', k, .57, .222, .07, .03, .02, rx=.16, mr=PLA, r=.008, mat=mat)
        for k in (-.09, -.045, 0, .045, .09): tube(sac, '#5f110d', [(k, .078, -.18), (k, .08, 0), (k, .076, .14)], .0035, 5, mr=mr, mat=mat)
    else:
        coussin(sac, T, 0, .02, -.01, .34, .13, .47, mat=mat, mr=mr); [coussin(sac, T2, s * .195, .035, 0, .095, .16, .46, mat=mat, mr=mr) for s in (-1, 1)]; coussin(sac, T, 0, .33, .235, .33, .52, .12, .16, mat=mat, mr=mr); [coussin(sac, T2, s * .185, .31, .215, .09, .5, .15, .16, mat=mat, mr=mr) for s in (-1, 1)]; coussin(sac, T, 0, .69, .305, .25, .16, .085, .12, mat=mat, mr=mr)
        for s in (-1, 1): tube(sac, CHROME, [(s * .05, .56, .28), (s * .05, .66, .3)], .006, 8, mr=CHR, mat=mat)
        n = 3 if ri == 0 else 5
        for i in range(n): k = (i - (n - 1) / 2) * (.1 if n == 3 else .055); tube(sac, T2, [(k, .088, -.2), (k, .092, 0), (k, .086, .16)], .004, 5, mr=mr, mat=mat)
    boite(sac, '#25282b', 0, -.075, 0, .38, .05, .42, mr=PLA, r=.01, mat=mat)
