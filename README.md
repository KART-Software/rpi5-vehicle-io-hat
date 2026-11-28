# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT。CAN ×2、GNSS (ZED-X20P)、ADC (ADS8688A を基板に直接実装)、IMU、スイッチ入力 19 本、12 V → 5 V の電源を 1 枚に載せる。回路図も基板もスクリプトで生成する。

DEBIX Infinity 版 (`debix-hat` リポジトリ) の `v2/` で使ったブロックごとの進め方を、Pi 5 版に当てはめて作り直す。

## 今の状態 (2026-11-28)

**段階 4 (ブロックのあいだ) まで済み。全部の線を表 (ブロックの ROUTES と `trunks.py`) で引いてあり、自動配線 (Freerouting) に回した線は無い。**

- **回路図:** `python3 tools/build_sch.py` で `board/` に生成する。ERC 0、意図との照合 0、仕様の接続表 0 (104 信号・373 ピン)。部品 226 個、ピン 803 本。
- **基板:** `python3 tools/build_pcb.py` で `board/rpi5-vehicle-io-hat.kicad_pcb` を白紙から作る。DRC エラー 0、回路図との食い違い 0、
  **未接続 0**、置けなかった行 0、高さ制限の超過 0、作り直して同じファイル。部品 226 個を全部配置。
  GND 以外のビア 149、GND のビア 325、長さ 3655 mm、90° 未満の折れ返し 0。
  製造先の下限での DRC (`tools/dfm_drc.py`) は `dfm_via_ring_gogo` 199、`dfm_track_4mil` 27 (DEBIX 版と同じ種類。0.5 / 0.25 mm のビアと 0.15 mm の線)。
- **気になる数字:** 1 mm 以内に GND のビアが無い信号ビアが 40 個 (1.5 mm 以内にも無いのが 22 個)。多いのは CAN コントローラ U1001 のまわりと
  RN1 のまわり (電解コンデンサ C103 のパッドの真裏と、内層 2 の線の束で、GND のビアを置く場所が無い)。内層 2 と裏面の線の重なりは 155 mm
  (ピンの列のあいだは 2 層とも同じ場所しか通れないので重なる。SPI1 の SCK・MOSI・MISO の裏面の線と、内層 2 の SW_INT・IMU の CS・INT が
  7〜9 mm 重なって並ぶ)。
- **割り付け (11-28 に決め直した):** 東と南のブロック (電源入力、3.3V、ADC、CAN、スイッチ入力) は DEBIX v2 と同じ位置。
  メインコネクタのピンに合わせて作ってあるので、動かさない。Pi 5 で作り直したのは、ヘッダまわり・電源入力の北側・GNSS の北の列と、
  新しい 3 ブロック (ホスト、CAN コントローラ、IMU)。くわしくは `floorplan.py` の先頭。
- **段階 3 で回路図を変えた所 (2026-11-28):**
  - SPI0 の直列抵抗 R1〜R4 (0402 ×4) → 4 素子のアレイ RN1 (DEBIX v2 と同じ品・同じ位置)。
  - ID EEPROM (U1) とそのまわり (C1、R5〜R7、TP1) をやめた。27・28 番と 3.3 V のピンは未接続。理由は `docs/spec.md` の「Pi 5 の ID EEPROM」。
  - C101 (22 nF 50 V) と C107 (100 nF 50 V) を 0603 → 0402。C209・C210 (理想ダイオード) も 0402 (DEBIX v2 と同じ)。
- **回路図のレビュー (2026-11-26):** 別のエージェントにデータシートと突き合わせさせた。ピンと配線の誤りは無し。くわしくは `docs/spec.md` の「回路図レビューでの修正」。
- **古い Pi 5 版との照合:** `debix-hat` リポジトリの 10 月の Pi 5 の回路図と、ADC と IMU のシート・上の変更点以外は部品・値・つながりが全部同じ (照合 3 が 0 件)。
- **文書:** `docs/spec.md`・`parts.md`・`mechanical.md` は両版の内容を含む写し。Pi 5 だけの内容に整理するのはこれから。

### ヘッダまわり (2026-11-28)

部品面はヘッダのすぐ南を +5V の帯が塞ぐので、信号は内層 2 と裏面でしか南へ下りられない。ピンの列のあいだを通れるのは 1 層 2 本ずつ
(2 列のあいだも 2 本、外側の列の北は 3 本)。これに合わせて、**GPIO として使うピン 13 本 (CS、割り込み、GNSS の RESET・EXTINT・PPS) を
割り当て直した** (`docs/pinmap-rpi5.md`。SPI0・SPI1・SPI3・UART0 のピンはそのまま)。

- どの線がどのすきまを通るかは `trunks.py` の `_header()` の上に書いてある。経由点は `tools/header_search/` の探索の道具で求めて書き写した
  (ネットごとに層とすきまを指定して探す。指定の中身が設計)。
- この 20 本で足したビアは 7 個 (GNSS の SPI3 ×4、PPS、UART RX、CAN1 INT)。ほかに、ブロックの側で CAN2 の CS・INT に 2 個ずつ、
  CAN1 の CS に 1 個、IMU の SPI0 の枝に 1 個ずつ。
- 通り道を作るために動かした物: SPI0 のヘッダ側の斜めの 2 本 (MISO に寄せた)、U1001 の CS のプルアップ R1011 (北へ)、
  プルダウンの GND のビア 2 個、GNSS の北の列へ行く +3V3 の枝 (X 27.5、0.2 mm)、IMU のクロックの OR ゲートの入力 (SCLK と CS を入れ替え)。
- 遠回りが残る線: CAN1 INT (33 番 → U1001 の南。43 mm。CAN1 の終端抵抗の列の南を回る)、CAN2 INT (36 番 → U1002。外側の列の北を
  西へ 27 mm 走ってから下りる)。どちらもレベルで見る遅い信号。

## これからの段階

DEBIX v2 と同じ順で進め、段階ごとに図と数字で確認する。

1. **回路図 (済み):** ホスト側を Pi 5 の 40 ピン (2.54 mm) にする。CAN コントローラ (MCP2518FD ×2 と 40 MHz 発振器)、5 A のヒューズ、IMU (ASM330LHH、SPI0) のブロックを足す (ID EEPROM は 11-28 にやめた)。RTC のブロックは外す。ADC は DEBIX v2 と同じ直接実装。
2. **割り付け (済み):** Pi 5 の取付穴・ヘッダ・高さ制限 (`mech/rpi5.json`) に合わせて `floorplan.py` を書き直す。
3. **ブロックごとの配置と配線 (済み)。**
4. **ブロックのあいだ (`trunks.py`) (済み)。**
5. **仕上げと検証。** DRC・高さ・製造先の下限・作り直しは確認済み。残り: シルクの整理、実装データ (BOM・配置)、文書を Pi 5 だけの内容に整理。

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
