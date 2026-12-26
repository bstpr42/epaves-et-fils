"""Bruitages fabriqués par calcul (aucune prise de son) : renvoie {nom: (signal, en_boucle)}"""
import numpy as np
SR=44100; rg=np.random.default_rng(7); T=lambda s:np.arange(int(s*SR))/SR; pi2=2*np.pi
def bruit(s,lo,hi,pente=0,circ=False): # bruit filtré ; boucle parfaite car calculé en cercle
    n=int(s*SR); f=np.fft.rfftfreq(n,1/SR); a=1/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**6)*np.maximum(f,20)**(pente/6.02); x=np.fft.irfft(a*np.exp(1j*pi2*rg.random(len(f))),n); return x/np.sqrt((x**2).mean())
def modes(s,fr,dec,amp,att=.0005): # objet frappé : une somme de résonances amorties
    t=T(s); return sum(a*np.sin(pi2*f*t+rg.random()*6)*np.exp(-t/d) for f,d,a in zip(fr,dec,amp))*np.minimum(1,t/att)
def tole(s,f0,n,d,br=1.): fr=f0*np.sort(1+rg.random(n)**1.4*14); return modes(s,fr,d*(f0/fr)**.45*(.6+rg.random(n)*.8),(f0/fr)**(.55/br)*(.4+rg.random(n)))
env=lambda s,a,d:(lambda t:np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d))(T(s))
def mix(s,*l): # [(instant, signal, volume)]
    o=np.zeros(int(s*SR))
    for t,x,v in l: i=int(t*SR); x=x[:max(0,len(o)-i)]; o[i:i+len(x)]+=x*v
    return o
def boucle(s,l): # évènements posés en cercle
    n=int(s*SR); o=np.zeros(n)
    for t,x,v in l: np.add.at(o,(int(t*SR)+np.arange(len(x)))%n,x*v)
    return o
def passe(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def salle(x,s=.25,v=.25): # petite réverbération
    h=bruit(s,200,5000)*np.exp(-T(s)/(s/5)); h/=np.sqrt((h**2).sum()); n=len(x)+len(h); return np.r_[x,np.zeros(len(h))]+v*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(h,n),n)
def normal(x,c=.8): return x/abs(x).max()*c
def grain(s,f,d): return bruit(s,f*.6,f*1.7)*env(s,.0008,d)
def pas_gravier():
    l=[(0,bruit(.12,60,260)*env(.12,.004,.03),.5)]
    for i in range(34): t=abs(rg.normal(.045,.035))+(.055 if i%3==0 else 0); l.append((t,grain(.03,1200+rg.random()*4200,.002+rg.random()*.005),.12+rg.random()*.5))
    return passe(mix(.26,*l),90,7500)
def pas_dur(): return mix(.16,(0,modes(.12,[95,180,320],[.02,.014,.009],[1,.6,.3]),.8),(0,grain(.05,1700,.006),.35),(.045,grain(.06,2600,.016),.10))
def clic(k): return mix(.09,(0,modes(.08,np.array([2150,3480,5230,7900])*(1+k*.03),[.012,.009,.006,.004],[1,.8,.6,.3]),.7),(0,grain(.02,4500,.002),.5),(.012,modes(.06,[1450,2900],[.007,.005],[.5,.4]),.5))
def verre(s,n): return mix(s,*[(rg.random()**2*s*.7,modes(.16,2600*(1+rg.random(4)*2.2),[.03]*4,rg.random(4)),.25+rg.random()*.4) for _ in range(n)])
def ferraille(s,n,f0): return salle(mix(s,*[((rg.random()**1.8)*s*.6,tole(.5,f0*(.6+rg.random()*1.8),14,.09),.3+rg.random()*.8) for _ in range(n)]),.3,.2)
def choc(): return mix(1.1,(0,modes(.4,[48,76,121],[.09,.06,.04],[1,.8,.5]),1.3),(0,bruit(.5,150,2600)*env(.5,.002,.07),.45),(.0,tole(.9,170,26,.16),.55),(.05,tole(.7,260,20,.1),.4),(.09,bruit(.4,700,5200)*env(.4,.01,.06)*(1+.8*np.sign(np.sin(pi2*61*T(.4)))),.13),(.12,verre(.9,22),.35))
def moteur_elec(s,f,harm,trem=0,prof=0): # demarreur : sifflement cadencé par les compressions
    t=T(s); ph=np.cumsum(f(t))/SR; c=1+prof*np.sin(pi2*trem*t); return sum(a*np.sin(pi2*h*ph) for h,a in harm)*c
