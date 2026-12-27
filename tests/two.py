# Two players: turns alternate, scores stay apart, wins are tallied, and the other player starts the next game.
import sys,time; sys.path.insert(0,'tests')
from srv import *
from PIL import Image
O=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]
with sync_playwright() as p:
    U=serve(); F=[]
    for name,w,h,t in(('tv',1280,720,False),('phone',393,851,True)):
        b,pg=chrome(p,None,w,h,1,t); E=pg.evaluate; pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); ok=lambda n,c:print('ok ' if c else 'BAD',name,n)
        E("window.SAID=[];const o=DT.caller.say.bind(DT.caller);DT.caller.say=(k,w,...a)=>{if(!k||!k.length)console.warn(new Error('silent').stack);SAID.push([].concat(k).join('+')+'/'+(w||0));return o(k,w,...a)}")
        pg.click('#kind [data-v="301"]'); pg.click('#two [data-v="2"]'); pg.screenshot(path=f'/tmp/t/two_{name}_home.png'); pg.click('#fin')
        def dart(n,k):
            pg.wait_for_function("!DT.G.wait",timeout=60000); E("([n,r])=>{const O="+str(O)+",a=n?O.indexOf(n)*18*Math.PI/180:0;DT.throwAt(Math.sin(a)*r,Math.cos(a)*r)}",[n,{1:.13,2:.166,3:.103,50:0}[k]])
        def visit(*d):
            who=E("DT.G.who"); [dart(*q) for q in d]; pg.wait_for_function(f"DT.G.who!={who}||DT.G.match.over",timeout=60000)
        L=lambda:E("DT.G.sides.map(m=>m.left)")
        ok('player one starts',E("DT.G.who")==0); visit((20,1),(20,1),(20,1)); ok('one has 241',L()==[241,301]); E('DT.G.finger=false'); visit((20,3),(20,3),(19,3)); E('DT.G.finger=true'); ok('two has 124',L()==[241,124] and E("DT.G.who")==0)
        ok('player two learnt',E("DT.G.guest.first.length")==3 and E("DT.G.guest.par")>0); time.sleep(1); E("DT.G.sides[0].left=DT.G.sides[0].start=121"); dart(20,3); dart(20,1); time.sleep(1.4); pg.screenshot(path=f'/tmp/t/two_{name}.png'); dart(1,1); pg.wait_for_function("DT.G.who==1",timeout=60000)
        pg.wait_for_function("!DT.G.wait",timeout=60000); E("DT.G.match.left=DT.G.match.start=40"); dart(20,2); pg.wait_for_function("DT.G.match.over",timeout=20000); time.sleep(2); ok('two wins',E("DT.G.wins.join()")=='0,1'); print(E("document.querySelector('#call').innerText")); pg.wait_for_function("DT.G.again&&!DT.G.wait",timeout=60000); time.sleep(.6); pg.screenshot(path=f'/tmp/t/two_{name}_won.png')
        pg.mouse.click(w/2,h/2); time.sleep(.5); ok('two starts the next game',E("DT.G.who")==1 and L()==[301,301]); said=E("SAID.join(' ')"); print(said); left=[int(x[1:].split('/')[0]) for x in said.split() if x[0]=='r']; ok('only says what is left when there is an out shot',bool(left) and all(n in(124,40) for n in left)); print(pg.errs[:4],pg.out); b.close()
        F+=[Image.open(f'/tmp/t/two_{name}{x}.png').convert('RGB') for x in('','_won','_home')]
    o=Image.new('RGB',(1500,1100)); [o.paste(i.resize((640,360)),(0,j*366)) for j,i in enumerate(F[:3])]; [o.paste(i.resize((280,606)),(650+j*284,0)) for j,i in enumerate(F[3:])]; o.save('/tmp/d/two.jpg',quality=88)
