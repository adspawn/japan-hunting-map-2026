"""原図の道路・海岸線と地理院ベクトルタイル（vec.json）を約3km角ごとに照合し、場所ごとのずれを求めて滑らかな補正式を作る → warp.json"""
import cv2,numpy as np,json
from export import tk,fw,XMIN,YMAX
from mosaic import W,H,RES
def ll2px(q):
    """JGD経緯度 → 補正前のモザイク画素"""
    a=q.copy()
    for _ in range(4):a+=q-tk(a[:,0],a[:,1])
    x,y=fw.transform(a[:,0],a[:,1]);return np.c_[(np.array(x)-XMIN)/RES,(YMAX-np.array(y))/RES]
def basis(x,y,deg=2):
    x=np.asarray(x)/5000-1;y=np.asarray(y)/5000-1;return np.stack([x**i*y**j for i in range(deg+1) for j in range(deg+1-i)],-1)
def render():
    L=np.zeros((H,W),np.uint8);S=np.zeros((H,W),np.uint8);V=json.load(open('vec.json'));n=np.cumsum([0]+[len(v[3]) for v in V]);P=np.concatenate([np.array(v[3],float) for v in V])
    P[:,0]=np.clip(P[:,0],129.6,130.7);P[:,1]=np.clip(P[:,1],32.85,33.75);P=np.round(ll2px(P)).astype(np.int32)
    for (k,ft,c,_),a,b in zip(V,n[:-1],n[1:]):
        if k=='waterarea':cv2.fillPoly(S,[P[a:b]],1)
        elif k=='road' and c in(0,1,3):cv2.polylines(L,[P[a:b]],False,255,6)
        elif k=='railway':cv2.polylines(L,[P[a:b]],False,255,5)
    return L,S
if __name__=='__main__':
    L,S=render();A=cv2.imread('mos.png');mx=A.max(2).astype(np.int16);mn=A.min(2)
    g=((mx-mn<34)&(mx<205)&(mx>80)).astype(np.uint8)*255;g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    r_=(A[...,2].astype(np.float32)+1)/(A[...,1]+1.);sea=((r_>.925)&(r_<.965)&(A[...,1]>235)).astype(np.uint8);sea=cv2.morphologyEx(sea,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    B=lambda m,s:cv2.GaussianBlur(m,(0,0),s);g=B(g,2.5);l=B(L,2.5);s1=B(sea*255,3);s2=B(S*255,3)
    R=200;D=52;P=[]
    def ncc(b,a):
        return cv2.matchTemplate(b,a,cv2.TM_CCOEFF_NORMED) if a.std()>8 and b.std()>8 else np.zeros((2*D+1,2*D+1),np.float32)
    for cy in range(R+D,H-R-D,170):
        for cx in range(R+D,W-R-D,170):
            if (mn[cy-R:cy+R:4,cx-R:cx+R:4]<250).mean()<.05:continue
            w=lambda m,q:m[cy-q:cy+q,cx-q:cx+q]
            s0=ncc(w(s2,R+D),w(s1,R));c=ncc(w(l,R+D),w(g,R))+.7*(s0 if w(s1,R).mean()>12 else 0)
            _,m,_,(px,py)=cv2.minMaxLoc(c);d=c.copy();cv2.circle(d,(px,py),9,-1,-1)
            if 0<px<2*D and 0<py<2*D:
                f=lambda a,o,b:(a-b)/(2*(a-2*o+b)+1e-9);P.append((cx,cy,px-D+f(c[py,px-1],m,c[py,px+1]),py-D+f(c[py-1,px],m,c[py+1,px]),m,m-d.max()))
    P=np.array(P);np.save('match.npy',P);print('照合',len(P),'score分位',np.quantile(P[:,4],[.1,.5,.9]).round(2),'差',np.quantile(P[:,5],[.1,.5,.9]).round(3))
    Q=P[(P[:,4]>.28)&(P[:,5]>.05)];ok=np.ones(len(Q),bool)
    for it in range(12):
        C=np.linalg.lstsq(basis(Q[ok,0],Q[ok,1],1 if it<4 else 2),Q[ok,2:4],rcond=None)[0];e=np.hypot(*(basis(Q[:,0],Q[:,1],1 if it<4 else 2)@C-Q[:,2:4]).T);ok=e<max(4,2.2*np.median(e[ok]))
    print('候補',len(Q),'採用',ok.sum(),'補正前 中央値m',round(np.median(np.hypot(*Q[ok,2:4].T))*RES,1),'補正後 中央値m',round(np.median(e[ok])*RES,1),'90%',round(np.quantile(e[ok],.9)*RES,1))
    for yy in range(5):print(' | '.join((lambda t:f'{np.median(t[:,2])*RES:5.0f},{-np.median(t[:,3])*RES:5.0f}/{len(t):3d}' if len(t) else '      -      ')(Q[ok&(Q[:,0]//1750==xx)&(Q[:,1]//1900==yy)]) for xx in range(6)))
    np.save('match_ok.npy',np.c_[Q,ok,e]);json.dump(C.tolist(),open('warp.json','w'))
