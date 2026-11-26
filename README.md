# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT。CAN ×2、GNSS (ZED-X20P)、ADC (ADS8688A を基板に直接実装)、IMU、スイッチ入力 19 本、12 V → 5 V の電源、ID EEPROM を 1 枚に載せる。回路図も基板もスクリプトで生成する。

DEBIX Infinity 版 (`debix-hat` リポジトリ) の `v2/` で使ったブロックごとの進め方を、Pi 5 版に当てはめて作り直す。

## 今の状態 (2026-11-26)

**段階 1 (回路図) まで済み。** 基板はこれから。

- **回路図:** `python3 tools/build_sch.py` で `board/` に生成する。ERC 0、意図との照合 0、仕様の接続表 0 (107 信号・380 ピン)。部品 235 個、ピン 820 本。
- **回路図のレビュー (2026-11-26):** 別のエージェントにデータシートと突き合わせさせた。ピンと配線の誤りは無し。足りなかった物のうち、決めなくても入れられる 5 点を入れた (`docs/spec.md` の「回路図レビューでの修正」)。IMU は SPI0 のままにして、クロックに OR ゲート (U1102) を入れた。外部用電源の 12 V 対策 (5 V に理想ダイオード、3.3 V はトラッキング LDO) と UART2 の直列 1 kΩ も入れた。
- **古い Pi 5 版との照合:** `debix-hat` リポジトリの 10 月の Pi 5 の回路図と、ADC と IMU のシート以外は部品・値・つながりが全部同じ (照合 3 が 0 件)。
- **古い版から変えた所:** ADC をモジュールから直接実装に (DEBIX v2 と同じ回路)。IMU (ASM330LHH) を SPI0 に追加し、GPIO12・GPIO16 を割り込みと CS に使う (メインコネクタの 10・35 番は予備になった)。
- **ブロック:** `blocks/` の host (40 ピンと ID EEPROM)・can_ctrl (MCP2518FD ×2)・imu は新しく書いた。ほかのブロックの回路は DEBIX v2 と同じ。
- **基板の表:** 新しい 3 ブロックの `PLACE`・`ROUTES` は空。ほかのブロックと `floorplan.py`・`trunks.py` は DEBIX 版の座標のままで、
  `build_pcb.py` はまだ動かない。段階 2 で割り付けから作る。
- **文書:** `docs/spec.md`・`parts.md`・`mechanical.md` は両版の内容を含む写し。Pi 5 だけの内容に整理するのはこれから。

## これからの段階

DEBIX v2 と同じ順で進め、段階ごとに図と数字で確認する。

1. **回路図 (済み):** ホスト側を Pi 5 の 40 ピン (2.54 mm) にする。CAN コントローラ (MCP2518FD ×2 と 40 MHz 発振器)、5 A のヒューズ、ID EEPROM、IMU (ASM330LHH、SPI0) のブロックを足す。RTC のブロックは外す。ADC は DEBIX v2 と同じ直接実装。
2. **割り付け:** Pi 5 の取付穴・ヘッダ・高さ制限 (`mech/rpi5.json`) に合わせて `floorplan.py` を書き直す。
3. **ブロックごとの配置と配線。**
4. **ブロックのあいだ (`trunks.py`)。**
5. **残りの自動配線と仕上げ、検証。**

## 構成

| 場所 | 中身 |
|---|---|
| `floorplan.py` | 割り付け: ブロックの範囲、位置の決まった部品、通り道 |
| `blocks/` | 1 ファイル = 回路図のシート 1 枚 = 基板のブロック 1 つ (回路、配置 `PLACE`、配線 `ROUTES`、出口 `PORTS`) |
| `trunks.py` | ブロックのあいだの配線 |
| `tools/` | 生成と確認の道具 (下の表) |
| `tools/legacy/` | `board_metrics.py` が使う古い道具 (`route_board.py` など)。数字を出す関数だけを使っている |
| `lib/` | `hat.kicad_sym`・`hat_modules.kicad_sym` (生成物)、`hat.pretty/` (自作フットプリント)、`3d/` |
| `docs/` | 仕様、部品、ピン割り当て、機械寸法 |
| `mech/` | Pi 5 と DEBIX の 3D データから取った座標 |
| `board/` | 生成物: 回路図と基板 |
| `out/` | 図や DRC の結果 (git に入れない) |

## 使い方

```sh
python3 tools/build_sch.py [--pdf]          # 回路図。ERC、意図との照合、仕様の接続表との照合
python3 tools/build_pcb.py                  # 白紙から基板を組み立てる
python3 tools/build_pcb.py --block can1     # そのブロックだけの基板を out/blocks/ に作って DRC
python3 tools/check.py                      # DRC (エラー)、回路図との食い違い、未接続
python3 tools/heights.py                    # 裏面の部品の高さ制限
python3 tools/dfm_drc.py board/rpi5-vehicle-io-hat.kicad_pcb          # 製造先の下限での DRC
python3 tools/board_metrics.py <前の基板> <今の基板>                    # ビア、長さ、重なりなどの数字
python3 tools/render.py <基板> <出力先> x0 y0 x1 y1 --scale 70         # 層ごとの図
python3 tools/gen_symbols.py                # lib/*.kicad_sym (ピン表を変えたときだけ)
```

別の回路図と同じ回路かを比べるときは、`REF_SCH=<比べる元の .kicad_sch> python3 tools/build_sch.py` (照合 3)。渡さなければ省く。

## 写しの確認 (2026-11-26)

写した直後、DEBIX 版の中身のまま新しい場所で生成して確かめた。

| 確認 | 結果 |
|---|---|
| 回路図 | ERC 0、意図との照合 0、DEBIX の回路図との照合 0、仕様の接続表 0 (212 部品、730 ピン) |
| 基板 | DRC エラー 0、回路図との食い違い 0、未接続 0、高さ制限を超える部品 0 |
| 元の基板との差 | プロジェクト名から決まるシートの UUID 4 か所だけ (線・ビア・配置は同じ) |
| `board_metrics.py` | 元の基板と同じ数字 |
| `gen_symbols.py` | 元と同じ `lib/*.kicad_sym` |
