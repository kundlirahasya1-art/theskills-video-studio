import sys; sys.path.insert(0,'/tmp/s')
from helpers import *
IMG="/tmp/s/img/"
SPARK=(598,1185,662,1250)
def load(k):
    im=cv2.imread(IMG+k+".png"); m=np.zeros(im.shape[:2],np.uint8); x0,y0,x1,y1=SPARK; m[y0:y1,x0:x1]=255
    return cv2.inpaint(im,m,6,cv2.INPAINT_TELEA)
IM={k:load(k) for k in ["6ff45b7c","cec5f57a","452c8de1","a9d02a61","99c4d575"]}
A,Bd,C,Dh,E="6ff45b7c","cec5f57a","452c8de1","a9d02a61","99c4d575"
PAND=(0.27,0.42)
def kb(key,fx,fy,z,ow,oh):
    im=IM[key]; ih,iw=im.shape[:2]
    s=max(ow/iw,oh/ih)*z; cw,ch=ow/s,oh/s
    x0=min(max(fx*iw-cw/2,0),iw-cw); y0=min(max(fy*ih-ch/2,0),ih-ch)
    M=np.float32([[s,0,-x0*s],[0,s,-y0*s]])
    out=cv2.warpAffine(im,M,(ow,oh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return out,(lambda nx,ny:((nx*iw-x0)*s,(ny*ih-y0)*s))
B=[0,3.3,7.2,9.4,12.0,15.6,20.5,22.9,26.2,28.5,31.1,35.0]
TOTAL=B[-1]; TH=0.2
TR=[2,1,3,5,2,4,1,3,5,2,4]  # transition type at boundary j (1..10)
PINK=(236,64,122)
# panels: dict(kind full/split, img, f0,f1 (fx,fy,z), items)
P=[
 dict(img=Bd,f0=(0.74,0.45,1.0),f1=(0.72,0.40,1.35)),
 dict(img=C,f0=(0.74,0.50,1.45),f1=(0.74,0.49,1.75),face=(0.74,0.48)),
 dict(img=A,f0=(0.79,0.50,1.65),f1=(0.79,0.49,2.0),face=(0.79,0.485)),
 dict(img=C,f0=(0.27,0.44,1.7),f1=(0.27,0.43,2.0),face=PAND),
 dict(img=E,f0=(0.55,0.5,1.0),f1=(0.55,0.5,1.12)),
 dict(split=True,top=(A,(0.27,0.38,1.45),(0.27,0.38,1.7)),bot=(E,(0.55,0.5,1.0),(0.55,0.52,1.25))),
 dict(img=C,f0=(0.74,0.52,1.6),f1=(0.74,0.50,1.95),face=(0.74,0.48)),
 dict(img=C,f0=(0.27,0.45,1.5),f1=(0.27,0.43,1.85),face=PAND),
 dict(img=A,f0=(0.40,0.55,1.2),f1=(0.35,0.45,1.9),face=(0.295,0.41)),
 dict(img=Dh,f0=(0.69,0.50,1.5),f1=(0.69,0.47,1.85),face=(0.69,0.46)),
 dict(img=Dh,f0=(0.5,0.5,1.0),f1=(0.5,0.5,1.12)),
]
# bubbles: (t0,t1,text,who,panel,face-bubble) who in 'P','A'
BUB=[
 (3.4,7.1,"पंडित जी, मेरे रिश्ते बार-बार टूट जाते हैं।","अनन्या",1),
 (7.5,9.3,"क्या मेरी ही क़िस्मत ख़राब है?","अनन्या",2),
 (9.45,11.9,"बेटी, पहले कुंडली देखने दो।","पंडित जी",3),
 (20.65,22.8,"तो क्या मेरी तक़दीर में प्यार नहीं है?","अनन्या",6),
 (22.95,23.9,"नहीं बेटी।","पंडित जी",7),
 (23.8,25.0,"ये सिर्फ़ संकेत हैं,","पंडित जी",7),
 (25.45,26.15,"फ़ैसला नहीं।","पंडित जी",7),
 (26.45,28.4,"समझदारी से आगे बढ़ो।","पंडित जी",8),
]
SPLIT_BUB=[(15.65,17.2,"शुक्र पर राहु का असर है,"),(17.6,20.45,"इसलिए प्रेम में उलझन और देरी के संकेत हैं।")]
NARR=[(0.1,3.25,"एक शाम, अनन्या पंडित जी के पास पहुँची।"),(12.05,15.5,"कुंडली में सबसे पहले शुक्र और सातवाँ घर देखा गया।"),(28.55,31.0,"और अनन्या के चेहरे पर मुस्कान लौट आई।")]
def mk_bubble(txt,tag=None,size=56,maxw=720):
    f=font(size); dm=ImageDraw.Draw(Image.new("RGBA",(8,8)))
    words=txt.split(" ");lines=[];cur=""
    for w_ in words:
        t=(cur+" "+w_).strip()
        if dm.textlength(t,font=f)<=maxw or not cur:cur=t
        else:lines.append(cur);cur=w_
    lines.append(cur); lh=int(size*1.3)
    tw=int(max(dm.textlength(l,font=f) for l in lines)); bw=tw+90; bh=lh*len(lines)+50
    m=30; tail=70; IW=bw+2*m; IH=bh+tail+2*m+40
    im=Image.new("RGBA",(IW,IH),(0,0,0,0)); d=ImageDraw.Draw(im)
    top=m+40; 
    d.rounded_rectangle((m+5,top+7,m+bw+5,top+bh+7),44,fill=(0,0,0,90))
    d.rounded_rectangle((m,top,m+bw,top+bh),44,fill=(255,255,255,255),outline=(20,20,20,255),width=6)
    cx=IW//2; 
    d.polygon([(cx-26,top+bh-3),(cx+26,top+bh-3),(cx,top+bh+tail)],fill=(255,255,255,255))
    d.line([(cx-26,top+bh),(cx,top+bh+tail),(cx+26,top+bh)],fill=(20,20,20,255),width=6)
    d.polygon([(cx-22,top+bh-2),(cx+22,top+bh-2),(cx+22,top+bh+1),(cx-22,top+bh+1)],fill=(255,255,255,255))
    for i,l in enumerate(lines):
        w2=dm.textlength(l,font=f); d.text(((IW-w2)/2,top+22+i*lh),l,font=f,fill=(20,20,20,255))
    if tag:
        ft=font(40); tw2=int(dm.textlength(tag,font=ft))+50
        d.rounded_rectangle((m-6,m-8,m-6+tw2,m+64),30,fill=PINK+(255,),outline=(255,255,255,255),width=4)
        d.text((m-6+25,m-2),tag,font=ft,fill=(255,255,255,255))
    return pil2bgra(im),(cx,top+bh+tail)
BI=[mk_bubble(t,w) for (_,_,t,w,_) in BUB]
SBI=[mk_bubble(t,"पंडित जी",52,700) for (_,_,t) in SPLIT_BUB]
def put_bub(fr,bub,tip_target,t,t0,t1):
    if not(t0<=t<t1):return
    img,tip=bub; p=ease((t-t0)/0.22); out=ease((t1-t)/0.15) if t1-t<0.15 else 1
    a=min(p,out); s=0.75+0.25*p
    h,w=img.shape[:2]; im2=cv2.resize(img,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    x=int(tip_target[0]-tip[0]*s); y=int(tip_target[1]-tip[1]*s)
    x=max(10,min(W-im2.shape[1]-10,x))
    blend_rgba(fr,im2,x,y,a)
def mk_narr(txt):
    f=font(52); dm=ImageDraw.Draw(Image.new("RGBA",(8,8)))
    words=txt.split(" ");lines=[];cur=""
    for w_ in words:
        t=(cur+" "+w_).strip()
        if dm.textlength(t,font=f)<=800 or not cur:cur=t
        else:lines.append(cur);cur=w_
    lines.append(cur); lh=int(52*1.3)
    tw=int(max(dm.textlength(l,font=f) for l in lines)); bw=tw+80;bh=lh*len(lines)+40
    im=Image.new("RGBA",(bw+20,bh+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((14,14,bw+14,bh+14),fill=(0,0,0,110))
    d.rectangle((6,6,bw+6,bh+6),fill=(255,214,0,255),outline=(25,25,25,255),width=6)
    for i,l in enumerate(lines):
        w2=dm.textlength(l,font=f); d.text((6+(bw-w2)/2,6+14+i*lh),l,font=f,fill=(25,25,25,255))
    return pil2bgra(im)
NI=[mk_narr(t) for (_,_,t) in NARR]
def put_narr(fr,T):
    for (a,b,_),im in zip(NARR,NI):
        if a<=T<b:
            p=ease((T-a)/0.3); o=ease((b-T)/0.2) if b-T<0.2 else 1
            h,w=im.shape[:2]; blend_rgba(fr,im,(W-w)//2,int(250-40*(1-p)),min(p,o))
CHIPS=[(12.5,15.5,"शुक्र",(310,1060)),(13.7,15.5,"सातवाँ घर",(560,1330))]
def chip(txt):
    f=font(54); dm=ImageDraw.Draw(Image.new("RGBA",(8,8))); tw=int(dm.textlength(txt,font=f))+70
    im=Image.new("RGBA",(tw+10,110),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,tw+4,100),50,fill=(120,40,190,240),outline=(255,214,0,255),width=5)
    d.text((39,16),txt,font=f,fill=(255,255,255,255)); return pil2bgra(im)
CH=[chip(t) for (_,_,t,_) in CHIPS]
def put_chips(fr,T):
    for (a,b,_,(x,y)),im in zip(CHIPS,CH):
        if a<=T<b:
            p=ease((T-a)/0.3); h,w=im.shape[:2]; pulse=1+0.04*math.sin(T*6)
            s=(0.6+0.4*p)*pulse; im2=cv2.resize(im,(int(w*s),int(h*s)))
            blend_rgba(fr,im2,x-im2.shape[1]//2,y-im2.shape[0]//2,p)
CTA=pil2bgra(text_img("अपनी कुंडली समझिए",76,(255,235,170,255),stroke=0,maxw=900))
CTA2=pil2bgra(text_img("कुंडली रहस्य डॉट कॉम पर",60,(255,255,255,255),maxw=900))
def put_cta(fr,T):
    for k,(im,a,yy_) in enumerate([(CTA,31.3,1300),(CTA2,32.9,1430)]):
        if T>=a:
            p=ease((T-a)/0.35); h,w=im.shape[:2]; s=0.8+0.2*p; im2=cv2.resize(im,(int(w*s),int(h*s)))
            pad=np.zeros((im2.shape[0]+40,im2.shape[1]+80,4),np.uint8); pad[:,:,3]=0
            # dark plate for legibility
            plate=np.zeros_like(pad); plate[:,:]=(10,5,25,170); 
            x=(W-pad.shape[1])//2; y=yy_-pad.shape[0]//2-int(30*(1-p))
            blend_rgba(fr,plate,x,y,p*0.75); blend_rgba(fr,im2,(W-im2.shape[1])//2,y+20,p)
def panel_idx(T):
    for i in range(len(P)):
        if B[i]<=T<B[i+1]:return i
    return len(P)-1
def panel_frame(i,T):
    p=P[i]; tl=(T-B[i])/(B[i+1]-B[i]); tl=min(max(tl,0),1); e=tl
    if p.get("split"):
        fr=np.full((H,W,3),245,np.uint8)
        hh=(H-30)//2
        for k,(key,f0,f1) in enumerate([p["top"],p["bot"]]):
            fx=f0[0]+(f1[0]-f0[0])*e; fy=f0[1]+(f1[1]-f0[1])*e; z=f0[2]+(f1[2]-f0[2])*e
            im,_=kb(key,fx,fy,z,W-24,hh-12)
            y0=12 if k==0 else hh+30+12-12+0
            fr[(12 if k==0 else hh+30):(12 if k==0 else hh+30)+hh-12, 12:W-12]=im
        # dark gutter
        fr[hh-0:hh+30]=(20,15,40)
        return fr,None
    f0,f1=p["f0"],p["f1"]
    fx=f0[0]+(f1[0]-f0[0])*e; fy=f0[1]+(f1[1]-f0[1])*e; z=f0[2]+(f1[2]-f0[2])*e
    im,mp=kb(p["img"],fx,fy,z,W,H)
    return im,mp
def scene(i,T):
    fr,mp=panel_frame(i,T); fr=grade(fr) if not P[i].get("split") else grade(fr)
    # bubbles for this panel
    for (a,b,t,w,pi),bub in zip(BUB,BI):
        if pi==i and mp is not None:
            fx,fy=mp(*P[i]["face"]); tip=(fx,max(300,fy-200)) if False else (fx,fy-175)
            tip=(min(max(tip[0],200),W-200),max(tip[1],520))
            put_bub(fr,bub,tip,T,a,b)
    if P[i].get("split"):
        for (a,b,_),bub in zip(SPLIT_BUB,SBI):
            put_bub(fr,bub,(560,640),T,a,b)
    return fr
def render_frame(T):
    k=None
    for j in range(1,len(P)):
        if B[j]-TH<=T<B[j]+TH:k=j
    if k is None: fr=scene(panel_idx(T),T)
    else:
        a=scene(k-1,T);b=scene(k,T); fr=transition(TR[k-1],a,b,(T-(B[k]-TH))/(2*TH))
    dust(fr,T); fr=np.clip(fr.astype(np.int16)+np.random.randint(-7,8,(H//2,W//2),dtype=np.int16).repeat(2,0).repeat(2,1)[:,:,None],0,255).astype(np.uint8)
    put_narr(fr,T); put_chips(fr,T); put_cta(fr,T)
    blend_rgba(fr,OV,0,0,1.0)
    return fr
OV=cv2.imread("/mnt/user-data/outputs/KR_overlay_logo_1080x1920.png",cv2.IMREAD_UNCHANGED)
if __name__=="__main__":
    out=sys.argv[1]
    if out.endswith(".png"):
        cv2.imwrite(out,render_frame(float(sys.argv[2])));sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    n=int(TOTAL*FPS)
    for f in range(n):
        p.stdin.write(render_frame(f/FPS).tobytes())
        if f%90==0:print("frame",f,"/",n,flush=True)
    p.stdin.close();p.wait()
