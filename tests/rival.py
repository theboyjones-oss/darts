# You against an opponent: choosing one, their turn, your turn, both ways of winning, and the menu in the middle of their throw.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    U=serve()
    for name,w,h,t in(('tv',1280,720,False),('phone',393,851,True)):
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',name,n); shot=lambda n:pg.screenshot(path=f'/tmp/t/r_{name}_{n}.png')
        ok('starts as practice, alone',E("DT.G.kind")=='free' and pg.get_attribute('#two [data-v="1"]','aria-pressed')=='true')
        pg.click('#two [data-v="3"]'); time.sleep(.4); ok('eleven to choose from',pg.locator('#foes button').count()==11); shot('pick'); E("DT.back()"); ok('back works',E("!!document.querySelector('#go')")); pg.click('#foe'); pg.click('#foes [data-v="Margaret Bell"]'); time.sleep(.3); shot('home'); ok('301 against Margaret',E("DT.G.kind+DT.G.foe")=='301Margaret Bell')
        E("window.SAID=[];const o=DT.caller.say.bind(DT.caller);DT.caller.say=(k,w,...a)=>{SAID.push([].concat(k).join('+')+'/'+(w||0));return o(k,w,...a)}"); pg.click('#fin'); time.sleep(.5); ok('you start',E("DT.G.who")==0 and not E("document.body.classList.contains('theirs')")); shot('you')
        def mine(x,y): pg.wait_for_function("!DT.G.wait&&!DT.theirs()",timeout=90000); E(f"DT.throwAt({x},{y})")
        for _ in range(3): mine(0,.13)
        pg.wait_for_function("DT.theirs()",timeout=60000); time.sleep(.9); shot('them'); pg.mouse.click(w/2,h/2); ok('touching does nothing on their turn',E("DT.hand.state")!='held')
        pg.wait_for_function("DT.rival.t>.36&&DT.rival.t<1",timeout=30000); shot('throw'); pg.wait_for_function("DT.G.match.darts==1",timeout=30000); pg.wait_for_function("DT.G.match.darts==1&&!DT.G.wait||DT.rival.t<.3",timeout=30000)
        E("DT.back()"); n=E("DT.G.match.darts"); time.sleep(3); shot('menu'); E("DT.back()"); pg.wait_for_function("DT.G.who==0",timeout=90000); ok('they threw three, even with the menu opened',E("DT.G.sides[1].darts")==3 and E("DT.G.sides[1].left+DT.G.sides[1].total")==301); print('   left',E("DT.G.sides.map(m=>m.left)"),'menu at dart',n)
        # they win: stand their aim on a double
        E("DT.G.sides[1].left=DT.G.sides[1].start=40; window.R=Math.random; Math.random=()=>0")
        for _ in range(3): mine(0,.13)
        pg.wait_for_function("DT.G.match.over",timeout=60000); E("Math.random=R"); time.sleep(2.2); print('  ',E("document.querySelector('#call').innerText").replace('\n',' / ')); shot('lost'); ok('they win',E("DT.G.wins.join()")=='0,1')
        pg.wait_for_function("DT.G.again&&!DT.G.wait",timeout=60000); time.sleep(.5); pg.mouse.click(w/2,h/2); time.sleep(.4); ok('they start the next game',E("DT.theirs()") and E("DT.G.match.left")==301); pg.wait_for_function("DT.G.who==0",timeout=90000); E("DT.G.match.left=DT.G.match.start=40"); mine(0,.166); pg.wait_for_function("DT.G.match.over",timeout=30000); time.sleep(2); print('  ',E("document.querySelector('#call').innerText").replace('\n',' / ')); shot('won'); ok('you win',E("DT.G.wins.join()")=='1,1')
        print('  ',E("SAID.join(' ')"),pg.errs[:4]); b.close()
