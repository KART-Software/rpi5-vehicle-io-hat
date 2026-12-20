# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT (CAN ×2、GNSS、ADC、スイッチ入力 19 本、12 V → 5 V 電源)。回路図も基板もスクリプトで生成する。今の状態とこれからの段階は `pcb/v1/README.md`。

一般的な PCB の知識と手順は個人用 skill `pcb-design` (`~/.claude/skills/pcb-design/`) にある。このファイルはこのリポジトリ固有の決まり。

## 構成

基板に関わる物は全部 `pcb/` の下 (DEBIX 版 `~/Projects/my/debix-hat` と同じ並び)。

- `pcb/v1/`: 今の設計。`blocks/`、`floorplan.py`、`trunks.py`、`spec_table.py` (仕様から書いた接続表)、`fab/parts.csv`、`board/` (生成した回路図と基板)、`README.md` (設計の記録)。
- `pcb/tools/` (道具。場所の決まりは `paths.py`)、`pcb/lib/`、`pcb/docs/`、`pcb/mech/`。生成物は `out/v1/`。
- 新しい版を作るときは `pcb/v2/` を足し、道具には環境変数 `HAT_DESIGN=v2` で渡す。
- 2026-12-21 に最上位からこの並びへ移した (前の状態は git のタグ `before-reorg-2026-12-21`)。

## 出どころ

- DEBIX Infinity 版は `~/Projects/my/debix-hat` (今の設計は `pcb/v1/`。2026-12-21 まで `v2/` と呼んでいた)。このリポジトリは、それを `ed7b18f` (2026-11-23) から写して始めた。道具の一部は今も同じファイル (`pcb/v1/README.md` の「並べ替え」)。両方に関わる変更では、もう一方をどうするかを報告に書く。
- 要件の出どころ (ほかのリポジトリ) は `pcb/docs/spec.md` の 7 章。
- ブロックの行の書き方と、DEBIX 版で分かったことは `pcb/docs/debix-v2-notes.md`。

## 生成と確認

```sh
python3 pcb/tools/build_sch.py [--pdf]     # 回路図。ERC 0、照合 0 が合格
python3 pcb/tools/build_pcb.py             # 白紙から基板 (位置の決まった部品 → ブロック → 幹線 → 仕上げ)
python3 pcb/tools/check.py                 # DRC エラー 0、食い違い 0、未接続 0 が合格
python3 pcb/tools/heights.py
python3 pcb/tools/dfm_drc.py pcb/v1/board/rpi5-vehicle-io-hat.kicad_pcb
python3 pcb/tools/fab.py                   # 製造と実装に出すデータ (out/v1/fab/)。部品表と配置ファイルの点検つき
```

- 基板は毎回白紙から作る。2 回流して同じファイルになることを確かめる。
- 変更の前後は `pcb/tools/board_metrics.py` の数字と `pcb/tools/render.py` の図で比べる。
- ブロックを変えたら `build_pcb.py --block <名前>` で、そのブロックだけの DRC と未接続を見る。

## 決まり

- `pcb/lib/*.kicad_sym` は手で編集しない。`pcb/tools/gen_symbols.py` の `PARTS` を直して再生成する。
- 配置はブロックの `PLACE`、配線は `ROUTES` と `pcb/v1/trunks.py` が正。基板ファイルを手で直さない。
- 配線は経由点を決めて表に書く。自動配線に任せるのは、表で引けなかった残りだけ。
- 回路を変えたら、`pcb/v1/spec_table.py` (接続表) も仕様書とデータシートから書き足す。`blocks/` の表を写さない (別々に書くから照合になる)。
- 回路図は IC のまわりを線で結び、ラベルは離れた所とシートをまたぐ信号だけ。
- 座標は基板座標 (部品面から見て左下が原点、mm)。KiCad 上の座標とは `x_kicad = x + 100`、`y_kicad = 106 − y`。
- ビアは 0.5 / 0.25 mm、間隔 0.15 mm、信号 0.15 mm。同じネットのパッドとも 0.1 mm 空ける。信号のビアの 1 mm 以内に GND のビア。
- シルクの説明の文字と、場所を決めて置く部品の名前は `pcb/v1/floorplan.py` の `SILK`。ジャンパとテストパッドは値 (役目の名前) がシルクに出るので、回路図の値を役目の名前にする。
- 発注型番と LCSC の番号は `pcb/v1/fab/parts.csv` (値とフットプリントで引く)。部品を足したら行を足す。
- ヘッダまわりの線 (`pcb/v1/trunks.py` の `_header()`) を引き直すときは `pcb/tools/header_search/` (使い方は `plan.py` の先頭)。
- 図の強調は層の色のまま、実際の線幅 +0.1 mm 以下。太い印で下や脇の線を隠さない。
- 部品・仕様を変えたら `pcb/docs/spec.md` (決めた理由も) と `pcb/docs/parts.md` を直す。日付を書く。
- 段階ごとに図と数字を見せて確認してから次へ進む。

## コミット

- 区切りのいい所でコミットしてよい。push は聞いてから。
