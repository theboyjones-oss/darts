# Camera version against an opponent, from a pretend camera film: your hand is ignored on their go.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,'/tmp/t/near.mjpeg',1280,720,1,False); E=pg.evaluate; pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=90000); pg.click('#two [data-v="3"]'); pg.click('#foes [data-v="Gary Stubbs"]'); E("DT.G.par=2"); pg.click('#go'); pg.wait_for_function("DT.G.mode=='play'",timeout=120000)
    E("""()=>{window.LOG=[];let on=null;setInterval(()=>{const t=DT.theirs(),h=DT.hand&&DT.hand.state;if(t&&h=='held')LOG.push('BAD held on their go');if(t!==on){on=t;LOG.push((t?'them ':'you ')+DT.G.sides.map(m=>m.left)+' '+DT.G.sides.map(m=>m.darts))}},50)}""")
    t0=time.time(); s=0
    while time.time()-t0<100:
        time.sleep(.5)
        if not s and E("DT.theirs()"): time.sleep(1); s=1; pg.screenshot(path='/tmp/t/rh.png'); print('camera picture hidden',E("getComputedStyle(document.querySelector('#cam')).opacity"))
    for l in dict.fromkeys(E("LOG")): print(l)
    print(pg.errs[:4]); b.close()
