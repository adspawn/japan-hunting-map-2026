"""lab.npz → 経緯度（TKY2JGDで旧日本測地系→JGD）→ KML / KMZ / マイマップ用KML。使い方: python export.py 出力先フォルダ"""
import cv2,numpy as np,json,sys,os,zipfile,tky2jgd
from pyproj import Transformer
from shapely.geometry import Polygon,MultiPolygon,mapping
from shapely.ops import unary_union,transform
from shapely.validation import make_valid
from xml.sax.saxutils import escape
from zones import AO,AB
RES=8.465;XMIN,YMAX=-123500,73500
inv=Transformer.from_crs(6670,6668,always_xy=True);fw=Transformer.from_crs(6668,6670,always_xy=True)
# --- TKY2JGD.par を格子にして双一次補間
I0,J0=int(32.7*120),int(29.4*80);NI,NJ=int(1.2*120),int(1.4*80);G=np.full((NI,NJ,2),np.nan)
for l in open(os.path.join(os.path.dirname(tky2jgd.__file__),'data','TKY2JGD.par'),encoding='latin1'):
    q=l.split()
    if len(q)==3 and len(q[0])==8 and q[0].isdigit():
        c=q[0];i=int(c[:2])*80+int(c[4])*10+int(c[6])-I0;j=int(c[2:4])*80+int(c[5])*10+int(c[7])-J0
        if 0<=i<NI and 0<=j<NJ:G[i,j]=float(q[1]),float(q[2])
ok=~np.isnan(G[...,0]);f=lambda y,x:np.c_[np.ones(len(y)),y,x,y*x,y**2,x**2]
Y,X=np.nonzero(ok);C=np.linalg.lstsq(f(Y,X),G[ok],rcond=None)[0];Y,X=np.nonzero(~ok);G[~ok]=f(Y,X)@C  # 海上は滑らかな式で補う
def tk(lon,lat):
    y=lat*120-I0;x=(lon-100)*80-J0;i=np.floor(y).astype(int);j=np.floor(x).astype(int);assert i.min()>=0 and j.min()>=0 and i.max()<NI-1 and j.max()<NJ-1
    u=(y-i)[:,None];v=(x-j)[:,None];d=G[i,j]*(1-u)*(1-v)+G[i+1,j]*u*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j+1]*u*v;return np.c_[lon+d[:,1]/3600,lat+d[:,0]/3600]
def px2ll(P):
    """モザイク画素→JGD経緯度。原図の地形・道路は印刷された経緯度線に対して場所により最大約300mずれているので、match.pyで求めた補正(warp.json)を加える"""
    if WARP is not None:
        x=P[:,0]/5000-1;y=P[:,1]/5000-1;P=P+np.stack([x**i*y**j for i in range(3) for j in range(3-i)],-1)@WARP
    lo,la=inv.transform(XMIN+P[:,0]*RES,YMAX-P[:,1]*RES);return tk(np.array(lo),np.array(la))
