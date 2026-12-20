# Raspberry Pi 5 版 ピンマップ

更新: 2026-11-29 (メインコネクタを 40 ピンに替えたので、GPIO2・GPIO3 の行き先の番号を直した。ヘッダの割り当ては変えていない)。2026-11-28 に、GPIO として使うピンを基板の通り道に合わせて割り当て直し、ID EEPROM を載せないことにした (1・17・27・28 番は未接続)

Raspberry Pi 5 の 40 ピンヘッダ (2.54 mm ピッチ) と HAT 上の回路の対応。

出典:
- SPI3 が GPIO5〜7 (CS は GPIO4)、SPI1 が GPIO19〜21、SPI0 が GPIO9〜11、UART0 が GPIO14/15 であること: `raspberrypi/linux` rpi-6.6.y の `rp1.dtsi` と `spi3-1cs-pi5-overlay.dts`
- 各 SPI の MISO / MOSI / SCLK の割り当て: RP1 ペリフェラルのデータシート (機能選択表、表 4)。SPI3 は GPIO4 = CSn[0]、GPIO5 = SIO[1] (MISO)、GPIO6 = SIO[0] (MOSI)、GPIO7 = SCLK。2026-11-26 のレビューで表とカーネル (`rp1_spi3_gpio5`) を読んで確かめた

## 全ピン

| ピン | Pi 信号 | HAT での接続先 |
|---|---|---|
| 1 | 3.3V | 未接続 |
| 2 | 5V | 5V 降圧出力 (Pi へ給電) |
| 3 | GPIO2 (SDA1) | 余り (直列 220 Ω の R8 を通ってメインコネクタの 39 番) |
| 4 | 5V | 5V 降圧出力 (Pi へ給電) |
| 5 | GPIO3 (SCL1) | 余り (直列 220 Ω の R9 を通ってメインコネクタの 40 番) |
| 6 | GND | GND |
| 7 | GPIO4 | GNSS RESET (HAT 側に 10 kΩ のプルアップ) |
| 8 | GPIO14 (TXD0) | GNSS RXD2 (JP503 で RXD1 に切替) |
| 9 | GND | GND |
| 10 | GPIO15 (RXD0) | GNSS TXD2 (JP502 で TXD1 に切替) |
| 11 | GPIO17 | GNSS CS |
| 12 | GPIO18 | GNSS TIMEPULSE (PPS)。直列 1 kΩ (R520) |
| 13 | GPIO27 | GNSS EXTINT |
| 14 | GND | GND |
| 15 | GPIO22 | CAN0 CS |
| 16 | GPIO23 | CAN1 CS |
| 17 | 3.3V | 未接続 |
| 18 | GPIO24 | IMU CS |
| 19 | GPIO10 (SPI0 MOSI) | ADC SDI、スイッチ IC SI、IMU SDI |
| 20 | GND | GND |
| 21 | GPIO9 (SPI0 MISO) | ADC SDO、スイッチ IC SO、IMU SDO |
| 22 | GPIO25 | スイッチ IC CS |
| 23 | GPIO11 (SPI0 SCLK) | ADC SCLK、スイッチ IC SCLK、IMU SPC (OR ゲートを通る) |
| 24 | GPIO8 (SPI0 CE0) | ADC CS |
| 25 | GND | GND |
| 26 | GPIO7 (SPI3 SCLK) | GNSS CLK |
| 27 | GPIO0 (ID_SD) | 未接続 (HAT の ID 専用のピン。ID EEPROM は載せない。ほかの用途にも使わない) |
| 28 | GPIO1 (ID_SC) | 未接続 (同上) |
| 29 | GPIO5 (SPI3 MISO) | GNSS MISO |
| 30 | GND | GND |
| 31 | GPIO6 (SPI3 MOSI) | GNSS MOSI (JP504 で切り離し) |
| 32 | GPIO12 | スイッチ IC INT |
| 33 | GPIO13 | CAN0 INT |
| 34 | GND | GND |
| 35 | GPIO19 (SPI1 MISO) | CAN0・CAN1 SDO |
| 36 | GPIO16 | CAN1 INT |
| 37 | GPIO26 | IMU INT1 |
| 38 | GPIO20 (SPI1 MOSI) | CAN0・CAN1 SDI |
| 39 | GND | GND |
| 40 | GPIO21 (SPI1 SCLK) | CAN0・CAN1 SCK |

余りは GPIO2、GPIO3 の 2 本 (メインコネクタの 39・40 番へ出す。I2C1 として外付け機器に使える)。2026-11-29 にメインコネクタを 40 ピン (JST PUD) に替えた。それまでは 9・34 番で、予備 (未接続) だった 10・35 番は無くなった (`docs/spec.md` 3.8 節)。

