import cv2,numpy as np,json
from pyproj import Transformer
T=Transformer.from_crs(6668,6670,always_xy=True)
def d(a,b=0,c=0): return a+b/60+c/3600
P={3:('63070075-000',d(130,30),d(33,50),1013,1943),4:('63070075-001',d(130,45),d(33,50),1102,1954),
5:('63070075-002',d(130,52,30),d(33,50),565,2015),6:('63070075-003',d(130,7,30),d(33,40),925,715),
7:('63070075-004',d(130,15),d(33,40),327,802),8:('63070075-005',d(130,30),d(33,40),421,822),
9:('63070075-006',d(130,37,30),d(33,40),975,1276),10:('63070075-007',d(130,52,30),d(33,40),1062,1286),
11:('63070075-008',d(131),d(33,40),367,1163),12:('63070076-000',d(130,30),d(33,25),1709,1054),
13:('63070076-001',d(130,37,30),d(33,30),1072,317),14:('63070076-002',d(130,52,30),d(33,30),1172,327),
15:('63070076-003',d(130,37,30),d(33,10),1293,2015),16:('63070076-004',d(130,52,30),d(33,10),1397,2025),
17:('63070076-005',d(130,22,30),d(33,10),685,1170)}
def refine(g,x,y,r,L=70):
    # local cross detection: darkest column/row averaged along line, allowing tilt
    x,y=int(round(x)),int(round(y)); h,w=g.shape
    if not(L+r<x<w-L-r and L+r<y<h-L-r): return None
    def best(a): # a: along x perpendicular; returns offset, contrast
        bg=cv2.medianBlur(a.astype(np.uint8),9).astype(float); dk=np.clip(bg-a,0,120)
        n=a.shape[0]; res=None
        for t in np.linspace(-.02,.02,9):
            s=np.zeros(a.shape[1])
            for i in range(n):
                s+=np.roll(dk[i],-int(round(t*(i-n/2))))
            s/=n; k=s[3:-3].argmax()+3
            if res is None or s[k]>res[1]:
                ww=s[k-2:k+3]; res=((ww*np.arange(k-2,k+3)).sum()/ww.sum(),s[k])
        return res
    c=best(g[y-L:y+L,x-r:x+r+1]); q=best(g[y-r:y+r+1,x-L:x+L].T)
    return x-r+c[0],y-r+q[0],c[1],q[1]
def fit(s,t):
    A=np.c_[s,np.ones(len(s))]; return np.linalg.lstsq(A,t,rcond=None)[0]
if __name__=='__main__':
    out={}
    for p,(f,lo,la,x0,y0) in P.items():
        g=cv2.cvtColor(cv2.imread(f'full/{f}.jpg'),cv2.COLOR_BGR2GRAY)
        k=1/9.525
        X0=np.array(T.transform(lo,la))
        pr=lambda L,B:((np.array(T.transform(L,B))-X0)*[k,-k]+[x0,y0])
        for it,r in enumerate((28,10,5,5)):
            S=[];D=[];LL=[]
            for i in range(-5,6):
                for j in range(-8,9):
                    L=lo+i*3.75/60;B=la+j*2.5/60
                    q=pr(L,B); z=refine(g,*q,r)
                    if z and min(z[2:])>35: S.append(T.transform(L,B));D.append(z[:2])
            S=np.array(S);D=np.array(D)
            ok=np.ones(len(S),bool)
            if it==0:
                off=D-np.array([ (s-X0)*[k,-k]+[x0,y0] for s in S]); m=np.median(off,0); ok=np.abs(off-m).max(1)<4
                x0+=m[0];y0+=m[1]; print(p,'shift',m.round(1),ok.sum(),len(S)); 
            else:
                for _ in range(4):
                    M=fit(S[ok]-X0,D[ok]); e=np.hypot(*(np.c_[S-X0,np.ones(len(S))]@M-D).T); ok=e<max(1.5,2.5*np.median(e[ok]))
                pr=lambda L,B,M=M:np.r_[np.array(T.transform(L,B))-X0,1]@M
        sc=[1/np.hypot(*M[0]),1/np.hypot(*M[1])]
        print('   n',ok.sum(),len(S),'rms px',round(float(np.sqrt((e[ok]**2).mean())),2),'max',e[ok].max().round(2),'m/px',np.round(sc,3),'rot',np.degrees(np.arctan2(M[0,1],M[0,0])).round(3))
        out[p]=dict(file=f,X0=list(X0),M=M.tolist())
    json.dump(out,open('geo.json','w'))
