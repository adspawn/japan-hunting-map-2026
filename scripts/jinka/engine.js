// 人家稠密（半径200m内に建物10棟以上）計算エンジン。window.CFG={name,TL,B:[[L0,L1,A0,A1],...]} を先に定義して実行する。
// cyberjapandata.gsi.go.jp のページ上で実行。進捗は window.S、完了時に jinka_<name>.txt を「ダウンロード」へ保存。
window.S={name:CFG.name,done:0,fail:0,n:0,phase:'fetch',t0:Date.now()};
(function(){
function msg(u,s,e,cb){let p=s;const v=()=>{let r=0,sh=0,b;do{b=u[p++];r+=(b&0x7f)*2**sh;sh+=7}while(b&0x80);return r};while(p<e){const k=v(),f=k>>3,t=k&7;if(t===0)cb(f,t,v());else if(t===2){const l=v();cb(f,t,[p,p+l]);p+=l}else if(t===5){p+=4}else if(t===1){p+=8}else throw 'wt'}}
function packed(u,s,e){let p=s;const a=[];while(p<e){let r=0,sh=0,b;do{b=u[p++];r+=(b&0x7f)*2**sh;sh+=7}while(b&0x80);a.push(r)}return a}
const td=new TextDecoder(),z=16,N=2**z;
let cap=1<<20,LON=new Float64Array(cap),LAT=new Float64Array(cap);
function push(lo,la){if(S.n>=cap){cap*=2;const a=new Float64Array(cap),b=new Float64Array(cap);a.set(LON);b.set(LAT);LON=a;LAT=b}LON[S.n]=lo;LAT[S.n]=la;S.n++}
function tile(u,tx,ty){msg(u,0,u.length,(f,t,r)=>{if(f!==3)return;let name='',ext=4096,fs=[];msg(u,r[0],r[1],(f2,t2,r2)=>{if(f2===1)name=td.decode(u.subarray(r2[0],r2[1]));else if(f2===5)ext=r2;else if(f2===2)fs.push(r2)});
 if(name!=='building')return;
 for(const fr of fs){let g=null,ty2=0;msg(u,fr[0],fr[1],(f3,t3,r3)=>{if(f3===4)g=packed(u,r3[0],r3[1]);if(f3===3)ty2=r3});if(!g||ty2!==3)continue;
  let x=0,y=0,i=0,sx=0,sy=0,n=0;while(i<g.length){const c=g[i++],id=c&7,cnt=c>>3;if(id===1||id===2){for(let j=0;j<cnt;j++){const dx=g[i++],dy=g[i++];x+=(dx>>>1)^-(dx&1);y+=(dy>>>1)^-(dy&1);sx+=x;sy+=y;n++}}if(n&&id===7)break}
  if(!n)continue;const cx=sx/n,cy=sy/n;if(cx<0||cx>=ext||cy<0||cy>=ext)continue;
  const X=tx+cx/ext,Y=ty+cy/ext;push(X/N*360-180,Math.atan(Math.sinh(Math.PI*(1-2*Y/N)))*180/Math.PI)}})}
const jobs=[];for(const c of CFG.TL.split(';')){const[x,rs]=c.split(':');for(const r of rs.split(',')){const[a,b]=r.split('-').map(Number);for(let y=a;y<=b;y++)jobs.push([+x,y])}}
S.total=jobs.length;let k=0;const failed=[];
async function worker(){while(k<jobs.length){const[x,y]=jobs[k++];let ok=false;for(let a=0;a<4&&!ok;a++){try{const r=await fetch(`https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/16/${x}/${y}.pbf`);if(r.status===404){ok=true;break}if(!r.ok)throw r.status;tile(new Uint8Array(await r.arrayBuffer()),x,y);ok=true}catch(e){await new Promise(r=>setTimeout(r,1500*(a+1)))}}if(!ok){S.fail++;failed.push(x+'/'+y)}S.done++}}
async function grid(bb){const[L0,L1,A0,A1]=bb,R=200,dla=20/110900,dlo=20/(111320*Math.cos((A0+A1)/2*Math.PI/180));
 const nx=Math.ceil((L1-L0)/dlo),ny=Math.ceil((A1-A0)/dla);const C=new Uint16Array(nx*ny);
 for(let i=0;i<S.n;i++){const gx=Math.floor((LON[i]-L0)/dlo),gy=Math.floor((A1-LAT[i])/dla);if(gx>=0&&gx<nx&&gy>=0&&gy<ny&&C[gy*nx+gx]<65535)C[gy*nx+gx]++}
 const Pf=new Uint32Array((nx+1)*ny);for(let y=0;y<ny;y++){let s=0,o=y*(nx+1),c=y*nx;for(let x=0;x<nx;x++){s+=C[c+x];Pf[o+x+1]=s}}
 const rr=Math.ceil(R/20),out=[];let on=0;
 for(let y=0;y<ny;y++){const lat=A1-(y+.5)*dla,cl=111320*Math.cos(lat*Math.PI/180)*dlo;const W=[];for(let d=-rr;d<=rr;d++){const dyM=d*20;W.push(dyM*dyM<=R*R?Math.floor(Math.sqrt(R*R-dyM*dyM)/cl):-1)}
  const runs=[];let cur=0,run=0;
  for(let x=0;x<nx;x++){let s=0;for(let d=-rr;d<=rr;d++){const yy=y+d,w=W[d+rr];if(yy<0||yy>=ny||w<0)continue;const a=Math.max(0,x-w),b=Math.min(nx,x+w+1),o=yy*(nx+1);s+=Pf[o+b]-Pf[o+a];if(s>=10)break}
   const v=s>=10?1:0;on+=v;if(v===cur)run++;else{runs.push(run);run=1;cur=v}}
  runs.push(run);out.push(runs.join('.'));if(y%200===0){S.row=y;S.ny=ny;await new Promise(r=>setTimeout(r,0))}}
 S.on+=on;return `${L0},${A1},${dlo},${dla},${nx},${ny}\n`+out.join('\n')}
window.saveOut=function(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([OUT],{type:'text/plain'}));a.download=`jinka_${CFG.name}.txt`;document.body.appendChild(a);a.click();a.remove();return a.download};
(async()=>{await Promise.all(Array.from({length:8},worker));S.t1=Date.now();S.failed=failed.join(' ');S.phase='grid';S.on=0;const parts=[];
 for(let i=0;i<CFG.B.length;i++){S.block=`${i+1}/${CFG.B.length}`;parts.push(await grid(CFG.B[i]))}
 window.OUT=parts.join('\n');S.outlen=OUT.length;S.t2=Date.now();S.phase='done';S.saved=saveOut()})();
})();'started '+CFG.name
