import cv2,numpy as np,sys
m=cv2.imread('mos.png');z=np.load('OB.npz')
t=[]
for a in sys.argv[2:]:
    x,y,r=map(int,a.split(','));c=m[y-r:y+r,x-r:x+r].copy();d=c.copy()
    for k,col in (('O',(0,255,255)),('B',(0,255,0))):
        q=cv2.findContours(z[k][y-r:y+r,x-r:x+r].copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(d,q,-1,col,1)
    t.append(cv2.resize(np.hstack([c,d]),(1400,700),interpolation=cv2.INTER_AREA if r>350 else cv2.INTER_CUBIC))
cv2.imwrite(sys.argv[1],np.vstack(t))