**2026-11-28 の割り当て直し:** CS・割り込み・RESET・EXTINT・PPS の 13 本 (7・11・12・13・15・16・18・22・24・32・33・36・37 番) を、基板でピンの列を抜ける順に合わせて並べ直した (ADC CS の 24 番だけ元のまま)。SPI0・SPI1・SPI3・UART0 のピン (ハードウェアで決まる) は動かしていない。どれも GPIO 番号をソフトで指定する信号。

## バスの割り当て

| バス | デバイス | 備考 |
|---|---|---|
| SPI0 | ADC (CS = GPIO8)、スイッチ IC (CS = GPIO25、INT = GPIO12)、IMU (CS = GPIO24、INT = GPIO26) | ADC とスイッチ IC は SPI モード 1、IMU はモード 3・5 MHz 以下 (デバイスごとに切り替わる)。IMU のクロックは OR ゲート U1102 を通る (CS が High のあいだは止まる) |
| SPI1 | CAN0 (CS = GPIO22、INT = GPIO13)、CAN1 (CS = GPIO23、INT = GPIO16) | MCP2518FD ×2。CS は SPI1 の既定 (GPIO18・GPIO17) ではないので、オーバーレイでピンを指定する |
| SPI3 | GNSS (CS = GPIO17。RESET = GPIO4、EXTINT = GPIO27、PPS = GPIO18) | CS は SPI3 の既定 (GPIO4) ではないので、オーバーレイでピンを指定する。SPI0 の CE1 (GPIO7) は使わない |
| UART0 | GNSS | ジャンパで ZED の UART2 か UART1 |

- CAN トランシーバの STB はジャンパで常時動作に固定する (DEBIX 版 (`~/Projects/my/debix-hat`) と同じ)。MCP2518FD の XSTBY は、Raspberry Pi のカーネルが rpi-7.0.y まで駆動しないため使わない。
- MCP2518FD は 40 MHz の発振器 1 個を 2 個で共用する。
- SPI0 の CE1 と SPI3 の SCLK がどちらも GPIO7 なので、SPI0 に GPIO7 を持たせない。SPI0 は CS が 3 本 (GPIO8・GPIO25・GPIO24) で、既存のオーバーレイ (`spi0-0cs`・`spi0-1cs`・`spi0-2cs`) では足りないので、自作のオーバーレイで `cs-gpios` を 3 本にする (GPIO7 を入れない)。IMU を使わない間は `dtoverlay=spi0-1cs` と、スイッチ IC 用の CS の追加で足りる。
- RP1 の SPI は Linux ドライバ (`spi_dw`) で SPI モード 1 に対応している。
- CAN0 INT は GPIO13 (2026-11-28 まで GPIO25)。MCP2515 用のオーバーレイ (`mcp2515-can0`) は使えない: SPI0 の CS0 (この基板では ADC) に MCP2515 を置き、既定で GPIO25 (この基板ではスイッチ IC の CS) を割り込みに取る。下の `mcp251xfd` を書く。
- オーバーレイの書き方 (2026-11-28 に `raspberrypi/linux` rpi-6.12.y の `overlays/README` と各 dts で確かめた。rpi-6.6.y も同じ。実機では未確認):
  - SPI1: `dtoverlay=spi1-2cs,cs0_pin=22,cs1_pin=23`。**`cs0_pin`・`cs1_pin` を書き落とすと既定の GPIO18・GPIO17 が CS になり、GPIO18 は ZED の TIMEPULSE の出力とぶつかる。** PPS の線に直列 1 kΩ (R520、2026-11-29) を入れてあるので、ぶつかっても流れるのは 3.3 mA までで壊れないが、PPS は読めなくなる。
  - CAN: `dtoverlay=mcp251xfd,spi1-0,oscillator=40000000,interrupt=13` と `dtoverlay=mcp251xfd,spi1-1,oscillator=40000000,interrupt=16` (`spi1-2cs` を先に書く)。`interrupt` の既定は GPIO25 (この基板ではスイッチ IC の CS)。
  - SPI3 (GNSS): `dtoverlay=spi3-1cs-pi5,cs0_pin=17`。**`cs0_pin` を書き落とすと既定の GPIO4 (この基板では ZED の RESET_N) が CS になり、転送のたびにリセットがかかる。**
  - PPS: `dtoverlay=pps-gpio` (`gpiopin` の既定が 18 なので、そのままで合う)。
  - UART0 (GNSS): `enable_uart=1` は、デバッグ用コネクタにケーブルが無いとカーネルのコンソールを GPIO14・15 へ出す。GNSS 用には `dtparam=uart0=on` か `dtoverlay=uart0-pi5` を使う。
  - 自作の SPI0 のオーバーレイでは、GPIO25・GPIO24 を `spi0_cs_pins` (機能が `spi0` のノード) に足さない。この 2 本には `spi0` の機能が無く、ピンの設定が失敗する読みになる (ドライバのソースからの推測)。
