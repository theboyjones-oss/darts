# Renders the fancy-dress crowd as a sheet: 12 people across, 8 poses down. Usage: fans.py <front|back> <pixels per person> <samples> <out>
import bpy,sys,math,numpy as np
from mathutils import Vector
SIDE,CW,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; ONLY=[int(a) for a in sys.argv[5].split(',')] if len(sys.argv)>5 else range(8)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
lin=lambda h:[(lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5)]+[1]
M={}
def mat(c,r=.6,m=0,sh=.25):
    k=(c,r,m)
    if k not in M:
        q=bpy.data.materials.new('m'); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Sheen Weight'].default_value=0 if m else sh; M[k]=q
    return M[k]
SK=['#f1c3a0','#c98a5e','#8a5636','#f6d2b5','#5f3a26','#e3a87f']
def obj(v,f,m,sub=0,smooth=True):
    d=bpy.data.meshes.new('d'); d.from_pydata([tuple(map(float,p)) for p in v],[],f); d.materials.append(m); d.polygons.foreach_set('use_smooth',[smooth]*len(d.polygons)); o=bpy.data.objects.new('o',d); C.objects.link(o)
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
    return o
class Fan:
    """x: across, z: up, -y: towards the camera in front."""
    def __init__(s,ox,oz,tilt): s.o=np.array([ox,0,oz]); s.c,s.s=math.cos(tilt),math.sin(tilt); s.py=.95
    def at(s,p): x,y,z=p; z0=z-s.py; return np.array([x*s.c-z0*s.s,y,x*s.s+z0*s.c+s.py])+s.o
    def ball(s,p,r,m,rot=0,n=24):
        r=(r,)*3 if np.isscalar(r) else r; v=[];f=[]
        for i in range(n//2+1):
            for j in range(n):
                a,b=math.pi*i/(n//2),2*math.pi*j/n; q=np.array([r[0]*math.sin(a)*math.cos(b),r[1]*math.sin(a)*math.sin(b),r[2]*math.cos(a)]); q=np.array([q[0]*math.cos(rot)-q[2]*math.sin(rot),q[1],q[0]*math.sin(rot)+q[2]*math.cos(rot)]); v.append(s.at(np.array(p)+q))
        f=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(n//2) for j in range(n)]; return obj(v,f,m)
    def lathe(s,pr,m,p=(0,0,0),flat=1,n=32,bend=0,lean=0):
        v=[]
        for r,z in pr:
            for j in range(n): b=2*math.pi*j/n; v.append(s.at((p[0]+r*math.cos(b)+bend*max(0,z)**2+lean*z,p[1]+r*flat*math.sin(b),p[2]+z)))
        return obj(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pr)-1) for j in range(n)],m)
    def tube(s,pts,rs,m):
        c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=5; c.resolution_u=10; c.use_fill_caps=True; q=c.splines.new('BEZIER'); q.bezier_points.add(len(pts)-1)
        for b,p,r in zip(q.bezier_points,pts,rs): b.co=tuple(s.at(p)); b.radius=r; b.handle_left_type=b.handle_right_type='AUTO'
        c.materials.append(m); o=bpy.data.objects.new('t',c); C.objects.link(o); return o
    def box(s,p,sz,m,rot=0):
        v=[]
        for a in(-1,1):
            for b in(-1,1):
                for c in(-1,1): x,z=a*sz[0]/2,c*sz[2]/2; v.append(s.at((p[0]+x*math.cos(rot)-z*math.sin(rot),p[1]+b*sz[1]/2,p[2]+x*math.sin(rot)+z*math.cos(rot))))
        o=obj(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,0,False); q=o.modifiers.new('b','BEVEL'); q.width=.012; q.segments=3; return o
FONT=bpy.data.fonts.load('/tmp/t/num.ttf')
def text(F,t,p,size,m,back=False,rot=0):
    c=bpy.data.curves.new('n','FONT'); c.body=t; c.font=FONT; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.004; c.materials.append(m); o=bpy.data.objects.new('n',c); C.objects.link(o); o.location=tuple(F.at(p)); o.rotation_euler=(math.pi/2,-rot if not back else rot,math.pi if back else 0)