def demarreur(ok):
    s=.95 if ok else 1.5; tr=9.5; t=T(s); f=lambda t:210*(1-.13*np.sin(pi2*tr*t))*(np.minimum(1,t/.07)); x=moteur_elec(s,f,[(1,.5),(2,.35),(3,.5),(5,.25),(7,.16),(11,.08)],tr,.45); x+=.55*bruit(s,90,900)*(.5+.5*np.sin(pi2*tr*t))**2+.12*bruit(s,1500,5000)*(.6+.4*np.sin(pi2*tr*t)); e=np.minimum(1,t/.03)*np.minimum(1,(s-t)/(.12 if ok else .25)); return mix(s+.1,(0,modes(.08,[410,1300,2700],[.012,.008,.004],[1,.7,.4]),.7),(.03,x*e,.5),(s-.05,modes(.1,[320,900],[.02,.01],[1,.6]),.0 if ok else .5))
def clac(): return mix(.25,(0,modes(.2,[330,820,1850,3300],[.025,.018,.01,.006],[1,.8,.7,.4]),1),(0,grain(.03,2500,.003),.5),(.07,modes(.15,[290,700],[.02,.012],[1,.6]),.35))
def klaxon(fr,s=.55): t=T(s); x=sum(np.tanh(3.2*np.sin(pi2*f*t+.4*np.sin(pi2*f*2*t)))*a for f,a in fr); x=passe(x,250,3600)+.5*passe(x,1900,2900); return x*np.minimum(1,t/.018)*np.minimum(1,(s-t)/.05)
def grince(s,f0,f1): # charnière : frottement qui accroche
    t=T(s); f=np.linspace(f0,f1,len(t))*(1+.05*np.sin(pi2*7*t)+.02*bruit(s,5,30)); p=np.cumsum(f)/SR; x=(p%1<.12)*1.-.12; return passe(x,500,3200)*np.sin(np.pi*t/s)**.6
def capot(): return salle(mix(.75,(0,modes(.08,[900,2100,3600],[.012,.008,.005],[1,.7,.4]),.5),(.03,grince(.34,34,70),.16),(.36,modes(.3,[72,118,205],[.05,.04,.03],[1,.8,.5]),.9),(.36,tole(.38,240,24,.075),.42)),.2,.12)
def ouvre(): return mix(.5,(0,modes(.1,[760,1700,3100],[.014,.01,.006],[1,.8,.5]),.8),(.045,modes(.1,[520,1350],[.018,.01],[1,.6]),.6),(.09,grince(.3,55,88),.14))
def sol(): return mix(.35,(0,modes(.3,[62,104,170],[.045,.03,.02],[1,.7,.4]),1),(0,bruit(.2,150,1600)*env(.2,.002,.03),.22),*[(.02+rg.random()*.1,grain(.03,2500,.004),.12) for _ in range(9)])
def caisse(): return salle(mix(.95,(0,modes(.06,[1100,2400],[.01,.006],[1,.7]),.5),(.05,bruit(.12,500,3000)*env(.12,.03,.03),.16),(.16,modes(.75,[2093,4190,5630,7040],[.22,.12,.08,.05],[1,.45,.3,.15]),.55),(.23,modes(.7,[2637,5280,7100],[.2,.1,.06],[1,.4,.2]),.45),*[(.2+rg.random()*.3,modes(.1,[4200+rg.random()*2500,8200],[.02,.012],[1,.5]),.13) for _ in range(9)]),.2,.1)
def marteau(): k=lambda:mix(.3,(0,modes(.2,[410,690,1180,2050,3300],[.03,.024,.016,.009,.005],[1,.9,.7,.5,.3]),1),(0,grain(.02,3000,.002),.5)); return salle(mix(.62,(0,k(),1),(.2,k(),.85)),.5,.3)
def aboie(s,f0): # impulsions de la gorge puis résonances de la gueule
    t=T(s); f=f0*(1+.55*np.exp(-t/.05)-.35*t/s)*(1+.03*bruit(s,20,90)); p=np.cumsum(f)/SR; g=((p%1)<.35)*np.sin(np.pi*(p%1)/.35)-.2+.35*bruit(s,400,5000)*np.exp(-t/.05); X=np.fft.rfft(g); fr=np.fft.rfftfreq(len(g),1/SR); H=sum(a/(1+((fr-c)/b)**2) for c,b,a in((560,140,1),(1150,200,.75),(2500,350,.3),(3600,500,.12))); return np.fft.irfft(X*H,len(g))*np.minimum(1,t/.012)*np.exp(-np.maximum(0,t-.07)/.05)
def chien(): return salle(mix(.75,(0,aboie(.24,245),1),(.36,aboie(.26,225),.9)),.3,.18)
def creve(): return mix(1.1,(0,modes(.2,[70,130,260],[.04,.025,.015],[1,.8,.5]),1.2),(0,bruit(.12,300,6000)*env(.12,.0008,.015),.8),(.03,bruit(1,1500,7000)*env(1,.01,.3),.18))
def ponceuse():
    s=2.; t=T(s); x=sum(a*np.sin(pi2*round(h*118*s)/s*t+rg.random()*6) for h,a in((1,.6),(2,.5),(3,.3),(4,.35),(6,.2),(9,.13))); return x*.45+bruit(s,1800,6500,-3)*(.62+.38*np.sin(pi2*round(118*s)/s*t))*.55+bruit(s,300,1200)*.18
