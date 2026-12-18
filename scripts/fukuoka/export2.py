import cv2,numpy as np,json,tkyg
import scipy.ndimage as nd
MOS=cv2.imread('mos.png').astype(np.float32)
from pyproj import Transformer
from shapely.geometry import Polygon,MultiPolygon,shape,mapping
from shapely.ops import unary_union
from shapely.validation import make_valid
from shapely import affinity
from xml.sax.saxutils import escape
RES=9.525;XMIN,YMAX=-95500,128500
inv=Transformer.from_crs(6670,6668,always_xy=True);tk=Transformer.from_crs(4301,6668,always_xy=True);fw=Transformer.from_crs(6668,6670,always_xy=True)
def px2ll(P):
    lo,la=inv.transform(XMIN+(P[:,0]+.0)*RES,YMAX-(P[:,1]+.0)*RES); return np.c_[tkyg.tk(np.array(lo),np.array(la))]   # grid printed in Tokyo datum -> JGD2011(≒WGS84)
T=np.arange(-5,2.01,.25);STAT={}
def ink(P,kind):
    x=P[...,0].ravel();y=P[...,1].ravel();c=[nd.map_coordinates(MOS[...,k],[y,x],order=1,mode='nearest').reshape(P.shape[:-1]) for k in range(3)]
    return (255-c[1])+.0*c[0] if kind=='O' else 255-c[2]     # red line: green dark / blue line: red dark