# poses: hands (left, right) as x, y, z; head tilt; lean; mouth 0..1
P=[dict(L=(-.40,-.16,.52),R=(.42,-.12,.55),t=.04,m=.15,b=0),dict(L=(-.42,-.12,.55),R=(.40,-.16,.52),t=-.04,m=.3,b=.03),dict(L=(-.27,-.42,1.02),R=(.27,-.42,1.02),t=.03,m=.6,b=.02),dict(L=(-.055,-.47,1.10),R=(.055,-.47,1.10),t=-.03,m=.7,b=0),
   dict(L=(-.55,-.10,1.80),R=(.55,-.10,1.80),t=.05,m=1,b=.07),dict(L=(-.33,-.14,1.90),R=(.33,-.14,1.90),t=-.05,m=.9,b=0),dict(L=(-.44,-.20,.92),R=(.42,-.12,1.92),t=-.09,m=1,b=.06),dict(L=(-.42,-.12,1.92),R=(.44,-.20,.92),t=.09,m=1,b=.06)]
SUIT=['#f5cf1e','#f4f4f0','#f4f4f0','#c81d24','#6b4a2c','#d99a1f','#6a2a93','#f7f5ef','#8d5a34','#2a49b5','#ffd23c','#1e8a57']
def fan(k,q,ox,oz):
    Q=q; p=P[q]; F=Fan(ox,oz+p['b'],p['t']); sk=mat(SK[(k*5+1)%6],.5); suit=mat(SUIT[k],.7); H=np.array([0,-.02,1.30]); face=k not in()
    full=k in(0,5,8)
    body=[(.30,-.2),(.33,.1),(.34,.4),(.315,.7),(.25,.90),(.13,1.0),(.10,1.12)]
    if k==0: F.lathe([(.30,-.2),(.36,.2),(.385,.7),(.37,1.1),(.335,1.4),(.25,1.65),(.13,1.86),(.075,1.97)],suit,flat=.86,bend=.028); F.ball((.115,0,1.985),(.07,.07,.055),mat('#4a3216'))
    elif k==5:
        F.lathe([(.32,-.2),(.38,.2),(.40,.7),(.375,1.15),(.31,1.48),(.18,1.62)],suit,flat=.88)
        for i in range(9):
            for j in range(16):
                z=.0+i*.165; r=np.interp(z,[-.2,.2,.7,1.15,1.48,1.62],[.32,.38,.40,.375,.31,.18]); a=2*math.pi*(j+.5*(i%2))/16
                if not(z>1.05 and z<1.5 and math.sin(a)<-.45): F.ball((r*math.cos(a),r*.88*math.sin(a),z),(.045,.045,.05),mat('#a86a12'),n=10)
        for i in range(14): a=i*2.4; r=.05+.012*i; F.tube([(0,0,1.56),(r*1.1*math.cos(a),r*math.sin(a),1.74),(r*2.3*math.cos(a),r*2*math.sin(a),2.03-.012*i)],[.05,.045,.004],mat('#2c8a3a'))
    else: F.lathe(body,suit,flat=.74)
    if k==8: F.ball(H+(0,.03,.03),(.30,.285,.31),suit); [F.ball(H+(x,.02,.29),(.095,.05,.095),suit) for x in(-.2,.2)]; [F.ball(H+(x,-.02,.29),(.055,.04,.055),mat('#e7bd93')) for x in(-.2,.2)]; F.ball((0,-.2,.55),(.21,.09,.27),mat('#e7bd93'))
    # head
    hy=-.20 if k==0 else -.21 if k==5 else -.10 if k==8 else 0; hr=(.215,.17,.225) if full else (.235,.225,.255); F.ball(H+(0,hy,0),hr,sk)
    fy=H[1]+hy-hr[1]
    if k!=10: [F.ball((x,fy+.022,1.345),(.03,.022,.042),mat('#15110f',.15)) for x in(-.085,.085)]; [F.ball((x+.01,fy+.002,1.36),.0095,mat('#ffffff',.2),n=8) for x in(-.085,.085)]
    hc=['#3a2416','#1a1412','#b5642a','#3a2416','#c9571c','#22160f','#6b3d1d','#2b1d14','#2b1d14','#d9d4c8','#ff4fa3','#7a4a22'][k]
    [F.tube([(x-.045,fy+.018,1.425+.01*(x>0)),(x,fy+.0,1.443),(x+.045,fy+.018,1.425+.01*(x<0))],[.011,.013,.011],mat(hc)) for x in(-.09,.09)]
    mo=p['m']; F.ball((0,fy+.03,1.225-.012*mo),(.075+.015*mo,.035,.018+.062*mo),mat('#5a0f14',.4)); 
    if mo>.4: F.ball((0,fy+.012,1.262),(.06,.02,.017),mat('#ffffff',.3)); F.ball((0,fy+.018,1.185-.015*mo),(.042,.022,.022),mat('#e0616a',.4))
    F.ball((0,fy-.006,1.295),(.03,.034,.026),sk); [F.ball((x,fy+.045,1.262),(.045,.02,.032),mat('#e8806a' if k%6 not in(2,4) else '#b0573f')) for x in(-.145,.145)]
    if not full: [F.ball((x,.0,1.29),(.03,.045,.06),sk) for x in(-.235,.235)]
    # hats, hair and beards
    if k in(1,2,6,7,11): F.ball(H+(0,.045,.05),(.248,.225,.235),mat(hc,.8))
    if k==1: F.lathe([(.29,0),(.29,.03),(.20,.035),(.052,.56),(.0,.57)],mat('#ff5a14',.45),(0,.01,1.47)); F.lathe([(.158,.18),(.111,.33)],mat('#fbfbf6',.4),(0,.01,1.47)); text(F,'T20',(0,-.262,.62),.2,mat('#d6202a'))
    if k==2:
        for a in np.linspace(0,2*math.pi,17)[:-1]:
            v=[]; 
            for r,z in body[:-1]:
                for da in(-.095,.095): v.append(F.at(((r+.004)*math.cos(a+da),(r+.004)*.74*math.sin(a+da),z)))
            obj(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],mat('#141414'))
        F.ball(H+(0,.02,.155),(.25,.235,.125),mat('#141414')); F.ball(H+(0,-.23,.17),(.17,.13,.02),mat('#141414'))
    if k==3: F.lathe([(.265,0),(.25,.12),(.19,.27),(.10,.44),(.03,.56)],mat('#d31f28'),(0,.01,1.43),bend=.45); F.ball((.155,0,1.99),.07,mat('#ffffff',.9)); F.tube([(.25*math.cos(a),.01+.24*math.sin(a),1.44) for a in np.linspace(0,2*math.pi,13)],[.052]*13,mat('#ffffff',.9)); 
    if k in(3,9): [F.ball((x,-.2+.02*abs(x)*10,z),(.085,.06,.09),mat('#f4f2ea',.9)) for x,z in((-.15,1.17),(.15,1.17),(-.07,1.08),(.07,1.08),(0,1.02),(0,.93))]; F.tube([(-.11,-.245,1.245),(0,-.262,1.272),(.11,-.245,1.245)],[.018,.03,.018],mat('#f4f2ea',.9))
    if k==3: F.lathe([(.350,.33),(.350,.43)],mat('#1a1614',.4),flat=.75); F.box((0,-.262,.38),(.13,.03,.12),mat('#e0b04a',.25,1)); F.tube([(0,-.255,.9),(0,-.262,.45)],[.04,.04],mat('#ffffff',.9))
    if k==4: F.ball(H+(0,.01,.09),(.262,.25,.2),mat('#9aa0a6',.28,1)); F.tube([(.262*math.cos(a),.01+.25*math.sin(a),1.40) for a in np.linspace(0,2*math.pi,13)],[.027]*13,mat('#c08d3a',.3,1)); [F.tube([(x*.22,0,1.47),(x*.40,0,1.50),(x*.47,-.01,1.69)],[.065,.05,.006],mat('#efe2c4',.4)) for x in(-1,1)]; [F.ball((x,-.19,z),(.09,.07,.1),mat('#c9571c',.9)) for x,z in((-.14,1.14),(.14,1.14),(-.06,1.05),(.06,1.05),(0,.98))]; F.lathe([(.36,.62),(.36,.82),(.27,.95)],mat('#cfc4b2',1),flat=.8)
    if k==6: 
        F.lathe([(.225,0),(.24,.1)],mat('#e9b93f',.22,1),(0,.01,1.49)); [F.tube([(.235*math.cos(a),.01+.235*math.sin(a),1.56),(.25*math.cos(a),.01+.25*math.sin(a),1.73)],[.048,.004],mat('#e9b93f',.22,1)) for a in np.linspace(0,2*math.pi,9)[:-1]]; [F.ball((.255*math.cos(a),.01+.255*math.sin(a),1.735),.02,mat('#e0263a',.15)) for a in np.linspace(0,2*math.pi,9)[:-1]]; F.lathe([(.33,.72),(.35,.85),(.24,.98)],mat('#fbf8f0',1),flat=.82); F.tube([(0,-.27,.8),(0,-.268,0)],[.06,.06],mat('#fbf8f0',1))
    if k==7: F.lathe([(.225,0),(.225,.16),(.30,.24),(.33,.36),(.27,.47),(.1,.52),(0,.52)],mat('#ffffff',.8),(0,.01,1.47)); F.tube([(-.13,-.225,1.255),(-.05,-.262,1.275),(0,-.262,1.262),(.05,-.262,1.275),(.13,-.225,1.255)],[.006,.03,.018,.03,.006],mat('#2b1d14')); [F.ball((x,-.25+.0*z,z),.022,mat('#222222',.3)) for x in(-.09,.09) for z in(.4,.56,.72)]; F.tube([(-.13,-.14,1.0),(0,-.2,.95),(.13,-.14,1.0)],[.04,.05,.04],mat('#d6202a'))
    if k==9:
        F.lathe([(.40,0),(.40,.015),(.25,.04),(.17,.30),(.07,.55),(.01,.68)],mat('#2a49b5'),(0,.01,1.45),bend=.18)
        for i in range(9): a=i*2.4-1.2; z=.12+.045*i; r=np.interp(z,[.04,.3,.55],[.25,.17,.07])+.006; F.ball((r*math.cos(a)+.18*z*z,.01+r*math.sin(a),1.45+z),(.024,.024,.024),mat('#ffd84a',.3),n=8)
    if k==10: 
        R=np.random.default_rng(4)
        for i in range(70): u=R.random()*2*math.pi; w=R.uniform(-.25,1); r=.33; c=math.sqrt(1-w*w); q=np.array([r*c*math.cos(u),r*c*math.sin(u)*.9+.05,r*w+.06]); 
        for i in range(90):
            w=1-2*(i+.5)/90; u=i*2.39996; c=math.sqrt(1-w*w); q=np.array([.31*c*math.cos(u),.05+.28*c*math.sin(u),.09+.31*w])
            if not(q[1]<-.03 and q[2]<.13 and abs(q[0])<.2): F.ball(H+q,.095,mat('#ff3f9b',.9),n=12)
        [F.ball((x,fy+.005,1.35),(.085,.03,.072),mat('#111318',.08)) for x in(-.095,.095)]; F.tube([(-.2,fy+.05,1.36),(0,fy-.01,1.37),(.2,fy+.05,1.36)],[.012]*3,mat('#ffd23c',.3))
    if k==11: F.ball(H+(0,-.01,.14),(.265,.27,.12),mat('#6d5a3a',.9)); F.ball(H+(0,-.22,.12),(.17,.12,.025),mat('#6d5a3a',.9)); F.lathe([(.352,.16),(.352,.22)],mat('#ffd23c'),flat=.75); F.lathe([(.345,.50),(.340,.56)],mat('#ffd23c'),flat=.75)
    # arms
    L,Rr=np.array(p['L'],float),np.array(p['R'],float)
    if k==11: cx=[0,.03,.0,.0,.0,.05,-.05,.05][Q]; cz=[.62,.64,1.0,1.03,1.84,1.88,1.82,1.82][Q]; rot=[.03,-.04,.05,-.05,.07,-.07,.16,-.16][Q]; L,Rr=np.array([cx-.33,-.30,cz-.02]),np.array([cx+.33,-.30,cz-.02])
    for sx,h in((-1,L),(1,Rr)):
        sh=np.array([sx*(.30 if full else .245),-.02,.90 if not full else .86]); mid=(sh+h)/2; d=h-sh; out=.17 if h[2]<1.5 else .06; el=mid+np.array([sx*out,.05 if h[2]>1.4 else -.02,-.07]); F.tube([sh-(sx*.06,0,0),el,h-(0,0,.03 if h[2]>1.4 else -.03)],[.095,.078,.062],suit if k!=10 else sk)
        if k==10: F.tube([sh-(sx*.06,0,0),sh+(el-sh)*.45],[.105,.095],suit)
        up=1 if h[2]>1.4 else 0; F.ball(h+(0,0,.03 if up else 0),(.075,.065,.082),sk); fist=Q in(6,7) 
        if not fist and k!=11: [F.tube([h+(dx*.6,0,.03+.03*up),h+(dx*1.5,-.01,(.15 if up else -.11)*(1-abs(dx)*2.4))],[.025,.019],sk) for dx in(-.055,-.018,.018,.055)]; F.tube([h+(-sx*.05,0,.02),h+(-sx*.125,-.01,.065 if up else -.03)],[.026,.02],sk)
        if k==3 or k==6: a=el+(h-el)*.78; F.ball(a,(.092,.09,.05),mat('#ffffff',.9))
    if k==11: F.box((cx,-.36,cz+.05),(.66,.025,.40),mat('#fffdf6',.6),rot); back=SIDE=='back'; text(F,'180',(cx,-.378 if not back else -.342,cz+.045),.50,mat('#d6202a'),back,rot)
    if k in(4,7) and Q in(0,1): h=Rr; F.lathe([(.062,0),(.07,.17)],mat('#f0a21c',.12),(h[0],h[1]-.05,h[2]-.02)); F.ball((h[0],h[1]-.05,h[2]+.165),(.074,.074,.04),mat('#fffaf0',.9))
