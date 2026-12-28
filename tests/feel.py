# The same flick has to land in the same place, at the same strength, in the app as it does in a browser.
# The app is taller and is allowed to be slow: its finger readings arrive in lumps, as they do from a busy phone.
import sys,time,math,os; sys.path.insert(0,'tests')
import srv; from srv import *
NATIVE="window.Native={ready(){},load(k){return localStorage.getItem('n_'+k)},save(k,v){localStorage.setItem('n_'+k,v)},keepOn(){},haptic(){},version(){return 'test'},settings(){}}"
GO="""async([frac,up,ms,every,late,lumps])=>{const v=document.querySelector('#view');for(let i=0;i<200&&DT.G.wait;i++)await new Promise(r=>setTimeout(r,60));
 const t0=performance.now(),y0=innerHeight*frac,mk=(k,y,t,c)=>{const e=new PointerEvent(k,{clientX:180,clientY:y,pointerId:1,bubbles:true,coalescedEvents:c||[]});Object.defineProperty(e,'timeStamp',{value:t});return e};
 const at=q=>y0-up*(q<=0?0:q>=1?1:(q*q*(3-2*q)*.5+q*.5)),n=DT.scene.darts.length;v.dispatchEvent(mk('pointerdown',y0,t0));let next=600+late,c=[];
 for(let s=8.33;s<ms;s+=8.33){c.push(mk('pointermove',at(s/ms),t0+600+s));if(600+s>=next){const l=c[c.length-1];v.dispatchEvent(mk('pointermove',l.clientY,l.timeStamp,lumps?c:[]));c=[];next+=every}}
 v.dispatchEvent(mk('pointerup',at(1),t0+606+ms));const d=DT.scene.darts[DT.scene.darts.length-1];return DT.G.wait&&d?[d.land.y,DT.G.strength]:null}"""
FL=[('slow',45,195),('small',60,110),('medium',100,130),('big',170,130),('long',200,220)]
def kind(p,U,h,native,every,lumps):
    b,pg=chrome(p,None,360,h,1,True)
    if native: pg.add_init_script(NATIVE)
    pg.goto(U); pg.wait_for_function("window.DT&&DT.G.mode=='page'",timeout=120000)
    if native: assert 'Version test' in pg.evaluate("document.querySelector('#sheet').innerText") or not lumps
    pg.click('#fin'); time.sleep(3); R={}
    for n,up,ms in FL: R[n]=[pg.evaluate(GO,[.7,up,ms,every,every*q,lumps]) for q in(.1,.4,.7)]
    assert not pg.errs,pg.errs; b.close(); return R
with sync_playwright() as p:
    W=kind(p,serve(),640,False,8.33,True); A=kind(p,serve(),800,True,45,True); O=None
    if len(sys.argv)>1: srv.W=sys.argv[1]; O=kind(p,serve(),800,True,45,False)
    sh=lambda L:' '.join('no throw    ' if x is None else '%+4.0fmm x%.2f'%(x[0]*1000,x[1]) for x in L)
    for n,_,_ in FL:
        same=all((a is None)==(w is None) and (a is None or abs(a[0]-w[0])<.003 and abs(a[1]-w[1])<.02) for a,w in zip(A[n],W[n])); print('ok ' if same else 'BAD',n.ljust(7),'web',sh(W[n]),'| app',sh(A[n]),('| old app '+sh(O[n])) if O else '')
