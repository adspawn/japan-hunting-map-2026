# independent check: draw the finished KML (lon/lat) over JGD2011 municipal boundaries and place tests
import re,json,numpy as np,cv2
from xml.etree import ElementTree as ET
from shapely.geometry import shape,Polygon,Point
from shapely.ops import unary_union
N={'k':'http://www.opengis.net/kml/2.2'};r=ET.parse('福岡県狩猟マップ_令和8年度.kml').getroot();F=[]
for p in r.iterfind('.//k:Placemark',N):
    F.append((p.find('k:styleUrl',N).text[1:],p.find('k:name',N).text,[[tuple(map(float,c.split(','))) for c in q.find('.//k:outerBoundaryIs//k:coordinates',N).text.split()] for q in p.iterfind('.//k:Polygon',N)]))
print(len(F),sum(len(c) for f in F for c in f[2]),'vertices')
js=json.load(open('ext/b9363c.json'));S=(129.95,32.95,131.22,34.28);k=1500;w,h=int((S[2]-S[0])*k*.833),int((S[3]-S[1])*k)
im=np.full((h,w,3),255,np.uint8);T=lambda c:np.round(np.c_[(np.array(c)[:,0]-S[0])*k*.833,(S[3]-np.array(c)[:,1])*k]).astype(np.int32)
for f in js['features']:
    g=shape(f['geometry'])
    for q in (g.geoms if g.geom_type=='MultiPolygon' else [g]): cv2.fillPoly(im,[T(q.exterior.coords)],(235,245,235));cv2.polylines(im,[T(q.exterior.coords)],True,(120,120,120),1)
C={'ho':(60,90,240),'sp':(0,0,160),'ju':(220,90,50),'na':(220,180,0),'ko':(200,0,170)};ov=im.copy()
for s,n,P in F:
    for c in P: cv2.fillPoly(ov,[T(c)],C[s])
im=cv2.addWeighted(ov,.55,im,.45,0)
for s,n,P in F:
    for c in P: cv2.polylines(im,[T(c)],True,C[s],1)
cv2.imwrite('final.png',im)
# municipality consistency: does each zone's area fall in the municipality the prefecture's table lists?
mu={}
for f in js['features']:
    q=f['properties'];n=(q.get('N03_003') or '')+(q.get('N03_004') or '') if (q.get('N03_003') or '').endswith('市') else q.get('N03_004');mu.setdefault(n,[]).append(shape(f['geometry']).buffer(0))
mu={a:unary_union(b) for a,b in mu.items() if a}
bad=[]
for p in r.iterfind('.//k:Placemark',N):
    d=p.find('k:description',N).text;m=re.search('所在地：(.*)',d)
    if not m:continue
    g=unary_union([Polygon([tuple(map(float,c.split(','))) for c in q.text.split()]).buffer(0) for q in p.iterfind('.//k:outerBoundaryIs//k:coordinates',N)])
    tot=sorted(((g.intersection(v).area/g.area,a) for a,v in mu.items()),reverse=True)
    top=[(round(a,2),b) for a,b in tot if a>.12]
    loc=m.group(1);city=re.sub('区$','',loc)
    miss=[b for a,b in top if not(b in loc or re.sub('^(北九州市|福岡市)','',b) in loc or (loc.startswith('福岡市') and b.startswith('福岡市') and '・' in loc and '糟屋' in loc))]
    if miss or not top: bad.append((p.find('k:name',N).text,loc,top))
print('所在地不一致:',*bad,sep='\n ')
