# The camera in odd moments: backing out while it starts, starting twice, switching apps, and the tracker breaking.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,'/tmp/t/near.mjpeg',1280,720,1,False); E=pg.evaluate; ok=lambda n,c:print('ok ' if c else 'BAD',n,flush=True)
    pg.add_init_script("window.WK=[];const W=Worker;window.Worker=class extends W{constructor(...a){super(...a);WK.push(this)}}")
    pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); E("DT.G.par=2"); live=lambda:E("!!(DT.tracker&&DT.tracker.stream)")
    pg.click('#go'); time.sleep(.15); E("DT.back()"); time.sleep(3); ok('backing out while it starts leaves the camera off',E("DT.G.mode")=='page' and not live())
    pg.click('#go'); time.sleep(.4); E("DT.back()"); pg.click('#go'); pg.wait_for_function("DT.G.mode=='play'",timeout=120000); ok('starting again loads the tracker only once',E("WK.length")==1); pg.wait_for_function("DT.hand.state!='away'",timeout=60000); ok('and it sees the hand',True)
    E("DT.onPause()"); ok('switching apps goes to the main screen, camera off',E("DT.G.mode")=='page' and not live()); E("DT.onResume()")
    pg.click('#go'); time.sleep(.3); E("DT.onPause()"); time.sleep(2); ok('switching apps while it starts does too',E("DT.G.mode")=='page' and not live()); E("DT.onResume()")
    pg.click('#cupgo'); pg.click('#need [data-v="1"]'); pg.click('#make'); pg.click('#next'); pg.wait_for_function("DT.G.mode=='play'",timeout=60000); E("DT.back()"); pg.wait_for_selector('#new'); pg.click('#new'); ok('the draw offers a pinch',E("DT.G.pinch>0")); E("DT.onPause()"); E("DT.onResume()"); ok('but not once the camera is off',E("DT.G.pinch")==0 and 'with your hand' in pg.inner_text('#next'))
    pg.click('#next'); pg.wait_for_function("DT.G.mode=='play'",timeout=60000); E("WK[0].dispatchEvent(new ErrorEvent('error',{message:'test'}))"); time.sleep(.5); ok('a broken tracker says so',E("!!document.querySelector('#re')") and not live()); pg.click('#re'); pg.wait_for_function("DT.G.mode=='play'",timeout=120000); pg.wait_for_function("DT.hand.state!='away'",timeout=60000); ok('and Try again works, still in the championship',E("WK.length")==2 and E("!!DT.G.cup"))
    E("DT.back();DT.back()"); time.sleep(.8); ok('two quick presses of back leave a sane screen',E("['play','page'].includes(DT.G.mode)")); print([e for e in pg.errs if 'INFO' not in e and 'WARN' not in e][:5]); b.close()
