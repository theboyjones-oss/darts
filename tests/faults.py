# Odd moments: each of these once went wrong.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    U=serve(); b,pg=chrome(p,None,393,851,1,True); E=pg.evaluate; ok=lambda n,c:print('ok ' if c else 'BAD',n,flush=True); pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000)
    P=lambda t,i,x,y,pr=True:E("([t,i,x,y,p])=>document.querySelector('#view').dispatchEvent(new PointerEvent(t,{pointerId:i,clientX:x,clientY:y,isPrimary:p,bubbles:true,button:t=='pointermove'?-1:0}))",[t,i,x,y,pr])
    pg.click('#kind [data-v="501"]'); pg.click('#fin'); time.sleep(.6)
    # a dart still flying when a new game starts, or when you leave
    E("()=>{DT.throwAt(0,.103);DT.back();document.querySelector('#new').click()}"); time.sleep(2.5); ok('a dart in the air does not score in the new game',E("DT.G.match.darts")==0 and E("DT.G.match.left")==501)
    pg.wait_for_function("!DT.G.wait"); E("()=>{DT.throwAt(0,.103);DT.back();document.querySelector('#quit').click()}"); time.sleep(3); ok('nor after leaving the game',E("DT.G.match.darts")==0 and E("DT.G.mode")=='page' and not E("DT.scene.mine.g.visible"))
    # menu opened with a finger still on the board
    pg.click('#fin'); time.sleep(.6); P('pointerdown',5,200,600); P('pointermove',5,200,595); E("DT.back()"); time.sleep(.2); P('pointermove',5,200,400); P('pointerup',5,200,250); time.sleep(1.5); ok('lifting a finger after opening the menu throws nothing',E("DT.G.match.darts")==0 and not E("DT.G.wait")); E("DT.back()"); time.sleep(.3)
    # a second finger
    pg.wait_for_function("!DT.G.wait"); P('pointerdown',6,200,600); P('pointermove',6,190,600); a=E("({...DT.hand.aim})"); P('pointerdown',7,40,300,False); P('pointermove',7,140,200,False); c=E("({...DT.hand.aim})"); P('pointerup',7,140,200,False); ok('a second finger does not move or throw the dart',abs(a['x']-c['x'])<1e-6 and abs(a['y']-c['y'])<1e-6 and E("DT.hand.state")=='held'); P('pointercancel',6,190,600); time.sleep(.3); ok('and the game carries on',E("DT.hand.state")!='held')
    # a bust with darts left shows no way out
    E("DT.G.match.left=DT.G.match.start=20"); E("DT.throwAt(0,.103)"); pg.wait_for_function("DT.G.match.darts>0"); ok('no way out is shown after a bust',E("DT.G.match.out")is None); pg.wait_for_function("!DT.G.wait",timeout=30000)
    # sounds that never finish must not stop the game
    E("DT.caller.say('s60')"); time.sleep(.6); t=E("DT.caller.talking"); E("DT.sound.pause(true)") if E("!!DT.sound") else None; time.sleep(7); ok('Dave never gets stuck mid-word (was talking: %s)'%t,not E("DT.caller.talking")); E("DT.sound&&DT.sound.pause(false)")
    # the menu's sound switch
    # graphics lost and given back, as phones do in the background
    E("()=>{const g=DT.scene.gl.getContext(),x=window.X=g.getExtension('WEBGL_lose_context');x.loseContext()}"); time.sleep(.5); E("X.restoreContext()"); time.sleep(1.5); pg.screenshot(path='/tmp/t/gl.png'); ok('picture comes back after the graphics are lost',not E("DT.scene.gl.getContext().isContextLost()"))
    # Escape shuts the menu
    if E("DT.G.mode")!='play': E("DT.back()")
    pg.keyboard.press('Escape'); ok('Escape opens the menu',E("!!document.querySelector('#back')")); pg.keyboard.press('Escape'); ok('and shuts it',E("DT.G.mode")=='play')
    print([e for e in pg.errs if 'INFO' not in e][:6]); b.close()
