# 山手線 E235系 11両編成 3Dモデル

東京〜有楽町〜新橋を走る、ブラウザーで動く3Dビューアーと、それを作るプログラムです。

| フォルダ | 中身 |
|---|---|
| `web/` | ビューアー本体(`index.html`)。3Dデータと画像は `src/` のプログラムで作ったもの |
| `src/` | 車両・駅・店・街並みを作る Python(Blender の `bpy` を使用)と、まとめる `.mjs` |
| `data/` | 沿線の地図データ(OpenStreetMap)。`route_base.json` は延伸前の路線データで、`src/route_join.py` の入力 |
| `tex/` `fonts/` | 模様・標識の画像と書体 |
| `tools/` | 描画確認・検査・梱包の道具。作業用フォルダの場所(`S=`)が書き込まれているので、別の環境では直して使う |
| `完成品/はじめに.txt` | 配布物に付ける説明書 |

## 動かす
`web/` を Web サーバーで開きます。例: `python3 -m http.server -d web 8000`

## 入れていないもの
完成品の HTML・ZIP・glb・blend・usdz・動画、描画した画像、途中の出力(`out/`)、参考写真。
写真は権利が撮影者にあるため入れていません(`yamanote_photos/` は一覧と作者の記録だけ)。

## 出典
地図: (c) OpenStreetMap contributors、ODbL。3D描画: three.js(MIT)。

## このプロジェクトについて

個人が趣味で作った非公式の作品です。JR東日本、JR東海、そのほかの鉄道会社とは関係ありません。会社名、路線名、ロゴは、それぞれの会社のものです。

`fonts/` の書体は SIL Open Font License 1.1 で配布されているものです。許諾文は同じフォルダーの `*-OFL.txt` にあります。three.js は MIT License(`web/three/LICENSE.txt`)、地図データは © OpenStreetMap contributors(ODbL)です。