def snap(ring,kind):
    # resample the ring, find printed line centre along each normal, smooth shifts along the ring, move inward
    r=np.array(ring)[:-1];d=np.roll(r,-1,0)-r;L=np.hypot(*d.T);tot=L.sum();n=max(int(tot/1.0),12)
    cum=np.r_[0,np.cumsum(L)];s=np.arange(n)*tot/n;q=np.c_[np.interp(s,cum,np.r_[r[:,0],r[0,0]]),np.interp(s,cum,np.r_[r[:,1],r[0,1]])]
    g=lambda a,w:nd.gaussian_filter1d(a,w,axis=0,mode='wrap')
    t=g(np.roll(q,-1,0)-np.roll(q,1,0),2.);t/=np.hypot(*t.T)[:,None]+1e-9
    sg=np.sign((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum());nr=sg*np.c_[t[:,1],-t[:,0]]
    v=ink(q[:,None]+T[None,:,None]*nr[:,None],kind);v=g(v,1.5)
    base=np.minimum(np.median(v[:,:6],1),300);pk=v.max(1)-np.maximum(v[:,0],v[:,-1]);w=np.clip(v-np.maximum(v[:,0],v[:,-1])[:,None]-.5*pk[:,None],0,None)
    off=(w*T).sum(1)/(w.sum(1)+1e-6);ok=(pk>25)&(off>-3.6)&(off<.8)
    med=np.median(off[ok]) if ok.sum()>20 else (-1.6 if kind=='O' else -1.1)
    off=np.where(ok,off,med);off=nd.median_filter(off,9,mode='wrap');off=g(off,1.5);STAT.setdefault(kind,[]).append((ok.mean(),off.mean(),n))
    out=q+off[:,None]*nr
    return out
def snapg(G,kind):
    R=[]
    for p in (G.geoms if hasattr(G,'geoms') else [G]):
        if p.geom_type!='Polygon':continue
        if p.area<150: R.append(p);continue
        z_=make_valid(Polygon(snap(p.exterior.coords,kind),[i.coords for i in p.interiors if Polygon(i).area>60]))
        z_=unary_union([a for a in (z_.geoms if hasattr(z_,'geoms') else [z_]) if a.geom_type=='Polygon' and a.area>20]).simplify(.2);R.append(z_)
    return unary_union(R)
def polys(m,off=(0,0),up=3,eps=.45,mn=12):
    m=cv2.copyMakeBorder(m,4,4,4,4,cv2.BORDER_CONSTANT)
    g=cv2.resize(m.astype(np.float32),None,fx=up,fy=up,interpolation=cv2.INTER_LINEAR);g=cv2.GaussianBlur(g,(0,0),up*.5)
    cs,h=cv2.findContours((g>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);R=[]
    f=lambda c:(c[:,0].astype(float)+.5)/up-.5-4+np.array(off)
    if h is None:return MultiPolygon()
    for i,c in enumerate(cs):
        if h[0][i][3]!=-1 or len(c)<4: continue
        ho=[];j=h[0][i][2]
        while j!=-1:
            if len(cs[j])>=4 and cv2.contourArea(cs[j])/up**2>60: ho.append(f(cs[j]))
            j=h[0][j][0]
        p=make_valid(Polygon(f(c),ho)).simplify(eps)
        if p.area>=mn:R.append(p)
    return unary_union(R)
def ll(g,fn):
    out=[]
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type!='Polygon':continue
        q=Polygon(fn(np.array(p.exterior.coords)),[fn(np.array(r.coords)) for r in p.interiors]);out.append(q if q.is_valid else q.buffer(0))
    u=unary_union(out);return u if u.geom_type=='MultiPolygon' else MultiPolygon([u])
z=np.load('lab.npz');LO,LB,Sp=z['LO'],z['LB'],z['Sp']
def lab(L,k,kind):
    ys,xs=np.nonzero(L==k)
    if len(ys)==0:return None
    y0,x0=ys.min(),xs.min();return ll(snapg(polys((L[y0:ys.max()+1,x0:xs.max()+1]==k).astype(np.uint8),(x0,y0),eps=.2),kind),px2ll)
GO={k:lab(LO,k,'O') for k in range(1,47)};GB={k:lab(LB,k,'B') for k in range(1,101)}
SPc={}
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
Z=np.load('cls2.npz');org=Z['arr_0'];red=Z['arr_2'];V=[];MO=cv2.imread('mos.png')
for k in (26,31,32):
    ys,xs=np.nonzero(LO==k);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;zm=(LO[y0:y1,x0:x1]==k).astype(np.uint8)
    m_=MO[y0:y1,x0:x1].astype(np.int16)
    solid=cv2.morphologyEx(cv2.morphologyEx(org[y0:y1,x0:x1],cv2.MORPH_CLOSE,E(1)),cv2.MORPH_OPEN,E(2))
    light=((m_.min(2)>175)&(zm>0)).astype(np.uint8)
    q=cv2.morphologyEx((light|red[y0:y1,x0:x1])&(1-solid)&zm,cv2.MORPH_CLOSE,E(3))&(1-solid);q=cv2.morphologyEx(q,cv2.MORPH_OPEN,E(4))
    n,l,st,_=cv2.connectedComponentsWithStats(q)
    for i in range(1,n):
        c=l==i;rd=(red[y0:y1,x0:x1][c]>0).mean();x,y,w,h,ar=st[i]
        if ar<250 or rd<.12 or (abs(w-h)<6 and 50<w<70): q[c]=0
    q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,E(3))&zm
    n,l,st,_=cv2.connectedComponentsWithStats(1-q,connectivity=4);kk=st[:,4]<700;kk[0]=False;q|=kk[l].astype(np.uint8)
    d=MO[y0:y1,x0:x1].copy();cv2.drawContours(d,cv2.findContours(q.copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0],-1,(255,0,255),3);V.append(cv2.resize(d,(700,700)))
    SPc[k]=ll(polys(q,(x0,y0),mn=150),px2ll)
cv2.imwrite('v.jpg',np.hstack(V))
# insets: frame corners carry JGD lat/lon
def inset(f,ox,oy,w,h,k,c,lon,lat,kind,reject):
    im=cv2.imread(f'full/{f}.jpg')[oy:oy+h,ox:ox+w].astype(np.int16);b,g,r=im[...,0],im[...,1],im[...,2]
    src=np.array(c)/k;dst=np.array([(lon[0],lat[0]),(lon[1],lat[0]),(lon[0],lat[1]),(lon[1],lat[1])])
    A=np.linalg.lstsq(np.c_[src,np.ones(4)],dst,rcond=None)[0];fn=lambda P:np.c_[P+.5,np.ones(len(P))]@A
    m=(((b-r>38)&(b-g>22)&(g<190))|((b-r>60)&(r<110)&(g<150)) if kind=='B' else ((r-g>60)&(r-b>50)&(r>140))).astype(np.uint8)
    orgm=((r-b>50)&(r-g>38)&(r>200)&(g>110)&(g<180)&(b<150)).astype(np.uint8)
    for x,y,rr in reject: cv2.circle(m,(int(x/k),int(y/k)),int(rr/k),0,-1)
    if kind=='B': m[:,:int(180/k)]=0;m[:int(255/k)]=0;m[int(640/k):]=0;m[int(560/k):,int(400/k):]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4);bg=s[1:,4].argmax()+1;m=(l!=bg).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(m);kk=s[:,4]>=12;kk[0]=False;m=kk[l].astype(np.uint8)
    if kind=='B':m=(l==1+s[1:,4].argmax()).astype(np.uint8)
    sp=cv2.morphologyEx(m&(1-cv2.morphologyEx(orgm,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))),cv2.MORPH_OPEN,np.ones((4,4),np.uint8))
    return ll(polys(m,mn=5),fn),ll(polys(sp,mn=100),fn)
