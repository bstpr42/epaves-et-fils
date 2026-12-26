"""Prépare les sons bruts (sons/*.mp3) pour le jeu : niveau, présence, boucle sans clic -> ../sons.js"""
import numpy as np, subprocess, base64, json, os
SR=44100; D=os.path.dirname(os.path.abspath(__file__))
def lire(f,extra=''): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{f}.mp3','-ac','1','-ar',str(SR),*(['-af',extra] if extra else []),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
rms=lambda x:np.sqrt((x**2).mean())
def lisse(x): # efface les variations lentes de volume
    e=np.sqrt(np.convolve(np.r_[x[-SR//4:],x,x[:SR//4]]**2,np.ones(SR//2)/(SR//2),'same'))[SR//4:-(SR//4)]; return x/np.maximum(e,1e-6)*e.mean()
def boucle(x,f=.12): # la fin rejoint le début là où les ondes se ressemblent le plus
    n=int(f*SR); best=max(range(0,int(.25*SR),7),key=lambda o:np.dot(x[:n],x[len(x)-n-o:len(x)-o])/(rms(x[len(x)-n-o:len(x)-o])+1e-9)); y=x[:len(x)-best]; w=np.linspace(0,1,n); c=np.dot(x[:n],y[-n:])/(np.linalg.norm(x[:n])*np.linalg.norm(y[-n:])); g=1/np.sqrt(w**2+(1-w)**2+2*w*(1-w)*max(0,c)); t=(y[-n:]*(1-w)+y[:n]*w)*g; return np.r_[t,y[n:-n]],c
def moteur(f,drive,shelf,extra='',bas=180):
    x=lire(f,extra); x=lisse(x-x.mean()); x=x/rms(x)*.2; x=np.tanh(x*drive)/np.tanh(drive); x,c=boucle(x); X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(35/np.maximum(fr,1))**4)*10**(shelf/20*np.clip((np.log2(np.maximum(fr,1)/bas))/2.2,0,1)); x=np.fft.irfft(X,len(x)); x=x/rms(x)*.17; p=abs(x).max(); x=x if p<.95 else np.tanh(x*1.1)/1.1; return x,c
L={'p4_idle':(2.2,3,''),'p4_rev':(2.2,3,''),'v8_idle':(7,20,''),'v8_rev':(8,20,''),'sport_idle':(6,17,''),'sport_rev':(1.6,2,''),'diesel_rev':(2.2,4,''),'diesel_idle':(2.6,9,f'asetrate={int(SR*.42)},aresample={SR}')}
out={}
for k,(d,s,e) in L.items():
    x,c=moteur('diesel_rev' if k=='diesel_idle' else k,d,s,e,70 if k[:2]=='v8' or k=='sport_idle' else 180); 
    if k=='diesel_idle': x,c=boucle(x[:int(4.5*SR)])
    m=int(.1*SR); y=np.r_[x[-m:],x,x[:m]]; r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','96k','-f','mp3','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True).stdout
    X=abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1/SR); j=np.r_[x[-300:],x[:300]]; print(k.ljust(12),'%.2fs raccord %.2f'%(len(x)/SR,c),'saut %.3f (normal %.3f)'%(abs(x[0]-x[-1]),np.percentile(abs(np.diff(x)),99)),'part audible sur portable (>150 Hz) %d%%'%(100*X[fr>150].sum()/X.sum()),'crete %.2f'%abs(x).max(),len(r)//1024,'Ko')
    out[k]={'d':base64.b64encode(r).decode(),'l':round(len(x)/SR,5)}
def coder(y,b): return subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',b,'-f','mp3','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True).stdout
def poser(k,x,lp):
    if lp: m=int(.1*SR); y=np.r_[x[-m:],x,x[:m]]
    else: y=x
    r=coder(y,'64k' if len(x)>5*SR else '96k'); out[k]={'d':base64.b64encode(r).decode(),'l':round(len(x)/SR,5) if lp else 0}; print(k.ljust(12),'%.2fs'%(len(x)/SR),'crete %.2f'%abs(x).max(),'niveau %.0f dB'%(20*np.log10(rms(x))),len(r)//1024,'Ko')
for k in ('piece','porte'): # vraies prises : on coupe le silence et on remet au niveau
    x=lire(k); i=max(0,np.argmax(abs(x)>abs(x).max()*.06)-150); x=x[i:]; x=x/abs(x).max()*.8; x[-800:]*=np.linspace(1,0,800); poser(k,x,False)
x=lisse(lire('jet')); x,_=boucle(x); poser('jet',x/rms(x)*.12,True)
import sys; sys.path.insert(0,D); import bruitages
for k,(x,lp) in bruitages.tous().items(): poser(k,x,lp)
# Voix : une prise par personnage, les répliques sont séparées par des silences ; (nom, début, fin) approximatifs, ajustés sur le son
VOIX={'boss':[('lot',.16,2.3),('commence',3.4,4.3),('mieux1',4.72,5.3),('mieux2',5.75,7.1),('moi',7.6,9.2),('une',9.76,10.8),('deux',11.4,12.35),('adjugee',12.8,13.55),('passe',14.1,15.55),('fin',16.13,18.32)],
'dylan':[('say0',.2,.75),('say1',1.85,2.5),('say2',3.6,4.85),('say3',5.25,6.0),('out',6.45,7.95),('win0',8.5,9.95),('win1',10.6,11.44)],
'vanhove':[('say0',.16,1.15),('say1',2.8,4.1),('say2',5.36,7.0),('say3',8.16,9.0),('out',10.0,11.75),('win0',12.8,13.6),('win1',14.56,15.84)],
'solene':[('say0',.24,1.25),('say1',2.8,3.75),('say2',4.8,5.6),('say3',6.56,7.75),('out',8.64,10.35),('win0',11.08,12.15),('win1',12.92,14.24)],
'marcel':[('repose',.08,1.8),('paie',3.12,4.75),('argent',6.06,7.84)],
'jo':[('say0',.08,2.35),('say1',3.68,7.1),('say2',8.16,10.6),('ok',11.12,14.56)],
'noa':[('cafe',.08,2.35),('say0',3.39,5.4),('say1',6.32,8.8),('say2',9.48,12.1),('say3',12.64,15.4),('say4',16.0,18.75),('say5',19.44,21.68)],
'tilio':[('ok',.08,2.6),('cher',3.92,6.1),('say0',7.5,10.45),('say1',11.7,15.0),('say2',15.68,17.44)]}
for q,l in VOIX.items():
    x=lire('voix/'+q); x=x/np.sqrt(np.mean(x[abs(x)>.02]**2))*.16; e=np.sqrt(np.convolve(x**2,np.ones(441)/441,'same'))
    for k,a,b in l:
        a0,b0=int(max(0,a-.12)*SR),int(min(len(x)/SR,b+.12)*SR); w=np.nonzero(e[a0:b0]>.008)[0]; u=max(0,a0+w[0]-600); v=min(len(x),a0+w[-1]+1500); y=x[u:v].copy()*{'tilio_say0':2.1}.get(q+'_'+k,1); y=np.tanh(y*1.1)/1.1; y[:300]*=np.linspace(0,1,300); y[-900:]*=np.linspace(1,0,900); poser(f'v_{q}_{k}',y,False)
open(f'{D}/../sons.js','w').write('// Sons préparés par sons/montage.py (prises ElevenLabs et bruitages calculés), ne pas modifier à la main\nwindow.SONS='+json.dumps(out,separators=(',',':'))+';\n'); print(os.path.getsize(f'{D}/../sons.js')//1024,'Ko')
