import cv2,numpy as np
m=cv2.imread('mos.png'); z=np.load('cls2.npz');org,red,dbl,unk=z['arr_0'],z['arr_2'],z['arr_4'],z['unk']
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
b,g,r=[m[...,i].astype(np.int16) for i in range(3)]
pur=((r-g>22)&(b-g>14)&(abs(r-b)<60)&(r<245)).astype(np.uint8)&(1-cv2.dilate(org,E(2)))
n,l,s,_=cv2.connectedComponentsWithStats(pur,connectivity=8)
k=s[:,4]>=25;k[0]=False;pur=k[l].astype(np.uint8)
fr=cv2.morphologyEx(pur,cv2.MORPH_CLOSE,np.ones((15,5),np.uint8))
fr=cv2.morphologyEx(fr,cv2.MORPH_CLOSE,E(5))
fr=cv2.morphologyEx(fr,cv2.MORPH_OPEN,E(6))
n,l,s,_=cv2.connectedComponentsWithStats(fr); k=s[:,4]>700;k[0]=False; fr=k[l].astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(1-fr,connectivity=4); k=s[:,4]<300; fr|=k[l].astype(np.uint8)
np.save('fr.npy',fr); print('forest ha',fr.sum()*.00907)
bh=np.zeros_like(fr); dd=((b-r>30)&(r<130)&(g<150)).astype(np.uint8)
for x0,x1,y0,y1 in ((1740,2220,6840,7170),(10680,10900,5850,6180)):
    q=dd[y0:y1,x0:x1]; q=cv2.morphologyEx(cv2.copyMakeBorder(q,30,30,30,30,0),cv2.MORPH_CLOSE,E(13)); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,E(7))[30:-30,30:-30]
    n,l,s,_=cv2.connectedComponentsWithStats(q); i=1+s[1:,4].argmax(); q=(l==i).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(1-q,connectivity=4); q|=((s[:,4]<3000)[l]).astype(np.uint8)
    bh[y0:y1,x0:x1]=q; print('lead',q.sum()*.00907)
np.save('bh.npy',bh)
def crop(x,y,r,S=700):
    d=m[y-r:y+r,x-r:x+r].copy()
    for k,c in ((bh,(0,200,0)),(fr,(255,0,0))):
        cv2.drawContours(d,cv2.findContours(k[y-r:y+r,x-r:x+r].copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0],-1,c,1 if S==700 else 2)
    return cv2.resize(d,(S,S),interpolation=cv2.INTER_AREA)
cv2.imwrite('v.jpg',np.vstack([np.hstack([crop(1980,7000,260),crop(10800,6010,200)]),np.hstack([crop(6000,6900,1100),crop(8400,4750,700)]),np.hstack([crop(8200,8200,900),crop(5500,3500,900)])]))
def raw(x,y,r): return cv2.resize(m[y-r:y+r,x-r:x+r],(1000,1000),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('v2.jpg',np.vstack([raw(9290,7960,125),raw(9170,4640,150)]))
