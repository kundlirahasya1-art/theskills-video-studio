import sys; sys.path.insert(0,'/tmp/s')
import story3 as S3
from story3 import *
P_=0.8; DRIFT=0.5; DEL=0.5
EV=[0.15,3.4,9.45,12.05,15.65,20.65,22.9,28.55,31.2]
PS=[e-0.55 for e in EV[1:]]  # orig pause points
def g(Tn):
    shift=0
    for p in PS:
        q=p+shift
        if Tn<q: return Tn-shift
        if Tn<q+P_: return p+(Tn-q)*(DRIFT/P_)
        shift+=P_-DRIFT
    return Tn-shift
def f(t):  # orig -> new
    shift=0
    for p in PS:
        if t<p: return t+shift
        if t<p+DRIFT: return p+shift+(t-p)*(P_/DRIFT)
        shift+=P_-DRIFT
    return t+shift
TOTAL_NEW=f(35.0)+0.3
if __name__=="__main__":
    out=sys.argv[1]
    if out.endswith(".png"):
        cv2.imwrite(out,S3.render3(g(float(sys.argv[2]))));sys.exit()
    if out=="times":
        import json; print(json.dumps({"B":[f(b) for b in S.B],"EV":[f(e)+DEL for e in EV],"total":TOTAL_NEW})); sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    N=int(TOTAL_NEW*FPS)
    for k in range(N):
        p.stdin.write(S3.render3(g(k/FPS)).tobytes())
        if k%90==0:print("frame",k,"/",N,flush=True)
    p.stdin.close();p.wait()
