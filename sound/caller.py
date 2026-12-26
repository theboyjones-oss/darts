# Records the caller: every score, every finish, and his patter. Each line is checked by a speech recogniser and retaken if it isn't clear.
import sys,os,json,re,subprocess,numpy as np,soundfile as sf
sys.path[:0]=[os.environ.get('VOICE','/tmp/v'),os.path.dirname(os.path.abspath(__file__))]; from eng import *; import shape as H
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); K=kokoro(); P=pocket(); SID=24
ones='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); tens='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def say(n):
    if n<20: return ones[n]
    if n<100: return tens[n//10]+('-'+ones[n%10] if n%10 else '')
    return 'one hundred'+(' and '+say(n%100) if n%100 else '')
def ref():
    o=[]
    for T in("Ladies and gentlemen, welcome to the darts!","Here we go, best of order please!","Oh, what a throw that is! Absolutely magnificent!"): a=K.generate(T,sid=SID,speed=1.); o+=[H.call(np.array(a.samples),a.sample_rate,hz=165,wide=1.3,hold=(.06,),shout=.25,arc=.08),np.zeros(5000)]
    return np.concatenate(o).astype('f4').tolist(),a.sample_rate
RF,RS=ref()
def norm(t):
    t=t.lower().replace('-',' ').replace(',',''); t=re.sub(r'\d+',lambda m:' '+say(int(m[0])).replace('-',' ')+' ' if int(m[0])<200 else m[0],t); return re.sub(r'[^a-z ]','',t).split()
def match(a,b):
    a,b=[w for w in norm(a) if w not in('and','a','oh')],[w for w in norm(b) if w not in('and','a','oh')]; return sum(w in b for w in a)/max(1,len(a))-.12*max(0,len(b)-len(a))
def take(T,kw,tries=7,need=1.):
    best=None
    for i in range(tries+1):
        if i<tries: g=s.GenerationConfig(); g.reference_audio=RF; g.reference_sample_rate=RS; g.num_steps=8; g.extra={'temperature':str(.6+.08*i),'seed':str(i+1)}; a=P.generate(T,g)
        else: a=K.generate(T,sid=SID,speed=.95)
        x,sr=np.array(a.samples),a.sample_rate
        if len(x)<sr*.2 or len(x)>sr*(1.6+.42*len(T.split())+.05*len(T)): continue
        try: y=H.pa(H.call(x,sr,**kw),sr,kw_wet(kw))
        except Exception: continue
        q=match(T,asr(y,sr)); 
        if best is None or q>best[0]+.01: best=(q,y,sr,'pocket' if i<tries else 'kokoro')
        if q>=need: break
    return best
kw_wet=lambda kw:.6+.6*kw.get('shout',.5)
def tone(v):
    if v<=15: return dict(hz=128,wide=1.0,hold=(.05,),arc=-.08,shout=.2)
    if v<60: return dict(hz=158,wide=1.2,hold=(.12,),arc=.05,shout=.42)
    if v<100: return dict(hz=178,wide=1.3,hold=(.24,),arc=.12,shout=.58)
    if v<140: return dict(hz=196,wide=1.35,hold=(.1,.42),arc=.2,shout=.72,vib=.015)
    return dict(hz=212,wide=1.4,hold=(.16,.75),arc=.3,shout=.85,vib=.03,growl=.05)
one={0}|{v for n in range(1,21) for v in(n,2*n,3*n)}|{25,50}; sums=sorted({a+b+c for a in one for b in one for c in one}); dbl=[2*n for n in range(1,21)]+[50]; outs=sorted({a+b+d for a in one for b in one for d in dbl})
J=[(f's{v}',{0:'No score!',26:'Twenty-six! Bed and breakfast!'}.get(v,say(v).capitalize()+('!' if v>15 else '.')),tone(v if v!=26 else 30)) for v in sums if v!=180]
J+=[(f'r{v}',f'You require {say(v)}{"!" if v>99 or v<41 else "."}',dict(hz=150 if v>40 else 160,wide=1.2,hold=(.1 if v>40 else .2,),arc=.06,shout=.34)) for v in outs]
hy=dict(hz=185,wide=1.35,hold=(.25,),arc=.14,shout=.6); dry=dict(hz=138,wide=1.15,hold=(.05,),arc=0.,shout=.2); big=dict(hz=205,wide=1.4,hold=(.5,),arc=.22,shout=.78,vib=.02)
Q=dict(open1=("Ladies and gentlemen, welcome to the darts!",big),open2=("Best of order, please! Game on!",hy),open3=("Game on!",big),warm=("Three darts to warm up. No pressure!",hy),
 low1=("Oh dear, oh dear, oh dear.",dry),low2=("My nan throws better than that!",dry),low3=("Did you have your eyes closed?",dry),low4=("Moving swiftly on.",dry),low5=("We've all been there.",dry),
 wall1=("The wall played well!",dry),wall2=("Somebody call a decorator!",dry),wall3=("The board is the round thing!",dry),
 ok1=("Those are tidy darts!",hy),ok2=("Oh, I like that!",hy),ok3=("Keep that up!",hy),
 ton1=("Lovely darts!",big),ton2=("Now we're cooking!",big),ton3=("Get in there!",big),ton4=("Listen to this crowd!",big),
 max1=("I need a lie down!",big),max2=("Somebody pinch me!",big),max3=("Have you ever seen anything like it!",big),
 bust1=("Too many! No score!",dry),bust2=("Greedy! Very greedy!",dry),bull=("In the bull's eye!",big),match=("And this is for the match!",hy),
 wait1=("Any time you like!",dry),wait2=("My tea is going cold!",dry),wait3=("The dart won't throw itself!",dry),bow=("Take a bow!",big),again=("Same again?",hy))
J+=[(k,*v) for k,v in Q.items()]
J+=[('shot','Game shot, and the match!',dict(hz=205,wide=1.4,hold=(.3,.9),arc=.28,shout=.85,vib=.03,growl=.06))]
def epic(src,kw):
    """One whole natural phrase, then every long vowel held. Built word by word it sounded like "ninety"."""
    T='One hundred and eighty!'
    if src[0]=='k': a=K.generate(T,sid=SID,speed=src[1])
    else: g=s.GenerationConfig(); g.reference_audio=RF; g.reference_sample_rate=RS; g.num_steps=8; g.extra={'temperature':'0.7','seed':str(src[1])}; a=P.generate(T,g)
    return H.pa(H.call(np.array(a.samples),a.sample_rate,**kw),a.sample_rate,1.25),a.sample_rate
E3=dict(x1=(('k',.75),dict(hz=228,wide=1.3,hold=(.4,1.8),arc=.4,shout=.85,growl=.1,vib=.05,speed=.8)),x2=(('k',.62),dict(hz=238,wide=1.3,hold=(.6,.5,2.7),arc=.5,shout=.9,growl=.13,vib=.06,speed=.85)),x3=(('p',14),dict(hz=236,wide=1.3,hold=(.35,.45,1.7),arc=.45,shout=.85,growl=.1,vib=.05,speed=.8)))
bad=[]; only=sys.argv[2:]
for k,(p,g) in E3.items():
    if only and k not in only: continue
    y,sr=epic(p,g); sf.write(f'{OUT}/{k}.wav',y,sr); print(k,round(len(y)/sr,1),'heard:',asr(y,sr),flush=True)
for i,(k,T,kw) in enumerate(J):
    if (only and k not in only) or (not only and os.path.exists(f'{OUT}/{k}.wav')): continue
    q,y,sr,w=take(T,kw) or (0,None,0,'')
    if y is None: bad.append((k,'nothing')); continue
    sf.write(f'{OUT}/{k}.wav',y,sr)
    if q<.99: bad.append((k,round(q,2),T,asr(y,sr),w))
    if i%40==0: print(i,'of',len(J),k,flush=True)
print('unsure',len(bad)); [print(b) for b in bad]; print('DONE',len(J))
