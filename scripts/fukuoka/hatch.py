import cv2,numpy as np
z=np.load('cls2.npz');org,blu,red,pur,dbl,drk,mag=[z[f'arr_{i}'] for i in range(7)]
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def rep(nm,m,mn):
    n,l,s,c=cv2.connectedComponentsWithStats(m);print(nm,' '.join(f"{int(s[i,4]*.00907)}ha@{int(c[i,0])},{int(c[i,1])}" for i in range(1,n) if s[i,4]*.00907>mn))
rh=red&(1-cv2.dilate(org,E(1))); rh=cv2.morphologyEx(cv2.morphologyEx(rh,cv2.MORPH_CLOSE,E(7)),cv2.MORPH_OPEN,E(7));rep('redhatch',rh,3)
bh=cv2.morphologyEx(cv2.morphologyEx(dbl&(1-cv2.dilate(blu,E(2))),cv2.MORPH_CLOSE,E(7)),cv2.MORPH_OPEN,E(9));rep('bluehatch',bh,20)
fr=cv2.morphologyEx(cv2.morphologyEx(pur,cv2.MORPH_CLOSE,E(5)),cv2.MORPH_OPEN,E(4));rep('forest',fr,150)
mg=cv2.morphologyEx(cv2.morphologyEx(mag,cv2.MORPH_CLOSE,E(8)),cv2.MORPH_OPEN,E(8));rep('mag',mg,20)
np.savez('hatch.npz',rh=rh,bh=bh,fr=fr,mg=mg)
m=cv2.imread('mos.png')
def crop(x,y,r):
    d=m[y-r:y+r,x-r:x+r].copy()
    for k,c in ((rh,(0,255,255)),(bh,(0,200,0)),(fr,(255,0,0)),(mg,(0,0,0))):
        cv2.drawContours(d,cv2.findContours(k[y-r:y+r,x-r:x+r].copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0],-1,c,2)
    return cv2.resize(d,(750,750),interpolation=cv2.INTER_AREA)
cv2.imwrite('v.jpg',np.vstack([np.hstack([crop(8050,3950,480),crop(9300,7950,300)]),np.hstack([crop(4350,8600,400),crop(9120,4650,350)]),np.hstack([crop(1950,7000,350),crop(10750,6000,350)])]))
