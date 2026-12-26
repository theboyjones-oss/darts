# Packs the caller's clips into one mp3, with an index of where each clip starts, and the crowd into mp3s of their own.
import subprocess,glob,json,os,sys
clips,crowd,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True); ix={}; b=b''
for f in sorted(glob.glob(clips+'/*.wav')):
    d=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','24000','-b:a','48k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0','-f','mp3','-'],capture_output=True).stdout; ix[os.path.basename(f)[:-4]]=[len(b),len(d)]; b+=d
open(out+'/caller.mp3','wb').write(b); json.dump(ix,open(out+'/caller.json','w'),separators=(',',':'))
for f in glob.glob(crowd+'/*.wav'): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-b:a','112k' if 'murmur' not in f else '96k',out+'/'+os.path.basename(f)[:-4]+'.mp3'])
print(len(ix),'clips',len(b)//1024,'KB'); print(subprocess.run(['du','-sh',out],capture_output=True,text=True).stdout)
