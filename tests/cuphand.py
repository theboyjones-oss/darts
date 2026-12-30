# The championship by camera, from a pretend camera film: after a match, a pinch on the draw page starts the next one.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,'/tmp/t/near.mjpeg',1280,720,1,False); E=pg.evaluate; ok=lambda n,c:print('ok ' if c else 'BAD',n); pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=90000); E("DT.G.par=2"); pg.click('#cupgo'); pg.click('#need [data-v="1"]'); pg.click('#make'); pg.click('#next'); pg.wait_for_function("DT.G.mode=='play'",timeout=120000); print(E("document.querySelector('#call').innerText").replace('\n',' / '))
    E("DT.G.sides[0].left=DT.G.sides[0].start=40;DT.throwAt(0,.166)"); pg.wait_for_function("DT.G.again&&!DT.G.wait",timeout=30000); t=time.time(); pg.wait_for_function("!!document.querySelector('#cup')",timeout=60000); ok('a pinch goes to the draw, after %.1fs'%(time.time()-t),True); pg.screenshot(path='/tmp/t/ch.png'); t=time.time(); pg.wait_for_function("DT.G.mode=='play'",timeout=60000); ok('a pinch starts the next match, after %.1fs'%(time.time()-t),E("DT.G.cup.c.round")==1 and E("DT.G.match.left")==501)
    pg.wait_for_function("DT.G.sides[1].darts>=3",timeout=90000); ok('and it plays on',E("DT.G.sides[0].darts")>=3); print([x for x in pg.errs if 'WARN' not in x and 'INFO' not in x][:4]); b.close()
