# Cuts one long Voicebox export into Dave's separate lines, polishes them, and checks the words with a speech recogniser.
# Usage: lines.py <export.wav> <manifest.json> <out folder>. The manifest is [[key, start ms, length ms], ...]
import sys,os,json,re,numpy as np,soundfile as sf
sys.path[:0]=['/tmp/v',os.path.dirname(os.path.abspath(__file__))]; from eng import *; from polish import level,room
W=dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety'.split(),[*range(21),30,40,50,60,70,80,90]))
def num(s):
    t=None
    for w in re.sub('[^a-z0-9 ]',' ',s.lower().replace('-',' ')).split():
        if w.isdigit(): t=(t or 0)+int(w)
        elif w in W: t=(t or 0)+W[w]
        elif w=='hundred': t=(t or 1)*100
        elif w not in('and','a'): return None
    return t
plain=lambda s:' '.join({'one':'1','won':'1','two':'2'}.get(w,w) for w in re.sub('[^a-z0-9 ]',' ',s.lower()).split())
SAY=dict(match='game shot and the match',leg='game shot and the leg',on='game on',none='no score',bust='bust no score',**{k+str(i):t%i for i in(1,2) for k,t in dict(first='player %d to throw first game on',leg='game shot and the leg player %d',win='game shot and the match player %d',p='player %d',go='player %d to throw').items()})
def right(k,h):
    if k in SAY: return plain(h)==SAY[k]
    if k[0]=='s': return num(h)==int(k[1:])
    m=re.match(r"\s*player (\w+)[^a-z]*you (?:will |'ll )?require[^a-z0-9]*(.*)$",h,re.I); return bool(m) and (m[1].lower() in(('two','2','to') if k[0]=='h' else ('one','1'))) and num(m[2])==int(re.sub(r'\D','',k.replace('h2_','')))
if __name__=='__main__':
    x,sr=sf.read(sys.argv[1],dtype='float64'); x=x if x.ndim==1 else x.mean(1); out=sys.argv[3]; os.makedirs(out,exist_ok=True); bad=[]
    for k,a,n in json.load(open(sys.argv[2])):
        c=x[int(a*sr/1000):int((a+n)*sr/1000)]; y=level(c,sr); h=asr(np.r_[np.zeros(sr//4),y,np.zeros(sr//4)],sr); ok=right(k,h); sf.write(f'{out}/{k}.wav',room(y,sr),sr)
        if not ok: bad.append([k,h])
        if '-v' in sys.argv: print('ok ' if ok else 'BAD',k,'|',h)
    print(json.dumps(bad))
