# The picture for the app on a TV's home screen, 320 by 180: the name in chalk, and Dave.
import sys; sys.path.insert(0,'tests')
from srv import *
with sync_playwright() as p:
    b,pg=chrome(p,None,1280,720,1,False); pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000)
    pg.evaluate("""()=>{document.querySelector('#sheet').style.display='none';document.documentElement.style.setProperty('--dave','104vh');DT.scene.slatesOn(false);DT.scene.slates.forEach(o=>o.g.visible=false);document.body.insertAdjacentHTML('beforeend','<div style="position:fixed;inset:0;z-index:1;background:radial-gradient(ellipse at 30% 50%,rgba(2,12,8,.82),rgba(2,10,7,.45))"></div><h1 class="logo" style="position:fixed;z-index:9;left:54px;top:170px;font-size:270px;margin:0;text-align:center">Darts<small>With Dave!</small></h1>')}"""); pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/banner.png'); b.close()
from PIL import Image
Image.open('/tmp/banner.png').convert('RGB').resize((320,180),Image.LANCZOS).save('app/src/main/res/drawable-xhdpi/banner.png')
