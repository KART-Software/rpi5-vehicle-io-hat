# 部品とライブラリの対応 (Raspberry Pi 5 版)

> **名前について (2026-12-21):** 今の設計は `pcb/v1/` に、道具は `pcb/tools/` にある (2026-12-21 に最上位から移した。DEBIX 版の `~/Projects/my/debix-hat` と同じ並び)。この文書の「DEBIX v2」は、DEBIX 版の今の設計 (`debix-hat` の `pcb/v1/`。2026-12-21 まで `v2/` と呼んでいた) のこと。10 月の古い基板 (`debix-hat` の `debix/`・`rpi5/`) は消した。

更新: 2026-11-29 (メインコネクタを Harwin Gecko から JST PUD の 40 ピンに替え、12V 入力のコネクタ JST XA を足した。XA ははじめ XH で、同じ日に替えた)。2026-11-28 に、Pi 5 版だけの内容に整理した (RTC、ADC モジュール、DEBIX 用のコネクタとヒューズを消し、型番の決まった 2 行を直した)

選定した部品ごとに、発注型番、KiCad のシンボル、フットプリントをまとめる。「照合」は、フットプリントのランド寸法とピン番号をメーカーの図面と突き合わせたかどうか。

`hat:` と `hat_modules:` はこのリポジトリの `lib/` にあるライブラリ、それ以外は KiCad 10 の標準ライブラリ。`lib/` のシンボルはどちらも `pcb/tools/gen_symbols.py` がピン表から生成する (手で編集しない)。`hat_modules:` (ADC モジュールの記号) は、今の回路図では使っていない。

発注に使う型番と LCSC の番号の表は `pcb/v1/fab/parts.csv` (`pcb/tools/fab.py` が部品表を作るときに、値とフットプリントで引く)。DEBIX 版だけの部品 (RTC、ADC モジュール、2.0 mm ピッチのソケットなど) は `debix-hat` リポジトリの `pcb/docs/parts.md`。

## IC

