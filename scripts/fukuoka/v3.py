import cv2,numpy as np,sys
m=cv2.imread('mos.png');z=np.load('lab.npz');T=[]
rng=np.random.RandomState(3);col=rng.randint(0,255,(110,3));col[:,1]=np.maximum(col[:,1],120)
for a in sys.argv[2:]:
    x,y,r=map(int,a.split(','));c=m[y-r:y+r,x-r:x+r].copy();S=750;k=S/(2*r);d=cv2.resize(c,(S,S),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);d=(d*.6+100).astype(np.uint8)
    for nm in('LO','LB'):
        L=z[nm][y-r:y+r,x-r:x+r]
        for i in np.unique(L)[1:]:
            q=cv2.resize((L==i).astype(np.uint8),(S,S),interpolation=cv2.INTER_NEAREST)
            cs=cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0];cc=tuple(int(v) for v in ((0,0,220) if nm=='LO' else (220,0,0)))
            cv2.drawContours(d,cs,-1,cc,2)
            b=max(cs,key=cv2.contourArea);M=cv2.moments(b);M0=M['m00'] or 1
            cv2.putText(d,nm[1]+str(i),(int(M['m10']/M0)-15,int(M['m01']/M0)+35),0,.7,(0,0,0),4);cv2.putText(d,nm[1]+str(i),(int(M['m10']/M0)-15,int(M['m01']/M0)+35),0,.7,(0,255,255),2)
    T.append(d)
if len(T)%2:T.append(T[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))
