# A whole World Championship: the draw, legs, leaving and coming back, winning it, and going out.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    U=serve()
    for name,w,h,t in(('tv',1280,720,False),('phone',393,851,True)):
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',name,n); shot=lambda n,full=False:pg.screenshot(path=f'/tmp/t/c_{name}_{n}.png'); txt=lambda s:E(f"document.querySelector('{s}').innerText").replace('\n',' / ')
        E("window.SAID=[];const o=DT.caller.say.bind(DT.caller);DT.caller.say=(k,w,...a)=>{SAID.push([].concat(k).join('+')+'/'+(w||0));return o(k,w,...a)}")
        shot('home'); pg.click('#cupgo'); shot('intro'); pg.click('#make'); time.sleep(.3); shot('draw'); C=lambda:E("JSON.parse(localStorage.getItem('darts_cup'))")
        c=C(); ok('twelve in the draw',len(c['rounds'][0])==4 and c['need']==2); print('  ',txt('.next'))
        E("DT.back()"); ok('back to the main screen, saved',E("!!document.querySelector('#go')") and 'Carry on' in txt('#cupgo')); pg.click('#cupgo'); pg.click('#fin'); time.sleep(.7); shot('start'); print('  ',txt('#call')); ok('501 on a double',E("DT.G.match.kind+DT.G.match.double")=='501true')
        def leg(win):
            pg.wait_for_function("DT.G.mode=='play'&&!DT.G.wait&&!DT.G.again",timeout=60000)
            if win:
                pg.wait_for_function("!DT.theirs()&&!DT.G.wait",timeout=60000); E("DT.G.match.left=DT.G.match.start=40;DT.throwAt(0,.166)")
            else:
                E("DT.G.sides[1].left=DT.G.sides[1].start=40;window.R=Math.random;Math.random=()=>0"); 
                if not E("DT.theirs()"):
                    for _ in range(3): pg.wait_for_function("!DT.G.wait",timeout=60000); E("DT.throwAt(0,.13)")
                pg.wait_for_function("DT.G.sides[1].over",timeout=60000); E("Math.random=R")
            pg.wait_for_function("document.querySelector('#call.stay b')&&/shot|win|Champ|Knock/.test(document.querySelector('#call').innerText)",timeout=30000); time.sleep(.6); print('  ',txt('#call')); 
        on=lambda:(pg.wait_for_function("DT.G.again&&!DT.G.wait",timeout=60000),time.sleep(.3),pg.mouse.click(w*.4,h*.5),time.sleep(.5))
        leg(True); on(); ok('one leg up, and they start the second',E("DT.G.wins.join()")=='1,0' and E("DT.theirs()")); shot('leg2'); print('  ',txt('#call'))
        E("DT.back()"); ok('menu offers the draw',txt('#new')=='See the draw'); pg.click('#new'); time.sleep(.3); shot('mid'); print('  ',txt('.next')); pg.click('#next'); time.sleep(.5); ok('carries on at 1-0',E("DT.G.wins.join()")=='1,0' and E("DT.theirs()"))
        leg(False); ok('one each',C()['legs']==[1,1]); shot('lostleg'); on(); leg(True); shot('through'); c=C(); ok('through to the quarter-finals',c['round']==1 and all(m['s'] for m in c['rounds'][0]) and all(m['p'][1] for m in c['rounds'][1])); on(); shot('qf'); ok('the draw is on screen',E("!!document.querySelector('#cup')"))
        for r in (1,2,3):
            pg.click('#next'); time.sleep(.3); leg(True); on(); leg(True); on()
        c=C(); ok('champion',c['champion']=='You' and len([1 for r in c['rounds'] for m in r if m['s']])==11); time.sleep(.3); shot('champ'); print('  ',txt('h2'))
        pg.click('#new'); pg.click('#need [data-v="1"]'); pg.click('#make'); pg.click('#next' if pg.locator('#next').count() else '#fin'); time.sleep(.3); leg(False); ok('out',C()['out']==0); on(); shot('out'); 
        for _ in range(3): pg.click('#on')
        c=C(); time.sleep(.3); shot('other'); ok('somebody else wins it',c['champion'] not in(None,'You')); print('  ',txt('h2')); pg.click('#quit'); ok('normal games still normal',E("!DT.G.cup")); pg.click('#fin'); time.sleep(.3); ok('practice',E("DT.G.match.kind")=='free')
        print('  ',E("SAID.filter(s=>!/^s|^r|^none/.test(s)).join(' ')"),pg.errs[:4]); b.close()
