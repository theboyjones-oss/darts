# Makes pretend camera films out of a real room, a real closed hand and a real open hand: one near, one across a room.
import cv2,numpy as np,subprocess,sys,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
M='/tmp/t/m/'; W,H=1280,720; F=.77*W
D=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/claude/darts/www/vision/hand_full.task'),min_hand_detection_confidence=.2))
def prep(im,a):
    r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(im[...,::-1]))).hand_landmarks[0]; P=np.array([[p.x*im.shape[1],p.y*im.shape[0]] for p in r]); c=P[[0,1,5,9,13,17]].mean(0); k=np.linalg.norm(P[0]-P[9])/.095
    return im.astype('f'),a.astype('f'),c,k
v=cv2.VideoCapture(M+'asl_hand.25fps.mp4')
for _ in range(14*22): v.read()
g=v.read()[1]; b=g.astype('f'); a=np.clip((b[...,2]-b[...,0]+28)/30,0,1); a=cv2.GaussianBlur(a,(0,0),1.2); fist=prep(g,a)
h=cv2.imread(M+'hands.jpg')[:,:352]; a=np.clip((235-h.min(2).astype('f'))/40,0,1); h=np.clip(h*np.array([1.05,1.12,1.3])+18,0,255).astype('u1'); hand=prep(h,a)
room=cv2.imread(M+'room.png'); room=cv2.copyMakeBorder(room,60,0,0,0,cv2.BORDER_REPLICATE)
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
AIM=[(.0,.0),(.05,.085),(-.09,-.04)]
def pose(t,z0):
    n=int(t//3.8)%3; s=t%3.8; ax,ay=AIM[n]; m=ease((s-1.95)/.5)-ease((s-.5)/.8)*0; x=ax*m; y=ay*m; z=z0; op=1 if s<1.55 else 0
    if s>=2.95: z+=.1*ease((s-2.95)/.3)
    if s>=3.25: f=ease((s-3.25)/.17); z-=.36*f; y-=.05*f; op=1 if s>3.25+.1 else 0
    if s<.5 and t>.5: q=ease(s/.5); px,py=AIM[(n-1)%3]; z=z0-.26*(1-q); x=px*(1-q); y=(py-.05)*(1-q)
    return x,y,z,op
def film(out,z0,cx,cy,bg,secs=22.8,fps=30):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-pix_fmt','yuvj420p','-q:v','3','-f','mjpeg',out],stdin=subprocess.PIPE); rng=np.random.default_rng(1); still=None
    for i in range(int(secs*fps)):
        acc=np.zeros((H,W,3),'f')
        for sub in(0,.25,.5):                                                  # a half-open shutter, so fast hands smear
            x,y,z,op=pose((i+sub)/fps,z0); im,al,c,k=(hand if op else fist); q=F/z/k*1.0; tx=cx-x*F/z; ty=cy-y*F/z; Mx=np.float32([[q,0,tx-c[0]*q],[0,q,ty-c[1]*q]]); fl=cv2.INTER_AREA if q<1 else 1
            if q<.5: s=.5*(1/q)**.0; im2,al2=im,al
            A=cv2.warpAffine(cv2.GaussianBlur(al,(0,0),max(.01,.4/q)),Mx,(W,H),flags=1)[...,None]; I=cv2.warpAffine(cv2.GaussianBlur(im,(0,0),max(.01,.4/q)),Mx,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE); acc+=bg*(1-A)+I*A
        o=np.clip(acc/3+rng.normal(0,3,(H//2,W//2,1)).repeat(2,0).repeat(2,1),0,255).astype('u1'); p.stdin.write(o.tobytes())
        if i in(20,70): cv2.imwrite(out+f'.{i}.jpg',o)
    p.stdin.close(); p.wait()
far=cv2.resize(room[25:25+206,130:496],(W,H),interpolation=cv2.INTER_CUBIC).astype('f'); k=W/366
film('/tmp/t/far.mjpeg',2.5,(313-130)*k,(31+60-25-9)*k,far)
near=cv2.GaussianBlur(cv2.resize(room[60:260,0:300],(W,H)),(0,0),6).astype('f'); film('/tmp/t/near.mjpeg',.95,560,330,near)
