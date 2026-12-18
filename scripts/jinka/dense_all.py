"""人家稠密の結果（jinka_<name>.txt）→ 多角形 → 県境+400mで切り抜き → <name>_dense.pkl
使い方: python dense_all.py jinka_saga.txt N03-21_41_210101.json saga
結果ファイルは1つ以上のブロックから成る（各ブロック先頭行は "L0,A1,dlo,dla,nx,ny"）。"""
import numpy as np,cv2,json,sys,pickle
from shapely.geometry import Polygon,shape
from shapely.ops import unary_union
src,geo,name=sys.argv[1:4]
L=open(src).read().strip().split('\n')
def block(hdr,rows):
    L0,A1,dlo,dla,nx,ny=hdr.split(',');L0,A1,dlo,dla=map(float,(L0,A1,dlo,dla));nx,ny=int(nx),int(ny)
    assert len(rows)==ny,(len(rows),ny)
    M=np.zeros((ny,nx),np.uint8)
    for j,r in enumerate(rows):
        v=0;i=0
        for n in map(int,r.split('.')):
            if v:M[j,i:i+n]=1
            i+=n;v^=1
        assert i==nx
    cell=dlo*dla*111320*np.cos(np.radians(A1))*110900;mn=int(np.ceil(5000/cell))   # 0.5ha
    n,l,s,_=cv2.connectedComponentsWithStats(M,connectivity=4);k=s[:,4]>=mn;k[0]=False;M=k[l].astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(1-M,connectivity=4);k=s[:,4]<mn;k[0]=False;M|=k[l].astype(np.uint8)
    cs,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    f=lambda c:[(L0+x*dlo,A1-y*dla) for x,y in c[:,0]]
    P=[]
    for i,c in enumerate(cs):
        if h[0][i][3]!=-1 or len(c)<3:continue
        ho=[];j=h[0][i][2]
        while j!=-1:
            if len(cs[j])>=3:ho.append(f(cs[j]))
            j=h[0][j][0]
        P.append(Polygon(f(c),ho).buffer(0))
    print('block',hdr,'cells on',int(M.sum()),'polys',len(P))
    return P
P=[];hdr=None;rows=[]
for ln in L:
    if ',' in ln:
        if hdr:P+=block(hdr,rows)
        hdr,rows=ln,[]
    else:rows.append(ln)
P+=block(hdr,rows)
G=unary_union(P)
js=json.load(open(geo));U=unary_union([shape(x['geometry']).buffer(0) for x in js['features']]).buffer(.004)
G=G.intersection(U)
pickle.dump(G,open(f'{name}_dense.pkl','wb'))
gs=list(G.geoms) if hasattr(G,'geoms') else [G]
lat=(U.bounds[1]+U.bounds[3])/2
print(len(gs),'parts',round(sum(p.area for p in gs)*111320*np.cos(np.radians(lat))*110900/1e4),'ha')
