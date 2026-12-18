"""佐賀県：地図に印刷された経緯度線（3分45秒×2分30秒間隔・旧日本測地系）の交点を検出し、各ページを平面直角座標系IIへアフィン変換で合わせる。"""
import cv2,numpy as np,json
from pyproj import Transformer
T=Transformer.from_crs(6668,6670,always_xy=True)
K=1/16.93
# ページ: 基準交点の経度・緯度とおおよその画素位置, 地図がある範囲(y0,y1)
P={2:(130,33.5,1510,2898,1812,3508),3:(130,33+1/3,1510,924,0,3508),4:(130.25,33+1/3,740,968,0,3508)}
def refine(g,x,y,r,L=60):
    x,y=int(round(x)),int(round(y));h,w=g.shape
    if not(L+r<x<w-L-r and L+r<y<h-L-r):return None
    def best(a):
        bg=cv2.medianBlur(a.astype(np.uint8),9).astype(float);dk=np.clip(bg-a,0,90);res=None;n=len(a)
        for t in np.linspace(-.02,.02,9):
            s=np.mean([np.roll(dk[i],-int(round(t*(i-n/2)))) for i in range(n)],0);k=s[2:-2].argmax()+2
            if res is None or s[k]>res[1]:
                q=s[k-1:k+2];res=((q*np.arange(k-1,k+2)).sum()/(q.sum()+1e-9),s[k])
        return res
    c=best(g[y-L:y+L,x-r:x+r+1]);q=best(g[y-r:y+r+1,x-L:x+L].T)
    return x-r+c[0],y-r+q[0],c[1],q[1]
def fit(s,t):return np.linalg.lstsq(np.c_[s,np.ones(len(s))],t,rcond=None)[0]
if __name__=='__main__':
    out={}
    for p,(lo,la,x0,y0,ya,yb) in P.items():
        g=cv2.cvtColor(cv2.imread(f'{p:02d}.jpeg'),cv2.COLOR_BGR2GRAY);X0=np.array(T.transform(lo,la))
        pr=lambda L,B:((np.array(T.transform(L,B))-X0)*[K,-K]+[x0,y0])
        for it,r in enumerate((30,12,6,5)):
            S=[];D=[]
            for i in range(-8,9):
                for j in range(-12,13):
                    L=lo+i/16;B=la+j/24;q=pr(L,B)
                    if not ya<q[1]<yb:continue
                    z=refine(g,*q,r)
                    if z and min(z[2:])>12:S.append(T.transform(L,B));D.append(z[:2])
            S=np.array(S);D=np.array(D)
            if it==0:
                off=D-((S-X0)*[K,-K]+[x0,y0]);m=np.median(off,0);x0+=m[0];y0+=m[1];ok=np.abs(off-m).max(1)<8;print(p,'shift',m.round(1),ok.sum(),len(S))
                M=fit(S[ok]-X0,D[ok])
            else:
                ok=np.ones(len(S),bool)
                for _ in range(5):
                    M=fit(S[ok]-X0,D[ok]);e=np.hypot(*(np.c_[S-X0,np.ones(len(S))]@M-D).T);ok=e<max(1.2,2.5*np.median(e[ok]))
            pr=lambda L,B,M=M:np.r_[np.array(T.transform(L,B))-X0,1]@M
        print('  n',ok.sum(),len(S),'rms',np.sqrt((e[ok]**2).mean()).round(2),'max',e[ok].max().round(2),'m/px',np.round([1/np.hypot(*M[0]),1/np.hypot(*M[1])],3),'rot',np.degrees(np.arctan2(M[0,1],M[0,0])).round(3))
        # 2次式で残りの歪みを吸収（平面直角km→画素）。mosaic.pyで使う
        Q=lambda S:(lambda u,v:np.c_[np.ones(len(u)),u,v,u*u,u*v,v*v])(*((S-X0)/1e4).T)
        for _ in range(5):
            C=np.linalg.lstsq(Q(S[ok]),D[ok],rcond=None)[0];e=np.hypot(*(Q(S)@C-D).T);ok=e<max(1.,2.5*np.median(e[ok]))
        print('  2次 n',ok.sum(),'rms',np.sqrt((e[ok]**2).mean()).round(2),'max',e[ok].max().round(2),'残差m',round(float(np.median(e[ok])*17),1))
        out[p]=dict(X0=list(X0),C=C.tolist())
    json.dump(out,open('geo.json','w'))