- RTC は載せない (Pi 5 本体に RTC がある)。
- IMU は SPI0 に足す (2026-11-26)。CS が 3 本になるので、`cs-gpios` に GPIO8・GPIO25・GPIO24 を並べたオーバーレイが要る。IMU のノードには `spi-cpol`・`spi-cpha` (モード 3) と `spi-max-frequency` 5 MHz 以下を書く。SPI1 へ移す案は採らない (CAN のバスに足さない)。
- GNSS の SPI を SPI0 にまとめる案は採らない (2026-11-26)。ADC には FIFO が無く、GNSS の読み出しがバスを占める間は ADC を読めない。ピンも足りている。

## ジャンパ

はんだジャンパ。どれも部品面にあり、既定の側は、はんだを盛らなくてもつながっている (フットプリントが `Bridged` の品)。基板のシルクには、部品番号の代わりに役目の名前が出ている。部品番号は 2026-11-28 の回路図のもの (`pcb/v1/blocks/gnss.py`、`pcb/v1/blocks/can.py`。以前は JP1〜JP4)。回路図とシルクの CAN1・CAN2 は、「全ピン」の表の CAN0・CAN1 に当たる。

| ジャンパ (シルクの名前) | つなぐ所 | 既定 | 切替後 |
|---|---|---|---|
| JP501 (D_SEL) | ZED D_SEL (47 番) と GND | 閉 (SPI モード) | 開 (UART モード) |
| JP502 (UART_RX) | GPIO15 (RXD0) のつなぎ先 (3 端子) | ZED TXD2 (27 番) | ZED TXD1 (42 番) |
| JP503 (UART_TX) | GPIO14 (TXD0) のつなぎ先 (3 端子) | ZED RXD2 (26 番。直列 1 kΩ の R516 を通る) | ZED RXD1 (43 番) |
| JP504 (MOSI) | GPIO6 (SPI3 MOSI。直列 33 Ω の R511 のあと) と ZED 43 番 | 閉 | 開 (UART モード時) |
| JP301・JP302 (TERM) | CAN1 (「全ピン」の表の CAN0) の終端。JP301 が CANH と 60.4 Ω のあいだ、JP302 が 60.4 Ω と CANL のあいだ (2 個の 60.4 Ω の中点は 4.7 nF で GND へ) | 閉 (終端あり) | 2 個とも開 (終端なし) |
| JP303 (STB) | CAN1 (「全ピン」の表の CAN0) のトランシーバの STB と GND | 閉 (常時動作) | 開 (IC の中のプルアップでスタンバイ) |
| JP401・JP402 (TERM) | CAN2 (「全ピン」の表の CAN1) の終端。JP401 が CANH の側、JP402 が CANL の側 (CAN1 と同じ回路) | 閉 (終端あり) | 2 個とも開 (終端なし) |
| JP403 (STB) | CAN2 (「全ピン」の表の CAN1) のトランシーバの STB と GND | 閉 (常時動作) | 開 (IC の中のプルアップでスタンバイ) |

## 未確認の点

- 5V ピン 2 本の電流定格は公式資料に記載が無い (HAT+ 仕様には 3 A と 5 A の給電クラスがあるだけ)
- ID EEPROM を載せないので、Pi 5 の USB の電流制限 (ヘッダ給電だと 600 mA) はイメージの設定で外す (`config.txt` の `usb_max_current_enable=1` かブートローダの `PSU_MAX_CURRENT`)。設定名と効き方は実機では未確認
- 起動時 (ドライバが設定する前) の各ピンのプルの向きは、RP1 の資料では確かめられなかった (データシートはピン別の一覧を載せていない)。設計は BCM2835 の表 (GPIO0〜8 がプルアップ、9〜27 がプルダウン) を前提にしている。その前提なら、CS と割り込みの線は HAT の 10 kΩ のプルアップで 2.57 V 以上 (内蔵プルダウン最小 35 kΩ との分圧) になり、High と読める。ADS8688A と TIC12400 の VIH (0.7 × VDD = 2.31 V) までの余裕は約 0.26 V。実機で起動直後に `pinctrl get 4,8,12,13,16-18,22-27` を見て確かめる