def pistolet(): s=2.; t=T(s); return bruit(s,2600,9500)*(1+.08*np.sin(pi2*22*t))*.7+bruit(s,500,1500)*.12
def roule(): return bruit(4,45,420,-4)*.8+bruit(4,500,1500,-3)*.28
def crisse():
    s=1.5; t=T(s); x=0
    for f,a in((930,1),(1010,.7),(1420,.35)): j=np.cumsum(bruit(s,3,25)); j=(j-j[-1]*np.arange(len(j))/len(j))/SR*38; k=round(f*s)/s*t+j; x=x+a*np.tanh(2*np.sin(pi2*k))
    return passe(x,600,4200)*(.8+.2*np.sin(pi2*round(31*s)/s*t))+.35*bruit(s,700,3500)
def pluie():
    s=5.; l=[(rg.random()*s,modes(.03,[2300+rg.random()*4200],[.004],[1]),.10+rg.random()*.3) for _ in range(900)]; return bruit(s,900,9000,-3)*.12+boucle(s,l)+bruit(s,200,900)*.03
def oiseau(k):
    out=[]; t0=0
    for i in range(rg.integers(2,7)):
        d=.05+rg.random()*.09; t=T(d); f0=[3300,4300,2500,5200][k]*(1+rg.random()*.15); f=f0*(1+[.28*np.sin(np.pi*t/d),-.3*t/d,.12*np.sin(pi2*28*t),.35*t/d][k]); out.append((t0,np.sin(pi2*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**1.3,.6+rg.random()*.4)); t0+=d+.02+rg.random()*[.05,.09,.03,.06][k]
    return mix(t0+.1,*out)
def oiseaux(): s=14.; l=[(rg.random()*s,salle(oiseau(rg.integers(0,4)),.6,.5),.08+rg.random()**2*.55) for _ in range(19)]; return boucle(s,l)+bruit(s,120,900,-4)*.012
def grillons():
    s=6.; o=bruit(s,100,700,-4)*.008; t=T(s)
    for f,c,a in((4350,3,.5),(4720,2.5,.33),(3980,3.5,.22)):
        ph=rg.random(); e=((t*c+ph)%1)<.42; o=o+a*np.sin(pi2*round(f*s)/s*t)*e*(.5+.5*np.sin(pi2*round(c*13)*t))**2
    return passe(o,300,9000)
def foule(): # brouhaha : une douzaine de voix floues
    s=7.; o=np.zeros(int(s*SR)); f=np.fft.rfftfreq(len(o),1/SR)
    for v in range(13):
        f0=95+rg.random()*120; l=[]; t0=rg.random()
        while t0<s-.4:
            d=.09+rg.random()*.16; t=T(d); p=np.cumsum(f0*(1+.12*np.sin(3*t+rg.random()*6)))/SR if False else f0*(1+rg.random()*.2)*t; g=np.maximum(0,np.sin(pi2*p))**6-.2; X=np.fft.rfft(g); fr=np.fft.rfftfreq(len(g),1/SR); a,b=300+rg.random()*450,900+rg.random()*1100; l.append((t0,np.fft.irfft(X*(1/(1+((fr-a)/90)**2)+.5/(1+((fr-b)/140)**2)),len(g))*np.sin(np.pi*t/d)**.7,.5+rg.random()*.5)); t0+=d+(.02 if rg.random()<.8 else .4+rg.random()*.9)
        o+=boucle(s,l)*(.4+rg.random()*.6)
    return passe(o,150,2200)
def tous():
    d={'clic0':clic(-1),'clic1':clic(0),'clic2':clic(1),'capot':capot(),'ouvre':ouvre(),'sol':sol(),'ferraille':ferraille(1.1,11,300),'benne':ferraille(1.6,20,190),'choc':choc(),'demarre':demarreur(True),'cale':demarreur(False),'clac':clac(),'klaxon':klaxon([(405,1),(508,.9)]),'klaxon_gros':klaxon([(294,1),(370,1),(440,.6)],.7),'caisse':caisse(),'marteau':marteau(),'chien':chien(),'creve':creve()}
    for i in range(4): d['gravier%d'%i]=pas_gravier()
    for i in range(2): d['pas%d'%i]=pas_dur()
    o={k:(normal(v),False) for k,v in d.items()}
    for k,f in dict(ponceuse=ponceuse,pistolet=pistolet,roule=roule,crisse=crisse,pluie=pluie,oiseaux=oiseaux,grillons=grillons,foule=foule).items(): x=f(); o[k]=(x/max(np.sqrt((x**2).mean())/.12,abs(x).max()/.9),True)
    return o