WARP=np.array(json.load(open('warp.json'))) if os.path.exists('warp.json') else None
def polys(m,x0,y0,up=2,eps=.5,mn=12):
    m=cv2.copyMakeBorder(m,6,6,6,6,cv2.BORDER_CONSTANT);g=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),None,fx=up,fy=up,interpolation=cv2.INTER_LINEAR),(0,0),up*.9)
    cs,h=cv2.findContours((g>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);R=[];t=lambda c:(c[:,0].astype(float)+.5)/up-.5-6+np.array([x0,y0])
    for i,c in enumerate(cs):
        if h[0][i][3]!=-1 or len(c)<4:continue
        ho=[];j=h[0][i][2]
        while j!=-1:
            if len(cs[j])>=4 and cv2.contourArea(cs[j])/up**2>60:ho.append(t(cs[j]))
            j=h[0][j][0]
        p=make_valid(Polygon(t(c),ho)).simplify(eps)
        if p.area>=mn:R.append(p)
    return unary_union(R)
def geom(L,k):
    ys,xs=np.nonzero(L==k);y0,x0=ys.min(),xs.min();g=polys((L[y0:ys.max()+1,x0:xs.max()+1]==k).astype(np.uint8),x0,y0);R=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon':R.append(make_valid(Polygon(px2ll(np.array(p.exterior.coords)),[px2ll(np.array(r.coords)) for r in p.interiors])))
    u=unary_union(R);return MultiPolygon([p for p in getattr(u,'geoms',[u]) if p.geom_type=='Polygon'])
ha=lambda g:transform(lambda x,y:fw.transform(x,y),g).area/1e4
# --- 一覧表（PDF 3ページ）。名称/所在地/存続期限（令和年、いずれも10月31日）
NO='北山ダム/佐賀市/12|天山/佐賀市・唐津市・多久市・小城市/15|金立/佐賀市/9|石井樋/佐賀市/11|森林公園/佐賀市/14|加唐島/唐津市/10|小川島/唐津市/10|松島/唐津市/10|馬渡島/唐津市/14|玄海/唐津市・玄海町/11|唐津/唐津市/13|高島/唐津市/9|鏡山/唐津市/11|樫原/唐津市/13|池原/唐津市/9|下千田溜池/唐津市/11|作礼山/唐津市/16|岸岳/唐津市/12|稗田/唐津市/15|八幡岳/唐津市/15|九千部山/鳥栖市/16|石谷山/鳥栖市・みやき町/12|朝日山/鳥栖市/14|鬼の鼻山/多久市/9|日南郷/伊万里市/12|黒髪山/伊万里市・有田町・武雄市/16|高野/武雄市/16|下宿/武雄市・嬉野市/11|鹿島/鹿島市/13|多良岳/鹿島市・太良町/16|八丁ダム/小城市/10|岡本/小城市/9|桜岡/小城市/10|唐泉山/嬉野市/12|岩屋川内/嬉野市/16|脊振山/神埼市・吉野ヶ里町/15|日の隈/神埼市/9|基山/基山町/8|古木場ダム/有田町/12|水堂/白石町/12|糸岐/太良町/14'.split('|')
NB='大和/佐賀市/9|岩田久保泉/佐賀市・神埼市/9|巨勢川調整池/佐賀市/8|佐賀/佐賀市/14|諸富/佐賀市/10|川副/佐賀市/10|波戸岬地区/唐津市/17|呼子/唐津市/12|七ツ釜地区/唐津市/17|神集島/唐津市/8|菅牟田/唐津市/8|満越地区/唐津市/17|唐津浜崎/唐津市/14|相知/唐津市/12|鳥栖基山/鳥栖市・基山町・みやき町/14|筑後川河川敷/鳥栖市・みやき町/12|多久/多久市/15|鬼の鼻山/多久市/9|福田地区/伊万里市/16|塩屋地区/伊万里市/16|伊万里団地/伊万里市/16|脇田地区/伊万里市/14|白野地区/伊万里市/14|伊万里/伊万里市/14|上古賀地区/伊万里市/14|高野地区/武雄市/17|武雄/武雄市/17|保養村/武雄市/15|鹿島/鹿島市/15|小城/小城市/10|牛津/小城市/10|嬉野/嬉野市/13|大野原/嬉野市/8|城原/神埼市/9|吉野ヶ里/神埼市・吉野ヶ里町/16|神埼/神埼市/9|三田川/吉野ヶ里町・上峰町/9|城戸・宮浦/基山町/8|鎮西山/上峰町/14|香田地区/みやき町/17|鳥栖・三養基/みやき町/11|藤ノ平ダム/玄海町/17|玄海/玄海町/9|有田/有田町/13|白石/白石町/11|福富干拓/白石町/14|佐志八幡地区/唐津市/16'.split('|')
NS={1:('北山ダム','佐賀市',12,70),2:('黒髪山','武雄市',16,56),3:('権現山','吉野ヶ里町',15,75),4:('竜門ダム','有田町',16,17),5:('多良岳','太良町',16,123),11:('東よか干潟（国指定）','佐賀市',16,218),12:('肥前鹿島干拓（国指定）','鹿島市',16,57)}
assert len(NO)==41 and len(NB)==47
WARN='非公式の地図です。佐賀県の鳥獣保護区等位置図（令和7年度版）から個人が作成しました。境界は目安で、100m前後（場所によりそれ以上）ずれることがあります。現地の標識と県の最新の位置図を優先してください。'
NOTE=WARN+'色の無い場所が狩猟可能とは限りません（住居集合地・公道・社寺境内・墓地・休猟区・自然公園の特別保護地区なども禁止）。迷うときは佐賀県生産者支援課 0952-25-7113 へ。'
NOW=8  # 作成時の年度（令和）。期限がこの年の10/31以前の区域は注意を付ける
def main(out):
    z=np.load('lab.npz');F=[];rep=[]
    def add(st,title,g,rule,yr,a,loc):
        h=ha(g);d=[rule,f'所在地：{loc}',f'存続期限：'+(f'令和{yr}年10月31日' if yr else '無期限')]
        if yr and yr<=NOW:d.append('※期限が過ぎています（更新・変更の有無を県に確認してください。確認できるまでは禁止として扱ってください）')
        d.append(f'面積：県の一覧表 {a:,}ha ／ この地図 約{max(round(h),1):,}ha')
        if abs(h/a-1)>.2:d.append('※一覧表の面積と差があります。原図の図示範囲のとおりに写していますが、境界付近は特に県の資料で確認してください')
        if '国指定' in title:d.append('※県の位置図の図示どおりです。告示の座標とは場所により100〜300mほど違うため、海側・堤防側とも余裕をみてください')
        d+=['',WARN];F.append((st,title,g,'\n'.join(d)));rep.append((title,a,round(h,1),round(h/a,2)))
    for k in range(1,42):n,l,y=NO[k-1].split('/');add('ho',f'【保護区{k}】{n}',geom(z['LO'],k),'鳥獣保護区：狩猟禁止',int(y),AO[k],l)
    for k,(n,l,y,a) in NS.items():add('sp',f'【特別保護地区{k if k<10 else "・国指定"+str(k-10)}】{n}',geom(z['LS'],k),'鳥獣保護区の特別保護地区：狩猟禁止',y,a,l)
    for k in range(1,48):
        n,l,y=NB[k-1].split('/');t={18:'銃器・くくりわな・はこおとし・囲いわな',34:'銃器・くくりわな'}.get(k,'銃器')
        add('ju',f'【{"銃・わな禁止" if k in(18,34) else "銃禁止"}{k}】{n}',geom(z['LB'],k),f'特定猟具使用禁止区域：{t}の使用禁止',int(y),AB[k],l)
    add('na','【鉛散弾禁止1】只江川河口',geom(z['LS'],21),'指定猟法禁止区域：鉛散弾の使用禁止',None,248,'白石町')
    C={'ho':('ff1414d2','661e5af0'),'sp':('ff0000a0','990000c8'),'ju':('ffa03214','66d25a32'),'na':('ffc88200','4dffbe00')}
    ring=lambda r:' '.join(f'{x:.5f},{y:.5f}' for x,y in r.coords);B=lambda t,r:f'<{t}><LinearRing><coordinates>{ring(r)}</coordinates></LinearRing></{t}>'
    pg=lambda p:'<Polygon>'+B('outerBoundaryIs',p.exterior)+''.join(B('innerBoundaryIs',i) for i in p.interiors)+'</Polygon>'
    def kml(tol):
        o=['<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>佐賀県 狩猟マップ（令和7年度版・非公式）</name><description>'+escape('赤=鳥獣保護区 / 濃赤=特別保護地区 / 青=特定猟具（主に銃器）使用禁止 / 水色=鉛散弾禁止。'+NOTE)+'</description>'];n=0
        for s,(a,b) in C.items():o.append(f'<Style id="{s}"><LineStyle><color>{a}</color><width>2</width></LineStyle><PolyStyle><color>{b}</color></PolyStyle></Style>')
        for st,t,g,d in F:
            if tol:g=g.simplify(tol)
            assert g.is_valid and not g.is_empty,t
            ps=list(getattr(g,'geoms',[g]));n+=sum(len(p.exterior.coords)+sum(len(i.coords) for i in p.interiors) for p in ps)
            o.append(f'<Placemark><name>{escape(t)}</name><description>{escape(d)}</description><styleUrl>#{st}</styleUrl>'+(pg(ps[0]) if len(ps)==1 else '<MultiGeometry>'+''.join(map(pg,ps))+'</MultiGeometry>')+'</Placemark>')
        return '\n'.join(o+['</Document></kml>']),n
    os.makedirs(out,exist_ok=True);s,n=kml(0);m,n2=kml(.00004)
    open(os.path.join(out,'佐賀県狩猟マップ_令和7年度版.kml'),'w',encoding='utf8').write(s);open(os.path.join(out,'佐賀県狩猟マップ_Googleマイマップ用.kml'),'w',encoding='utf8').write(m)
    with zipfile.ZipFile(os.path.join(out,'saga_hunting_map.kmz'),'w',zipfile.ZIP_DEFLATED) as zf:zf.writestr('doc.kml',s)
    json.dump([(st,t,mapping(g)) for st,t,g,_ in F],open('f.json','w'));print(len(F),'区域 頂点',n,'マイマップ用',n2)
    with open('area.csv','w',encoding='utf-8-sig') as f:f.write('区域,一覧表ha,地図ha,比\n'+'\n'.join(','.join(map(str,r)) for r in rep))
    print('±20%以内',sum(abs(r[3]-1)<=.2 for r in rep),'/',len(rep));print('外れ',[(r[0],r[1],r[2]) for r in rep if abs(r[3]-1)>.2])
if __name__=='__main__':main(sys.argv[1])
