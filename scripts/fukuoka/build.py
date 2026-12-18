import cv2,numpy as np,json
from seg import *
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
tot=[np.zeros((H,W),np.uint8) for _ in range(7)]
anyd=np.zeros((H,W),np.uint8); known=np.zeros((H,W),np.uint8); discs=[]
for p in range(3,18):
    im=load(p);a=A(p)
    c=list(classes(im)); b,g,r=[im[...,i].astype(np.int16) for i in range(3)]
    c.append(((r-g>110)&(b-g>20)&(g<130)&(r>170)).astype(np.uint8)) # magenta park
    ring=(((r-g>80)&(r-b>60))|((b-r>60)&(r<110)&(g<150))).astype(np.float32)
    S=72;yy,xx=np.mgrid[:S,:S]-S/2+.5;R=np.hypot(yy,xx);best=None
    for rr in (27,28,29,30,31,32):
        t=(np.abs(R-rr)<1.4).astype(np.float32);t/=t.sum()
        i=((R<rr-3)&(R>rr-6)).astype(np.float32);i/=i.sum()
        s=cv2.filter2D(ring,-1,t)-.6*cv2.filter2D(ring,-1,i)
        if best is None: best=s;br=np.full(s.shape,rr)
        else: m=s>best;best=np.where(m,s,best);br[m]=rr
    pk=(best>.62)&(best==cv2.dilate(best,np.ones((41,41))))
    dm=np.zeros(im.shape[:2],np.uint8); n=0
    for y,x in zip(*np.nonzero(pk)):
        n+=1; cv2.circle(dm,(int(x),int(y)),int(br[y,x])+3,1,-1)
        u=np.linalg.solve(a[:,:2],np.array([x,y])-a[:,2]); discs.append((p,float(u[0]),float(u[1]),int(br[y,x]),round(float(best[y,x]),2)))
    print(p,n)
    cov=(im.min(2)<253).astype(np.uint8); cov=cv2.morphologyEx(cov,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    W_=lambda m:cv2.warpAffine(m,a,(W,H),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
    anyd|=W_(dm); known|=W_(cov&(1-dm))
    for k in range(7): tot[k]|=W_(c[k]*(1-dm))
np.savez('cls2.npz',*tot,unk=anyd&(1-known)); json.dump(discs,open('discs.json','w'))
