import numpy as np,cv2,json
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
kx,ky,L0,A1,cs,nx=92700,110900,130.52,33.635,10,560
rows=open('mask.txt').read().strip().split('|');M=np.zeros((len(rows),nx),np.uint8)
for j,r in enumerate(rows):
    v=0;i=0
    for n in map(int,r.split('.')):M[j,i:i+n]=v;i+=n;v^=1
    assert i==nx,(j,i)
print(M.shape,M.mean())
# remove specks smaller than ~0.5ha and fill tiny holes
n,l,s,_=cv2.connectedComponentsWithStats(M,connectivity=4);k=s[:,4]>=50;k[0]=False;M=k[l].astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(1-M,connectivity=4);k=s[:,4]<50;k[0]=False;M|=k[l].astype(np.uint8)
cs_,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE);P=[]
f=lambda c:[(L0+(x)*cs/kx,A1-(y)*cs/ky) for x,y in c[:,0]]
for i,c in enumerate(cs_):
    if h[0][i][3]!=-1 or len(c)<3:continue
    ho=[];j=h[0][i][2]
    while j!=-1:
        if len(cs_[j])>=3:ho.append(f(cs_[j]))
        j=h[0][j][0]
    P.append(Polygon(f(c),ho).buffer(0))
G=unary_union(P).simplify(.00004)
gs=list(G.geoms) if hasattr(G,'geoms') else [G]
area=sum(p.area for p in gs)*kx*ky/1e4;print(len(gs),'parts',round(area),'ha of',round(5600*4450/1e4))
json.dump([[[list(map(lambda t:[round(t[1],5),round(t[0],5)],p.exterior.coords))]+[list(map(lambda t:[round(t[1],5),round(t[0],5)],i.coords)) for i in p.interiors] for p in gs]],open('dense.json','w'))
# KML
ring=lambda c:' '.join(f'{x:.5f},{y:.5f}' for x,y in c)
pg=lambda p:'<Polygon><outerBoundaryIs><LinearRing><coordinates>'+ring(p.exterior.coords)+'</coordinates></LinearRing></outerBoundaryIs>'+''.join('<innerBoundaryIs><LinearRing><coordinates>'+ring(i.coords)+'</coordinates></LinearRing></innerBoundaryIs>' for i in p.interiors)+'</Polygon>'
d='銃猟禁止の目安（人家稠密）：半径200m以内に建物が10棟以上ある範囲。国土地理院の地図データ（建物）から計算した試作。倉庫・小屋なども1棟に数えるため広めに出る。わな猟は対象外。最終的な判断は現地の状況による。'
k=f'''<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>試作 人家稠密の目安（篠栗・若杉山周辺）</name><Style id="jk"><LineStyle><color>ff0080ff</color><width>2</width></LineStyle><PolyStyle><color>5500a5ff</color></PolyStyle></Style><Placemark><name>【銃猟禁止の目安】人家稠密（試作）</name><description>{d}</description><styleUrl>#jk</styleUrl><MultiGeometry>{''.join(pg(p) for p in gs)}</MultiGeometry></Placemark></Document></kml>'''
open('send/test_jinka_sasaguri.kml','w').write(k)
