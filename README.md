# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT。CAN ×2、GNSS (ZED-X20P)、ADC (ADS8688A を基板に直接実装)、IMU、スイッチ入力 19 本、12 V → 5 V の電源、ID EEPROM を 1 枚に載せる。回路図も基板もスクリプトで生成する。

DEBIX Infinity 版 (`debix-hat` リポジトリ) の `v2/` で使ったブロックごとの進め方を、Pi 5 版に当てはめて作り直す。

## 今の状態 (2026-11-28)

**段階 3 (ブロックごとの配置とブロック内の配線) まで済み。段階 4 (ブロックのあいだ) は、ヘッダまわり以外が済み。**

- **回路図:** `python3 tools/build_sch.py` で `board/` に生成する。ERC 0、意図との照合 0、仕様の接続表 0 (107 信号・380 ピン)。部品 232 個、ピン 820 本。
- **基板:** `python3 tools/build_pcb.py` で `board/rpi5-vehicle-io-hat.kicad_pcb` を白紙から作る。DRC エラー 0、回路図との食い違い 0、
  置けなかった行 0、高さ制限の超過 0、作り直して同じファイル。部品は 232 個のうち 231 個を配置 (未配置は TP1)。
  **未接続は 25 本で、全部ヘッダのピンにつながる信号** (下の「残り」)。GND 以外のビア 135、長さ 3058 mm、90° 未満の折れ返し 1 か所 (要修正)。
- **割り付け (11-28 に決め直した):** 東と南のブロック (電源入力、3.3V、ADC、CAN、スイッチ入力) は DEBIX v2 と同じ位置。
  メインコネクタのピンに合わせて作ってあるので、動かさない。Pi 5 で作り直したのは、ヘッダまわり・電源入力の北側・GNSS の北の列と、
  新しい 3 ブロック (ホスト、CAN コントローラ、IMU)。くわしくは `floorplan.py` の先頭。
- **段階 3 で回路図を変えた所 (2026-11-28):**
  - SPI0 の直列抵抗 R1〜R4 (0402 ×4) → 4 素子のアレイ RN1 (DEBIX v2 と同じ品・同じ位置)。
  - ID EEPROM の電源: 1 番ピン → 17 番ピン (どちらも Pi の 3.3 V)。
  - C101 (22 nF 50 V) と C107 (100 nF 50 V) を 0603 → 0402。C209・C210 (理想ダイオード) も 0402 (DEBIX v2 と同じ)。
- **回路図のレビュー (2026-11-26):** 別のエージェントにデータシートと突き合わせさせた。ピンと配線の誤りは無し。くわしくは `docs/spec.md` の「回路図レビューでの修正」。
- **古い Pi 5 版との照合:** `debix-hat` リポジトリの 10 月の Pi 5 の回路図と、ADC と IMU のシート・上の変更点以外は部品・値・つながりが全部同じ (照合 3 が 0 件)。
- **文書:** `docs/spec.md`・`parts.md`・`mechanical.md` は両版の内容を含む写し。Pi 5 だけの内容に整理するのはこれから。

### 段階 4 の残り (ヘッダまわり)

済んだ分: SPI0 (ヘッダ → RN1 → ADC → スイッチ入力 IC)、SW_CS・ADC_CS、ID_SD・ID_SC、CAN の TXD・RXD、+5V (ヘッダの 2・4 番まで)、
+12V、+3V3 (GNSS・IMU・CAN コントローラまで)、センサ用 5V・外部用 3.3V、UART2、GPIO2・GPIO3 (メインコネクタの 9・34 番まで)。

残り (25 本): GNSS の 9 本 (SPI ×4、UART ×2、RESET・EXTINT・PPS)、CAN コントローラの 7 本 (SPI1 ×3、CS ×2、INT ×2)、
IMU の 5 本 (SPI0 の枝 ×3、CS、INT)、SW_INT、ID EEPROM の +3V3_PI、WP のテストパッド TP1。

- **ピンの入れ替え (2026-11-28 に了承。SPI・UART のピンはそのまま、CS・INT・RESET・EXTINT・PPS だけ動かす):**
  部品面のヘッダのすぐ南は +5V でふさがるので、信号は内層 2 と裏面で南へ下りる。ピンの列のあいだを通れるのは 1 すきま 2 本ずつ
  (2 列のあいだも 2 本、外側の列の北は 3 本)。今のところの案:
  - GNSS: 7 番 = RESET、11 番 = SPI の CS、12 番 = PPS、13 番 = EXTINT (行き先が西の順に並ぶ。PPS と EXTINT は 2 列のあいだを西へ)。
  - SW_CS: 22 番 (RN1 の 1 番の真北。裏面でまっすぐ下りる)。ADC_CS は 24 番のまま。
  - SW_INT・IMU の CS・INT と CAN コントローラの CS・INT (計 7 本) の割り当ては未定。19 番 (MOSI) より西へ下りられる線の本数が
    足りず (X 26〜30.4 に、内層 2 と裏面を合わせて 9 本。要るのは SPI1 と SCLK を入れて 12 本)、24・25 番のあいだのすきまを
    空けるか (GNSS の MISO のビアの置き場所)、部品面の電解コンデンサの下を使うかを決める必要がある。
- **TP1 (ID EEPROM の WP のテストパッド):** 置き場所が無い (EEPROM のまわりは、部品面が +5V、内層 2 が +12V でビアを打てない)。
  R7 のパッドで代用してテストパッドをやめるか、別の場所へ線を延ばすかを決める。

## これからの段階

DEBIX v2 と同じ順で進め、段階ごとに図と数字で確認する。

1. **回路図 (済み):** ホスト側を Pi 5 の 40 ピン (2.54 mm) にする。CAN コントローラ (MCP2518FD ×2 と 40 MHz 発振器)、5 A のヒューズ、ID EEPROM、IMU (ASM330LHH、SPI0) のブロックを足す。RTC のブロックは外す。ADC は DEBIX v2 と同じ直接実装。
2. **割り付け (済み):** Pi 5 の取付穴・ヘッダ・高さ制限 (`mech/rpi5.json`) に合わせて `floorplan.py` を書き直す。
3. **ブロックごとの配置と配線 (済み。TP1 を除く)。**
4. **ブロックのあいだ (`trunks.py`)。** ヘッダまわり以外は済み。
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
