# Turns ordinary speech into a darts caller: higher and wider pitch, held vowels, a rougher, brighter shout, and an arena PA.
import numpy as np,pyworld as pw
from scipy.signal import butter,sosfilt,resample_poly
FP=5.0; R=np.random.default_rng(3)
def trim(x,sr,pad=.02):
    e=np.convolve(np.abs(x),np.ones(sr//100)/(sr//100),'same'); i=np.where(e>.018*e.max()/.6)[0]; return x[max(0,i[0]-int(pad*sr)):i[-1]+int(pad*sr)]
def holds(f0,sp,n=1):
    """The steady middle of the last n voiced stretches: where a caller would hold the note."""
    v=f0>0; runs=[]; i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and v[j]: j+=1
            if j-i>9: runs.append((i,j))
            i=j
        else: i+=1
    out=[]; L=np.log(sp+1e-12); d=np.r_[0,np.abs(np.diff(L,axis=0)).mean(1)]; E=sp.sum(1)
    for a,b in runs[-n:]:
        a2,b2=a+(b-a)//3,b-3; c=min(range(a2,max(a2+1,b2-5)),key=lambda k:d[k:k+6].sum()-.9*np.log(E[k:k+6].mean()+1e-12)); out.append((c,c+6))
    return out
def call(x,sr,hz=190,form=1.05,wide=1.4,hold=(0,),arc=.12,shout=.7,growl=0.,speed=1.,vib=.0):
    """hold: seconds to add to the last held vowels, last one last. arc: how far the pitch climbs across the line, in octaves."""
    x=trim(np.asarray(x,float),sr); f0,t=pw.harvest(x,sr,f0_floor=60,f0_ceil=420,frame_period=FP); f0=pw.stonemask(x,f0,t,sr); sp=pw.cheaptrick(x,f0,t,sr); ap=pw.d4c(x,f0,t,sr); n=len(f0)
    H=holds(f0,sp,len(hold)); H=[None]*(len(hold)-len(H))+H; m=[]; heldmask=[]; prev=0
    for h,sec in zip(H,hold):
        if h is None or sec<=0: continue
        a,b=h; m+=list(np.arange(prev,a,speed)); heldmask+=[0]*(len(np.arange(prev,a,speed))); k=int(sec*1000/FP); q=np.clip(np.linspace(a,b,k)+.5*np.interp(np.arange(k)/9,np.arange(k//9+2),R.standard_normal(k//9+2)),a,b); m+=list(q); heldmask+=list(np.sin(np.pi*np.linspace(0,1,k))); prev=b
    r=np.arange(prev,n-1,speed); m+=list(r); heldmask+=[0]*len(r); m=np.clip(np.array(m),0,n-1.001); hm=np.array(heldmask)
    i=m.astype(int); fr=(m-i)[:,None]; S=np.exp(np.log(sp[i]+1e-14)*(1-fr)+np.log(sp[i+1]+1e-14)*fr); A=ap[i]*(1-fr)+ap[i+1]*fr; f=f0[np.round(m).astype(int)]; v=f>0; med=np.median(f0[f0>0]); N=len(f); u=np.linspace(0,1,N); tt=np.arange(N)*FP/1000
    g=np.where(v,hz*np.clip(np.maximum(f,1)/med,.66,1.6)**wide*2**(arc*np.sin(np.pi*np.clip(u*1.08,0,1)**1.4)+vib*np.sin(2*np.pi*5.6*tt)*np.clip(hm*1.5,0,1)),0); g*=1+(.006+.012*shout)*np.convolve(R.standard_normal(N),np.ones(3)/3,'same'); g=np.where(v,np.clip(g,75,520),0)
    F=np.linspace(0,sr/2,S.shape[1]); k=1+(form-1)*shout; S=np.stack([np.interp(F/k,F,s) for s in S]); tilt=np.clip(np.maximum(F,60)/500,.35,7)**(1.15*shout); S=S*tilt[None]**2/tilt.mean(); A=np.clip(A+(.05*shout*(F/ (sr/2))**.5)[None],0,1)
    y=pw.synthesize(g,S.copy(order='C'),A.copy(order='C'),sr,FP); M=len(y); pf=np.interp(np.arange(M)/sr,tt,np.where(v,g,0))
    if growl: ph=np.cumsum(pf/2)/sr; ga=np.interp(np.arange(M)/sr,tt,np.clip(.45+hm,0,1)); y=y*(1+growl*ga*np.sin(2*np.pi*ph)+growl*.35*np.interp(np.arange(M)/sr,np.arange(M//300+2)*300/sr,R.standard_normal(M//300+2)))
    e=np.sqrt(np.convolve(y*y,np.ones(int(.05*sr))/int(.05*sr),'same'))+1e-9; y=y/(e/e.max()+.09)**(.35+.25*shout); y/=np.abs(y).max(); y=np.tanh(y*(1.2+1.8*shout)); return y/np.abs(y).max()
def pa(y,sr,wet=1.):
    """Big speakers in a big room: a little boxy, with the slap coming back off the far wall."""
    y=sosfilt(butter(2,[130,min(7600,sr*.47)],'band',fs=sr,output='sos'),y); n=len(y)+int(.75*sr); o=np.zeros(n); o[:len(y)]=y; lo=sosfilt(butter(1,2600,fs=sr,output='sos'),y)
    for d,g in((.043,.16),(.112,.20),(.187,.12),(.271,.085),(.39,.05),(.55,.028)): k=int(d*sr); o[k:k+len(y)]+=lo*g*wet
    return o/np.abs(o).max()*.93