D=lambda d,m,s=0:d+m/60+s/3600
GO[2],SPc[2]=inset('63070075-000',540,110,460,470,1000/460,[(142,70),(840,73),(138,915),(836,918)],(D(130,5,30),D(130,7,30)),(D(34,15,30),D(34,13,30)),'O',[(591,568,75)])
GB[21],_=inset('63070075-000',120,2580,400,310,2.5,[(177,118),(851,121),(174,686),(848,689)],(D(130,21,30),D(130,23,10)),(D(33,46,20),D(33,45,10)),'B',[(724,350,85)])
GO[24],_=inset('63070075-001',370,40,640,440,1.5625,[(127,44),(882,49),(123,652),(879,656)],(D(130,42),D(130,45)),(D(34,1,40),D(33,59,40)),'O',[(325,245,58)]);SPc[24]=GO[24]
GO[41],_=inset('63070075-003',140,130,420,400,1000/420,[(148,96),(922,101),(143,872),(917,877)],(D(129,58),D(130,0)),(D(33,42),D(33,40,20)),'O',[(518,275,82)]);SPc[41]=GO[41]
t=lambda o,k,P:Polygon([(o[0]+x/k,o[1]+y/k) for x,y in P])
LEAD={1:ll(t((1720,6740),700/520,[(65,385),(130,322),(240,303),(290,316),(400,314),(448,300),(549,222),(611,265),(568,392),(440,446),(430,494),(421,437),(240,465),(165,481)]),px2ll),
2:ll(t((10600,5810),1.75,[(190,178),(265,130),(412,320),(420,400),(472,520),(487,590),(470,614),(390,585),(330,560),(250,480),(205,400),(190,330),(162,242),(195,195)]),px2ll)}
a=[(8800+x/2.381,4550+y/2.381) for x,y in [(437,160),(440,200),(487,248),(492,212),(570,180),(610,208),(660,212),(707,255),(680,270),(677,340),(640,405),(560,430),(545,450),(553,530),(570,620),(543,660),(562,688),(625,655),(680,560),(712,490),(790,395),(848,370),(848,312),(905,350),(910,365),(960,375),(958,320),(935,270),(938,190),(885,95)]]
a+=[(9020+x/3.333,4490+y/3.333) for x,y in [(520,290),(540,190),(530,110),(480,95),(370,105),(310,155),(240,160),(100,230),(0,290)]]
PARK={1:ll(t((9050,7820),2.0833,[(290,125),(330,120),(390,140),(412,175),(415,208),(475,208),(520,230),(590,278),(610,290),(625,320),(650,430),(656,500),(655,550),(560,545),(480,558),(420,560),(370,530),(310,515),(225,510),(208,460),(208,370),(225,290),(255,235),(270,190)]),px2ll),2:ll(Polygon(a),px2ll)}
NO='和白干潟・多々良川河口/福岡市|沖ノ島（一部特別保護地区）/宗像市|石釜/福岡市早良区|地島/宗像市|玄界島/福岡市西区|行橋/行橋市・京都郡苅田町|柏の森/飯塚市|寺内/朝倉市|高良山/久留米市|姫島/糸島市|四王寺山/大野城市・太宰府市・糟屋郡宇美町|松ヶ江/北九州市門司区|遠賀/遠賀郡遠賀町・遠賀郡岡垣町|くつろぎの森グリーンピア八女/八女市|清水山/みやま市|古処山/朝倉市・嘉麻市|石峰山/北九州市若松区|八木山/飯塚市|和布刈/北九州市門司区|到津/北九州市小倉北区・戸畑区・八幡東区|花立/小郡市・朝倉郡筑前町|池ノ山/八女市|三塚山/大牟田市|白島（特別保護地区）/北九州市若松区|八屋/豊前市・築上郡吉富町|帆柱山（一部特別保護地区）/北九州市八幡東区・八幡西区|甘木山/大牟田市|部崎/北九州市門司区|三郡山/飯塚市|大法白馬山/嘉麻市|五ヶ山（95林班特別保護地区）/福岡市早良区・那珂川市|英彦山（一部特別保護地区）/田川郡添田町|足立山/北九州市小倉北区・小倉南区|夜須高原/朝倉郡筑前町|釈迦岳/八女市|川崎/田川郡川崎町|天拝山/筑紫野市・太宰府市|田川/田川市|須恵/糟屋郡須恵町|求菩提山/豊前市・築上郡築上町|烏帽子島（特別保護地区）/糸島市|若杉山/糟屋郡篠栗町|福岡市/福岡市・糟屋郡新宮町・糟屋郡久山町|日向神/八女市|上野/田川郡福智町|津屋崎干潟/福津市'.split('|')
NB='安宅/田川郡川崎町|有安/飯塚市|鴨生田池/直方市・宮若市|小野牟田池/直方市|城山/宗像市|塩屋・本城/北九州市若松区・八幡西区|楠橋/北九州市八幡西区|吉田・岩瀬/中間市・遠賀郡水巻町|五反田/福津市|田尻・太郎丸/福岡市西区|西牟田/久留米市|三沢/小郡市|苅田/京都郡苅田町|門司北部/北九州市門司区|平尾台/北九州市小倉南区・京都郡苅田町|青葉台/北九州市若松区|響灘緑地/北九州市若松区|松ヶ江/北九州市門司区|久留米/久留米市|福智町神崎/田川郡福智町|相島/糟屋郡新宮町|芥屋/糸島市|若松/北九州市若松区|合所ダム/うきは市|湯川山/遠賀郡岡垣町|本庄池/京都郡みやこ町|花鶴川河口/古賀市|永満寺地区/直方市|上陽/八女市|東徳永/行橋市|いこいの森/京都郡みやこ町|塚田溜池周辺/遠賀郡岡垣町|筑後川河川敷/久留米市|島津丸山古墳/遠賀郡遠賀町|彦山川・中元寺川・泌川/田川市・田川郡糸田町・田川郡福智町|筵内浦田/古賀市|猪野ダム/糟屋郡久山町|久山西部/糟屋郡久山町|草場/糟屋郡久山町|宮司・在自/福津市|犬鳴ダム/宮若市|飯之倉地区/宮若市|葛川/京都郡苅田町|田形/八女市|御清水ヶ池/行橋市|力丸ダム/宮若市|別府浦池/福岡市東区・糟屋郡久山町|宗像市江口地区/宗像市|松延池/朝倉郡筑前町|陣屋ダム/田川郡添田町|篠栗/糟屋郡篠栗町|野田原台地/田川郡添田町|油木ダム/田川郡添田町|山神ダム/筑紫野市|牛頸ダム/大野城市|瑞梅寺ダム/糸島市|西田原/田川郡川崎町|中島/中間市|吉田・多礼ダム・河東不燃物処理場/宗像市|新宮湊地区/糟屋郡新宮町|高橋/糟屋郡久山町|弓の師/築上郡築上町|乙隈/小郡市|宮若/宮若市|金武/福岡市西区|立花山/糟屋郡新宮町|久末ダム/福津市|行橋・勝山/行橋市・京都郡みやこ町|久留米東部/久留米市|久保白/飯塚市|仁保/飯塚市|築城飛行場/行橋市・築上郡築上町|岩石山/田川郡添田町|ふれあいの森/宗像市|筑紫/筑紫野市|福智町彦山川/田川郡福智町|田川市彦山川/田川市|長木・二塚/行橋市|矢留・南泉/行橋市・京都郡みやこ町|牟田池/宗像市・福津市|松隈・津和崎/糸島市|渡半島/福津市|金の原/田川郡添田町|室見川流域/福岡市西区・早良区|太宰府南部/太宰府市・筑紫野市|雨水/福岡市東区・糟屋郡粕屋町|岡垣東部/遠賀郡岡垣町|香月/北九州市八幡西区|背振少年自然の家/福岡市早良区|新原東/古賀市|金田ふれあいスポーツ公園/田川郡福智町|求菩提山/豊前市・築上郡築上町|九州大学元岡キャンパス/福岡市西区・糸島市|駕与丁/糟屋郡粕屋町|多々良川北部/福岡市東区|小倉南/北九州市小倉南区・門司区|天神山/行橋市|頴田神籠石/飯塚市|殿川ダム/京都郡苅田町|山口ダム/京都郡苅田町'.split('|')
AO=[291,94,1297,170,125,1255,165,176,1186,105,1785,680,838,272,190,2530,1850,840,330,205,430,223,585,60,825,3600,555,327,370,52,1450,3000,1903,267,1390,509,965,1048,733,1123,1,2160,26417,520,339,63]
AB=[250,332,94,87,190,235,31,61,24,196,350,810,3344,2200,766,166,151,250,1200,56,125,144,1703,60,268,102,15,23,138,90,90,18,300,59,138,103,31,46,16,262,74,4,43,233,10,100,58,37,28,12,107,184,116,45,45,12,186,30,132,42,25,77,36,553,71,210,310,256,724,360,50,504,123,200,595,81,45,124,212,14,70,308,420,2216,242,104,600,21,19,65,220,243,316,220,310,2360,88,43,27,10]
assert len(NO)==46==len(AO) and len(NB)==100==len(AB),(len(NO),len(NB),len(AB))
def yr(k,t):
    for lim,y in t:
        if k<=lim:return y
