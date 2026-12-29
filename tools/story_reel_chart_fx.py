import sys; sys.path.insert(0,'/tmp/s')
import story2 as S2
import story as S
from story import *
S.CHIPS[:]=[]; S.CH[:]=[]   # old chips off
GOLD=(60,200,255)  # BGR
def hp(cx,cy,h):
    p=lambda x,y:(cx-h+2*h*x,cy-h+2*h*y)
    TL,TR,BR,BL=p(0,0),p(1,0),p(1,1),p(0,1); T,R,Bt,L=p(.5,0),p(1,.5),p(.5,1),p(0,.5); C=p(.5,.5)
    mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    mTL,mTR,mBR,mBL=mid(T,L),mid(T,R),mid(Bt,R),mid(Bt,L)
    H_={1:[mTL,T,mTR,C],2:[TL,T,mTL],3:[TL,L,mTL],4:[mTL,L,mBL,C],5:[L,BL,mBL],6:[BL,Bt,mBL],
        7:[mBL,Bt,mBR,C],8:[Bt,BR,mBR],9:[BR,R,mBR],10:[mBR,R,mTR,C],11:[R,TR,mTR],12:[TR,T,mTR]}
    lines=[(TL,TR),(TR,BR),(BR,BL),(BL,TL),(TL,BR),(TR,BL),(T,R),(R,Bt),(Bt,L),(L,T)]
    return H_,lines
def cen(poly): return (sum(p[0] for p in poly)/len(poly),sum(p[1] for p in poly)/len(poly))
def seg(img,a,b,pr,col,th):
    pr=max(0,min(1,pr))
    if pr<=0:return
    q=(a[0]+(b[0]-a[0])*pr,a[1]+(b[1]-a[1])*pr)
    cv2.line(img,(int(a[0]),int(a[1])),(int(q[0]),int(q[1])),col,th,cv2.LINE_AA)
def venus(img,c,r,col,th=5):
    cv2.circle(img,(int(c[0]),int(c[1]-r*0.6)),int(r),col,th,cv2.LINE_AA)
    cv2.line(img,(int(c[0]),int(c[1]+r*0.4)),(int(c[0]),int(c[1]+r*1.9)),col,th,cv2.LINE_AA)
    cv2.line(img,(int(c[0]-r*0.7),int(c[1]+r*1.1)),(int(c[0]+r*0.7),int(c[1]+r*1.1)),col,th,cv2.LINE_AA)
_T={}
def tx(t,size,col,**k):
    key=(t,size,col)
    if key not in _T:_T[key]=pil2bgra(text_img(t,size,col,maxw=700,shadow=False,**k))
    return _T[key]
def put_tx(fr,im,cx,cy,a=1.0,s=1.0):
    if s!=1.0: im=cv2.resize(im,(max(1,int(im.shape[1]*s)),max(1,int(im.shape[0]*s))))
    blend_rgba(fr,im,int(cx-im.shape[1]/2),int(cy-im.shape[0]/2),a)
def chart_fx(fr,T,t0,cx,cy,h,rahu_t=None,show7_t=None,venus_t=None,lab7=True):
    tl=T-t0
    if tl<0:return
    # dark glass backing
    a=ease(tl/0.3)
    x0,y0,x1,y1=int(cx-h-40),int(cy-h-40),int(cx+h+40),int(cy+h+40)
    sub=fr[y0:y1,x0:x1].astype(np.float32); fr[y0:y1,x0:x1]=(sub*(1-0.62*a)+np.array([30,12,20],np.float32)*0.62*a).astype(np.uint8)
    Hs,lines=hp(cx,cy,h)
    L=np.zeros((H,W,3),np.uint8)
    # lines draw in
    for i,(p,q) in enumerate(lines):
        st=0.1+i*0.07
        seg(L,p,q,(tl-st)/0.35,GOLD,5)
    # house numbers
    for n,poly in Hs.items():
        c=cen(poly); st=0.9+n*0.05
        if tl>st:
            pa=ease((tl-st)/0.25)
            cv2.putText(L,str(n),(int(c[0]-14),int(c[1]+14)),cv2.FONT_HERSHEY_DUPLEX,1.1*pa,(190,225,255),2,cv2.LINE_AA)
    # house 7 highlight
    glow=np.zeros((H,W,3),np.uint8)
    if show7_t is not None and T>=show7_t:
        k=ease((T-show7_t)/0.5); pul=0.65+0.35*math.sin((T-show7_t)*6)
        pts=np.array(Hs[7],np.int32); cv2.fillPoly(glow,[pts],(int(40*k*pul),int(150*k*pul),int(255*k*pul)))
        cv2.polylines(L,[pts],True,(120,230,255),9,cv2.LINE_AA)
    if venus_t is not None and T>=venus_t:
        k=ease((T-venus_t)/0.4); c=cen(Hs[7]); venus(L,(c[0]-5,c[1]-12),int(22*(0.5+0.5*k)),(int(255*k),int(190*k),int(255*k)),6)
    rahu_col=None
    if rahu_t is not None and T>=rahu_t:
        k=ease((T-rahu_t)/0.9); c=cen(Hs[7]); sx=c[0]+330*(1-k); sy=c[1]-180*(1-k)
        rc=(int(c[0]+30*k+ (sx-c[0])*(1-k)),int(c[1]+55-20*(1-k)*0+ (sy-c[1])*(1-k)))
        cv2.circle(L,(int(sx+28*k),int(sy+48*k)),30,(110,30,90),-1,cv2.LINE_AA); cv2.circle(L,(int(sx+28*k),int(sy+48*k)),30,(200,120,255),4,cv2.LINE_AA)
        pr=(int(sx+28*k),int(sy+48*k))
        # dark smoke over house 7 glow once arrived
        if k>0.9: glow=(glow*0.55).astype(np.uint8)
    g=cv2.GaussianBlur(L,(0,0),14); g2=cv2.GaussianBlur(glow,(0,0),22)
    cv2.add(fr,L,fr); cv2.add(fr,g,fr); cv2.add(fr,g2,fr); cv2.add(fr,glow,fr)
    # labels
    if venus_t is not None and T>=venus_t:
        k=ease((T-venus_t)/0.4); c=cen(Hs[7]); put_tx(fr,tx("शुक्र",50,(255,235,255,255),stroke=6,stroke_fill=(25,5,40)),c[0],c[1]+h*0.26-int(20*(1-k)),k)
    if rahu_t is not None and T>=rahu_t+0.6:
        k=ease((T-rahu_t-0.6)/0.4); c=cen(Hs[7]); put_tx(fr,tx("राहु",48,(240,190,255,255),stroke=6,stroke_fill=(25,5,40)),c[0]+h*0.42,c[1]+h*0.36,k)
    if lab7 and show7_t is not None and T>=show7_t+0.3:
        k=ease((T-show7_t-0.3)/0.4); put_tx(fr,tx("सातवाँ घर",62,(255,235,170,255)),cx,cy+h+105-int(20*(1-k)),k)
        put_tx(fr,tx("जीवनसाथी का घर",44,(255,255,255,255)),cx,cy+h+175-int(20*(1-k)),k)
