# Evens out Dave's volume and adds a little hall echo.
import numpy as np
from scipy.signal import butter,sosfilt
from shape import trim
def level(x,sr,rms=.15):
    x=trim(x,sr,.03); x=sosfilt(butter(2,80,'high',fs=sr,output='sos'),x); w=int(.12*sr); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same'))+1e-6; x=x*(e/e.max()+.12)**-.28; v=np.abs(x)>.05*np.abs(x).max(); x*=rms/np.sqrt((x[v]**2).mean()); return np.tanh(x*1.25)/1.25
def room(x,sr,w=.5):
    o=np.zeros(len(x)+int(.8*sr)); o[:len(x)]=x; lo=sosfilt(butter(1,2800,fs=sr,output='sos'),x)
    for d,g in((.047,.12),(.113,.17),(.19,.11),(.28,.08),(.4,.05),(.56,.03)): k=int(d*sr); o[k:k+len(x)]+=lo*g*w
    return o/max(1,np.abs(o).max()/.95)
