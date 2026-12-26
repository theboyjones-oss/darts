# Renders the set in Blender: the padded leather wall, the board, and two slates. Usage: set.py <what> <pixels> <samples> <out>
import bpy,sys,math,numpy as np
from mathutils import Vector
WHAT,PX,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.02
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.threads_mode='AUTO'
def lin(h): c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(n,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col) if isinstance(col,str) else col; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def bump(m,scale,strength,dist=.001,detail=6,kind='ShaderNodeTexNoise',rough=None):
    t=m.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new(kind); n.inputs['Scale'].default_value=scale
    if 'Detail' in n.inputs: n.inputs['Detail'].default_value=detail
    p=t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=strength; p.inputs['Distance'].default_value=dist
    t.links.new(g.outputs['Object'],n.inputs['Vector']); o=n.outputs[0]; t.links.new(o,p.inputs['Height']); t.links.new(p.outputs[0],b.inputs['Normal'])
    if rough:
        r=t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value,r.inputs[4].default_value=rough; t.links.new(o,r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness'])
    return p
def mesh(n,v,f,m,smooth=True):
    d=bpy.data.meshes.new(n); d.from_pydata(v,[],f); d.materials.append(m); o=bpy.data.objects.new(n,d); C.objects.link(o)
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    return o
def box(cx,cy,cz,w,h,d,m,bev=.003):
    x,y,z=w/2,h/2,d/2; v=[(cx+a*x,cy+b*y,cz+c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; o=mesh('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; return o
def lathe(pr,m,n=160,pos=(0,0,0)):
    v=[(pos[0]+r*math.cos(a),pos[1]+r*math.sin(a),pos[2]+z) for r,z in pr for a in [2*math.pi*i/n for i in range(n)]]; k=len(pr)
    return mesh('lathe',v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m)
def tube(pts,r,m,closed=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=closed; c.materials.append(m); o=bpy.data.objects.new('t',c); C.objects.link(o); return o
def light(kind,loc,to,e,size=.5,col=(1,.86,.68)):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    if kind=='SPOT': l.spot_size=1.2; l.spot_blend=.8; l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.55,.42,.3,1); W.node_tree.nodes['Background'].inputs[1].default_value=.045
brass=mat('brass','#b98a3e',.27,1); bump(brass,60,.08,rough=(.2,.42))
R=.2255
def ring(e,R=.385,z=.24):
    m=bpy.data.materials.new('led'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); em=t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.85,.66,1); em.inputs[1].default_value=e; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(em.outputs[0],o.inputs[0])
    q=tube([(R*math.cos(a),R*math.sin(a),z) for a in np.linspace(0,2*math.pi,97)[:-1]],.011,m,True); q.visible_camera=False
def cam(span):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span; o=bpy.data.objects.new('c',c); C.objects.link(o); o.location=(0,0,3); S.camera=o
def wall():
    N=1500; L=1.42; x=np.linspace(-L,L,N); X,Y=np.meshgrid(x,x); a=X/.23+Y/.29; b=X/.23-Y/.29
    fa,fb=np.abs(np.sin(math.pi*a)),np.abs(np.sin(math.pi*b)); h=.05*(fa*fb)**.36
    da=np.minimum(a%1,1-a%1); db=np.minimum(b%1,1-b%1); near=np.exp(-((da*da+db*db)/.05)); ang=np.arctan2(((b+.5)%1)-.5,((a+.5)%1)-.5)
    rng=np.random.default_rng(3); ph=rng.random((60,60))*6.28; pa=ph[(np.round(a).astype(int)%60),(np.round(b).astype(int)%60)]
    h+=near*.0022*np.sin(ang*11+pa)+near*.0014*np.sin(ang*19+pa*2)-.008*np.exp(-((da*da+db*db)/.006))
    h+=.0012*np.sin(X*31+np.sin(Y*23)*2)*np.sin(Y*27+np.sin(X*19)*2)
    Z=h-.055; v=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); i=np.arange(N*N).reshape(N,N); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    m=mat('leather','#0d3a2b',.36); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.25; m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.22; bump(m,260,.35,.0012,3,'ShaderNodeTexVoronoi',rough=(.28,.5))
    d=bpy.data.meshes.new('w'); d.vertices.add(len(v)); d.vertices.foreach_set('co',v.astype('f').ravel()); d.loops.add(f.size); d.loops.foreach_set('vertex_index',f.ravel()); d.polygons.add(len(f)); d.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); d.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); d.update(); d.materials.append(m); o=bpy.data.objects.new('w',d); C.objects.link(o)
    pr=[(.0005,.007),(.006,.0062),(.0105,.0035),(.0125,-.001),(.012,-.006)]; r=int(L/.115)+3
    for p in range(-r,r):
        for q in range(-r,r):
            x=(p+q)*.23/2; y=(p-q)*.29/2
            if abs(x)<L and abs(y)<L and math.hypot(x,y)>R: lathe(pr,brass,20,(x,y,-.052))