CHP=[S.chip("प्रेम में उलझन"),S.chip("देरी के संकेत")]
# floating graha letters
GR=["सूर्य","चंद्र","मंगल","बुध","गुरु","शुक्र","शनि","राहु","केतु"]
rnd=random.Random(5); FL=[(rnd.uniform(80,1000),rnd.uniform(0,6.28),rnd.uniform(18,34),rnd.randrange(9),rnd.uniform(0,1920)) for _ in range(9)]
def floaters(fr,T):
    if 12.0<=T<20.6: return
    for x,ph,v,gi,y0 in FL:
        y=(y0-v*T*2.2)%1920; xx=x+40*math.sin(T*0.6+ph)
        al=0.22+0.12*math.sin(T*1.5+ph)
        if 300<y<1750: put_tx(fr,tx(GR[gi],40,(255,214,120,255)),xx,y,al)
STR=[(rnd.uniform(60,1020),rnd.uniform(250,1500),rnd.uniform(0,6.28),rnd.uniform(14,34)) for _ in range(28)]
def sparkles(fr,T):
    if T<28.6: return
    L=np.zeros((H,W,3),np.uint8)
    for x,y,ph,s in STR:
        a=max(0,math.sin((T-28.6)*3+ph))**3*min((T-28.6)/0.6,1)
        if a>0.05:
            c=(int(120*a),int(215*a),int(255*a)); s2=int(s*(0.5+a))
            cv2.line(L,(int(x-s2),int(y)),(int(x+s2),int(y)),c,3,cv2.LINE_AA); cv2.line(L,(int(x),int(y-s2)),(int(x),int(y+s2)),c,3,cv2.LINE_AA)
    cv2.add(fr,cv2.GaussianBlur(L,(0,0),5),fr); cv2.add(fr,L,fr)
# disable old chart glow inside post by wrapping
_post=S2.post
def post3(fr,T):
    if 12.0<=T<15.6:
        fr=(fr.astype(np.float32)*0.55).astype(np.uint8)
    return _post(fr,T)
def render3(T):
    k=None
    for j in range(1,len(P)):
        if B[j]-TH<=T<B[j]+TH:k=j
    if k is None: fr=S.scene(panel_idx(T),T)
    else:
        a=S.scene(k-1,T);b=S.scene(k,T); fr=transition(TR[k-1],a,b,(T-(B[k]-TH))/(2*TH))
    fr=post3(fr,T)
    # chart drawings (after post so lines stay crisp)
    if 12.0<=T<15.7: chart_fx(fr,T,12.0,540,1020,330,show7_t=13.7,venus_t=12.75)
    if 15.6<=T<20.7: chart_fx(fr,T,15.6,540,1325,225,show7_t=15.6+0.6,venus_t=15.6+0.5,rahu_t=16.4,lab7=False)
    if 17.7<=T<20.5:
        k=ease((T-17.7)/0.4); put_tx(fr,CHP[0],300,1690,k,0.75+0.25*k)
    if 18.9<=T<20.5:
        k=ease((T-18.9)/0.4); put_tx(fr,CHP[1],780,1690,k,0.75+0.25*k)
    floaters(fr,T); sparkles(fr,T)
    S2.dust(fr,T)
    fr=np.clip(fr.astype(np.int16)+np.random.randint(-7,8,(H//2,W//2),dtype=np.int16).repeat(2,0).repeat(2,1)[:,:,None],0,255).astype(np.uint8)
    S.put_narr(fr,T);S.put_cta(fr,T)
    blend_rgba(fr,S.OV,0,0,1.0)
    return fr
if __name__=="__main__":
    out=sys.argv[1]
    if out.endswith(".png"):
        cv2.imwrite(out,render3(float(sys.argv[2])));sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    N=int(TOTAL*FPS)
    for f in range(N):
        p.stdin.write(render3(f/FPS).tobytes())
        if f%90==0:print("frame",f,"/",N,flush=True)
    p.stdin.close();p.wait()
