# The double you need lights up for a few seconds when one dart can win it.
import sys,time; sys.path.insert(0,'tests')
from srv import *
from PIL import Image
with sync_playwright() as p:
    U=serve(); F=[]
    for name,w,h,t in(('tv',1280,720,False),('phone',393,851,True)):
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',name,n)
        pg.click('#kind [data-v="501"]'); pg.click('#fin'); time.sleep(4); lit=lambda:E("DT.scene.target.left>0?DT.scene.target.name:null"); ok('nothing lit at the start',lit() is None)
        def left(n): pg.wait_for_function("!DT.G.wait",timeout=60000); E(f"DT.scene.mark(null);DT.G.match.left=DT.G.match.start={n};DT.spot(5)")
        for n,want in((40,'D20'),(32,'D16'),(6,'D3'),(50,'Bull'),(121,None),(41,None),(2,'D1')):
            left(n); ok(f'{n} lights {want}',lit()==want)
            if n in(32,50,6): time.sleep(.75); pg.screenshot(path=f'/tmp/t/d_{name}{n}.png'); F.append(f'/tmp/t/d_{name}{n}.png')
        left(41); E("DT.throwAt(Math.sin(Math.PI/10)*.13,Math.cos(Math.PI/10)*.13)"); time.sleep(.2); pg.wait_for_function("!DT.G.wait",timeout=60000); time.sleep(.2); ok('hitting 1 from 41 lights D20',lit()=='D20'); time.sleep(6); ok('and it fades',lit() is None)
        y=h*.8; pg.mouse.move(w*.4,y); pg.mouse.down(); time.sleep(.3); ok('picking up the dart lights it again',lit()=='D20')
        E("""()=>{const v=document.querySelector('#view');let t=performance.now()+400,y=innerHeight*.8;for(let i=0;i<9;i++){t+=16;y-=innerHeight*.022;const e=new PointerEvent('pointermove',{clientX:innerWidth*.4,clientY:y,pointerId:1,bubbles:true});Object.defineProperty(e,'timeStamp',{value:t});v.dispatchEvent(e)}}"""); time.sleep(.45); pg.screenshot(path=f'/tmp/t/d_{name}slide.png'); F.append(f'/tmp/t/d_{name}slide.png'); print(pg.errs[:3],pg.out); b.close()
    o=Image.new('RGB',(1500,1330)); 
    for i,f in enumerate(F[:4]): o.paste(Image.open(f).convert('RGB').resize((745,419)),(i%2*752,i//2*425))
    for i,f in enumerate(F[4:]): o.paste(Image.open(f).convert('RGB').resize((217,470)),(i*224,855))
    o.save('/tmp/d/dbl.jpg',quality=90)
