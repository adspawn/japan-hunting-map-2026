import numpy as np,cv2,json,sys
from shapely.geometry import Polygon,shape
from shapely.ops import unary_union
from shapely.prepared import prep
src=sys.argv[1];L=open(src).read().strip().split('\n')
L0,A1,dlo,dla,nx,ny=L[0].split(',');L0,A1,dlo,dla=map(float,(L0,A1,dlo,dla));nx,ny=int(nx),int(ny)
M=np.zeros((ny,nx),np.uint8)
for j,r in enumerate(L[1:]):
    v=0;i=0
    for n in map(int,r.split('.')):
        if v:M[j,i:i+n]=1
        i+=n;v^=1
    assert i==nx
print('cells on',M.sum(),'ha',M.sum()*0.04)
n,l,s,_=cv2.connectedComponentsWithStats(M,connectivity=4);k=s[:,4]>=13;k[0]=False;M=k[l].astype(np.uint8)   # >=0.5ha
n,l,s,_=cv2.connectedComponentsWithStats(1-M,connectivity=4);k=s[:,4]<13;k[0]=False;M|=k[l].astype(np.uint8)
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
G=unary_union(P)
# keep only parts touching Fukuoka (+400m)
js=json.load(open('ext/b9363c.json'));U=unary_union([shape(x['geometry']).buffer(0) for x in js['features']]).buffer(.004)
G=G.intersection(U)
import pickle;pickle.dump(G,open('dense_all.pkl','wb'))
gs=list(G.geoms) if hasattr(G,'geoms') else [G]
print(len(gs),'parts',round(sum(p.area for p in gs)*93000*110900/1e4),'ha')
for tol in (.00004,.00008,.00012,.00018):
    s_=G.simplify(tol);print(tol,sum(len(p.exterior.coords)+sum(len(i.coords) for i in p.interiors) for p in (s_.geoms if hasattr(s_,'geoms') else [s_]) if p.geom_type=='Polygon'))
