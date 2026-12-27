# Cuts and polishes Dave's Voicebox takes. Usage: dave.py <folder of wavs> <out folder>. Only ever the call itself: anything he said around it is cut away.
import sys,glob,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shape import trim
U,OUT=sys.argv[1].rstrip('/')+'/',sys.argv[2]; os.makedirs(OUT,exist_ok=True)
def take(k,a=None,b=None):
    x,sr=sf.read(glob.glob(U+k)[0],dtype='float64'); x=x[int((a or 0)*sr):int(b*sr) if b else None].copy(); n=int(.008*sr); x[:n]*=np.linspace(0,1,n); m=int(.04*sr); x[-m:]*=np.linspace(1,0,m); return x,sr
def slow(x,sr,by):                              # longer, same pitch
    if by==1: return x
    sf.write('/tmp/d/_a.wav',x,sr,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/d/_a.wav','-af',f'rubberband=tempo={1/by}:formant=preserved:transients=smooth:window=long','-c:a','pcm_f32le','/tmp/d/_b.wav'],check=True); return sf.read('/tmp/d/_b.wav',dtype='float64')[0]
def level(x,sr,rms=.15):
    x=trim(x,sr,.03); x=sosfilt(butter(2,80,'high',fs=sr,output='sos'),x); w=int(.12*sr); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same'))+1e-6; x=x*(e/e.max()+.12)**-.28; v=np.abs(x)>.05*np.abs(x).max(); x*=rms/np.sqrt((x[v]**2).mean()); return np.tanh(x*1.25)/1.25
def room(x,sr,w=.5):
    o=np.zeros(len(x)+int(.8*sr)); o[:len(x)]=x; lo=sosfilt(butter(1,2800,fs=sr,output='sos'),x)
    for d,g in((.047,.12),(.113,.17),(.19,.11),(.28,.08),(.4,.05),(.56,.03)): k=int(d*sr); o[k:k+len(x)]+=lo*g*w
    return o/max(1,np.abs(o).max()/.95)
O={'n145':take('player-one--you-require-one-hu*')}
# ten whole takes of the 180, nothing stretched or joined; three were said after a lead-in, which is cut off
for i,(k,a) in enumerate((('343c',0),('c0f0',0),('215c',0),('34f7',0),('0790',1.5),('bc9d',.2),('9518',1.48),('8565',0),('0b49',1.62),('ca33',.15)),1): O[f'e{i}']=take(f'*-{k}*',a)
if __name__=='__main__':
    for k,(x,sr) in O.items():
        y=room(level(x,sr),sr); sf.write(f'/tmp/d/{k}.wav',y,sr); subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/d/{k}.wav','-b:a','96k',f'{OUT}/{k}.mp3'],check=True)
