# rpi5-vehicle-io-hat

学生フォーミュラの車両に載せる、Raspberry Pi 5 用の拡張基板 (HAT)。CAN、GNSS、アナログ入力、スイッチ入力、IMU を 1 枚にまとめ、車両の 12 V から Pi 5 にも給電する。

回路図も基板も、Python の表から KiCad のファイルを生成している。

| 部品面 | 裏面 |
|---|---|
| ![部品面](docs/img/hat-top.png) | ![裏面](docs/img/hat-bottom.png) |

## 状態

- 版は v1。配置と配線は済んでいて、DRC エラー 0、回路図との食い違い 0、未接続 0。
- まだ発注していない。実物は無い。

## 機能

| ブロック | 内容 | 主な部品 |
|---|---|---|
| 電源入力 | 車両の 12 V → 5.1 V (6 A)。ヒューズ、TVS、逆接保護つき。Pi 5 へも給電する | LM61460-Q1、LM74700-Q1 |
| 3.3 V | 基板の中の 3.3 V (1 A)。外へ出すセンサ用 5 V と外部用 3.3 V は別に作る | TPS7A8101 |
| CAN ×2 | CAN FD のコントローラ (SPI) とトランシーバ。終端つき | MCP2518FD、TCAN1044AV-Q1 |
| GNSS | 多周波の RTK 受信機。SPI か UART。アンテナ (U.FL) に給電する。USB-C とバックアップ電池つき | u-blox ZED-X20P |
| ADC | 8 ch、16 bit。入力ごとに RC フィルタ | ADS8688A |
| スイッチ入力 | GND に落とすスイッチを 19 本 | TIC12400-Q1 |
| IMU | 6 軸 (加速度と角速度)。SPI | ASM330LHH |

RTC は載せていない (Pi 5 の本体にある)。HAT の ID EEPROM も載せていない。

仕様と、そう決めた理由は [docs/spec.md](docs/spec.md)。

## 基板

| 項目 | 値 |
|---|---|
| 外形 | 65 × 56 mm (Raspberry Pi の HAT の外形) |
| 層 | 4 層 (部品面 / GND / 信号と電源の幹線 / 裏面) |
| 線幅・間隔 | 信号 0.15 mm、間隔 0.15 mm |
| ビア | 外径 0.5 mm、穴 0.25 mm |
| 取り付け | M2.5 の穴 4 つ (58 × 49 mm)。Pi 5 の上に 11 mm のスタンドオフで載せる |
| 設計ツール | KiCad 10 |

寸法と Pi 5 との位置関係は [docs/mechanical.md](docs/mechanical.md)。アクティブクーラーは、この高さでは一緒に付けられない。

## 配線

3 層を重ねた図。赤が部品面、緑が内層 2、青が裏面。GND のベタは抜いて描いてある (内層 1 は全面が GND)。目盛りは mm で、部品面から見て左下が原点。部品の輪郭は、部品面が実線、裏面が破線。

![配線の全体](docs/img/route-all.png)

| 部品面 | 内層 2 | 裏面 |
|---|---|---|
| ![部品面](docs/img/route-f.png) | ![内層 2](docs/img/route-in2.png) | ![裏面](docs/img/route-b.png) |

全部の線を、経由点を決めた表から引いている (自動配線に回した線は無い)。配置と配線の記録は [docs/design-hat-v1.md](docs/design-hat-v1.md)。

## コネクタ

| 番号 | 用途 | 型番 |
|---|---|---|
| J901 | メイン (ADC、CAN ×2、スイッチ 19 本、センサ用 5 V、外部用 3.3 V) | JST PUD 40 ピン B40B-PUDSS |
| J902 | 12 V 入力 | JST XA 2 ピン B02B-XASK-1 |
| J903 | CAN2 の分岐 (+12 V、GND、CAN2_L、CAN2_H) | JST GH 4 ピン BM04B-GHS-TBT |
| J502 | GNSS のアンテナ | U.FL (Hirose U.FL-R-SMT-1) |
| J501 | GNSS の USB-C | GCT USB4105-GF-A-120 |
| J1 | Pi 5 の 40 ピンヘッダ (2.54 mm) に挿すソケット。裏面 | 2×20、高さ 8.5 mm |

- メインコネクタのピン配置は [docs/spec.md](docs/spec.md) の 3.8 節。
- Pi 5 の側のピンの対応は [docs/pinmap-rpi5.md](docs/pinmap-rpi5.md)。

## 開き方

生成した KiCad のファイルがリポジトリに入っているので、見るだけなら KiCad 10 で `pcb/hat-v1/board/hat.kicad_pro` を開く。

## 作り直し方

回路図と基板は手で編集しない。表を直して生成し直す。KiCad 10 (`kicad-cli` と `pcbnew` の Python) と google-chrome (図を作るときだけ) が要る。

```sh
python3 pcb/tools/build_sch.py    # 回路図。ERC と、接続表との照合
python3 pcb/tools/build_pcb.py    # 白紙から基板。配置 → 配線 → 仕上げ
python3 pcb/tools/check.py        # DRC、回路図との食い違い、未接続
python3 pcb/tools/fab.py          # 製造と実装に出すデータ (out/hat-v1/fab/)
```

- `build_sch.py` と `build_pcb.py` は、動かすと生成物を上書きする。
- 同じ表からは、毎回同じファイルができる。

| 場所 | 中身 |
|---|---|
| `pcb/hat-v1/blocks/` | ブロックごとの回路・配置・配線の表 (1 ファイル = 回路図のシート 1 枚) |
| `pcb/hat-v1/floorplan.py` | ブロックの割り付けと、位置の決まっている部品 |
| `pcb/hat-v1/trunks.py` | ブロックのあいだの幹線 |
| `pcb/hat-v1/spec_table.py` | 仕様書から書いた接続表 (回路図との照合に使う) |
| `pcb/hat-v1/fab/parts.csv` | 発注型番と LCSC の番号 |
| `pcb/hat-v1/board/` | 生成した回路図と基板 |
| `pcb/tools/` | 生成・検証・図の道具 |
| `pcb/lib/` | 記号、自作のフットプリント、3D モデル |

## 製造

- JLCPCB の 4 層 (JLC04161H-7628) に合わせてある。
- `fab.py` が、ガーバーの zip、部品表 `bom.csv`、配置 `cpl.csv`、自分で付ける部品の一覧 `hand.csv` を出す。
- 自分ではんだ付けする部品は、挿入部品のコネクタ (J1、J901、J902) と、リフローできないバックアップ電池 (BT501)。

## 文書

| ファイル | 内容 |
|---|---|
| [docs/spec.md](docs/spec.md) | 仕様と、決めたことの理由 |
| [docs/pinmap-rpi5.md](docs/pinmap-rpi5.md) | Pi 5 のピンとの対応 |
| [docs/parts.md](docs/parts.md) | 部品と、KiCad の記号・フットプリントの対応 |
| [docs/mechanical.md](docs/mechanical.md) | 寸法、取り付け、高さ |
| [docs/design-hat-v1.md](docs/design-hat-v1.md) | 設計の記録、道具の使い方 |