| 部品 | 発注型番 | シンボル | フットプリント | 照合 |
|---|---|---|---|---|
| 降圧 | LM61460AASQRJRRQ1 | `hat:LM61460` | `hat:Texas_RJR0014A_VQFN-HR-14_4.0x3.5mm` | 済 (TI 図面 4223976/H の輪郭と一致) |
| 理想ダイオード制御 | LM74700QDBVRQ1 | `Power_Management:LM74700` | `Package_TO_SOT_SMD:SOT-23-6` | 未 |
| 逆接保護 MOSFET | onsemi NVTFS5C670NLTAG (JLC C900529。2026-12-20 に DMT6007LFG-7 から替えた。JLC に在庫が無いため。DMT6008LFG はゲート耐圧 ±12 V で不可) | `Transistor_FET:DMT6008LFG` (S = 1〜3、G = 4、D = 5) | `Package_SON:Diodes_PowerDI3333-8` | 済 フットプリントは 2026-12-21 から自作の `hat:onsemi_WDFN-8_3.3x3.3mm_P0.65mm_CASE511AB` (onsemi の外形図 98AON30561E の推奨ランド。それまでの `Package_SON:Diodes_PowerDI3333-8` との違い: ドレインの左右に耳 0.55 × 0.57 mm、ドレインの上の辺が 0.10 mm ソース寄り、1〜4 番は 0.66 mm 長。耳の上下の位置は、図の中心を全高 3.60 mm の真ん中とみなして決めた。`pcb/tools/gen_footprints.py` で作る)。 |
| 3.3V LDO | TPS7A8101DRB | `hat:TPS7A8101DRB` | `Package_DFN_QFN:Texas_DRB0008A` | 済 |
| 電流制限スイッチ (センサ用 5V) | TPS2553DBVR | `hat:TPS2553DBV` | `Package_TO_SOT_SMD:SOT-23-6` | 未 |
| センサ用 5V の理想ダイオード (2026-11-26) | LM74700QDBVRQ1 (入力と同じ品) + AO3404A (C30010、30 V、VGS ±20 V、25 mΩ。JLC 15171 個、$0.12) | `Power_Management:LM74700`、`Transistor_FET:AO3400A` (1 G、2 S、3 D) | `Package_TO_SOT_SMD:SOT-23-6`、`Package_TO_SOT_SMD:SOT-23` | 未 |
| 外部用 3.3V のトラッキング LDO (2026-11-26) | Infineon TLE4250-2G (C976300。JLC 6443 個、$0.60) | `hat:TLE4250-2G` (1 ADJ/EN、2・5 GND、3 I、4 Q) | `hat:Infineon_PG-SCT595-5` (自作。2026-11-27。データシート Rev. 1.0 の図 3・図 4 から。5 番は幅 1.2 mm の足で 1 番と 2 番の向かいにまたがるので、標準の SOT-23-5 のランドでは足の半分しか載らない。ランドは幅 0.5 / 0.75 / 1.3 mm、長さ 1.1 mm) | 未 (実物との照合) |
| 外部用 3.3V の出力コンデンサ | 4.7 µF 25 V X5R 0603。0603X475K250CT (C2992628。`pcb/v1/fab/parts.csv`) | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | 未 |
| CAN トランシーバ | TCAN1044AVDDFRQ1 | `hat:TCAN1044AV` | `Package_TO_SOT_SMD:Texas_DDF0008A_SOT-8_1.6x2.9mm_P0.65mm` | 済 (TI 図面 4222047/E と同一) |
| CAN 用 TVS | ESD2CANFD24DBZRQ1 | `Power_Protection:NUP2105L` (1・2 = 信号線、3 = GND) | `Package_TO_SOT_SMD:SOT-23` | 済 (ピン配置) |
| スイッチ入力 | TIC12400QDCPRQ1 | `hat:TIC12400-Q1` | `Package_SO:HTSSOP-38-1EP_4.4x9.7mm_P0.5mm_EP2.74x4.75mm_ThermalVias` | 済 |
| GNSS | ZED-X20P | `RF_GPS:ZED-F9P` (ピン互換) | `hat:ublox_ZED-X20P` (自作。2026-12-21。KiCad 標準の `RF_GPS:ublox_ZED` をもとに、u-blox の手引き UBXDOC-963802114-12901 R05 の表 71・72 に合わせた: 長い辺の列の銅の中心を 7.50 → 7.45 mm、ペーストの開口は別に置いて、まわりのピン 1.55 × 0.75 mm (短い辺の列は中心を 0.05 mm 外)、中央の GND 1.05 mm 角。`pcb/tools/gen_footprints.py` で作る) | 済 (表 71・72 と寸法を照合) |
| V_USB 用 LDO | TPS7A2033PDBVR | `Regulator_Linear:TPS7A20xxxDBV` | `Package_TO_SOT_SMD:SOT-23-5` | 未 |
| USB の ESD 保護 | TPD2E2U06DRLR | `Power_Protection:TPD2E2U06DRL` | `Package_TO_SOT_SMD:SOT-553` | 未 |
| CAN コントローラ | MCP2518FDT-E/QBB | `hat:MCP2518FD_QBB` (ピン番号は標準の `Interface_CAN_LIN:MCP2518FD-xQBB` と同じ。配線しやすいピン並びにしたもの) | `Package_DFN_QFN:DFN-14-1EP_3x4.5mm_P0.65mm_EP1.65x4.25mm` | 未 |
| 40 MHz 発振器 | SiT8924BA-22-33E-40.000000 | `Oscillator:SiT8008xx-2x-xxE` | `Oscillator:Oscillator_SMD_SiT_PQFN-4Pin_3.2x2.5mm` | 済 |
| IMU (2026-11-26) | ST ASM330LHHTR (C459826。JLC の実装用の在庫 9457 個、$5.5。2026-11-22 の一覧) | `hat:ASM330LHH` (ピン番号はデータシート DocID031239 Rev 3 の表 2) | `Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y` | 未 (ランド図との照合が残る) |
| IMU のクロックのゲート (2026-11-26) | Nexperia 74LVC1G32GW,125 (C12516。JLC の実装用の在庫 19098 個、$0.09。2026-11-22 の一覧) | `74xGxx:74LVC1G32` (1 B、2 A、3 GND、4 Y、5 VCC。データシートの表 3) | `Package_TO_SOT_SMD:SOT-353_SC-70-5` | 未 (外形図との照合が残る) |
| ADC (2026-11-23 から基板に直接実装) | ADS8688AIDBTR (C2670630。JLC の実装用の在庫 40 個、$12.6)。ALARM を使わないので ADS8688IDBTR (C527390。在庫 2760 個、$9.2) でも同じ基板で動く | `hat:ADS8688A` (ピン番号はデータシート SBAS680 の DBT のピン表。KiCad 標準の `Analog_ADC:ADS8688` と同じ番号) | `Package_SO:TSSOP-38_4.4x9.7mm_P0.5mm` | 未 (ランドは KiCad 標準。TI の図面 MPDS368 との照合が残る) |

