# The crowd is off unless switched on in the menu, and Dave is always bottom right.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,None,1280,720,1,False); E=pg.evaluate; U=serve(); pg.goto(U); W="window.DT&&DT.G.mode=='page'"; pg.wait_for_function(W,timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',n)
    E("localStorage.clear();localStorage.setItem('darts_opt',JSON.stringify({crowd:'on',sound:true}))"); pg.reload(); pg.wait_for_function(W,timeout=120000); ok('off even for someone who had it on',E("DT.G.opt.crowd")=='off')
    dave=lambda:E("(()=>{const r=document.querySelector('#mc').getBoundingClientRect(),s=getComputedStyle(document.querySelector('#mc'));return r.right>innerWidth-30&&r.bottom>innerHeight-15&&r.bottom<innerHeight+15&&r.width>80&&s.opacity=='1'})()")
    ok('Dave on the start screen',dave()); pg.click('#kind [data-v="501"]'); pg.click('#fin'); time.sleep(5); ok('Dave in the game',dave()); ok('no crowd sound',E("!DT.crowd.play('roar')&&!DT.crowd.play('clap')")); ok('no crowd to see',E("!DT.scene.backs.g.visible"))
    seen=[]
    for _ in range(3): pg.wait_for_function("!DT.G.wait",timeout=60000); E("DT.throwAt(0,.103)"); time.sleep(.3); seen.append(dave())
    pg.wait_for_function("DT.G.cheer",timeout=30000); t=time.time(); time.sleep(.8); ok('no cutaway on a 180',E("DT.scene.cut<=0")); seen.append(dave()); pg.wait_for_function("!DT.G.cheer&&!DT.G.wait",timeout=30000); print('180 to next throw %.1fs'%(time.time()-t)); ok('Dave through all of it',all(seen))
    pg.click('#gear'); time.sleep(.5); ok('Dave in the menu',dave()); pg.click('#crd [data-v="on"]'); pg.click('#back'); time.sleep(1); ok('crowd comes back when switched on',E("DT.scene.backs.g.visible&&!!DT.crowd.play('clap')")); pg.reload(); pg.wait_for_function(W,timeout=120000); ok('and stays on next time',E("DT.G.opt.crowd")=='on'); print(pg.errs[:3],pg.out); b.close()
