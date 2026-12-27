import sys; sys.path[:0]=['/tmp/v','/home/claude/darts/sound']; from eng import *; from polish import level,room; import json,subprocess
x,sr=sf.read('/home/claude/takes/1.wav',dtype='float64'); M={k:(a,n) for k,a,n in json.load(open('/home/claude/takes/1.json'))}; cut=lambda k:x[int(M[k][0]*sr/1000):int(sum(M[k])*sr/1000)]
def halves(c):
    h=int(.02*sr); e=np.array([np.sqrt((c[i:i+h]**2).mean()) for i in range(0,len(c)-h,h)]); q=e<.05*e.max(); best=None; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if .35<i*.02<1.25 and (best is None or j-i>best[1]-best[0]): best=(i,j)
            i=j
        else: i+=1
    m=(best[0]*h+best[1]*h)//2; return c[:m],c[m:],(best[1]-best[0])*.02
rms=lambda v:np.sqrt((v[np.abs(v)>.05*np.abs(v).max()]**2).mean())
h2,_,g=halves(cut('h2_145')); O={}
for k in('r206','r40','r170'):
    a,b,g=halves(cut(k)); y=np.r_[h2*rms(a)/rms(h2),b]; y=room(level(y,sr),sr); O['two_'+k]=y; print(k,round(g,2),asr(y,sr),pitch(a,sr),pitch(h2,sr))
sf.write('/home/claude/takes/out/two206.wav',O['two_r206'],sr)