## 受動部品・保護部品

| 部品 | 発注型番 | フットプリント | 照合 |
|---|---|---|---|
| ヒューズ | 0452005.MRL (5 A) | `Fuse:Fuse_Littelfuse-NANO2-451_453` | 済 |
| 12V 入力 TVS | SMBJ24CA (代替 TPSMB2616CA) | `Diode_SMD:D_SMB` | 未 |
| 入力 EMI フィルタ | BLM31KN121SH1 (120 Ω / 100 MHz、6 A、9 mΩ) | `Inductor_SMD:L_1206_3216Metric` | 未 |
| 5V → 降圧入力のショットキー | PMEG4010EH (40 V、1 A) | `Diode_SMD:D_SOD-123F` | 未 |
| 入力の電解コンデンサ | 47 µF 50 V、6.3×7.7 mm (型番は未選定) | `Capacitor_SMD:CP_Elec_6.3x7.7` | 未 |
| アンテナ給電のトランジスタ | BC857B ×2 | `Package_TO_SOT_SMD:SOT-23` | 未 |
| インダクタ 4.7 µH | Coilcraft XAL6060-472MEC (JLC C7421717。2026-12-20 に Würth 74439346047 から替えた。JLC に在庫が無いため。同じパッドに載る。向きは `pcb/docs/spec.md` 3.1 節) | `Inductor_SMD:L_Wuerth_XHMI-6060` | 済 |
| バックアップ電池 | MS621T-FL11E | `hat:Battery_Seiko_MS621T-FL11E_HandSolder` (1 = +、2 = −) | 済 (カタログの端子図から作成。推奨ランドは非公開) |
| 充電用ショットキー | BAS70H | `Diode_SMD:D_SOD-123F` | 未 |
| アンテナのバイアス用インダクタ | LQG15HS47NJ02 | `Inductor_SMD:L_0402_1005Metric` | 未 |
| フェライトビーズ | BLM15HB121SH1 | `Inductor_SMD:L_0402_1005Metric` | 未 |
| スイッチ入力の ESD 用コンデンサ | Samsung CL05B153KB5VPNC (C472435。15 nF 50 V X7R、0402、AEC-Q200、ソフト端子。2026-11-18 に決めた。`pcb/docs/spec.md` 3.6 節) | `Capacitor_SMD:C_0402_1005Metric` | 未 |

ADC のまわりの受動部品 (モジュールをやめて直接載せた分。2026-11-23)。在庫は JLC の実装用の数で、JLCPCB の部品の一覧 (2026-11-22 付け。KiCad の MCP サーバーの
`download_jlcpcb_database` で取り込んだもの) から読んだ。同じ日に jlcsearch の検索で見た数は LCSC (通販) の在庫に近く、実装用の数とは合わなかった
(ADS8688IDBTR 7444 と 2760、YC124-FR-071KL 8015 と 8)。

