import cv2,numpy as np,glob
from pyproj import Transformer
import tkyg
old=Transformer.from_crs(4301,6668,always_xy=True)
for lo,la in((130.25,33.53),(130.5,33.1),(130.8,33.2),(131.06,33.52),(130.95,33.9),(130.5,33.6)):
    a=old.transform(lo,la);b=tkyg.tk(np.array([lo]),np.array([la]));print(lo,la,'公式-旧 m E,N:',round((b[0][0]-a[0])*92700,1),round((b[1][0]-a[1])*110900,1))
fw=Transformer.from_crs(6668,6670,always_xy=True);M=cv2.imread('mos.png')
fs=sorted(glob.glob('/tmp/claude-tool-results/*/*.png'),key=lambda f:f.split('-blob-')[1])
def feats(im,kind):
    f=im.astype(np.float32);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    b,gg,r=[f[...,i] for i in range(3)]
    ch=[np.clip(255-g,0,160),np.clip(np.minimum(r,gg)-b,0,120)]
    return [cv2.GaussianBlur(c,(0,0),.9)-cv2.GaussianBlur(c,(0,0),6) for c in ch]
C={'ojt2tq':(130.56,33.85),'nmwuq9':(130.8,33.83),'jeh26t':(130.25,33.53),'9bluq5':(130.57,33.61),'d3rper':(130.82,33.2),'ylynxj':(130.5,33.09),'vernew':(130.44,33.43),'ue4wdl':(131.06,33.52),'0mvr13':(130.926,33.478)}
R=256*2**14
res=[]
for f in fs:
    k=f.split('-')[-2]
    if k not in C: continue
    s=cv2.imread(f);cx,cy=C[k]
    # cross centre
    sub=s[395:430,740:782];d=(sub.max(2)<70);ys,xs=np.nonzero(d);ccx=740+(xs.min()+xs.max())/2;ccy=395+(ys.min()+ys.max())/2
    X,Y=np.meshgrid(np.arange(s.shape[1]),np.arange(s.shape[0]));px=(X-ccx)/.8005;py=(Y-ccy)/.8005
    m0=lambda la:(1-np.log(np.tan(np.radians(la))+1/np.cos(np.radians(la)))/np.pi)/2*R
    lon=cx+px/R*360;lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(m0(cy)+py)/R))))
    tl,tb=tkyg.inv(lon,lat);E,N=fw.transform(tl,tb)
    w=cv2.remap(M,((np.array(E)+95500)/9.525).astype(np.float32),((128500-np.array(N))/9.525).astype(np.float32),cv2.INTER_LINEAR,borderValue=(255,255,255))
    A=feats(s,0);B=feats(w,0);mpp=156543.034*np.cos(np.radians(cy))/2**14/.8005;out=[]
    for y in range(60,660,100):
        for x in range(60,1380,110):
            if (w[y:y+100,x:x+110].min(2)>250).mean()>.5: continue
            S=0
            for a,b in zip(A,B):
                t=b[y+0:y+100,x:x+110]
                if t.std()>.5:S=S+cv2.matchTemplate(a[y-25:y+125,x-25:x+135],t,cv2.TM_CCOEFF_NORMED)
            if np.isscalar(S): continue
            _,v,_,(mx,my)=cv2.minMaxLoc(S)
            if v<.45 or not(0<mx<50 and 0<my<50):continue
            q=lambda a,b,c:(a-c)/(2*(a-2*b+c))
            dx=q(S[my,mx-1],S[my,mx],S[my,mx+1]);dy=q(S[my-1,mx],S[my,mx],S[my+1,mx]);mx+=dx;my+=dy
            out.append((v,(mx-25)*mpp,-(my-25)*mpp))
    o=np.array(out)
    if len(o): 
        md=np.median(o[:,1:],0);ok=np.hypot(*(o[:,1:]-md).T)<25;print(k,C[k],'cross',ccx,ccy,'n',ok.sum(),'/',len(o),'地理院との残差 E,N(m)',o[ok,1:].mean(0).round(1),'ばらつき',o[ok,1:].std(0).round(1),'mpp',round(mpp,2))
    else: print(k,'none')
