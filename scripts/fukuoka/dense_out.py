import pickle,json,zipfile
from shapely.geometry import Polygon,MultiPolygon
G=pickle.load(open('dense_all.pkl','rb'))
D='銃猟禁止の目安（人家稠密）：半径200m以内に建物が10棟以上ある範囲。国土地理院の地図データ（建物、令和8年12月取得）から計算した非公式の目安。倉庫・小屋も1棟に数えるため広めに出る。データに無い新しい建物は含まない。わな猟は対象外。最終的な判断は現地の状況による。'
def parts(g):return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and not p.is_empty]
ring=lambda c:' '.join(f'{x:.5f},{y:.5f}' for x,y in c)
pg=lambda p:'<Polygon><outerBoundaryIs><LinearRing><coordinates>'+ring(p.exterior.coords)+'</coordinates></LinearRing></outerBoundaryIs>'+''.join('<innerBoundaryIs><LinearRing><coordinates>'+ring(i.coords)+'</coordinates></LinearRing></innerBoundaryIs>' for i in p.interiors)+'</Polygon>'
npts=lambda ps:sum(len(p.exterior.coords)+sum(len(i.coords) for i in p.interiors) for p in ps)
def kml(ps,name,per_part):
    h=f'<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>{name}</name><description>{D}</description><Style id="jk"><LineStyle><color>ff0070e0</color><width>1</width></LineStyle><PolyStyle><color>5500a5ff</color></PolyStyle></Style>'
    if per_part: body=''.join(f'<Placemark><name>人家稠密の目安 {i+1}</name><description>{D}</description><styleUrl>#jk</styleUrl>{pg(p)}</Placemark>' for i,p in enumerate(ps))
    else: body=f'<Placemark><name>【銃猟禁止の目安】人家稠密</name><description>{D}</description><styleUrl>#jk</styleUrl><MultiGeometry>{"".join(pg(p) for p in ps)}</MultiGeometry></Placemark>'
    return h+body+'</Document></kml>'
# Organic Maps: fine
A=parts(G.simplify(.00005));print('organic',npts(A),len(A))
z=zipfile.ZipFile('send/fukuoka_jinka_mitsu.kmz','w',zipfile.ZIP_DEFLATED);z.writestr('doc.kml',kml(A,'福岡県 人家稠密の目安（銃猟禁止・非公式）',False));z.close()
# HTML
Hh=parts(G.simplify(.00008));json.dump([[[[round(y,5),round(x,5)] for x,y in p.exterior.coords]]+[[[round(y,5),round(x,5)] for x,y in i.coords] for i in p.interiors] for p in Hh],open('dense_all.json','w'));print('html',npts(Hh))
# My Maps: <=48k points, <=2000 features; drop holes <1ha
for tol in (.0002,.00025,.0003,.00035):
    M=[Polygon(p.exterior.coords,[i.coords for i in p.interiors if Polygon(i).area*1.03e10>1e4]) for p in parts(G.simplify(tol))]
    n=npts(M);print('mymaps',tol,n,len(M))
    if n<46000:break
open('福岡県_人家稠密の目安_Googleマイマップ用.kml','w').write(kml(M,'福岡県 人家稠密の目安（銃猟禁止・非公式）',True))
