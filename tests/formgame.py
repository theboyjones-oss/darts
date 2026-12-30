# In the game itself: your scores are remembered, championship opponents use them, and ordinary games don't.
import sys,time; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,None,393,851,1,True); E=pg.evaluate; ok=lambda n,c:print('ok ' if c else 'BAD',n); pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000)
    f=lambda:E("DT.G.form.points/DT.G.form.darts*3"); a=f(); print('starts at',round(a)); pg.click('#fin'); time.sleep(.4)
    def three(x,y):
        for _ in range(3): pg.wait_for_function("!DT.G.wait&&!DT.theirs()",timeout=90000); E(f"DT.throwAt({x},{y})")
        pg.wait_for_function("!DT.G.wait",timeout=60000)
    three(0,.103); ok('practice does not count',f()==a); E("DT.back()"); pg.click('#quit'); pg.click('#two [data-v="3"]'); pg.click('#foes [data-v="Joost Bakker"]'); pg.click('#fin'); time.sleep(.4); ok('ordinary games: their own standard',E("!DT.G.cup")); three(0,.134); c=f(); print('after sixty',round(c)); ok('scores count',c>a)
    pg.wait_for_function("DT.G.who==0&&!DT.G.wait",timeout=90000); ok('their throws do not',f()==c); E("DT.back()"); pg.click('#quit'); pg.click('#cupgo'); pg.screenshot(path='/tmp/t/form.png'); pg.click('#make'); pg.click('#fin'); time.sleep(.4)
    r=E("[DT.G.cup.play.off,DT.G.cup.foe.off,DT.G.cup.play.name==DT.G.cup.foe.name,DT.G.cup.play.most[501]]"); print(r); ok('championship: eased to your standard',r[0]>r[1] and r[2]); pg.reload(); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=60000); ok('remembered',abs(f()-c)<.01); print(pg.errs[:4]); b.close()
