# Plays the real game, in real time, from a pretend camera film. Usage: play.py near|far
import sys,time; sys.path.insert(0,'tests')
from srv import *
n=sys.argv[1]
with sync_playwright() as p:
    b,pg=chrome(p,f'/tmp/t/{n}.mjpeg',400,225,1,False); E=pg.evaluate; pg.goto(serve()); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=90000); pg.click('#go'); t0=time.time(); pg.wait_for_function("DT.G.mode!='load'",timeout=90000); print('started',round(time.time()-t0,1),E("DT.G.mode"),E("document.querySelector('#sheet').textContent.slice(0,200)") if E("DT.G.mode")!='play' else '')
    E("()=>{window.LOG=[];window.S={n:0,h:0,z:0,lock:0};const T=DT.tracker,o=T.on.frame;T.on.frame=(m,t)=>{S.n++;if(m){S.h++;S.zs=(S.zs||[]);S.zs.push(+m.z.toFixed(2));(S.hg=S.hg||[]).push(+m.hang.toFixed(2))}if(T.crop)S.z++;if(T.find.locked)S.lock++;o(m,t)};window.hook=()=>{const H=DT.hand;if(H.k)return;H.k=1;for(const k in H.on){const f=H.on[k];H.on[k]=a=>{LOG.push([k,(performance.now()/1000).toFixed(1),a&&a.speed?[a.x,a.y,a.speed].map(v=>+v.toFixed(3)):a||'']);f(a)}}};hook()}")
    s=0
    while time.time()-t0<int(sys.argv[2]) if len(sys.argv)>2 else 48:
        time.sleep(1); E("hook()"); s+=1
        if s in(4,9,15,30): pg.screenshot(path=f'/tmp/t/g_{n}_{s}.png')
    print('hang',E('S.hg&&[.1,.5,.9].map(q=>S.hg.slice().sort((a,b)=>a-b)[S.hg.length*q|0])'));print(n,'fps',E("DT.tracker.fps.toFixed(1)"),'ms',E("DT.tracker.ms.slice(-5).map(Math.round)"),'model',E("DT.tracker.model"),E("({n:S.n,hand:S.h,zoomed:S.z,locked:S.lock})"),'z',E("S.zs&&[Math.min(...S.zs),S.zs.slice().sort((a,b)=>a-b)[S.zs.length>>1],Math.max(...S.zs)]"))
    print(E("({why:DT.tracker.why,w:DT.tracker.video.videoWidth,h:DT.tracker.video.videoHeight,idle:DT.tracker.idle,wait:!!DT.tracker.wait,ct:DT.tracker.video.currentTime})"))
    for l in E("LOG"): print(*l)
    print(E("DT.G.par"),E("DT.G.match.visit.map(h=>h.short)"),E("DT.G.match.total"),pg.errs[:4],pg.out[:3]); b.close()
