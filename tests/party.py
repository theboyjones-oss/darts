# Pictures of the crowd and the caller, then a real game by touch, checking who says what and when.
import sys,time; sys.path.insert(0,'tests')
from srv import *
from PIL import Image
S=[('phone',393,851,True),('tv',1280,720,False)]
FR="([n,o])=>{for(let i=0;i<n;i++)DT.scene.frame({dt:1/30,held:false,push:0,near:0,aim:{x:0,y:0},close:false,wild:.42,...o})}"
if len(sys.argv)<2 or 'look' in sys.argv:
  with sync_playwright() as p:
    U=serve()
    for name,w,h,t in S:
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); E("DT.G.hold=true"); k=[]
        def shot(n): f=f'/tmp/t/p_{name}_{n}.jpg'; pg.screenshot(path=f,type='jpeg',quality=88); k.append(f)
        E(FR,[4,{}]); shot('home'); E("""()=>{DT.G.mode='x';document.body.className='play hand';const m=DT.scene;m.slatesOn(true);m.write({label:'To go',big:'121',small:'T20  T7  D20',visit:['T20','20',''],sum:80});m.ready(true)}""")
        E(FR,[40,dict(held=True,aim=dict(x=.02,y=.09))]); shot('aim'); E("""()=>{document.querySelector('#mc').className='on';}"""); E('DT.scene.rain()'); E(FR,[45,dict(wild=2)]); time.sleep(1.5); shot('call')
        E("""()=>{const c=document.querySelector('#call');c.className='stay big';c.children[0].textContent='180';c.children[1].textContent='One hundred and eighty!';document.querySelector('#mc').className='on big';DT.scene.cheer(9,2,true)}"""); E(FR,[60,{}]); time.sleep(1.5); shot('180')
        print(name,pg.errs[:4],pg.out); b.close(); im=[Image.open(f) for f in k]; o=Image.new('RGB',(w*4,h) if t else (w*2,h*2)); [o.paste(i,((j%(4 if t else 2))*w,0 if t else j//2*h)) for j,i in enumerate(im)]; o.save(f'/tmp/t/party_{name}.jpg',quality=88)
if len(sys.argv)<2 or 'game' in sys.argv:
  with sync_playwright() as p:
    b,pg=chrome(p,None,320,560,1,False); E=pg.evaluate; pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',n); T0=time.time()
    E("""()=>{window.LOG=[];const t0=performance.now();const c=DT.caller,r=DT.crowd;let last=null;setInterval(()=>{const k=c.now&&c.now.k;if(k!==last){last=k;if(k)LOG.push([((performance.now()-t0)/1000).toFixed(1),'he says',k])}},20);const o=r.play.bind(r);r.play=(n,...a)=>{LOG.push([((performance.now()-t0)/1000).toFixed(1),'crowd',[].concat(n).join('/')]);return o(n,...a)}}""")
    pg.click('#kind [data-v="501"]'); ok('finish choice shows',E("!document.querySelector('#dbl').hidden")); pg.click('#fin'); time.sleep(5); ok('opens the show',any(l[1]=='he says' and l[2]=='first1' for l in E("LOG"))); pg.screenshot(path='/tmp/t/open.png')
    def dart(n,t):
        r={1:.13,2:.166,3:.103,50:0}[t]; O=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]; 
        pg.wait_for_function("!DT.G.wait",timeout=60000); E("([n,r])=>{const O="+str(O)+",a=n?O.indexOf(n)*18*Math.PI/180:0;DT.throwAt(Math.sin(a)*r,Math.cos(a)*r)}",[n,r])
    def visit(*d):
        for q in d: dart(*q)
        pg.wait_for_function("DT.G.match.visit.length==0||DT.G.match.over",timeout=60000)
    visit((20,3),(20,3),(20,3)); ok('321 left',E("DT.G.match.left")==321); visit((20,3),(19,3),(8,1)); print(E("DT.G.match.left")); visit((20,1),(5,1),(1,1)); print(E("DT.G.match.left")); visit((20,3),(20,1),(0,50)); L=E("DT.G.match.left"); print('left',L,E("DT.G.match.out")); time.sleep(4)
    E("()=>{DT.G.match.left=DT.G.match.start=40}"); dart(20,2); pg.wait_for_function("DT.G.match.over",timeout=20000); time.sleep(1.5); pg.screenshot(path='/tmp/t/won.png'); time.sleep(9); ok('won and ready',E("DT.G.again&&!DT.G.wait"))
    r=E("(async()=>{const o={};for(const w of [0,1]){const t=performance.now();await DT.caller.say('r121',w);o[w]=Math.round(performance.now()-t)}return o})()"); print('121 for one and two, ms',r); ok('player two line plays',3000<r['1']<6000)
    for l in E("LOG"): print(*l)
    print(pg.errs[:4],pg.out); b.close()
