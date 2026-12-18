# 人家稠密レイヤー（九州6県）

半径200m以内に建物10棟以上ある範囲を「銃猟禁止の目安（人家稠密）」として塗るためのツール一式。
福岡県で使った `scripts/fukuoka/run.js`・`dense_all.py`・`dense_out.py` を県共通にしたもの。

## 県ごとの規模

| 県 | ファイル | z16タイル | 格子ブロック | 目安時間（福岡実績から） |
|---|---|---|---|---|
| 佐賀 | run/run_saga.js | 10,654 | 1 | 約2分 |
| 長崎 | run/run_nagasaki.js | 22,222 | 4（対馬・本土・五島・男女群島） | 約4分 |
| 熊本 | run/run_kumamoto.js | 30,526 | 1 | 約5分 |
| 大分 | run/run_oita.js | 26,317 | 1 | 約4.5分 |
| 宮崎 | run/run_miyazaki.js | 30,723 | 1 | 約5分 |
| 鹿児島 | run/run_kagoshima.js | 39,526 | 11（本土・甑・種子屋久・トカラ・奄美など） | 約7分 |

（福岡：21,240タイル・約3.5分＋格子計算25秒）

## 状況（2026-12-18）

- 佐賀：完成。`output/佐賀/` に KMZ/KML。稠密範囲は県内約8.9万ha（県の約36%）、10,654タイル・約55.6万棟・取得失敗0。
- 長崎・熊本・大分・宮崎・鹿児島：未計算（ユーザーの指示により、まず福岡・佐賀まで）。
- 再開する前に：`data/boundary/` の県境は簡略化1%版で、海岸や小島が抜けることがある（佐賀では約94ha・66タイル）。国土数値情報 N03 の原寸から作った詳細版を `data/boundary/detail/` に同じファイル名で置き、`gen.py` を流し直す。佐賀は対応済み。

## 手順A（おすすめ：パソコンの Node.js で直接実行）

```
node scripts/jinka/node_run.js scripts/jinka/run/run_saga.js <出力フォルダ>
```

ブラウザも保存ダイアログも不要。計算は `engine.js` そのもので、佐賀ではブラウザ版の結果とバイト単位で一致した。取得に失敗したタイルが残るとファイルを書かずに終了コード1。

## 手順B（パソコンのClaudeブラウザ）

1. ブラウザで `https://cyberjapandata.gsi.go.jp/` を開く（同じサイト上でないと fetch できない）。
2. `run/run_<県>.js` の中身をそのまま JavaScript として実行する。`'started <県>'` が返る。
3. 進捗は `S` を見る：`S.done/S.total`（取得）、`S.phase`（fetch→grid→done）、`S.block`・`S.row/S.ny`（格子計算）。
4. `S.phase==='done'` で `jinka_<県>.txt` が自動で「ダウンロード」に保存される。保存されていなければ `saveOut()` を実行。
5. `S.fail` が 0 でなければ `S.failed` に失敗タイルが入っている（数件なら結果への影響は小さい）。
6. 1県ずつ流す。別の県はページを再読み込みしてから。

## 後処理

shapely 2.0系と numpy 2.2 の組み合わせでは動かないため、仮想環境に `shapely>=2.1 numpy opencv-python-headless` を入れて使う。

```
python scripts/jinka/dense_all.py jinka_saga.txt data/boundary/N03-21_41_210101.json saga
python scripts/jinka/dense_out.py saga 佐賀県
```

出力：`send/saga_jinka_mitsu.kmz`（Organic Maps用）、`send/佐賀県_人家稠密の目安_Googleマイマップ用.kml`、`saga_dense.json`（ブラウザ版HTML用）。

## 作り直し・確認

- `python scripts/jinka/gen.py` で `tiles/` と `run/` を再生成（県境は `data/boundary/`、smartnews-smri/japan-topography の N03-21 簡素化1%版）。
- タイルの選び方は「県境を0.004度（約400m）広げた範囲に掛かるタイル全部」。福岡で同じ計算をすると `scripts/fukuoka/tiles.txt` の21,240タイルと完全一致する。
- `node scripts/jinka/test/synthetic.js scripts/jinka/run/run_saga.js`：建物12棟の偽タイルで計算を通すテスト（約12.7haが塗られれば正常）。

## 福岡版からの変更点

- 県ごとの設定を `window.CFG={name,TL,B}` にまとめ、エンジンは `engine.js` 共通。
- 格子の範囲（福岡は固定値）を県ごとに自動設定。経度方向の格子幅もブロックの中央緯度で計算。
- 離島の多い県は格子をブロックに分割（結果ファイルにブロックごとの見出し行が入る。`dense_all.py` が対応）。
- 完了時に自動保存、失敗タイルの一覧を `S.failed` に記録。
