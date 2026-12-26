# Runs the hand tracker over a film at full speed and saves the points, for replay.mjs.
import cv2,json,sys,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
n,model=sys.argv[1],sys.argv[2]; W,H=1280,720
D=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=f'/home/claude/darts/www/vision/hand_{model}.task'),running_mode=vision.RunningMode.VIDEO,min_hand_detection_confidence=.35,min_hand_presence_confidence=.4,min_tracking_confidence=.3))
c=cv2.VideoCapture(f'/tmp/t/{n}.mjpeg'); out=[]; i=0; cx,cy=(560,330) if n=='near' else (612,220); s=640 if n=='near' else 250
while 1:
    ok,f=c.read()
    if not ok:break
    x,y=int(cx-s/2),int(cy-s/2); g=cv2.copyMakeBorder(f,s,s,s,s,cv2.BORDER_CONSTANT)[y+s:y+2*s,x+s:x+2*s]; g=cv2.resize(g,(min(s,320),)*2,interpolation=cv2.INTER_AREA)
    r=D.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(g[...,::-1])),i*33+1)
    out.append({'t':i*1000/30,'hand':r.hand_landmarks and {'p':[[(x+p.x*s)/W,(y+p.y*s)/H] for p in r.hand_landmarks[0]],'w':[[p.x,p.y,p.z] for p in r.hand_world_landmarks[0]]} or None}); i+=1
    if out[-1]['hand']: P=out[-1]['hand']['p']; cx+=.7*(np.mean([p[0] for p in P])*W-cx); cy+=.7*(np.mean([p[1] for p in P])*H-cy)
json.dump(out,open(f'/tmp/t/{n}_{model}.json','w')); print(n,model,i,sum(1 for o in out if not o['hand']),'missed')
