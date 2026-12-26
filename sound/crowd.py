# Makes the crowd: hundreds of separate shouting voices, whistles and horns, in a big hall, mixed with two real public-domain recordings.
import numpy as np,subprocess,sys,os
from scipy.signal import lfilter,fftconvolve,butter,sosfilt,resample_poly
SR=32000; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/s/out'; os.makedirs(OUT,exist_ok=True); R=np.random.default_rng(7)
V={'u':(330,850,2250,3200,4200),'o':(480,900,2400,3300,4300),'a':(820,1250,2650,3500,4500),'A':(950,1500,2800,3700,4700),'e':(560,1850,2550,3500,4500),'i':(310,2250,3000,3700,4600)}
def curve(pts,n): x,y=zip(*pts); return np.interp(np.linspace(0,1,n),x,y)
def smooth(n,hz): s=np.convolve(R.standard_normal(n//160+40),np.ones(5)/5,'same'); s=np.interp(np.arange(n)/160,np.arange(len(s)),s); return s
def voice(dur,vowels,pitch,rough=.5,female=False,att=.06,rel=.35,air=.12):
    """One person. vowels: [(when, letter)], pitch: [(when, Hz)], both with when from 0 to 1."""
    n=int(dur*SR); t=np.arange(n)/SR; f0=curve(pitch,n)*2**((smooth(n,6)*.35+.35*np.sin(6.283*(R.uniform(4.5,6.5)*t+R.random())))/12); f0*=1+rough*.05*np.interp(np.arange(n)/70,np.arange(n//70+2),R.standard_normal(n//70+2))
    ph=np.cumsum(f0)/SR; fr=ph%1; g=np.where(fr<.55,.5-.5*np.cos(np.pi*fr/.55),np.where(fr<.72,np.cos(np.pi*.5*(fr-.55)/.17),0)); g=np.diff(g,prepend=0)*SR/300
    sub=1-rough*.45*(np.floor(ph)%2); g=g*sub; g=np.clip(g*1.4,-1.6,1.6)+air*R.standard_normal(n)*(.4+.6*(fr<.6)); k=1.17 if female else 1.0; k*=R.uniform(.93,1.08); y=np.zeros(n); B=256; z=np.zeros((5,2)); amp=(1,.8,.62,.42,.28)
    ws=[w for w,_ in vowels]; F=np.array([V[v] for _,v in vowels],float)*k; out=[]
    for i in range(0,n,B):
        p=i/n; b=g[i:i+B]; s=0
        for j in range(5):
            f=np.interp(p,ws,F[:,j]); bw=70+f*.055; r=np.exp(-np.pi*bw/SR); a1=-2*r*np.cos(2*np.pi*f/SR); a=[1,a1,r*r]; q,z[j]=lfilter([(1-r)*np.sqrt(1+r*r-2*r*np.cos(4*np.pi*f/SR))],a,b,zi=z[j]); s=s+q*amp[j]
        out.append(s)
    y=np.concatenate(out); e=np.minimum(1,t/att)*np.minimum(1,(dur-t)/rel)**1.4; y*=e*(1+.18*smooth(n,8)); return y/(np.sqrt(np.mean(y*y))+1e-9)
def pick(kind):
    w=R.random()<.32; lo,hi=(330,560) if w else (170,340); p=np.exp(R.uniform(np.log(lo),np.log(hi)))
    if kind=='woo': d=R.uniform(.7,2.1); return voice(d,[(0,'u'),(.25,'u'),(1,'o' if R.random()<.5 else 'u')],[(0,p*.8),(.25,p*1.5),(.7,p*1.35),(1,p*.8)],.25,w,air=.08)
    if kind=='yeah': d=R.uniform(.6,1.7); return voice(d,[(0,'i'),(.14,'e'),(.4,'a'),(1,'a')],[(0,p*.95),(.2,p*1.3),(.6,p*1.15),(1,p*.75)],.6,w)
    if kind=='rah': d=R.uniform(.9,2.6); return voice(d,[(0,'a'),(.5,'A'),(1,'a')],[(0,p),(.2,p*1.35),(.75,p*1.25),(1,p*.8)],.9,w,air=.2)
    if kind=='oi': d=R.uniform(.3,.5); return voice(d,[(0,'o'),(.5,'o'),(1,'i')],[(0,p*1.2),(1,p*.9)],.7,w,.02,.12)
    if kind=='scream': p=R.uniform(650,1050); d=R.uniform(.6,1.6); return voice(d,[(0,'A'),(1,'e')],[(0,p*.8),(.3,p*1.15),(1,p*.85)],.3,True,air=.15)
    if kind=='aww': d=R.uniform(1.0,1.7); return voice(d,[(0,'a'),(.3,'o'),(1,'o')],[(0,p*1.05),(.25,p*1.1),(1,p*.6)],.3,w,.09,.6)
    if kind=='ooh': d=R.uniform(2.0,2.5); return voice(d,[(0,'u'),(.6,'o'),(1,'a')],[(0,p*.62),(.5,p*.85),(1,p*1.45)],.35,w,.5,.12)
def whistle():
    d=R.uniform(.35,.95); n=int(d*SR); t=np.arange(n)/SR; a,b,c=R.uniform(1500,1900),R.uniform(2300,3100),R.uniform(1600,2400); f=curve([(0,a),(.3,b),(.45,b),(.6,a*1.05),(.8,b*1.02),(1,c)] if R.random()<.5 else [(0,a),(.4,b),(1,c)],n)*(1+.006*smooth(n,20)); y=np.sin(6.283*np.cumsum(f)/SR)+.12*np.sin(12.566*np.cumsum(f)/SR)+.05*R.standard_normal(n); return y*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.07)
def horn(d=.9,f=None):
    n=int(d*SR); t=np.arange(n)/SR; f=f or R.uniform(390,470); y=0
    for m in(1,1.005,1.262): ph=np.cumsum(f*m*(1-.05*np.exp(-t*30)))/SR; y=y+np.tanh(4*(2*(ph%1)-1))
    s=butter(2,[350,5200],'band',fs=SR,output='sos'); return sosfilt(s,y)*np.minimum(1,t/.015)*np.minimum(1,(d-t)/.05)
def real(f,rate=1.0):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{HERE}/src/{f}','-ac','1','-ar',str(int(SR/rate)),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); return x/np.sqrt(np.mean(x*x))
_ir=None
def hall(x,wet=.55):
    global _ir
    if _ir is None:
        n=int(2.3*SR); t=np.arange(n)/SR; _ir=[]
        for c in(0,1):
            r=R.standard_normal(n); lo=sosfilt(butter(1,2600,fs=SR,output='sos'),r)*np.exp(-t*2.9); hi=r*np.exp(-t*7)*.35; q=(lo+hi)*np.minimum(1,t/.012); _ir.append(q/np.sqrt((q*q).sum()))
    return np.stack([x[c]*(1-wet*.45)+wet*fftconvolve(x[c],_ir[c])[:x.shape[1]] for c in(0,1)])
class Mix:
    def __init__(s,sec): s.n=int(sec*SR); s.x=np.zeros((2,s.n))
    def add(s,y,at,g=1.,pan=None,far=None):
        i=int(at*SR); pan=R.uniform(-1,1) if pan is None else pan; y=np.asarray(y); 
        if far: y=sosfilt(butter(1,far,fs=SR,output='sos'),y)
        if i<0: y=y[-i:]; i=0
        y=y[:max(0,s.n-i)]; a=(pan+1)*np.pi/4; s.x[0,i:i+len(y)]+=y*g*np.cos(a); s.x[1,i:i+len(y)]+=y*g*np.sin(a)
BANK={}
def bank(k,m):
    if k not in BANK: BANK[k]=[pick(k) for _ in range(m)]
    return BANK[k]
def shout(m,kinds,count,when,gain=1.):
    """count people, each choosing from kinds, starting at when() seconds. Nearer people are louder and brighter."""
    ks=list(kinds); pr=np.array([kinds[k] for k in ks],float); pr/=pr.sum()
    for _ in range(count):
        k=ks[R.choice(len(ks),p=pr)]; b=bank(k,34); y=b[R.integers(len(b))]; q=R.uniform(.9,1.12); y=np.interp(np.arange(0,len(y)-1,q),np.arange(len(y)),y); d=R.random()**.6; m.add(y,when(),gain*(1-.82*d),far=2200+6500*(1-d)**1.5)
def clapping(m,at,sec,g,fi=.05,fo=1.2):
    for r,off,p in((1.0,.5,-.7),(.93,3.1,.7),(1.07,5.2,0)):
        x=real('applause-1.mp3',r); n=int(sec*SR); y=x[int(off*SR):int(off*SR)+n]; t=np.arange(len(y))/SR; m.add(y*np.minimum(1,t/fi)*np.clip((sec-t)/fo,0,1)**1.3,at,g,p)
def save(name,x,peak=.9,loop=0,kbps=112,loud=None):
    if loop: k=int(loop*SR); w=np.sqrt(np.linspace(0,1,k)); x=np.concatenate([x[:,-k:]*w[::-1]+x[:,:k]*w,x[:,k:-k]],1)
    else: k=int(.03*SR); x[:,-k:]*=np.linspace(1,0,k)
    x=x/np.sqrt(np.mean(x**2)); x=np.tanh(x*.32*(loud or 1))*1.0; x*=peak/np.abs(x).max(); p=f'{OUT}/{name}.wav'
    import wave; w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes()); w.close(); print(name,round(x.shape[1]/SR,2),'s')
_R={}
def rec(f,rate=1.0):
    """A stereo recording, sped up or down, evened out to one loudness."""
    if (f,rate) not in _R:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{HERE}/src/{f}.mp3','-ac','2','-ar',str(int(SR/rate)),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).T.astype(float)
        e=np.sqrt(np.convolve((x**2).mean(0),np.ones(8000)/8000,'same'))+1e-3; _R[f,rate]=x/e
    return _R[f,rate]
def bright(x,g): return x+g*sosfilt(butter(2,[1100,5200],'band',fs=SR,output='sos'),x)
def lay(m,f,rate,off,env,g,flip=False,lift=0):
    x=rec(f,rate); i=int(off*SR)%max(1,x.shape[1]-m.n-1); y=x[:,i:i+m.n]; y=y[::-1] if flip else y; n=y.shape[1]; m.x[:,:n]+=(bright(y,lift) if lift else y)*env[:n]*g
def shape(sec,rise,hold,fall,floor=0): t=np.arange(int(sec*SR))/SR; u=np.clip(t/rise,0,1); d=np.clip((t-hold)/fall,0,1); return (u*u*(3-2*u))*((1-d)**1.7*(1-floor)+floor)*np.clip((sec-t)/.25,0,1)
def roar(sec,rise,claps,whist,horns,tail,o=0,size=5):
    """size: how many copies of the real shouting crowd stand side by side."""
    m=Mix(sec); hold=sec-tail; E=shape(sec,rise,hold,tail); late=shape(sec,rise*2.2,hold+.3,tail)
    for k in range(size): lay(m,'shouting',(1.12,1.24,1.0,1.33,1.18,.93,1.28,1.06)[k%8],(12,21,4.5,19.5,8.5,2,14,23)[k%8]-1+o,E,1/np.sqrt(size)*1.25,k%2,6)
    lay(m,'festival',1.0,(9,18,42)[o%3],late,claps*.8); lay(m,'festival',1.07,57,late,claps*.6,True); lay(m,'hall-applause',1.0,6+o*3,late,claps*.8); lay(m,'hall-applause',.94,14,late,claps*.6,True)
    L=np.sqrt((m.x**2).mean())
    for _ in range(whist): m.add(whistle()*L,R.uniform(.25,hold),R.uniform(.3,.8),far=7000)
    for _ in range(horns):
        a=R.uniform(.3,max(.4,hold-1.4)); f=R.uniform(400,470); p=R.uniform(-.9,.9)
        for w,d in((0,.13),(.17,.13),(.34,.75)) if R.random()<.6 else((0,1.0),): m.add(horn(d,f)*L,a+w,.6,p,4500)
    return hall(m.x,.1)
def chant(bpm=126):
    """An original terrace singalong: the crowd belts a tune, stamping and clapping along."""
    b=60/bpm; tune=[(0,0,1),(1,0,.5),(1.5,2,.5),(2,4,1),(3,4,1),(4,5,1),(5,4,.5),(5.5,2,.5),(6,4,2),(8,2,1),(9,2,.5),(9.5,4,.5),(10,5,1),(11,7,1),(12,4,1),(13,2,1),(14,0,1.6)]; sc=1.; L=32*b; m=Mix(L+.6)
    st={0:0,2:2,4:4,5:5,7:7,9:9}; base=146.8
    for rep in range(2):
        for beat,step,ln in tune:
            if rep and beat>=14: step,ln=0,1.6
            f=base*2**(step/12)
            for i in range(46):
                fem=i%3==0; p=f*(2 if fem or i%4==1 else 1)*2**(R.normal(0,.28)/12); d=ln*b*.96+R.uniform(0,.08); y=voice(d,[(0,'o'),(1,'o' if i%5 else 'a')],[(0,p*.95),(.12,p),(1,p*.985)],.35,fem,.045,.09,.1); dd=R.random()**.7; m.add(y,(rep*16+beat)*b+abs(R.normal(0,.03)),1-.75*dd,far=2000+5000*(1-dd))
    n=int(.09*SR); e=np.exp(-np.arange(n)/SR*55)
    for k in range(32):
        for i in range(60 if k%2 else 26):
            c=sosfilt(butter(1,[R.uniform(700,1100),R.uniform(2200,4200)],'band',fs=SR,output='sos'),R.standard_normal(n))*e; m.add(c,k*b+abs(R.normal(.012,.016)),R.uniform(1,3.4))
        if k%2==0: t=np.arange(int(.22*SR))/SR; m.add(np.sin(6.283*(52*t+18*np.exp(-t*30)/30*-1))*np.exp(-t*15)*9,k*b,1,0)
    for _ in range(4): m.add(whistle(),R.uniform(1,L-2),.5)
    x=hall(m.x,.5); return x
if __name__=='__main__':
    only=sys.argv[2:]; do=lambda k:not only or k in only
    if do('murmur'):
        m=Mix(26); one=np.ones(m.n)
        for r,off,g,fl in((1,0,1.,0),(.9,2,.8,1),(1.1,5,.7,0)):
            x=np.stack([real('crowd-1.mp3',r)]*2); k=int(.8*SR); x=x[:,int(.2*SR):-int(.2*SR)]; w=np.sqrt(np.linspace(0,1,k)); a=-off
            while a<26: y=x[0].copy(); y[:k]*=w; y[-k:]*=w[::-1]; m.add(y,a,g,(-.5,.6,0)[int(r*10)%3]); a+=x.shape[1]/SR-.8
        x=rec('shouting',.97); n=min(m.n,x.shape[1]); m.x[:,:n]+=bright(x[:,:n],3)*.45; save('murmur',hall(bright(m.x[:,:n-1],1.5),.15),.8,2.5)
    if do('cheer'): [save(f'cheer{i+1}',roar(3.6,.22,1.1,1+i%2,0,2.0,i)) for i in range(3)]
    if do('big'): [save(f'big{i+1}',roar(6.2,.25,1.3,4,1,2.8,i+1)) for i in range(2)]
    if do('roar'): save('roar',roar(11,.35,1.4,11,4,4.2,2),loud=1.1)
    if do('clap'):
        E=shape(4.4,.3,2.2,2.2); m=Mix(4.4); [lay(m,f,r,o,E,g,fl) for f,r,o,g,fl in(('festival',1.0,42,.9,0),('hall-applause',1.0,9,1,1),('hall-applause',1.06,17,.7,0))]; lay(m,'shouting',1.12,12,shape(4.4,.2,.8,1.8),.35,0,5); save('clap',hall(m.x,.08))
    if do('aww'):
        m=Mix(2.4); E=shape(2.4,.1,.5,1.6); [lay(m,'shouting',r,o,E,.45,f,5) for r,o,f in((.92,3,0),(.86,9,1))]; L=np.sqrt((m.x**2).mean()); q=Mix(2.4); shout(q,{'aww':1},26,lambda:abs(R.normal(.05,.07))); m.x+=q.x*L/np.sqrt((q.x**2).mean())*1.15; save('aww',hall(m.x,.12),.75)
    if do('ooh'):
        m=Mix(3.0); t=np.arange(m.n)/m.n; E=t**1.6*np.clip((1-t)/.04,0,1); [lay(m,'shouting',r,o,E,.7,f,6) for r,o,f in((1.0,11,0),(1.12,20,1),(1.2,5,0))]; L=np.sqrt((m.x**2).mean()); q=Mix(3.0); shout(q,{'ooh':1},24,lambda:abs(R.normal(0,.12))); m.x+=q.x*L/np.sqrt((q.x**2).mean())*.8; save('ooh',hall(m.x,.12),.7)
    if do('sing'): x=chant(); L=int(32*60/126*SR); k=x[:, L:].shape[1]; x[:,:k]+=x[:,L:]; save('sing',x[:,:L]) if False else save('sing',np.concatenate([x[:,:L],x[:,:0]],1))
