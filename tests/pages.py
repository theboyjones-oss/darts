# Every page on phones both ways up, a tablet and TVs: flags anything that scrolls, runs off the side or hides behind Dave.
import sys; sys.path.insert(0,'tests')
from srv import *
SZ=[(800,340,2),(915,390,2),(1280,720,1),(1180,820,1),(360,780,2),(1920,1080,1)]
with sync_playwright() as p:
    U=serve()
    for w,h,d in SZ:
        b,pg=chrome(p,None,w,h,d,w<1000); pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000); n=f'{w}x{h}'; E=pg.evaluate; E(f"DT.insets({36 if min(w,h)<500 else 0},0)")
        def S(k):
            pg.wait_for_timeout(250); pg.screenshot(path=f'/tmp/t/s_{n}_{k}.png'); r=E("""(()=>{const s=document.querySelector('#sheet'),W=innerWidth,H=innerHeight,m=document.querySelector('#mc').getBoundingClientRect(),o=[];for(const e of s.querySelectorAll('button,h1,h2,p,legend,select')){const r=e.getBoundingClientRect();if(!r.width)continue;if(r.left<-1||r.right>W+1)o.push('SIDE '+(e.id||e.textContent.slice(0,20)));if(s.scrollHeight<=H&&r.right>m.left+6&&r.bottom>m.top+6&&r.left<m.right&&r.top<H)o.push('DAVE '+(e.id||e.textContent.slice(0,20)))}return [s.scrollHeight-s.clientHeight,o.join('; ')]})()""")
            if r[0]>0 or r[1]: print(n,k,'scrolls' if r[0]>0 else '',r)
        S('first'); pg.click('#kind [data-v="501"]'); pg.click('#two [data-v="3"]'); S('pick'); pg.click('#foes [data-v="Priya Nair"]'); S('home'); pg.click('#cupgo'); S('cup'); pg.click('#make'); S('draw'); pg.click('#fin'); pg.wait_for_timeout(2600); S('play'); E("DT.back()"); S('menu')
        E("document.querySelector('#quit').click()"); pg.click('#fin'); pg.wait_for_timeout(300); E("DT.G.finger=false;DT.back()"); S('hmenu'); E("document.querySelector('#quit').click()"); pg.click('#go'); pg.wait_for_selector('#re',timeout=60000); S('trouble'); print(n,'done',[e for e in pg.errs if 'NotFound' not in e][:3]); b.close()
