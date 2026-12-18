import cv2,json,numpy as np,sys
sys.path.insert(0,'s');from bay import P,F,M
H,W=M.shape[:2];cov=np.zeros((H,W),np.uint8)
for st,n,g in F:
    if st in('na',):continue
    for p in g['coordinates']:cv2.fillPoly(cov,[(P(r)).round().astype(np.int32) for r in p],1)
    if '保護区1】' in n:
        for p in g['coordinates']:cv2.fillPoly(cov,[P(p[0]).round().astype(np.int32)],1)
z=np.load('cls.npz');E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
col=cv2.morphologyEx(cv2.morphologyEx(z['arr_0'],cv2.MORPH_CLOSE,E(2)),cv2.MORPH_OPEN,E(3))
cb=cv2.morphologyEx(cv2.morphologyEx(z['arr_1'],cv2.MORPH_CLOSE,E(2)),cv2.MORPH_OPEN,E(3))
def comps(m,nm,mn):
    n,l,s,c=cv2.connectedComponentsWithStats(m);L=sorted(((int(s[i,4]),int(c[i,0]),int(c[i,1]),int(s[i,2]),int(s[i,3])) for i in range(1,n) if s[i,4]>mn),reverse=True);print(nm,len(L),[(round(a*.00907,1),x,y,w,h) for a,x,y,w,h in L[:25]]);return L
g=cv2.dilate(cov,E(2));a=comps(col&(1-g),'塗り残し(橙) ha',70);b=comps(cb&(1-g),'塗り残し(青) ha',110)
anyc=cv2.dilate(cv2.morphologyEx(col|cb|z['arr_2']|z['arr_3']|z['arr_4'],cv2.MORPH_CLOSE,E(12)),E(3))
ov=comps(cv2.morphologyEx(cov&(1-anyc),cv2.MORPH_OPEN,E(5)),'色の無い所を塗った ha',150)
pts=(a[:6]+b[:8]+ov[:10])
T=[]
for s_,x,y,w,h in pts:
    r=max(w,h,90);r=int(min(r,400));x0,y0=max(x-r,0),max(y-r,0);k=360/(2*r)
    c=cv2.resize(M[y0:y0+2*r,x0:x0+2*r],(360,360));
    for st,n,g_ in F:
        for p in g_['coordinates']:
            for q in p:cv2.polylines(c,[((P(q)-[x0,y0])*k).round().astype(np.int32)],True,(0,0,255) if st in('ho','sp') else (0,170,0),2)
    cv2.putText(c,f'{x},{y}',(5,18),0,.55,(0,0,0),2);T.append(c)
while len(T)%5:T.append(np.full((360,360,3),255,np.uint8))
cv2.imwrite('v.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]))
