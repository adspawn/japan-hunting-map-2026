"""福岡県のブラウザ版HTMLを雛形に、佐賀県版を作る。
使い方: python html.py 雛形.html 人家稠密.kmz 市町村界.json 出力.html   （f.json のあるフォルダで実行）
雛形に au 圏外（AU）が入っていれば、佐賀県にかかるものだけ残す。au入りの出力は公開しないこと。"""
import json,sys,zipfile
from xml.etree import ElementTree as ET
from shapely.geometry import shape,Polygon
from shapely.ops import unary_union
src,jk,n03,out=sys.argv[1:5]
N={'k':'http://www.opengis.net/kml/2.2'}
h=open(src,encoding='utf8').read()
def once(a,b):
    global h
    assert h.count(a)==1,(a,h.count(a)); h=h.replace(a,b)
yx=lambda r:[[round(y,5),round(x,5)] for x,y in r]
polys=lambda g:[[yx(r.coords) for r in [p.exterior,*p.interiors]] for p in (g.geoms if hasattr(g,'geoms') else [g])]
desc={}
for p in ET.parse('out/佐賀県狩猟マップ_令和7年度版.kml').getroot().iterfind('.//k:Placemark',N):
    desc[p.find('k:name',N).text]=p.find('k:description',N).text
F=[[s,n,desc[n],polys(shape(g))] for s,n,g in json.load(open('f.json'))]
z=zipfile.ZipFile(jk);P=ET.fromstring(z.read(z.namelist()[0])).find('.//k:Placemark',N)
c=lambda e:[[round(float(v),5) for v in t.split(',')[:2]][::-1] for t in e.text.split()]
F.append(['jk',P.find('k:name',N).text,P.find('k:description',N).text,[[c(r) for r in q.iterfind('.//k:coordinates',N)] for q in P.iterfind('.//k:Polygon',N)]])
pref=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(n03,encoding='utf8'))['features']])
area=pref.buffer(.005).simplify(.001)
dump=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
i=h.index('const F=');j=h.index('\nconst K=',i)
h=h[:i]+'const F='+dump(F)+';\nconst PREF='+dump(polys(area))+';'+h[j:]
if 'const AU=' in h:
    i=h.index('const AU=')+9;d,e=json.JSONDecoder().raw_decode(h[i:])
    d['features']=[f for f in d['features'] if shape(f['geometry']).buffer(0).intersects(pref)]
    h=h[:i]+dump(d)+h[i+e:];print('au圏外',len(d['features']))
once('<title>福岡県 狩猟マップ</title>','<title>佐賀県 狩猟マップ（令和7年度版）</title>')
once('例：英彦山','例：多良岳')
once('[[33,130],[33.98,131.2]]','[[32.95,129.72],[33.62,130.56]]')
once('if(!all.pad(.5).contains(p))','if(!inP(y,x,PREF))')
once('福岡県の外にいるため','佐賀県の外にいるため')
once('境界は概略です。現地の標識を優先してください。</small>','令和7年度版・非公式。境界は100m前後ずれることがあります。現地の標識を優先してください。</small>')
once("ko:['国定公園特別保護地区','#b40096','#f032c8',.3],",'')  # 佐賀の原図には無い区分
open(out,'w',encoding='utf8').write(h);print(out,len(F),len(h)//1024,'KB')
