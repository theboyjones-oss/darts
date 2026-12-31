# Hundreds of random taps, flicks, turns of the phone and trips to other apps. Nothing may throw an error or leave the game stuck.
import sys,time,random; sys.path.insert(0,'tests')
from srv import *
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1; SECS=int(sys.argv[2]) if len(sys.argv)>2 else 150; R=random.Random(SEED)
with sync_playwright() as p:
    b,pg=chrome(p,None,360,640,1,True); E=pg.evaluate; pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); log=[]; seen={}; t0=time.time(); n=0
    E("window.REJ=[];addEventListener('unhandledrejection',e=>REJ.push(String(e.reason&&e.reason.stack||e.reason)))")
    def press():
        l=E("[...document.querySelectorAll('#sheet button')].filter(b=>b.offsetWidth).map((b,i)=>b.id||(b.parentElement.id+'/'+b.dataset.v))"); l=[x for x in l if x!='go' and x!='next' or R.random()<.6]
        if l:
            k=R.choice(l); E("k=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>(b.id||(b.parentElement.id+'/'+b.dataset.v))==k);b&&b.click()}",k); return 'press '+k
        return 'wait'
    def flick():
        x=R.uniform(120,240); pg.mouse.move(x,500); pg.mouse.down()
        for i in range(R.randint(1,5)): pg.mouse.move(x+R.uniform(-60,60),500+R.uniform(-60,30))
        for i in range(1,4): pg.mouse.move(x,500-i*R.choice([15,70]))
        pg.mouse.up(); return 'flick'
    def nearly(): E("()=>{const m=DT.G.match;if(DT.G.mode=='play'&&m.down&&!m.over&&!m.visit.length&&!DT.G.wait)for(const s of DT.G.sides)s.left=s.start=[2,32,40,50,3][Math.floor(Math.random()*5)]}"); return 'nearly out'
    def back(): E("DT.back()"); return 'back'
    def away(): E("DT.onPause()"); time.sleep(R.choice([.05,.8])); E("DT.onResume()"); return 'away'
    def turn(): pg.set_viewport_size(R.choice([dict(width=360,height=640),dict(width=640,height=330),dict(width=800,height=500)])); return 'turn'
    def throw(): E("()=>{if(DT.G.mode=='play'&&!DT.G.wait&&!DT.theirs()&&!DT.G.match.over)DT.throwAt(Math.random()*.2-.1,Math.random()*.34-.17)}"); return 'throw'
    def double(): E("()=>{const o=DT.G.match&&DT.G.match.out;if(DT.G.mode=='play'&&!DT.G.wait&&!DT.theirs()&&o&&o.length==1&&o[0][0]=='D'){const i=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5].indexOf(+o[0].slice(1)),a=i*Math.PI/10;DT.throwAt(Math.sin(a)*.166,Math.cos(a)*.166)}}"); return 'double'
    while time.time()-t0<SECS:
        play=E("DT.G.mode")=='play'; f=R.choice([flick,throw,throw,throw,double,double,nearly,back,away,turn] if play else [press,press,press,press,press,back,away,turn]); 
        try: a=f()
        except Exception as e: a='ERR '+str(e)[:200]; print('BAD',a)
        log.append(a); seen[a.split(' ')[0]]=seen.get(a.split(' ')[0],0)+1; n+=1; time.sleep(R.choice([.05,.2,.6,1.5]))
        bad=[e for e in pg.errs if 'INFO' not in e and 'NotFoundError' not in e and 'WebGL' not in e and 'camera' not in e.lower() and 'device not found' not in e.lower()]+E("REJ")
        if bad: print('BAD',bad[:3],'after',log[-8:]); break
        if n%25==0 and E("DT.G.mode")=='play':
            s=E("[DT.G.run,DT.G.match.darts]"); 
            try: pg.wait_for_function("!DT.G.wait",timeout=25000)
            except Exception: print('BAD stuck',E("[DT.G.mode,DT.G.wait,DT.theirs(),DT.caller.talking]"),log[-10:]); break
        c=E("[DT.G.sides.every(m=>m.left>=0&&m.visit.length<=3),DT.scene.darts.length]")
        if not c[0] or c[1]>9: print('BAD state',c,log[-8:]); break
    print('seed',SEED,'done',n,'actions',seen,'rounds',E("(JSON.parse(localStorage.darts_cup||'null')||{}).round")); b.close()
