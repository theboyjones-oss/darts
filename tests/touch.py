# Plays by mouse, walks through menus, a bust and a finish.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,None,320,560,1,False); E=pg.evaluate; pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=90000); ok=lambda n,c:print('ok ' if c else 'BAD',n)
    pg.click('#kind [data-v="301"]'); pg.click('#fin'); ok('301 on',E("DT.G.match.left")==301)
    def throw(dx,dy,up=.19,n=9):
        pg.wait_for_function("!DT.G.wait",timeout=20000); E('''([dx,dy,up,n])=>{const v=document.querySelector('#view');let t=performance.now(),y=400,x=160;const f=(k)=>{const e=new PointerEvent(k,{clientX:x,clientY:y,pointerId:1,bubbles:true});Object.defineProperty(e,'timeStamp',{value:t});v.dispatchEvent(e)};f('pointerdown');for(let i=1;i<=40;i++){t+=16;x=160+dx*i/40;y=400+dy*i/40;f('pointermove')}t+=300;f('pointermove');const Y=y;for(let i=1;i<=n;i++){t+=16;y=Y-innerHeight*up*i/n;f('pointermove')}t+=8;f('pointerup')}''',[dx,dy,up,n])
    throw(0,0,.08,4); time.sleep(.5); ok('a short slide does not throw',E("DT.G.match.darts")==0 and not E("DT.G.wait")); print(E("document.querySelector('#hint').innerText").replace(chr(10),' / '))
    throw(0,0); pg.wait_for_function("DT.G.match.darts==1",timeout=9000); h=E("DT.G.match.visit[0]"); print(h['name'],E("DT.G.match.left")); ok('aims at the bull',h['n']==25)
    throw(0,-50); pg.wait_for_function("DT.G.match.darts==2",timeout=9000); print(E("DT.G.match.visit[1].name"))
    E("DT.G.match.left=1;DT.G.match.start=99"); throw(0,0); pg.wait_for_function("document.querySelector('#call b').textContent=='Bust'",timeout=9000); ok('bust goes back',E("DT.G.match.left")==99); time.sleep(2.5); ok('next three',E("DT.G.match.visit.length")==0)
    pg.click('#gear'); ok('menu',E("DT.G.mode")=='page'); pg.screenshot(path='/tmp/t/menu.png'); pg.click('#back'); ok('back to game',E("DT.G.mode")=='play' and E("DT.G.match.left")==99)
    pg.wait_for_function("!DT.G.wait"); E("DT.G.match.left=50"); throw(0,0); time.sleep(3.6); print(E("[DT.G.match.left,DT.G.match.over,document.querySelector('#call b').textContent]")); 
    pg.click('#gear'); pg.click('#quit'); ok('home',E("!!document.querySelector('#go')")); pg.click('#go'); pg.wait_for_function("DT.G.mode=='page'",timeout=20000); print(E("document.querySelector('#sheet').innerText")[:160]); print(pg.errs[:3],pg.out); b.close()
