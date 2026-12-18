import re
from xml.etree import ElementTree as ET
from shapely.geometry import Polygon
from shapely.ops import unary_union
K='http://www.opengis.net/kml/2.2';ET.register_namespace('',K);N={'k':K}
t=ET.parse('福岡県狩猟マップ_令和8年度_第2版.kml');r=t.getroot();D=r.find('k:Document',N)
D.find('k:name',N).text='福岡県 狩猟マップ（令和8年度・非公式）'
D.find('k:description',N).text='赤=鳥獣保護区 / 濃赤=特別保護地区 / 青=銃器使用禁止 / 水色=鉛散弾禁止 / 紫=国定公園特別保護地区。福岡県の鳥獣保護区等位置図（令和8年度）から個人が作成した非公式の地図です。境界は目安です。現地の標識と県の位置図を優先してください。色の無い場所が狩猟可能とは限りません。'
E=lambda n:'{%s}%s'%(K,n);tot=0;worst=0
def ring(p,tag,c):
    b=ET.SubElement(ET.SubElement(p,E(tag)),E('LinearRing'));ET.SubElement(b,E('coordinates')).text=' '.join(f'{x:.5f},{y:.5f}' for x,y in c);return len(c)
for pm in D.iterfind('k:Placemark',N):
    ps=[]
    for q in pm.iterfind('.//k:Polygon',N):
        R=[[tuple(map(float,v.split(',')[:2])) for v in c.text.split()] for c in q.iterfind('.//k:coordinates',N)];ps.append(Polygon(R[0],R[1:]).buffer(0))
    g=unary_union(ps);s=g.simplify(.00004);assert s.is_valid and not s.is_empty
    worst=max(worst,g.symmetric_difference(s).area/g.area);assert s.hausdorff_distance(g)<.0002,pm.find('k:name',N).text
    for ch in list(pm):
        if ch.tag in(E('Polygon'),E('MultiGeometry')):pm.remove(ch)
    gs=list(s.geoms) if hasattr(s,'geoms') else [s];par=ET.SubElement(pm,E('MultiGeometry')) if len(gs)>1 else pm
    for a in gs:
        p=ET.SubElement(par,E('Polygon'));tot+=ring(p,'outerBoundaryIs',a.exterior.coords)+sum(ring(p,'innerBoundaryIs',i.coords) for i in a.interiors)
t.write('福岡県狩猟マップ_Googleマイマップ用.kml',encoding='utf-8',xml_declaration=True)
print('頂点',tot,'区域',len(D.findall('k:Placemark',N)),'最大面積差%',round(worst*100,2))