| 部品 | 発注型番 (LCSC の番号) | JLC の実装用の在庫 | フットプリント | 照合 |
|---|---|---|---|---|
| 入力の 1 kΩ (4 素子のアレイ ×4) | 4D02WGF1001TCE (C2769475、1 %)。代替は 5 % の YC124-JR-071KL (C326869) か 4D02WGJ0102TCE (C25726)。1 % の YC124-FR-071KL は在庫 8 個で使えない | 46835 (代替 154693・133727) | `Resistor_SMD:R_Array_Convex_4x0402` | 未 |
| 入力の 10 nF ×8 (C0G、0402) | GRM1555CYA103JE01D (C1518210、村田、35 V、±5 %)。代替 CGA0402C0G103J250GT (C36911359、HRE、25 V) | 5340 (代替 2305)。0402 の C0G の 10 nF で在庫があるのはこの 2 品だけ | `Capacitor_SMD:C_0402_1005Metric` | 未 |
| REFCAP・REFIO の 22 µF (REFIO は 2026-11-26 に 10 µF 0603 から替えた。前の品は CL10A106MA8NRNC、C96446) | CL21A226MAQNNNE (C45783、25 V X5R、0805、Basic) | 3360923 | `Capacitor_SMD:C_0805_2012Metric` | 未 |
| AVDD・DVDD の 10 µF | CL05A106MP5NUNC (C315248、10 V X5R、0402) | 415202 | `Capacitor_SMD:C_0402_1005Metric` | 未 |
| AVDD・REFCAP の 1 µF | CL05A105KA5NQNC (C52923、25 V X5R、0402、Basic) | 7514754 | `Capacitor_SMD:C_0402_1005Metric` | 未 |
| AVDD のフェライトビーズ | BLM15AG601SN1D (C76884、600 Ω / 100 MHz、300 mA、0.52 Ω) | 1305141 | `Inductor_SMD:L_0402_1005Metric` | 未 |
| SDO の 22 Ω | 0402WGF220JTCE (C25092、Basic) | 4043005 | `Resistor_SMD:R_0402_1005Metric` | 未 |

## コネクタ

| 部品 | 発注型番 | シンボル | フットプリント | 照合 |
|---|---|---|---|---|
| メイン J901 (2026-11-29 から) | JST B40B-PUDSS (PUD、2.0 mm ピッチ、2 × 20、スルーホール、上向き) | `Connector_Generic:Conn_02x20_Odd_Even` | `hat:JST_PUD_B40B-PUDSS_2x20_P2.00mm_Vertical_Tight` (KiCad 標準のフットプリントの写し。外形 (コートヤード) の西の側の余白だけ 0.5 → 0.25 mm に詰めた。パッドは標準のままで径 1.2 mm、穴 0.75 mm) | 未 (JST の図面との照合が残る) |
| 12V 入力 J902 (2026-11-29 から) | JST B02B-XASK-1 (XA、2.5 mm ピッチ、2 ピン、スルーホール、上向き、ボス無し、ロック付き) | `Connector_Generic:Conn_01x02` (1 = +12V、2 = GND) | `Connector_JST:JST_XA_B02B-XASK-1_1x02_P2.50mm_Vertical` | 未 (JST の図面との照合が残る) |
| CAN2 の分岐のコネクタ J903 (2026-12-20) | JST BM04B-GHS-TBT (GH、1.25 mm、4 ピン、面実装、上向き、ロック付き、1 A。JLC C161692)。相手は GHR-04V-S + SSHL-002T-P0.2 (AWG 30〜26。型番は JST の資料で未確認。圧着済みのケーブルが売られている)。面実装なので実装を頼める | `Connector_Generic_MountingPin:Conn_01x04_MountingPin` (1 = +12V、2 = GND、3 = CAN2_L、4 = CAN2_H) | `Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical` | 未 (JST の図面との照合が残る) |
| GNSS USB (2026-12-20 から) | GCT USB4105-GF-A-120 (横向き。JLC C5184243。2026-12-21 に USB4105-GF-A (C3020560、外装の脚 0.95 mm) から替えた: JLC に在庫が無く、脚の長さだけ違う -120 (脚 1.20 mm、同じランド。GCT の図面の品番の表) は jlcsearch で 5,366 個。-060 (脚 0.60 mm、C3025063) は 3,005 個)。それまでは縦向きの USB4145-03-0230-C | `Connector:USB_C_Receptacle_USB2.0_16P` | `hat:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal_Tight` (標準ライブラリの写し。GND のパッド 4 つを 0.1 mm 短くした。DEBIX v2 と同じ物) | 済 |
| GNSS アンテナ (基板端) | Samtec SMA-J-P-H-ST-EM1 | `Connector:Conn_Coaxial` | `Connector_Coaxial:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount` | 済 |
| GNSS アンテナ (垂直) | Würth 60312002114503 | `Connector:Conn_Coaxial` | `Connector_Coaxial:SMA_Wurth_60312002114503_Vertical` | 済 |
| ホストのヘッダ J1 (Pi 5 の 40 ピンの相手) | 2×20、2.54 mm ピッチのソケット (高さ 8.5 mm。`pcb/docs/mechanical.md`) | `Connector_Generic:Conn_02x20_Odd_Even` | `Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical` | 未 |