lo=lambda k:'令和25年10月31日' if k<3 else f'令和{yr(k,[(6,9),(14,10),(18,11),(22,12),(25,13),(30,14),(34,15),(38,16),(41,17),(46,18)])}年11月14日'
lb=lambda k:f'令和{yr(k,[(10,9),(18,10),(32,11),(43,12),(49,13),(65,14),(69,15),(81,16),(93,17),(100,18)])}年11月14日'
F=[]
def add(st,title,g,rule,lim=None,ha=None,loc=None):
    d=rule+''.join(f'\n{a}：{b}' for a,b in (('存続期限',lim),('面積（県の一覧表）',ha and f'約{ha:,}ha'),('所在地',loc)) if b)+'\n出典：令和8年度福岡県鳥獣保護区等位置図（境界は概略。現地標識を優先）'
    F.append((st,title,g,d))
for k in range(1,47):
    n,l=NO[k-1].split('/');add('ho',f'【保護区{k}】{n}',GO[k],'鳥獣保護区：狩猟禁止',lo(k),AO[k-1],l)
for k,g in SPc.items():
    n=NO[k-1].split('（')[0];add('sp',f'【特別保護地区】{n}（保護区{k}内）',g,'鳥獣保護区の特別保護地区：狩猟禁止')
for k in range(1,101):
    n,l=NB[k-1].split('/');add('ju',f'【銃禁止{k}】{n}',GB[k],'特定猟具（銃器）使用禁止区域：銃器の使用禁止',lb(k),AB[k-1],l)