def board(full):
    if not full: lathe([(0,.045),(R-.003,.045),(R,.042),(R,-.03)],mat('b','#0b0b0b',.7)); return
    ORD=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]; n=3000; g=(np.arange(n)+.5)/n*2*R-R; X,Y=np.meshgrid(g,g); r=np.hypot(X,Y); th=np.degrees(np.arctan2(X,Y)); s=(np.floor((th+9)/18).astype(int)%20); even=(s%2==0)
    col=np.zeros((n,n,3)); hx=lambda h:np.array(lin(h)[:3]); blk,crm,red,grn=hx('#151412'),hx('#d9c79c'),hx('#b3141b'),hx('#0b6b3a')
    col[:]=np.where(even[...,None],blk,crm); tr=((r>.099)&(r<.107))|((r>.162)&(r<.170)); col=np.where(tr[...,None],np.where(even[...,None],red,grn),col)
    col[r>.170]=hx('#100f0e'); col[r<.0159]=grn; col[r<.00635]=red
    rng=np.random.default_rng(1); import cv2
    q=rng.random((n,n)).astype('f'); fib=cv2.GaussianBlur(q,(0,0),1.1); fib=(fib-fib.mean())/fib.std(); big=cv2.GaussianBlur(q,(0,0),26); big=(big-big.mean())/big.std()
    k=np.clip(1+.17*fib+.05*big,.35,1.7)[...,None]; col=col*k+.006*np.clip(fib,0,3)[...,None]*(r<.17)[...,None]
    im=bpy.data.images.new('b',n,n,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; px=np.ones((n,n,4),'f'); px[...,:3]=np.clip(col,0,1); im.pixels.foreach_set(px.ravel())
    m=mat('sisal','#ffffff',.82); t=m.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.5,.5,0); mp.inputs['Scale'].default_value=(1/(2*R),)*3; ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im; t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],ti.inputs[0]); t.links.new(ti.outputs[0],b.inputs['Base Color']); bump(m,1500,.5,.0008,4)
    lathe([(0.0001,.045),(.05,.045),(.1,.045),(.171,.045)],m); rim=mat('rim','#0f0e0d',.55); bump(rim,900,.35,.0006); lathe([(.171,.045),(.1715,.0452),(R-.004,.0452),(R-.001,.044),(R,.041),(R,-.03)],rim)
    st=mat('steel','#d7dadd',.22,1); Zt=.0458
    for rr in(.0159,.099,.107,.162,.170): tube([(rr*math.cos(a),rr*math.sin(a),Zt) for a in np.linspace(0,2*math.pi,241)[:-1]],.00062,st,True)
    tube([(.00635*math.cos(a),.00635*math.sin(a),Zt) for a in np.linspace(0,2*math.pi,49)[:-1]],.0006,st,True)
    for i in range(20):
        a=math.radians(18*i+9); tube([(.0159*math.sin(a),.0159*math.cos(a),Zt),(.176*math.sin(a),.176*math.cos(a),Zt)],.00062,st)
    tube([(.2175*math.cos(a),.2175*math.sin(a),.0475) for a in np.linspace(0,2*math.pi,241)[:-1]],.0011,st,True)
    F=bpy.data.fonts.load('/tmp/t/num.ttf'); wh=mat('num','#e9e6dc',.35,.0)
    for i,v in enumerate(ORD):
        a=math.radians(18*i); c=bpy.data.curves.new('n','FONT'); c.body=str(v); c.font=F; c.size=.036; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0009; c.bevel_depth=.0002; c.materials.append(wh); o=bpy.data.objects.new('n',c); C.objects.link(o); o.location=(.195*math.sin(a),.195*math.cos(a),.0475); o.rotation_euler=(0,0,-a+(math.pi if math.cos(a)<-.1 else 0))
def slate(w,h):
    m=mat('slate','#17191a',.8); t=m.node_tree; b=t.nodes['Principled BSDF']; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,3.2,1); mp.inputs['Rotation'].default_value=(0,0,.5); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value=9; cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.95; cr.color_ramp.elements[0].color=lin('#15181a'); cr.color_ramp.elements[1].color=lin('#34393b')
    for x,y in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],nz.inputs[0]),(nz.outputs[0],cr.inputs[0]),(cr.outputs[0],b.inputs['Base Color'])): t.links.new(x,y)
    box(0,0,.0,w-.02,h-.02,.012,m,.001); e=.017
    for y in(-1,1): box(0,y*(h/2-e/2),.004,w,e,.022,brass,.004)
    for x in(-1,1): box(x*(w/2-e/2),0,.004,e,h-e*2+.004,.022,brass,.004)
    for x in(-1,1):
        for y in(-1,1): lathe([(.0002,.018),(.0035,.0175),(.005,.0155),(.0052,.013)],mat('s','#8d6a30',.3,1),20,(x*(w/2-e/2),y*(h/2-e/2),0))
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.film_transparent=True; X=Y=PX
if WHAT=='wall': wall(); board(False); ring(88,.29,.17); cam(1.9); light('AREA',(-1.2,2.0,1.5),(0,0,0),14,.5); light('AREA',(1.3,1.9,1.4),(.2,0,0),9,.4)
if WHAT=='board': board(True); ring(21); cam(2*R+.004); light('AREA',(-.5,1.2,1.2),(0,0,0),3,.25)
if WHAT in('wide','tall'):
    w,h=(.82,.36) if WHAT=='wide' else (.38,.62); slate(w,h); cam(max(w,h)); light('AREA',(-.3,.9,1.1),(0,0,0),13,.5); light('AREA',(.5,-.3,.9),(0,0,0),5,.3)
    if w>h: Y=int(PX*h/w)
    else: X=int(PX*w/h)
S.render.resolution_x,S.render.resolution_y=X,Y; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