def caller(q,ox):
    """The master of ceremonies: gold sequins, a quiff, a moustache and a microphone."""
    # mouth, right hand (mic), left hand, tilt, brows, bounce
    M_=[(.12,(.17,-.40,1.03),(-.42,-.12,.55),.02,0,0),(.55,(.17,-.40,1.03),(-.44,-.22,.70),.03,.01,0),(1,(.17,-.41,1.03),(-.50,-.25,.95),-.03,.025,.01),(.3,(.17,-.40,1.03),(-.36,-.44,1.02),.05,.03,0),
        (1.25,(.19,-.42,1.02),(-.60,-.12,1.72),-.10,.045,.05),(.8,(.19,-.42,1.02),(-.52,-.14,1.88),-.13,.045,.02),(1.35,(.18,-.42,1.02),(-.66,-.10,1.50),-.06,.05,.06),(.2,(.40,-.14,.60),(-.13,-.30,1.42),.12,-.03,0)][q]
    mo,R_,L_,tl,br,bo=M_; F=Fan(ox,.13+bo,tl); sk=mat('#f0bd98',.45); gold=mat('#ffc52e',.3,.25); H=np.array([0,-.02,1.30])
    F.lathe([(.33,-.2),(.36,.1),(.37,.4),(.345,.7),(.27,.90),(.14,1.0),(.10,1.12)],gold,flat=.76); g=np.random.default_rng(2)
    for i in range(420):
        z=g.uniform(.0,.9); a=g.uniform(0,2*math.pi); r=np.interp(z,[-.2,.1,.4,.7,.9],[.33,.36,.37,.345,.27])+.004
        if not(math.sin(a)<-.55 and z>.35 and abs(math.cos(a))<.16+.5*(z-.35)): F.ball((r*math.cos(a),r*.76*math.sin(a),z),(.014,.014,.014),mat(['#fff0a8','#ffffff','#e08a10'][i%3],.15,.5),n=6)
    F.lathe([(.0,0),(.12,.0),(.17,.30),(.15,.42),(.0,.43)],mat('#fbfbf8',.7),(0,-.125,.56),flat=.93,n=24)
    for x in(-1,1): F.tube([(x*.03,-.285,.42),(x*.12,-.285,.70),(x*.17,-.20,.93),(x*.10,-.06,1.03)],[.022,.045,.045,.03],mat('#15151a',.25)); F.ball((x*.068,-.275,.985),(.068,.03,.048),mat('#c4152b',.35))
    F.ball((0,-.295,.985),(.024,.022,.028),mat('#8e0d1e',.35)); [F.ball((0,-.287-.0*z,z),.012,mat('#15151a',.3),n=8) for z in(.62,.72,.82)]
    F.ball(H,(.235,.225,.255),sk); fy=H[1]-.225; [F.ball((x,.0,1.29),(.03,.045,.06),sk) for x in(-.235,.235)]
    wide=1+.35*min(1,max(0,br*20)); [F.ball((x,fy+.012,1.35),(.052,.022,.058*wide),mat('#ffffff',.2)) for x in(-.085,.085)]; [F.ball((x,fy-.006,1.35),(.026,.012,.032),mat('#1b120d',.12)) for x in(-.085,.085)]; [F.ball((x+.009,fy-.016,1.364),.008,mat('#ffffff',.2),n=8) for x in(-.085,.085)]
    if q==7: [F.ball((x,fy+.004,1.352),(.058,.03,.062),sk) for x in(-.085,.085)]
    hair=mat('#23150e',.35); [F.tube([(x-.055,fy+.012,1.435+br-(.02 if x<0 and br<0 else 0)),(x,fy-.008,1.458+br),(x+.055,fy+.012,1.435+br-(.02 if x>0 and br<0 else 0))],[.014,.019,.014],hair) for x in(-.092,.092)]
    F.ball((0,fy+.03,1.205-.022*mo),(.07+.03*mo,.035,.014+.072*mo),mat('#56101a',.4))
    if mo>.4: F.ball((0,fy+.008,1.243),(.062+.012*mo,.02,.018),mat('#ffffff',.25)); F.ball((0,fy+.014,1.165-.035*mo),(.048,.024,.024),mat('#e0616a',.4))
    F.ball((0,fy-.012,1.298),(.036,.042,.032),mat('#e8a785',.45)); [F.ball((x,fy+.045,1.26),(.05,.02,.036),mat('#e58168')) for x in(-.15,.15)]
    F.tube([(-.155,fy+.05,1.285),(-.11,fy+.0,1.245),(-.02,fy-.018,1.262),(.02,fy-.018,1.262),(.11,fy+.0,1.245),(.155,fy+.05,1.285)],[.005,.024,.022,.022,.024,.005],hair)
    F.ball(H+(0,.06,.07),(.25,.215,.235),hair)
    for i in range(7): x=(i-3)*.055; F.tube([(x,.02,1.50),(x*1.15,-.17,1.575),(x*1.1+.03,-.235,1.68+.03*math.cos(i-3)),(x+.07,-.10,1.745)],[.055,.06,.05,.012],hair)
    for sx,h in((1,np.array(R_)),(-1,np.array(L_))):
        sh=np.array([sx*.265,-.02,.88]); d=h-sh; el=(sh+h)/2+np.array([sx*(.20 if h[2]<1.4 else .07),-.02 if h[2]<1.4 else .05,-.11 if h[2]<1.4 else -.05]); F.tube([sh-(sx*.06,0,0),el,h-(0,0,.05 if h[2]>1.4 else .045)],[.10,.084,.066],gold); F.ball(h-(0,0,.03),(.062,.06,.03),mat('#fbfbf8',.7)); F.ball(h+(0,0,.03),(.075,.068,.08),sk)
        if sx<0: [F.tube([h+(dx*.6,0,.07),h+(dx*1.6,-.01,.17*(1-abs(dx)*2.2))],[.026,.02],sk) for dx in(-.055,-.018,.018,.055)]; F.tube([h+(.05,0,.03),h+(.13,-.01,.075)],[.027,.021],sk)
    h=np.array(R_)
    if q!=7: F.tube([h+(.01,-.055,-.10),h+(-.045,-.045,.105)],[.022,.027],mat('#17171b',.3)); F.ball(h+(-.058,-.043,.148),(.052,.052,.056),mat('#3a3d44',.35,.8)); F.tube([h+(-.075,-.095,.115),h+(-.03,-.095,.128)],[.008,.008],mat('#e2a92c',.2,1))
