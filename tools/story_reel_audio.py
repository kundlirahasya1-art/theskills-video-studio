import json,subprocess,numpy as np,wave
SR=44100
T=json.load(open('/tmp/s/times.json'));TOT=T['total']+0.3;N=int(TOT*SR)
def load(p,s,e):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ss',str(s),'-t',str(e-s),'-ac','1','-ar',str(SR),'-af','highpass=f=80','-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.float32).copy();fd=int(0.02*SR)
    a[:fd]*=np.linspace(0,1,fd);a[-fd:]*=np.linspace(1,0,fd);return a
SL=[('narr',0,2.9),('ananya',0,5.9),('pandit',0,2.5),('narr',3.30,6.85),('pandit',2.70,7.70),('ananya',6.30,8.60),('pandit',8.0,13.1),('narr',7.05,9.7),('narr',10.0,13.5)]
vo=np.zeros(N,np.float32)
for (f,s,e),at in zip(SL,T['EV']):
    a=load(f'/tmp/s/{f}.mp3',s,e);i=int(at*SR);vo[i:i+len(a)]+=a[:N-i]
rng=np.random.default_rng(3);t=np.arange(N)/SR
amb=(0.05*np.sin(2*np.pi*98*t)+0.035*np.sin(2*np.pi*147*t)+0.025*np.sin(2*np.pi*196*t))*(0.8+0.2*np.sin(2*np.pi*0.1*t))
br=np.cumsum(rng.normal(0,1,N));br-=np.convolve(br,np.ones(SR)/SR,'same');br/=np.abs(br).max();amb+=0.05*br
env=np.convolve(np.abs(vo),np.ones(int(0.15*SR))/int(0.15*SR),'same');env=np.clip(env/0.08,0,1)
amb*=1-0.55*env
fx=np.zeros(N,np.float32)
def whoosh(at,d=0.5,g=0.22):
    n=int(d*SR);x=rng.normal(0,1,n);x=np.cumsum(x);x-=np.convolve(x,np.ones(400)/400,'same');x/=np.abs(x).max()
    w=np.sin(np.linspace(0,np.pi,n))**2;i=int(at*SR);fx[i:i+n]+=(x*w*g)[:N-i]
for b in T['B'][1:-1]:whoosh(max(b-0.45,0))
n=int(0.35*SR);i=int((T['B'][4]+0.3)*SR);x=rng.normal(0,1,n)*np.exp(-np.linspace(0,6,n))*0.12;fx[i:i+n]+=x
mix=vo*1.0+amb+fx
w=wave.open('/tmp/s/mix5_raw.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes());w.close()
