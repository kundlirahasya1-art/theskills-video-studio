import sys; sys.path.insert(0,'/tmp/s')
import story as S
from story import *
# speech envelope
raw=subprocess.run(["ffmpeg","-v","error","-i","/tmp/s/voice.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
spf=16000//FPS; n=len(a)//spf
env=np.sqrt((a[:n*spf].reshape(n,spf)**2).mean(1)); env=env/ (env.max()+1e-6)
env=np.convolve(env,np.ones(3)/3,'same')
def E_(T):
    i=min(int(T*FPS),n-1); return float(env[i])
yy_,xx_=np.mgrid[0:H,0:W].astype(np.float32)
# shafts
shaft=np.zeros((H,W),np.float32)
for off,wd,al in [(0.55,160,0.5),(0.80,110,0.4),(1.05,200,0.3)]:
    pts=np.array([[W*off-wd,0],[W*off+wd,0],[W*(off-0.75)+wd*2.2,H*0.75],[W*(off-0.75)-wd*0.4,H*0.75]],np.int32)
    cv2.fillPoly(shaft,[pts],al)
shaft=cv2.GaussianBlur(shaft,(0,0),50)*np.clip(1-yy_/(H*0.8),0,1)
SHAFT3=np.repeat(shaft[:,:,None],3,2)*np.array([0.35,0.62,0.95],np.float32)*60
# DOF mask (blur edges / top&bottom)
dm=np.clip(np.abs(yy_-H*0.45)/(H*0.42)-0.35,0,1)*np.clip(1,0,1); dm=np.maximum(dm,np.clip(np.abs(xx_-W/2)/(W*0.6)-0.45,0,1)*0.8); dm=np.clip(dm*1.4,0,1)[:,:,None]
def sat(fr,s):
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)[:,:,None].astype(np.float32)
    return np.clip(g+(fr.astype(np.float32)-g)*s,0,255)
def mood(T):
    # sad (cool/desat) -> hopeful (warm)
    if 3.3<=T<9.4 or 20.5<=T<26.2: return 0.80,(8,-2,-8)   # BGR shift: bluish
    if T>=28.5: return 1.12,(-6,4,12)
    return 1.0,(0,0,0)
def post(fr,T):
    f=fr.astype(np.float32)
    # breathing / subtle liquid warp
    dx=2.2*np.sin(2*np.pi*0.35*T+yy_/280); dy=3.0*np.sin(2*np.pi*0.28*T+xx_/240)
    f=cv2.remap(f,xx_+dx,yy_+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # flicker on bright areas (lamps / diya)
    fl=0.55+0.25*math.sin(T*9.1)+0.15*math.sin(T*23.3+1)+0.1*math.sin(T*41)
    gray=cv2.cvtColor(np.clip(f,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    m=np.clip((gray.astype(np.float32)-175)/80,0,1); m=cv2.GaussianBlur(m,(0,0),25)[:,:,None]
    f+=m*(fl-0.55)*np.array([30,70,110],np.float32)*1.1+m*np.array([8,20,35],np.float32)*0.4
    # light shafts
    f+=SHAFT3*(0.8+0.2*math.sin(T*0.9))
    # mood grade
    s,(b,g,r)=mood(T); f=sat(f,s)+np.array([b,g,r],np.float32)
    # hope glow ramp at end
    if T>=28.5:
        k=min((T-28.5)/2.0,1); sm=cv2.resize(np.clip(f,0,255).astype(np.uint8),(270,480)); br=cv2.GaussianBlur(cv2.convertScaleAbs(cv2.subtract(sm,np.full_like(sm,120)),alpha=2.5),(0,0),8)
        f+=cv2.resize(br,(W,H)).astype(np.float32)*0.28*k
    # chart glow (panel with chart)
    if 12.0<=T<15.6:
        p=0.5+0.5*math.sin(T*5); R=(yy_-1000)**2+(xx_-540)**2
        f+=np.exp(-R/(2*230**2))[:,:,None]*np.array([20,110,170],np.float32)*(0.25+0.35*p)
    f=np.clip(f,0,255).astype(np.uint8)
    # depth of field blur edges
    bl=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(540,960)),(0,0),4),(W,H))
    f=(f*(1-dm*0.85)+bl*(dm*0.85)).astype(np.uint8)
    # chromatic aberration
    b_,g_,r_=cv2.split(f)
    f=cv2.merge([shift(b_,2,0),g_,shift(r_,-2,0)])
    # speech pulse + handheld shake
    e=E_(T); sc=1.0+0.010*e+0.004*math.sin(T*0.7)
    sx=4*math.sin(T*1.3)+2*math.sin(T*3.1); sy=4*math.sin(T*1.7+1)+2*math.sin(T*2.9)
    M=np.float32([[sc,0,W/2*(1-sc)+sx],[0,sc,H/2*(1-sc)+sy]])
    f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    return f
# typewriter bubble reveal
_orig=S.put_bub
def put_bub2(fr,bub,tip_target,t,t0,t1):
    img,tip=bub; h,w=img.shape[:2]
    r=min(max((t-t0-0.12)/(0.35+0.05*(w/20)),0),1) if True else 1
    im=img.copy(); cut=int(w*(0.08+0.92*r)); im[62:,cut:,3]=0
    _orig(fr,(im,tip),tip_target,t,t0,t1)
S.put_bub=put_bub2
def render_frame2(T):
    k=None
    for j in range(1,len(P)):
        if B[j]-TH<=T<B[j]+TH:k=j
    if k is None: fr=S.scene(panel_idx(T),T)
    else:
        a=S.scene(k-1,T);b=S.scene(k,T); fr=transition(TR[k-1],a,b,(T-(B[k]-TH))/(2*TH))
    fr=post(fr,T)
    dust(fr,T)
    fr=np.clip(fr.astype(np.int16)+np.random.randint(-7,8,(H//2,W//2),dtype=np.int16).repeat(2,0).repeat(2,1)[:,:,None],0,255).astype(np.uint8)
    S.put_narr(fr,T);S.put_chips(fr,T);S.put_cta(fr,T)
    blend_rgba(fr,S.OV,0,0,1.0)
    return fr
if __name__=="__main__":
    out=sys.argv[1]
    if out.endswith(".png"):
        cv2.imwrite(out,render_frame2(float(sys.argv[2])));sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    N=int(TOTAL*FPS)
    for f in range(N):
        p.stdin.write(render_frame2(f/FPS).tobytes())
        if f%90==0:print("frame",f,"/",N,flush=True)
    p.stdin.close();p.wait()
