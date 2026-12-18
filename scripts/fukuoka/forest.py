import cv2,numpy as np
M=cv2.imread('mos.png');z=np.load('lab.npz');H,W=M.shape[:2]
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
p=np.zeros((H,W),np.uint8)
for y in range(0,H,1000):
    b,g,r=[M[y:y+1000,:,i].astype(np.int16) for i in range(3)]
    p[y:y+1000]=(r-g>16)&(b-g>8)&(r-b<45)&(r-b>-40)&(r<240)
p&=1-cv2.dilate((z['LO']>0).astype(np.uint8),E(2))
# horizontal hatch lines: long thin runs
hl=cv2.morphologyEx(p,cv2.MORPH_OPEN,np.ones((1,9),np.uint8))
hh=cv2.morphologyEx(hl,cv2.MORPH_CLOSE,np.ones((11,1),np.uint8))       # join adjacent hatch lines (≈7-8px pitch)
hh=cv2.morphologyEx(hh,cv2.MORPH_CLOSE,np.ones((3,13),np.uint8))
hh=cv2.morphologyEx(hh,cv2.MORPH_OPEN,np.ones((9,5),np.uint8))
n,l,s,_=cv2.connectedComponentsWithStats(hh);k=s[:,4]>250;k[0]=False;hh=k[l].astype(np.uint8)
f=cv2.morphologyEx(hh|(p&cv2.dilate(hh,E(5))),cv2.MORPH_CLOSE,E(5));f=cv2.morphologyEx(f,cv2.MORPH_OPEN,E(3))
n,l,s,_=cv2.connectedComponentsWithStats(1-f,connectivity=4);k=s[:,4]<450;k[0]=False;f|=k[l].astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(f);k=s[:,4]>350;k[0]=False;f=k[l].astype(np.uint8)
np.save('fr.npy',f);print('ha',f.sum()*.0090726)
T=[]
for x,y,r in ((6000,6900,1000),(8400,4750,700),(8200,8200,900),(5500,3500,900),(2800,7700,800),(9300,10000,1500)):
    d=M[y-r:y+r,x-r:x+r].copy();cv2.drawContours(d,cv2.findContours(f[y-r:y+r,x-r:x+r].copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0],-1,(0,140,0),5);T.append(cv2.resize(d,(750,750),interpolation=cv2.INTER_AREA))
cv2.imwrite('v.jpg',np.vstack([np.hstack(T[i:i+2]) for i in (0,2,4)]))
