// synthetic MVT: one tile gets 12 buildings clustered at center
global.window=global;
function vi(n){const a=[];while(n>127){a.push(n&127|128);n=Math.floor(n/128)}a.push(n);return a}
const key=(f,t)=>vi(f<<3|t);const ld=(f,b)=>[...key(f,2),...vi(b.length),...b];const zz=n=>(n<<1)^(n>>31);
function feat(x,y){const g=[...vi(1<<3|1),...vi(zz(x)),...vi(zz(y)),...vi(3<<3|2),...vi(zz(10)),...vi(0),...vi(0),...vi(zz(10)),...vi(zz(-10)),...vi(0),...vi(7<<3|1)];
 return [...key(3,0),...vi(3),...ld(4,g)]}
const fs_=[];for(let i=0;i<12;i++)fs_.push(...ld(2,feat(2000+(i%4)*30,2000+Math.floor(i/4)*30)));
const layer=[...ld(1,[...Buffer.from('building')]),...fs_,...key(5,0),...vi(4096)];
const pbf=new Uint8Array(ld(3,layer));let hit='https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/16/56482/26326.pbf';
global.fetch=async(u)=>{if(!hit)hit=u;return u===hit?{status:200,ok:true,arrayBuffer:async()=>pbf.buffer}:{status:404}};
global.document={createElement:()=>({click(){},remove(){}}),body:{appendChild(){}}};global.URL={createObjectURL:()=>'x'};global.Blob=class{};
const fs=require('fs');eval(fs.readFileSync(process.argv[2],'utf8'));
const iv=setInterval(()=>{if(S.phase==='done'){clearInterval(iv);console.log(hit,'buildings',S.n,'on cells',S.on,'≈ha',S.on*0.04);fs.writeFileSync('/tmp/jinka_test.txt',OUT)}},200);
