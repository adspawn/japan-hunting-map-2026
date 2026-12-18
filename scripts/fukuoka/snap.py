# measure signed offset (px, + = outward) between exported polygon edge and the printed boundary line centre
import json,cv2,numpy as np
from shapely.geometry import shape
from pyproj import Transformer
import scipy.ndimage as nd
a=Transformer.from_crs(6668,4301,always_xy=True);b=Transformer.from_crs(6668,6670,always_xy=True)
M=cv2.imread('mos.png')
F=json.load(open('f.json'));res={'ho':[],'ju':[]}
def P(r):
    r=np.array(r);lo,la=a.transform(r[:,0],r[:,1]);x,y=b.transform(lo,la);return np.c_[(np.array(x)+95500)/9.525,(128500-np.array(y))/9.525]
T=np.arange(-7,7.01,.5)
for st,n,g in F:
    if st not in res: continue
    for p in g['coordinates']:
        q=P(p[0]);q=q[:-1]
        if cv2.contourArea(q.astype(np.float32))<150: continue
        s=np.sign(sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))
        d=np.roll(q,-1,0)-q;L=np.hypot(*d.T)
        for i in np.nonzero(L>5)[0]:
            for t in np.arange(2,L[i]-2,3):
                c=q[i]+d[i]/L[i]*t;nrm=s*np.array([d[i,1],-d[i,0]])/L[i]
                xy=c+T[:,None]*nrm;x=xy[:,0];y=xy[:,1]
                if x.min()<2 or y.min()<2 or x.max()>M.shape[1]-3 or y.max()>M.shape[0]-3: continue
                v=np.stack([nd.map_coordinates(M[int(y.min())-1:int(y.max())+3,int(x.min())-1:int(x.max())+3,k].astype(float),[y-int(y.min())+1,x-int(x.min())+1],order=1) for k in range(3)],1)
                res[st].append(v)
for k,v in res.items():
    v=np.array(v);print(k,v.shape);m=np.median(v,0)
    for t,(B,G,R) in zip(T,m):print(f'{t:5.1f} R{R:4.0f} G{G:4.0f} B{B:4.0f}')