W,HH=1.62,2.43
rows=list(ONLY)
if SIDE=='caller': [caller(q,(q-3.5)*W) for q in range(8)]
else:
  for r,q in enumerate(rows):
    for k in range(12): fan(k,q,(k-5.5)*W,(len(rows)-1-r)*HH+.13)
def sun(d,e,c,a=.3): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=a; o=bpy.data.objects.new('s',l); C.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
if SIDE!='back': sun((.35,1,-.75),3.0,(1,.90,.78)); sun((-1,-.55,-.35),3.4,(1,.22,.62),.15); sun((1,-.55,-.35),3.4,(.18,.62,1),.15); bg.inputs[0].default_value=(.32,.36,.55,1); bg.inputs[1].default_value=.55
else: sun((0,-1,-.42),4.6,(1,.80,.55),.2); sun((-1,-.25,-.3),2.0,(1,.3,.6),.15); sun((1,-.25,-.3),2.0,(.25,.65,1),.15); bg.inputs[0].default_value=(.12,.16,.16,1); bg.inputs[1].default_value=.35
c=bpy.data.cameras.new('c'); c.type='ORTHO'; o=bpy.data.objects.new('c',c); C.objects.link(o); S.camera=o; cz=(len(rows)*HH)/2-.05
if SIDE!='back': o.location=(0,-9,cz); o.rotation_euler=(math.pi/2,0,0)
else: o.location=(0,9,cz); o.rotation_euler=(math.pi/2,0,math.pi)
if SIDE=='caller': rows=[0]; o.location=(0,-9,HH/2-.05)
N=8 if SIDE=='caller' else 12
S.render.resolution_x=CW*N; S.render.resolution_y=int(CW*1.5)*len(rows); c.ortho_scale=max(N*W,len(rows)*HH); S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
