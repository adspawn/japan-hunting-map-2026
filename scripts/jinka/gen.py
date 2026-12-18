"""県境（N03 GeoJSON）から z16 タイル一覧と、ブラウザで流す run_<name>.js を作る。
使い方: python scripts/jinka/gen.py   （リポジトリ直下で実行）
- タイル: 県境を約400m（0.004度）広げた範囲に掛かる z16 タイル全部（福岡の tiles.txt と完全一致を確認済み）
- 格子ブロック: 離島が遠い県（長崎・鹿児島）は、海ばかりの巨大格子を避けるため島ごとに分ける"""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from tiles import pref,tiles,enc
from blocks import blocks,mb
R=os.path.join(H,'..','..')
names={41:('saga','佐賀'),42:('nagasaki','長崎'),43:('kumamoto','熊本'),44:('oita','大分'),45:('miyazaki','宮崎'),46:('kagoshima','鹿児島')}
eng=open(os.path.join(H,'engine.js'),encoding='utf-8').read()
for c,(n,j) in names.items():
    U=pref(os.path.join(R,'data','boundary',f'N03-21_{c}_210101.json'));T=tiles(U,.004);tl=enc(T);k=sum(len(v) for v in T.values())
    B=blocks(U.buffer(.004),cap=95)
    open(os.path.join(H,'tiles',f'{n}.txt'),'w').write(tl)
    cfg=json.dumps({'name':n,'TL':tl,'B':[[b[0],b[2],b[1],b[3]] for b in B]},separators=(',',':'))
    open(os.path.join(H,'run',f'run_{n}.js'),'w',encoding='utf-8').write(f'// {j}県 人家稠密 z16 {k}タイル / 格子ブロック{len(B)}\nwindow.CFG={cfg};\n'+eng)
    print(j,n,k,'tiles',len(B),'blocks',round(sum(mb(b) for b in B)),'MB')
