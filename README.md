# rpi5-vehicle-io-hat

車両用の Raspberry Pi 5 向け HAT。CAN ×2、GNSS (ZED-X20P)、ADC (ADS8688A を基板に直接実装)、IMU、スイッチ入力 19 本、12 V → 5 V の電源、ID EEPROM を 1 枚に載せる。回路図も基板もスクリプトで生成する。

DEBIX Infinity 版 (`debix-hat` リポジトリ) の `v2/` で使ったブロックごとの進め方を、Pi 5 版に当てはめて作り直す。

## 今の状態 (2026-11-28)

**段階 3 (ブロックごとの配置とブロック内の配線) まで済み。** ブロックのあいだの配線 (段階 4) はこれから。

- **回路図:** `python3 tools/build_sch.py` で `board/` に生成する。ERC 0、意図との照合 0、仕様の接続表 0 (107 信号・380 ピン)。部品 232 個、ピン 820 本。
- **基板 (段階 3):** `python3 tools/build_pcb.py --block host,power_in,power_3v3,adc,can1,can2,gnss,sw_in,can_ctrl,imu,main_conn` で、
  全 11 ブロックを載せた基板を `out/blocks/` に作る。DRC エラー 0、回路図との食い違い 0、置けなかった行 0、高さ制限の超過 0。
  部品は 232 個のうち 231 個を配置 (未配置は ID EEPROM の WP のテストパッド TP1。下の「持ち越すこと」)。
  未接続 75 本は全部ブロックのあいだの線。`build_pcb.py` (ブロックのあいだまで) はまだ意味のある結果を出さない (`trunks.py` が空)。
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

### 段階 4 へ持ち越すこと

- **ヘッダのピンの並びと行き先の並びが合わない。** 東の端のピン (SW_INT・SW_CS・IMU の CS と INT・SPI1) が西の幹線と CAN コントローラへ、
  西のピン (CAN の CS、GNSS の UART) が東へ行くので、1 層では必ず交差する。部品面のヘッダのすぐ南は +5V の太い線でふさがるので、
  使えるのは内層 2 と裏面、それにピンの列のあいだだけ。今のピン割り当てのままだと、遅い信号 (CS・INT・RESET など) に層の乗り換えの
  ビアを 1〜2 個ずつ足す引き方になる。ソフトで動かせる GPIO (CS・INT・RESET・EXTINT・PPS) の割り当てを基板の並びに合わせて
  入れ替えれば、大半が素直に引ける。どちらにするかは未決。
- **済んでいる分:** SPI0 の 4 本と SW_CS・ADC_CS はヘッダから RN1 まで引いてある (SCLK・MOSI は内層 2、SW_CS・ADC_CS は裏面、ビア無し)。
  ID_SD・ID_SC も裏面で引いてある。CAN1 の TXD・RXD は裏面、CAN2 は部品面で幹線を越えて、DEBIX v2 と同じビアまで来ている。
- **TP1 (ID EEPROM の WP のテストパッド):** 置き場所が無い (EEPROM のまわりは、部品面が +5V、内層 2 が +12V でビアを打てない)。
  R7 のパッドで代用してテストパッドをやめるか、別の場所へ線を延ばすかを決める。
- **GNSS の +3V3 の幹 (DEBIX v2 では X 29.4 の内層 2)** は CAN コントローラの真下になるので、通り道を変える。

## これからの段階

DEBIX v2 と同じ順で進め、段階ごとに図と数字で確認する。

1. **回路図 (済み):** ホスト側を Pi 5 の 40 ピン (2.54 mm) にする。CAN コントローラ (MCP2518FD ×2 と 40 MHz 発振器)、5 A のヒューズ、ID EEPROM、IMU (ASM330LHH、SPI0) のブロックを足す。RTC のブロックは外す。ADC は DEBIX v2 と同じ直接実装。
2. **割り付け (済み):** Pi 5 の取付穴・ヘッダ・高さ制限 (`mech/rpi5.json`) に合わせて `floorplan.py` を書き直す。
3. **ブロックごとの配置と配線 (済み。TP1 を除く)。**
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
