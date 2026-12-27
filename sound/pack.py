# Packs Dave's clips into one mp3, with an index: where each clip starts, how long it is, and where "Player one," or "Player two," ends.
import subprocess,glob,json,os,sys
clips,out=sys.argv[1:3]; cuts=json.load(open(clips+'/cuts.json')); ix={}; b=b''
for f in sorted(glob.glob(clips+'/*.wav')):
    k=os.path.basename(f)[:-4]
    if k[0]=='r' and int(k[1:])>180: continue   # he only says what's left when it can be finished in three darts
    d=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','24000','-b:a','48k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0','-write_xing','0','-f','mp3','-'],capture_output=True).stdout; ix[k]=[len(b),len(d)]+([cuts[k]] if k in cuts else []); b+=d
open(out+'/caller.mp3','wb').write(b); json.dump(ix,open(out+'/caller.json','w'),separators=(',',':')); print(len(ix),'clips',len(b)//1024,'KB')
