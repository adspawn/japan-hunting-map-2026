global.window=global;global.fetch=async()=>({status:404});
let saved=null;global.document={createElement:()=>({click(){saved=this.download},remove(){}}),body:{appendChild(){}}};
global.URL={createObjectURL:()=>'x'};global.Blob=class{};
const fs=require('fs');const r=eval(fs.readFileSync(process.argv[2],'utf8'));console.log(r);
const iv=setInterval(()=>{if(S.phase==='done'){clearInterval(iv);console.log(S.total,S.fail,S.on,S.saved,S.outlen,(S.t2-S.t0)/1000+'s');fs.writeFileSync('/tmp/jinka_smoke.txt',OUT)}},200);
