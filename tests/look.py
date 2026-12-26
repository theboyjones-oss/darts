# Still pictures of each screen, stepping the game's clock by hand.
import sys; sys.path.insert(0,'tests')
from srv import *
from PIL import Image
S=[('phone',393,851,True),('tv',1280,720,False),('tab',834,1112,True)]
with sync_playwright() as p:
    U=serve()
    for name,w,h,t in S:
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=90000); E("DT.G.hold=true"); k=[]
        def step(s,o="{}"): E("([s,o])=>{for(let i=0;i<s;i++)DT.scene.frame({dt:1/30,held:false,push:0,near:0,aim:{x:0,y:0},close:false,...o})}",[s,eval(o) if isinstance(o,str) else o])
        def shot(n): f=f'/tmp/t/l_{name}_{n}.jpg'; pg.screenshot(path=f,type='jpeg',quality=88); k.append(f)
        step(2); shot('home'); pg.click('#fin'); E("DT.G.finger=false;DT.G.mode='x';document.querySelector('#hint b').textContent='Throw!';document.querySelector('#hint span').textContent='Hand back, then forward, and open your fingers';document.querySelector('#hint').className='on';document.body.className='play hand held'")
        aim=dict(x=.01,y=.095); H=dict(held=True,push=0,aim=aim); step(14,H); shot('aim')
        E("DT.scene.throw({x:.004,y:.1035},.44,d=>{window.D=1;const h={value:60,n:20,times:3,ring:[.099,.107],i:0};DT.scene.flash(h)})"); step(8,dict(close=True)); shot('fly'); step(14,dict(close=True)); shot('hit')
        E("DT.scene.ready(true)"); step(30,H); shot('back'); print(name,pg.errs[:4],pg.out); b.close()
        im=[Image.open(f) for f in k]; W=sum(i.width for i in im) if t else 1280*2; o=Image.new('RGB',(W,851 if t else 720*3)); x=y=0
        for i in im:
            o.paste(i,(x,y)); x+=i.width
            if not t and x>=2560: x=0;y+=720
        o.save(f'/tmp/t/look_{name}.jpg',quality=88)
