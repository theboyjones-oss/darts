# T20 and the rest appear for about a second, then go up in smoke.
import sys,time,math; sys.path.insert(0,'tests')
from srv import *
from PIL import Image
import io
with sync_playwright() as p:
    U=serve(); rows=[]
    for name,w,h,t in(('tv',1280,720,False),('phone',393,851,True)):
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',name,n)
        pg.click('#kind [data-v="501"]'); pg.click('#fin'); time.sleep(4)
        E("""()=>{window.H=[];let last='';const f=()=>{const e=document.querySelector('#hit'),v=e.className;if(v!==last){H.push([Math.round(performance.now()),v,e.children[0].textContent]);last=v}requestAnimationFrame(f)};f()}""")
        for want,n,r in(('T20',0,.103),('D16',12,.166),('5',19,.13),('Bull',0,0),('25',0,.012),('Miss',0,.2)):
            pg.wait_for_function("!DT.G.wait",timeout=60000); E("H.length=0"); a=n*math.pi/10; i=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]; a={'D16':i.index(16),'5':i.index(5)}.get(want,0)*math.pi/10
            E(f"DT.throwAt({math.sin(a)*r},{math.cos(a)*r})"); pg.wait_for_function("H.some(x=>x[1].includes('on'))",timeout=30000)
            if want=='T20':
                time.sleep(.5); fr=[pg.screenshot(type='jpeg',quality=85)]; pg.wait_for_function("H.some(x=>x[1].includes('gone'))",timeout=9000)
                for _ in range(3): fr.append(pg.screenshot(type='jpeg',quality=85)); time.sleep(.05)
                rows.append([Image.open(io.BytesIO(x)) for x in fr])
            pg.wait_for_function("H.length&&H[H.length-1][1]===''",timeout=30000); L=E("H"); on=[x for x in L if 'on' in x[1] and 'gone' not in x[1]][0]; g=[x for x in L if 'gone' in x[1]][0]; ok(f"{want} shown {(g[0]-on[0])/1000:.2f}s, smoke {(L[-1][0]-g[0])/1000:.2f}s",on[2]==want and 900<g[0]-on[0]<1900)
        print(pg.errs[:3],pg.out); b.close()
    o=Image.new('RGB',(1500,1300)); [o.paste(i.resize((745,419)),(k%2*752,k//2*425)) for k,i in enumerate(rows[0])]; [o.paste(i.resize((203,440)),(k*210,855)) for k,i in enumerate(rows[1])]; o.save('/tmp/d/smk.jpg',quality=88)
