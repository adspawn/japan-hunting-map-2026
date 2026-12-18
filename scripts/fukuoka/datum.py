import json,cv2,numpy as np
from pyproj import Transformer
from shapely.geometry import shape
m=cv2.imread('mos.png');T=Transformer.from_crs(6668,6670,always_xy=True)
Tk=Transformer.from_crs(4301,6668,always_xy=True)
print('tokyo->jgd shift at 130.5,33.6 (sec):',[(a-b)*3600 for a,b in zip(Tk.transform(130.5,33.6),(130.5,33.6))])
js=json.load(open('ext/b9363c.json'));rings=[]
for f in js['features']:
    g=shape(f['geometry'])
    for p in (g.geoms if g.geom_type=='MultiPolygon' else [g]): rings.append(np.array(p.exterior.coords)[:,:2])
gray=cv2.cvtColor(m,cv2.COLOR_BGR2GRAY); drk=(m.max(2)<75).astype(np.float32); drk=cv2.filter2D(drk,-1,np.ones((5,5))/25)
pts=[]
for r in rings:
    X,Y=T.transform(r[:,0],r[:,1]);P=np.c_[(np.array(X)+95500)/9.525,(128500-np.array(Y))/9.525]
    for a,b in zip(P[:-1],P[1:]):
        n=max(int(np.hypot(*(b-a))/4),1); pts.append(a+(b-a)*np.linspace(0,1,n,endpoint=False)[:,None])
P=np.vstack(pts); print(len(P))
# score shift
best=[]
for dx in range(-60,61,3):
    for dy in range(-60,61,3):
        q=(P+[dx,dy]).astype(int);ok=(q>=0).all(1)&(q[:,0]<m.shape[1])&(q[:,1]<m.shape[0]);best.append((drk[q[ok,1],q[ok,0]].mean(),dx,dy))
best.sort(reverse=True);print(best[:6],[b for b in best if b[1:]==(0,0)])
dx,dy=best[0][1:]
def ov(x,y,r):
    d=m[y-r:y+r,x-r:x+r].copy()
    for rr in rings:
        X,Y=T.transform(rr[:,0],rr[:,1]);Q=np.c_[(np.array(X)+95500)/9.525,(128500-np.array(Y))/9.525]
        cv2.polylines(d,[(Q-[x-r,y-r]).astype(int)],False,(255,0,255),2);cv2.polylines(d,[(Q+[dx,dy]-[x-r,y-r]).astype(int)],False,(0,180,0),2)
    return cv2.resize(d,(750,750))
cv2.imwrite('v.jpg',np.hstack([ov(5250,3500,400),ov(9000,8000,400)]))