add('na','【鉛散弾禁止1】泉川河口',LEAD[1],'指定猟法（鉛散弾）禁止区域','定めない',385,'糸島市');add('na','【鉛散弾禁止2】椎田',LEAD[2],'指定猟法（鉛散弾）禁止区域','定めない',260,'築上郡築上町')
add('ko','【国定公園特別保護地区1】耶馬日田英彦山国定公園',PARK[1],'国定公園特別保護地区：狩猟禁止','定めない',322,'田川郡添田町');add('ko','【国定公園特別保護地区2】北九州国定公園',PARK[2],'国定公園特別保護地区：狩猟禁止','定めない',320,'北九州市小倉南区')
C={'ho':('ff1414d2','661e5af0'),'sp':('ff0000a0','990000c8'),'ju':('ffa03214','66d25a32'),'na':('ffc88200','4dffbe00'),'ko':('ff9600c8','4dc832f0')}
ring=lambda r:' '.join(f'{x:.5f},{y:.5f}' for x,y in r.coords)
def pg(p):return '<Polygon><outerBoundaryIs><LinearRing><coordinates>'+ring(p.exterior)+'</coordinates></LinearRing></outerBoundaryIs>'+''.join('<innerBoundaryIs><LinearRing><coordinates>'+ring(i)+'</coordinates></LinearRing></innerBoundaryIs>' for i in p.interiors)+'</Polygon>'
o=['<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>福岡県 狩猟マップ（令和8年度）</name><description>赤=鳥獣保護区 / 濃赤=特別保護地区 / 青=銃器使用禁止 / 水色=鉛散弾禁止 / 紫=国定公園特別保護地区。塗りの無い場所が狩猟可能とは限りません。</description>']
for s,(a,b) in C.items():o.append(f'<Style id="{s}"><LineStyle><color>{a}</color><width>2</width></LineStyle><PolyStyle><color>{b}</color></PolyStyle></Style>')
for st,n,g,d in F:
    ps=list(g.geoms);assert ps and g.is_valid,n;G=pg(ps[0]) if len(ps)==1 else '<MultiGeometry>'+''.join(map(pg,ps))+'</MultiGeometry>'
    o.append(f'<Placemark><name>{escape(n)}</name><description>{escape(d)}</description><styleUrl>#{st}</styleUrl>{G}</Placemark>')
o.append('</Document></kml>');open('福岡県狩猟マップ_令和8年度.kml','w').write('\n'.join(o))
json.dump([(st,n,mapping(g)) for st,n,g,d in F],open('f.json','w'))
from shapely.ops import transform
ar=lambda g:transform(lambda x,y:fw.transform(x,y),g).area/1e4
print(len(F),'features');print({n:round(ar(g),1) for st,n,g,d in F if st in('sp','na','ko') or '島' in n})

print([(n,[round(c,4) for c in g.centroid.coords[0]]) for st,n,g,d in F if '相島' in n or '沖ノ島' in n or '白島' in n or '烏帽子' in n or '地島' in n])

for k,v in STAT.items(): v=np.array(v);print(k,'線を検出できた割合',round((v[:,0]*v[:,2]).sum()/v[:,2].sum(),3),'平均移動px',round((v[:,1]*v[:,2]).sum()/v[:,2].sum(),2))
print(' '.join(f'{n[1:n.index(chr(0x3011))]}:{ar(g):.0f}' for st,n,g,d in F))
