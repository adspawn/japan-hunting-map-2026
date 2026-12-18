import json,re
from xml.etree import ElementTree as ET
N={'k':'http://www.opengis.net/kml/2.2'};F=[]
c=lambda e:[[round(float(v),5) for v in t.split(',')][::-1] for t in e.text.split()]
for p in ET.parse('福岡県狩猟マップ_令和8年度_第2版.kml').getroot().iterfind('.//k:Placemark',N):
    F.append([p.find('k:styleUrl',N).text[1:],p.find('k:name',N).text,p.find('k:description',N).text,[[c(r) for r in q.iterfind('.//k:coordinates',N)] for q in p.iterfind('.//k:Polygon',N)]])
DZ=json.load(open('dense.json'));F.append(['jk','【銃猟禁止の目安】人家稠密（試作・篠栗〜若杉山のみ）','半径200m以内に建物が10棟以上ある範囲。国土地理院の地図データの建物から計算した試作です。倉庫・小屋も1棟に数えるため広めに出ます。わな猟は対象外。最終的な判断は現地の状況によります。',DZ[0]])
D=json.dumps(F,ensure_ascii=False,separators=(',',':'))
css=open('lf/package/dist/leaflet.css').read();js=open('lf/package/dist/leaflet.js').read().replace('//# sourceMappingURL=leaflet.js.map','')
css=re.sub(r'url\((images/[^)]*)\)','none',css)
H='''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>福岡県 狩猟マップ（人家稠密 試作）</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>__CSS__
html,body{margin:0;height:100%}body{display:flex;flex-direction:column;font:15px/1.5 "Hiragino Sans","Yu Gothic UI",Meiryo,sans-serif;color:#1c1c1c}
#st{padding:10px 14px;background:#262626;color:#fff;font-weight:600}#st small{display:block;font-weight:400;font-size:13px;color:#ddd}
#st.ng{background:#b3121d}#st.gun{background:#2346a8}#st.near{background:#f2b705;color:#1c1c1c}#st.near small{color:#1c1c1c}
#bar{display:flex;gap:8px;padding:8px 14px;background:#fff;border-bottom:1px solid #ccc}
button,input{font:inherit;min-height:44px;border-radius:6px;border:1px solid #888;padding:0 14px;background:#fff;color:#1c1c1c}input{flex:1;min-width:0;font-size:16px}
#gps{background:#1c1c1c;color:#fff;white-space:nowrap}#map{flex:1;min-height:0}.leaflet-control-layers{font-size:14px;line-height:1.9}
.sw{display:inline-block;width:14px;height:14px;margin:0 5px -2px 2px;border:2px solid}.leaflet-popup-content{white-space:pre-line;font-size:14px}</style></head><body>
<div id="st" role="status">「現在地」を押すと、禁止区域の中かどうかを表示します<small>境界は概略です。現地の標識を優先してください。</small></div>
<div id="bar"><button id="gps">現在地</button><input id="q" list="zl" placeholder="区域名で探す（例：英彦山）" aria-label="区域名で探す"><datalist id="zl"></datalist></div><div id="map"></div>
<script>__JS__</script><script>const F=__D__;
const K={ho:['鳥獣保護区','#d21414','#f05a1e',.4],sp:['特別保護地区','#8c0000','#c80000',.45],ju:['銃器使用禁止','#1432a0','#325ad2',.4],na:['鉛散弾禁止','#0082c8','#00beff',.3],ko:['国定公園特別保護地区','#b40096','#f032c8',.3],jk:['銃猟禁止の目安（人家稠密・試作）','#e07000','#ffa500',.35]};
const gsi=(id,e,z)=>L.tileLayer(`https://cyberjapandata.gsi.go.jp/xyz/${id}/{z}/{x}/{y}.${e}`,{maxNativeZoom:z,maxZoom:19,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html">国土地理院</a>'});
const std=gsi('std','png',18),map=L.map('map',{layers:[std],preferCanvas:true});
const G={},B=[];for(const k in K)G[k]=L.layerGroup().addTo(map);
for(const [k,n,d,p] of F){const s=K[k],l=L.polygon(p,{color:s[1],weight:2,fillColor:s[2],fillOpacity:s[3]}).bindPopup(()=>{const e=document.createElement('div'),b=document.createElement('b');b.textContent=n;e.append(b,'\\n'+d);return e});G[k].addLayer(l);B.push({k,n,p,l});zl.append(new Option(n,n))}
const ov={};for(const k in K)ov[`<span class="sw" style="background:${K[k][2]}66;border-color:${K[k][1]}"></span>${K[k][0]}`]=G[k];
L.control.layers({'地理院地図（標準）':std,'地理院地図（淡色）':gsi('pale','png',18),'航空写真（撮影時期は場所で異なります）':gsi('seamlessphoto','jpg',18)},ov,{collapsed:innerWidth<700}).addTo(map);L.control.scale({imperial:false}).addTo(map);
const all=L.latLngBounds([[33,130],[33.98,131.2]]);map.fitBounds([[33.595,130.52],[33.635,130.58]]);L.rectangle([[33.595,130.52],[33.635,130.58]],{color:'#444',weight:1,dashArray:'6 6',fill:false,interactive:false}).addTo(map);
q.onchange=()=>{const v=q.value.trim(),z=v&&(B.find(b=>b.n===v)||B.find(b=>b.n.includes(v)));if(z){if(!map.hasLayer(G[z.k]))G[z.k].addTo(map);map.fitBounds(z.l.getBounds(),{maxZoom:15});z.l.openPopup()}};
const inR=(y,x,r)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const[a,b]=r[i],[e,f]=r[j];if((a>y)!==(e>y)&&x<(f-b)*(y-a)/(e-a)+b)c=!c}return c};
const inP=(y,x,p)=>p.some(r=>inR(y,x,r[0])&&!r.slice(1).some(h=>inR(y,x,h)));
const dist=(y,x,p)=>{const ky=110900,kx=111320*Math.cos(y*Math.PI/180);let m=1e12;for(const q of p)for(const r of q)for(let i=1;i<r.length;i++){const ax=(r[i-1][1]-x)*kx,ay=(r[i-1][0]-y)*ky,dx=(r[i][1]-x)*kx-ax,dy=(r[i][0]-y)*ky-ay,t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,(ax+t*dx)**2+(ay+t*dy)**2)}return Math.sqrt(m)};
const say=(c,a,b)=>{st.className=c;st.textContent=a;const s=document.createElement('small');s.textContent=b;st.append(s)};
let w=null,me=null,ac=null,first;
function pos(g){const{latitude:y,longitude:x,accuracy:a}=g.coords,p=[y,x];
if(!me){ac=L.circle(p,{radius:a,color:'#0a7',weight:1,fillOpacity:.12,interactive:false}).addTo(map);me=L.circleMarker(p,{radius:8,color:'#fff',weight:3,fillColor:'#0a7',fillOpacity:1,interactive:false}).addTo(map)}
me.setLatLng(p);ac.setLatLng(p).setRadius(a);me.bringToFront();if(first){map.setView(p,15);first=false}
const inn=B.filter(b=>inP(y,x,b.p)),e=`GPS誤差 約${Math.round(a)}m。境界は概略です。現地の標識を優先してください。`,ban=inn.find(b=>'ho sp ko'.includes(b.k));
if(ban)return say('ng','狩猟禁止区域の中：'+inn.map(b=>b.n).join('、'),e);if(inn.length)return say('gun',(inn.some(b=>b.k==='ju')?'銃器使用禁止区域の中：':inn.some(b=>b.k==='jk')?'人家稠密の目安（銃猟禁止）の中：':'鉛散弾禁止区域の中：')+inn.map(b=>b.n).join('、'),e);
if(!all.pad(.5).contains(p))return say('','福岡県の外にいるため判定できません',e);
const c=B.map(b=>[dist(y,x,b.p),b]).sort((m,n)=>m[0]-n[0])[0],t=c[0]<1000?`約${Math.round(c[0]/10)*10}m`:`約${(c[0]/1000).toFixed(1)}km`;
if(a>1000)return say('near','位置の誤差が大きいため判定できません',e);if(c[0]<a+100)return say('near',`境界付近です：${c[1].n}まで${t}`,e);say('',`地図上の区域の外。最寄りは${c[1].n}まで${t}`,'狩猟できるとは限りません（公道・社寺境内・墓地・住宅密集地などは地図にありません）。'+e)}
gps.onclick=()=>{if(w!==null){navigator.geolocation.clearWatch(w);w=null;gps.textContent='現在地';me&&me.remove();ac&&ac.remove();me=ac=null;return say('','現在地の表示を止めました','もう一度押すと再開します。')}
if(!navigator.geolocation)return say('near','このブラウザでは現在地を使えません','');first=true;gps.textContent='停止';say('','現在地を取得中です','位置情報の許可を求められたら「許可」を選んでください。');
w=navigator.geolocation.watchPosition(pos,e=>{if(e.code===1){navigator.geolocation.clearWatch(w);w=null;gps.textContent='現在地'}say('near',e.code===1?'位置情報が許可されていません':'現在地を取得できません',e.code===1?'ブラウザとパソコンの位置情報の設定を確認してください。':'電波の届く場所でしばらく待つか、設定を確認してください。')},{enableHighAccuracy:true,maximumAge:5000,timeout:30000})};
</script></body></html>'''
open('福岡県狩猟マップ_人家稠密テスト.html','w').write(H.replace('__CSS__',css).replace('__JS__',js).replace('__D__',D))