## コネクタの相手側 (ハーネス)

| コネクタ | ハウジング | 端子 | 適合電線 |
|---|---|---|---|
| メイン J901 (JST PUD) | PUDP-40V-S | SPUD-001T-P0.5 (AWG 26〜22) / SPUD-002T-P0.5 (AWG 28〜24) | AWG 22〜28。1 ピン 3 A (AWG 22 のとき) |
| 12V 入力 J902 (JST XA) | XAP-02V-1 | SXA-001T-P0.6 (AWG 28〜22) か SXA-01T-P0.6 (AWG 24〜20) | AWG 28〜20。3 A (AWG 22・20 のとき) |

定格は JST のカタログの値 (2026-11-29): PUD も XA も 250 V、−25〜+85 ℃。PUD の基板側 (B40B-PUDSS) は長さ 42.0 mm、幅 8.3 mm、高さ 9.6 mm で、足は座面から 3.1 mm (1.6 mm の基板の裏から 1.5 mm 出る)。

圧着の工具: PUD は JST の手動工具 WC-PUD1 (販売店のページで約 580〜720 USD)。DigiKey のフォーラムの適合表は、汎用の圧着工具 Engineer PA-09・PA-21 に SPUD-001T-P0.5 を挙げている (メーカーが認めた組み合わせではない)。XA の工具は、この文書に記録が無い。

2026-11-28 までのメインコネクタは Harwin Gecko G125-MV15005L1P (50 ピン、1.25 mm ピッチ)。費用で替えた: 圧着端子が 1 個 約 1.2〜1.6 USD (ハーネス 1 本に 48 個)、工具 (圧着 Z125-900、ポジショナ Z125-901、抜き差し Z125-902) が約 2,700〜3,000 USD (販売店のページの値段。確かめ直していない)。理由と見送った案は `pcb/docs/spec.md` 4.1 節の「メインコネクタと電源のコネクタ」。

## 注意点

- **USB-C のシェル**: パッド名は `SH` (KiCad のシンボルと同じ)。固定脚 4 本を基板に貫通させてはんだ付けする。型番末尾 0230 は脚の長さ 2.3 mm で、1.6 mm 厚の基板を貫通する。固定脚のスロット幅 0.6 mm は基板メーカーの加工可否を確認する。
- **TPS7A8101**: 標準の `VSON-8-1EP_3x3mm...EP1.65x2.4mm` は別の品種向けで、放熱パッドが合わない。`Texas_DRB0008A` を使う。
- **MS621T**: リフロー不可。フットプリントにペースト層は無く、部品配置ファイルからも除外してある。− 側のタブは電池の下を通るので、その下に露出した銅箔やビアを置かない。
- **J901 (PUD) のフットプリント**: 標準の余白 (0.5 mm) では、本体から 0.5 mm にある ADC の入力の抵抗アレイと外形が重なるので、西の側だけ 0.25 mm にした写しを `pcb/lib/hat.pretty/` に置いてある。本体の東の面は基板の縁 (X 65.0) にそろえてあり、DRC を全部の重さで見ると、外形が基板の縁で切れる警告が 3 件出る (エラーではない)。
- **J902 (XA)**: ロックが付く。はじめは手に入りやすい XH (ロック無し) にしたが、同じ日 (2026-11-29) に XA に替えた。ピッチ (2.5 mm) と定格 (3 A) は XH と同じ。ボス無しの B02B-XASK-1 を使う (ボス付きの B02B-XASK-1-A は基板に位置決めの穴が要る)。本体は XH より奥行きが 0.65 mm 大きい (6.4 mm) ので、位置を 0.8 mm 南へ下げた。1 番 (西のピン) が +12V で、シルクはコネクタの東に、縦向きの「12V」「GND」をピンと同じ順で並べてある。定格 3 A に対して、入力電流の最悪の場合は 9 V で 3.3 A (`pcb/docs/spec.md` 3.1 節)。一時的に定格を超えるのは受け入れると決めた (2026-11-29)。
- **DMT6007LFG**: フットプリントのドレインはパッド 5 の 1 個だけ (6〜8 番は無い)。
