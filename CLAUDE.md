# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT (CAN ×2、GNSS、ADC、スイッチ入力 19 本、12 V → 5 V 電源)。回路図も基板もスクリプトで生成する。今の状態とこれからの段階は `docs/design-hat-v1.md`。

一般的な PCB の知識と手順は個人用 skill `pcb-design` (`~/.claude/skills/pcb-design/`) にある。このファイルはこのリポジトリ固有の決まり。

## 構成

基板に関わる物は全部 `pcb/` の下。

- `pcb/hat-v1/`: 今の設計。`blocks/`、`floorplan.py` (割り付けと、設計の名前 `NAME`・`TITLE`)、`trunks.py`、`spec_table.py` (仕様から書いた接続表)、`fab/parts.csv`、`mech/` (Pi 5 の 3D データから取った座標)、`board/` (生成した回路図と基板)。
- `pcb/tools/` (道具。場所の決まりは `paths.py`)、`pcb/lib/` (`logo/` はシルクに入れるロゴの画像。置く位置は `floorplan.py` の `LOGOS`)。生成物は `out/hat-v1/`。
- `docs/`: `design-hat-v1.md` (設計の記録、道具の使い方、ブロックと配線の表の書き方)、`spec.md` (仕様と決めたことの理由)、`parts.md`、`pinmap-rpi5.md`、`mechanical.md`。
- `pcb/` の下は設計ごとのディレクトリ (`<基板>-v<番号>`)。新しい版は `pcb/hat-v2/`、ほかの基板はその名前で足す。道具には環境変数 `PCB_DESIGN=hat-v2` のように渡す (既定は `hat-v1`)。
- 2026-12-21 に最上位からこの並びへ移した (前の状態は git のタグ `before-reorg-2026-12-21`)。

## 出どころ

- 要件の出どころ (ほかのリポジトリ) は `docs/spec.md` の 7 章。

## 生成と確認

```sh
python3 pcb/tools/build_sch.py [--pdf]     # 回路図。ERC 0、照合 0 が合格
python3 pcb/tools/build_pcb.py             # 白紙から基板 (位置の決まった部品 → ブロック → 幹線 → 仕上げ)
python3 pcb/tools/check.py                 # DRC エラー 0、食い違い 0、未接続 0 が合格
python3 pcb/tools/heights.py
python3 pcb/tools/dfm_drc.py pcb/hat-v1/board/hat.kicad_pcb
python3 pcb/tools/fab.py                   # 製造と実装に出すデータ (out/hat-v1/fab/)。部品表と配置ファイルの点検つき
```

- 基板は毎回白紙から作る。2 回流して同じファイルになることを確かめる。
- 変更の前後は `pcb/tools/board_metrics.py` の数字と `pcb/tools/render.py` の図で比べる。
- ブロックを変えたら `build_pcb.py --block <名前>` で、そのブロックだけの DRC と未接続を見る。

## 決まり

- `pcb/lib/*.kicad_sym` は手で編集しない。`pcb/tools/gen_symbols.py` の `PARTS` を直して再生成する。
- 配置はブロックの `PLACE`、配線は `ROUTES` と `pcb/hat-v1/trunks.py` が正。基板ファイルを手で直さない。
- 配線は経由点を決めて表に書く。自動配線に任せるのは、表で引けなかった残りだけ。
- 回路を変えたら、`pcb/hat-v1/spec_table.py` (接続表) も仕様書とデータシートから書き足す。`blocks/` の表を写さない (別々に書くから照合になる)。
- 回路図は IC のまわりを線で結び、ラベルは離れた所とシートをまたぐ信号だけ。
- 座標は基板座標 (部品面から見て左下が原点、mm)。KiCad 上の座標とは `x_kicad = x + 100`、`y_kicad = 106 − y`。
- ビアは 0.5 / 0.25 mm、間隔 0.15 mm、信号 0.15 mm。同じネットのパッドとも 0.1 mm 空ける。信号のビアの 1 mm 以内に GND のビア。
- シルクの説明の文字と、場所を決めて置く部品の名前は `pcb/hat-v1/floorplan.py` の `SILK`。ジャンパとテストパッドは値 (役目の名前) がシルクに出るので、回路図の値を役目の名前にする。
- 発注型番と LCSC の番号は `pcb/hat-v1/fab/parts.csv` (値とフットプリントで引く)。部品を足したら行を足す。
- 図の強調は層の色のまま、実際の線幅 +0.1 mm 以下。太い印で下や脇の線を隠さない。
- 部品・仕様を変えたら `docs/spec.md` (決めた理由も) と `docs/parts.md` を直す。日付を書く。
- 段階ごとに図と数字を見せて確認してから次へ進む。

## コミット

- 区切りのいい所でコミットしてよい。push は聞いてから。
