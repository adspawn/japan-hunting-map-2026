import json,math,sys
from shapely.geometry import shape,box
from shapely.ops import unary_union
from shapely.prepared import prep
Z=16;N=2**Z
def lon2x(l):return (l+180)/360*N
def lat2y(a):r=math.radians(a);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*N
def x2lon(x):return x/N*360-180
def y2lat(y):return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/N))))
def pref(path):
    js=json.load(open(path));return unary_union([shape(f['geometry']).buffer(0) for f in js['features']])
def tiles(U,buf):
    G=U.buffer(buf) if buf else U;P=prep(G);mnx,mny,mxx,mxy=G.bounds
    out={}
    for x in range(int(lon2x(mnx)),int(lon2x(mxx))+1):
        for y in range(int(lat2y(mxy)),int(lat2y(mny))+1):
            if P.intersects(box(x2lon(x),y2lat(y+1),x2lon(x+1),y2lat(y))):out.setdefault(x,[]).append(y)
    return out
def enc(d):
    s=[]
    for x in sorted(d):
        ys=sorted(d[x]);rs=[];a=b=ys[0]
        for y in ys[1:]:
            if y==b+1:b=y
            else:rs.append(f'{a}-{b}');a=b=y
        rs.append(f'{a}-{b}');s.append(f'{x}:'+','.join(rs))
    return ';'.join(s)
def dec(t):
    S=set()
    for c in t.strip().split(';'):
        x,rs=c.split(':')
        for r in rs.split(','):
            a,b=map(int,r.split('-'));S.update((int(x),y) for y in range(a,b+1))
    return S
