// run/run_<県>.js をパソコンの Node.js（18以降）で直接実行し、jinka_<県>.txt を書き出す（ブラウザ・保存ダイアログ不要）。
// 使い方: node scripts/jinka/node_run.js scripts/jinka/run/run_nagasaki.js <出力フォルダ>
// 計算は engine.js そのもの。失敗タイルが残ったときは一覧を表示し、ファイルを書かずに終了コード1。
const fs=require('fs'),path=require('path');
const [src,out='.']=process.argv.slice(2);
global.window=global;
let saved=false;
global.document={createElement:()=>({click(){saved=true},remove(){}}),body:{appendChild(){}}};
URL.createObjectURL=()=>'';
process.on('unhandledRejection',e=>{console.error('error',e);process.exit(1)});
console.log((0,eval)(fs.readFileSync(src,'utf8')));
let tick=0;
const iv=setInterval(()=>{
  if(++tick%30===0)console.log(S.phase,S.done+'/'+S.total,'buildings',S.n,'fail',S.fail,S.block||'',S.row||'');
  if(S.phase!=='done'||!saved)return;
  clearInterval(iv);
  console.log('done',S.name,'tiles',S.done+'/'+S.total,'fail',S.fail,'buildings',S.n,'on',S.on,'fetch',Math.round((S.t1-S.t0)/1000)+'s','grid',Math.round((S.t2-S.t1)/1000)+'s');
  if(S.fail){console.error('failed tiles:',S.failed);process.exit(1)}
  fs.writeFileSync(path.join(out,`jinka_${S.name}.txt`),OUT);
},1000);
