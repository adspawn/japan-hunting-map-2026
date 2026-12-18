"""位置の補正用：地理院ベクトルタイル（experimental_bvmap）の道路・鉄道・河川・海岸線を取得 → vec.json（経緯度の折れ線）"""
import json,math,urllib.request,concurrent.futures as cf,sys,collections,gzip
import mapbox_vector_tile as mvt
Z=int(sys.argv[1]) if len(sys.argv)>1 else 12;N=2**Z
tx=lambda a:int((a+180)/360*N);ty=lambda b:int((1-math.asinh(math.tan(math.radians(b)))/math.pi)/2*N)
def get(t):
    for _ in range(3):
        try:
            d=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{Z}/{t[0]}/{t[1]}.pbf',timeout=30).read();return t,mvt.decode(gzip.decompress(d) if d[:2]==b'\x1f\x8b' else d,default_options={'y_coord_down':True})
        except urllib.error.HTTPError as e:
            if e.code==404:return t,{}
        except Exception as e:pass
    return t,None
if __name__=='__main__':
    L=[(x,y) for x in range(tx(129.70),tx(130.56)+1) for y in range(ty(33.64),ty(32.94)+1)];O=[];cnt=collections.Counter()
    with cf.ThreadPoolExecutor(6) as ex:R=list(ex.map(get,L))
    print(len(L),'枚 失敗',sum(r is None for _,r in R))
    for (x,y),r in R:
        for k in ('road','railway','river','coastline','boundary','waterarea'):
            if not r or k not in r:continue
            e=r[k]['extent'];f=lambda c:[((x+p[0]/e)/N*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+p[1]/e)/N))))) for p in c]
            for q in r[k]['features']:
                g=q['geometry'];t=g['type'];pr=q['properties'];cnt[(k,pr.get('ftCode'),pr.get('rdCtg'))]+=1
                C=g['coordinates'];C=[C] if t=='LineString' else C if t in('MultiLineString','Polygon') else [a for b in C for a in b] if t=='MultiPolygon' else []
                for c in C:O.append((k,pr.get('ftCode'),pr.get('rdCtg'),f(c)))
    print(cnt.most_common(40));json.dump(O,open('vec.json','w'))
