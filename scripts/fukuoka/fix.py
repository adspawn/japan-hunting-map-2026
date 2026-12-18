import cv2,numpy as np
M=cv2.imread('mos.png');z=dict(np.load('lab0.npz'));LO,LB=z['LO'],z['LB'];E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
for k,x0,x1,y0,y1 in ((66,4800,4995,5480,5655),(82,4640,4700,4225,4285),(5,6000,6160,3940,4030)):
    c=M[y0:y1,x0:x1].astype(int);b,g,r=c[...,0],c[...,1],c[...,2]
    t=((b-g>8)&(r<165)&(g<160)&(r-b<15)).astype(np.uint8);t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,E(1));t=cv2.morphologyEx(t,cv2.MORPH_OPEN,E(2))
    w=LB[y0:y1,x0:x1];u=((w==k)|((t>0)&(w==0)&(LO[y0:y1,x0:x1]==0))).astype(np.uint8);u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,E(3))
    n,l,s,_=cv2.connectedComponentsWithStats(1-u,connectivity=4);h=s[:,4]<220;h[0]=False;u|=h[l].astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(u);keep=np.unique(l[(w==k)]);u=np.isin(l,keep[keep>0]);add=u&(w==0)&(LO[y0:y1,x0:x1]==0);w[add]=k;print(k,'+',round(add.sum()*.00907,1),'ha')
y0,y1,x0,x1=8030,8090,7596,7636
c=M[y0:y1,x0:x1].min(2);q=cv2.morphologyEx((c>165).astype(np.uint8),cv2.MORPH_CLOSE,E(2));q=cv2.morphologyEx(q,cv2.MORPH_OPEN,E(3));w=LO[y0:y1,x0:x1];r=(w==16)&(q>0);n_,l_,s_,c_=cv2.connectedComponentsWithStats(r.astype(np.uint8));r=l_==1+s_[1:,4].argmax();w[r]=0;print('16 -',round(r.sum()*.00907,1))

# county-wide: blue/purple-over-blue area touching a blue zone but not covered
def scan(L,OT,name,f):
    H,W=L.shape;tot=0
    for k in np.unique(L)[1:]:
        ys,xs=np.nonzero(L==k);y0,y1,x0,x1=max(ys.min()-25,0),ys.max()+25,max(xs.min()-25,0),xs.max()+25
        c=M[y0:y1,x0:x1].astype(np.int16);t=cv2.morphologyEx(f(c[...,0],c[...,1],c[...,2]).astype(np.uint8),cv2.MORPH_OPEN,E(2))
        w=L[y0:y1,x0:x1];o=OT[y0:y1,x0:x1];fr=(w==0)&(o==0);m=((t>0)&fr).astype(np.uint8)
        n,l,s,cc=cv2.connectedComponentsWithStats(m);near=cv2.dilate((w==k).astype(np.uint8),E(2));add=np.zeros_like(m)
        for i in range(1,n):
            if 45<s[i,4]<4000 and ((l==i)&(near>0)).sum()>6:
                add|=(l==i).astype(np.uint8);print(name,k,'欠け',round(s[i,4]*.00907,1),'ha @',int(cc[i,0])+x0,int(cc[i,1])+y0)
        if add.any():
            u=cv2.morphologyEx(((w==k)|(add>0)).astype(np.uint8),cv2.MORPH_CLOSE,E(3));w[(u>0)&fr]=k
scan(LB,LO,'銃禁止',lambda b,g,r:(b-g>8)&(r<165)&(g<160)&(r-b<15)&(b>105))
scan(LO,LB,'保護区',lambda b,g,r:(r-b>35)&(g-b>5)&(g<185)&(r>150)&(r-g>45))
LB[3300:3391,6380:6500][LB[3300:3391,6380:6500]==32]=0
for _ in range(2):
    for k,X,Y in ((24,8131,10075),(50,8540,7429),(53,9051,7325),(56,2690,7683),(37,5325,5541),(80,5063,3672)):
        y0,y1,x0,x1=Y-50,Y+50,X-50,X+50;c=M[y0:y1,x0:x1].astype(int);b,g,r=c[...,0],c[...,1],c[...,2]
        t=cv2.morphologyEx(((b-r>28)&(r<150)&(b-g>14)).astype(np.uint8),cv2.MORPH_OPEN,E(1));w=LB[y0:y1,x0:x1];m=((t>0)&(w==0)&(LO[y0:y1,x0:x1]==0)).astype(np.uint8)
        n,l,q,_=cv2.connectedComponentsWithStats(m);near=cv2.dilate((w==k).astype(np.uint8),E(1))
        for i in range(1,n):
            if 12<q[i,4]<900 and ((l==i)&(near>0)).sum()>4: w[l==i]=k
np.savez('lab.npz',**z)
