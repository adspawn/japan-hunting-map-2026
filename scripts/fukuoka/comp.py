import cv2,numpy as np
z=np.load('cls.npz');org,blu,red,pur,dbl,drk=[z[f'arr_{i}'] for i in range(6)]
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def clean(m,c=3,o=3,hole=2600,mn=250):
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(c)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,E(o))
    n,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4)
    k=np.zeros(n,np.uint8);k[1:]=s[1:,4]<hole; m=m|k[l]
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4)
    k=np.zeros(n,np.uint8);k[1:]=s[1:,4]>=mn; return k[l]
O=clean(org); B=clean(blu,3,2,2600,40)
np.savez('OB.npz',O=O,B=B)
for nm,m in (('O',O),('B',B)):
    n,l,s,c=cv2.connectedComponentsWithStats(m,connectivity=4); print(nm,n-1)
    print(' '.join(f"{i}:{int(s[i,4]*9.525**2/1e4)}ha@{int(c[i,0])},{int(c[i,1])}" for i in range(1,n) if s[i,4]*9.525**2>25e3))
