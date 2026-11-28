"""ホスト (Raspberry Pi 5 の 40 ピンヘッダ) と、そのそばの部品: SPI0 の直列抵抗 (アレイ RN1)、HAT の ID EEPROM。
ピン配置は docs/pinmap-rpi5.md。"""
from common import C, G, R, TP
from sch import Sheet

J1 = {
    1: None,                                      # Pi の 3.3 V (1 本目)。つながない (ID EEPROM は、すぐ南に置けた 17 番から取る)
    2: "+5V", 3: "HDR_GPIO2", 4: "+5V", 5: "HDR_GPIO3", 6: "GND", 7: "GNSS_SPI_CS", 8: "GNSS_UART_TX", 9: "GND",
    10: "GNSS_UART_RX", 11: "CAN2_CS", 12: "CAN1_CS", 13: "GNSS_RESET", 14: "GND", 15: "GNSS_EXTINT", 16: "GNSS_PPS",
    17: "+3V3_PI",                                # Pi の 3.3 V (2 本目)。ID EEPROM の電源だけ
    18: "CAN2_INT", 19: "HDR_MSPI_MOSI", 20: "GND", 21: "MSPI_MISO", 22: "CAN1_INT", 23: "HDR_MSPI_SCLK", 24: "HDR_ADC_CS",
    25: "GND", 26: "GNSS_SPI_CLK", 27: "ID_SD", 28: "ID_SC", 29: "GNSS_SPI_MISO", 30: "GND", 31: "GNSS_SPI_MOSI",
    32: "IMU_INT", 33: "SW_INT", 34: "GND", 35: "CAN_SPI_MISO", 36: "IMU_CS", 37: "HDR_SW_CS", 38: "CAN_SPI_MOSI",
    39: "GND", 40: "CAN_SPI_SCK",
}
# SPI0 の直列抵抗のアレイ (k 番の向かいが 9 − k 番)。1〜4 番がヘッダの側
RN1 = {1: "HDR_SW_CS", 8: "SW_CS", 2: "HDR_MSPI_SCLK", 7: "MSPI_SCLK", 3: "HDR_MSPI_MOSI", 6: "MSPI_MOSI", 4: "HDR_ADC_CS", 5: "ADC_CS"}
# このシートの中だけで使うネット (ヘッダのピンにはラベルが付く)
LOCAL = {"+3V3_PI", "HDR_MSPI_MOSI", "HDR_MSPI_SCLK", "HDR_ADC_CS", "HDR_SW_CS", "ID_SD", "ID_SC", "HDR_GPIO2", "HDR_GPIO3"}
# ホストから見た向き
OUTPUTS = {"GNSS_SPI_CS", "GNSS_UART_TX", "CAN1_CS", "CAN2_CS", "GNSS_RESET", "GNSS_EXTINT", "GNSS_SPI_CLK", "GNSS_SPI_MOSI",
           "CAN_SPI_MOSI", "CAN_SPI_SCK", "IMU_CS"}
BIDIR = {"GPIO2", "GPIO3"}


def schematic():
    s = Sheet("host", "ホストのヘッダ (Raspberry Pi 5 の 40 ピン) とそのそばの部品", 12, paper="A3")
    s.side_gnd = True
    s.text("ホストのヘッダ: Raspberry Pi 5 の 40 ピン (2 × 20、2.54 mm ピッチ)。2・4 番から Pi へ 5 V を給電する", G(20, 14), 2.5)
    j = s.part("Connector_Generic:Conn_02x20_Odd_Even", "J1", "RPI_40PIN",
               "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical", G(160, 110), J1)
    for pin, net in J1.items():
        if net is None or net in LOCAL or net in ("GND", "+5V"):
            continue
        left = pin % 2 == 1
        end = G(128 if left else 198, j[pin].y / 127)
        s.wire(j[pin], end)
        shape = "bidirectional" if net in BIDIR else "output" if net in OUTPUTS else "input"
        s.port(net, shape, end, "l" if left else "r")

    # SPI0 の直列抵抗: 4 素子のアレイ RN1 (DEBIX v2 と同じ品・同じ位置。2026-11-28 に 0402 ×4 の R1〜R4 から替えた)。
    # 西の縦の幹線の途中 (電解コンデンサの裏) に置く。ヘッダから約 13 mm
    s.text("SPI0 の直列抵抗 (駆動側の終端)。4 素子のアレイ。西の縦の幹線の途中に置く", G(214, 46), 1.8)
    for rot in (0, 90, 180, 270):
        rn = s.part("Device:R_Pack04", "RN1", "33", "Resistor_SMD:R_Array_Convex_4x0402", G(232, 68), RN1, rot=rot,
                    fields=((0, -6.4), (0, 5.2)))
        if rn[1].x < rn[8].x and rn[1].y == rn[8].y:
            break
        s.parts.remove(rn)
    for k in range(1, 5):
        a, b = RN1[k], RN1[9 - k]
        y = rn[k].y / 127
        s.wire(G(214, y), rn[k])
        s.label(a, G(215, y))
        s.wire(rn[9 - k], G(250, y))
        s.port(b, "output", G(250, y), "r")

    # メインコネクタへ出る GPIO2・GPIO3 (I2C1) の保護の直列抵抗。Pi 側のプルアップは 1.8 kΩ なので、
    # 外の機器が Low に引いたときに 0.68 V (3.3 V × 470 / 2270) で収まる 470 Ω にする (1 kΩ だと 1.18 V で I2C の Low にならない)
    s.text("メインコネクタへ出る GPIO2・GPIO3 の保護の直列抵抗 (ハーネスから入る電流を抑える)", G(214, 96), 1.8)
    for i, (ref, a, b) in enumerate((("R8", "HDR_GPIO2", "GPIO2"), ("R9", "HDR_GPIO3", "GPIO3"))):
        y = 106 + 8 * i
        r = R(s, ref, "470", G(232, y), "r", a, b)
        s.wire(G(214, y), r[1])
        s.label(a, G(215, y))
        s.wire(r[2], G(250, y))
        s.port(b, "bidirectional", G(250, y), "r")

    # HAT の ID EEPROM (Pi の 3.3 V で動かす。ID_SD・ID_SC は Pi が起動時に読む専用の I2C)
    s.text("HAT の ID EEPROM: CAT24C32 (アドレス 0x50)。Pi の 17 番ピンの 3.3 V で動かす。WP は 1 kΩ で上げてテストパッドに出す", G(30, 46), 1.8)
    u = s.part("Memory_EEPROM:CAT24C256", "U1", "CAT24C32YI-GT3", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm", G(70, 70),
               {"A0": "GND", "A1": "GND", "A2": "GND", "GND": "GND", "SDA": "ID_SD", "SCL": "ID_SC", "WP": "_wp", "VCC": "+3V3_PI"})
    s.wire(u["VCC"], G(70, 56), G(104, 56))
    s.label("+3V3_PI", G(71, 56))
    s.flag(G(100, 56))
    c = C(s, "C1", "100n", G(60, 56), "d", "+3V3_PI", "GND", side="l")
    s.wire(c[1], G(70, 56))
    r5 = R(s, "R5", "3.9k", G(84, 56), "d", "+3V3_PI", "ID_SD")
    s.wire(u["SDA"], G(84, 68), r5[2])
    s.wire(G(84, 68), G(110, 68))
    s.label("ID_SD", G(100, 68))
    r6 = R(s, "R6", "3.9k", G(92, 56), "d", "+3V3_PI", "ID_SC")
    s.wire(u["SCL"], G(92, 70), r6[2])
    s.wire(G(92, 70), G(110, 70))
    s.label("ID_SC", G(100, 70))
    r7 = R(s, "R7", "1k", G(104, 56), "d", "+3V3_PI", "_wp")
    s.wire(u["WP"], G(104, 72), r7[2])
    TP(s, "TP1", "ID_WP", G(110, 72), "r", "_wp")
    s.wire(G(104, 72), G(110, 72))
    return s


# ---------------------------------------------------------------- 基板
# 位置の決まっている部品: J1 (裏面)。n 番ピンは X = 8.37 + 2.54 × ((n − 1) // 2)、奇数番 (内側の列) Y 51.23、偶数番 (外側の列) Y 53.77。
# パッドは直径 1.7 mm なので、隣のピンとのすき間は 0.84 mm (0.15 mm の線が 2 本通る)。座標は全部、基板座標で書く。
#
# ヘッダのまわりの通り道 (どの層も同じ形):
#   ピンの列のあいだ (X = 9.64 + 2.54 k): 南北に 2 本 (中心から ±0.15)
#   2 列のあいだ (Y 52.35・52.65): 東西に 2 本
#   外側の列の北 (Y 54.9・55.2・55.5): 東西に 3 本
# 部品面のヘッダのすぐ南 (Y 48.2〜50.1) は +5V の太い線なので、信号は内層 2 と裏面で南へ下りる。


def P(x, y):
    return ("abs", round(x, 4), round(y, 4))


def pin(k):
    """ヘッダのピンの中心 (基板座標)。"""
    return (round(8.37 + 2.54 * ((k - 1) // 2), 2), 51.23 if k % 2 else 53.77)


# SPI0 の直列抵抗のアレイ RN1 (裏面、電解コンデンサ C103 の裏。DEBIX v2 と同じ位置)。北の列 (1〜4 番、ヘッダ側) が西から
# SW_CS・SCLK・MOSI・ADC_CS、南の列 (8〜5 番) が幹線側。内層 2 とのビアは千鳥に置く
RN_X = {"SW_CS": 32.5, "MSPI_SCLK": 33.0, "MSPI_MOSI": 33.5, "ADC_CS": 34.0}
RN_N = {"MSPI_SCLK": 39.3, "MSPI_MOSI": 39.9}                      # 北のビアの Y (SW_CS と ADC_CS は裏面のまま来る)
RN_SV = {"SW_CS": (32.5, 36.3), "MSPI_SCLK": (33.25, 36.9), "MSPI_MOSI": (33.75, 36.3), "ADC_CS": (34.25, 36.9)}
RN_STUB = {"SW_CS": [], "MSPI_SCLK": [(33.0, 37.3), (33.25, 37.05)], "MSPI_MOSI": [(33.5, 37.35), (33.75, 37.1)],
           "ADC_CS": [(34.0, 37.4), (34.25, 37.15)]}
RN_PIN = {"SW_CS": 1, "MSPI_SCLK": 2, "MSPI_MOSI": 3, "ADC_CS": 4}
# ヘッダのピン → RN1 の北のビア (内層 2)。SCLK は MOSI の西へ回り、斜め (x + y = 一定) に東へ寄る
SPI_IN = {
    # SCLK (23 番、内側): 2 列のあいだ (Y 52.35) を西へ行き、17・18 番と 19・20 番のあいだを南へ
    "MSPI_SCLK": [pin(23), (35.19, 52.35), (30.41, 52.35), (30.11, 52.05), (30.11, 46.85), (31.65, 45.31), (31.65, 44.4),
                  (33.0, 43.05), (33.0, 39.3)],
    # MOSI (19 番、内側): 真南へ
    "MSPI_MOSI": [pin(19), (31.23, 50.0), (31.95, 49.28), (31.95, 44.6), (33.5, 43.05), (33.5, 39.9)],
}
# 裏面のまま RN1 まで行く 2 本 (ビア無し):
# SW_CS (37 番、内側): 35・36 番と 37・38 番のあいだを北へ抜け、外側の列の北 (Y 54.9) を西へ。17・18 番と 19・20 番のあいだを南へ下り、
#   RN1 の 1 番へ
SW_CS_IN = [pin(37), (52.97, 52.35), (52.82, 52.5), (52.82, 54.6), (52.52, 54.9), (30.41, 54.9), (30.11, 54.6), (30.11, 49.6),
            (32.5, 47.21), (32.5, 39.2)]
# ADC_CS (24 番、外側): 21・22 番と 23・24 番のあいだを南へ抜けて西へ寄り、ビーズ FB101 の西 (X 33.3) を RN1 の 4 番まで
ADC_CS_IN = [pin(24), (35.04, 52.5), (35.04, 50.05), (34.74, 49.75), (33.6, 49.75), (33.3, 49.45), (33.3, 41.0), (34.0, 40.3)]

# ID EEPROM (裏面、ヘッダの 27・28 番の真南。+12V の太い線を内層 2 へ移して空けた所)。向きは回転 0:
#   西の列 (下から SDA・SCL・WP・VCC)、東の列 (上から A0・A1・A2・GND = 全部 GND)。
#   ID_SD・ID_SC はヘッダから IC の胴の下へ入り、パッドの内側の端につなぐ。電源・プルアップ・WP は西の端から。
UX, UY = 41.9, 47.66
PLACE = {
    "RN1": ("abs", 33.25, 38.2, 90, "B"),
    "U1": ("abs", UX, UY, 0, "B"),
    # 西の端の小物 (裏面)。3 段: 下から R5 (SDA のプルアップ)、R6 (SCL のプルアップ)、R7 (WP のプルアップ)。
    # R5・R6 は東のパッドが信号、R7 は東のパッドが +3V3_PI (すぐ東が VCC のパッド)。C1 はその西 (東のパッドが GND)
    "R5": ("abs", 37.05, 46.6, 180, "B"), "R6": ("abs", 37.05, 47.56, 180, "B"), "R7": ("abs", 37.05, 48.66, 0, "B"),
    "C1": ("abs", 35.2, 48.7, 180, "B"),
    # GPIO2・GPIO3 の保護の 470 Ω: メインコネクタの東の縁 (裏面)。1 番ピン (ヘッダの側) が北。
    # ヘッダからの線は東の縁を回って来る (trunks.py。DEBIX v2 の ONOFF・SYS_nRST と同じ道)
    "R8": ("abs", 63.9, 42.7, 90, "B"), "R9": ("abs", 63.3, 39.2, 90, "B"),
}
HUB = (35.0, 47.75)      # +3V3_PI が部品面から裏面へ下りるビア (17 番ピンから部品面で来る。trunks.py)


def _spi_in():
    rows = []
    for net, pts in SPI_IN.items():
        x = RN_X[net]
        rows += [("path", "HDR_" + net, [P(*q) for q in pts], 0.15, "I"),
                 ("via", "HDR_" + net, P(x, RN_N[net])), ("path", "HDR_" + net, [P(x, RN_N[net]), f"RN1.{RN_PIN[net]}"], 0.2, "B")]
    rows.append(("path", "HDR_SW_CS", [P(*q) for q in SW_CS_IN] + ["RN1.1"], 0.15, "B"))
    rows.append(("path", "HDR_ADC_CS", [P(*q) for q in ADC_CS_IN] + ["RN1.4"], 0.15, "B"))
    for net in RN_X:
        rows += [("via", net, P(*RN_SV[net])),
                 ("path", net, [f"RN1.{9 - RN_PIN[net]}"] + [P(*q) for q in RN_STUB[net]] + [P(*RN_SV[net])], 0.15, "B")]
    # アレイのビアのそばに置ける GND のビアは、東のこの 1 か所だけ (西は内層 2 の幹線、北と東は電源入力の部品)
    rows.append(("via", "GND", P(35.3, 36.5)))
    return rows


ROUTES = _spi_in() + [
    # ---- ID EEPROM の信号: 28 番 (ID_SC) は 25・26 番と 27・28 番のあいだを南へ、27 番 (ID_SD) は真南へ。胴の下でパッドの内側の端へ
    ("path", "ID_SC", [P(*pin(28)), P(40.12, 52.5), P(40.12, 47.635), P(39.82, 47.335), "U1.6"], 0.15, "B"),
    ("path", "ID_SD", [P(*pin(27)), P(41.39, 47.5), P(40.575, 46.685), "U1.5"], 0.15, "B"),
    # 東の列 (A0〜A2 と GND) は胴の下でまとめて、C114 の GND のビア (43.1, 48.0) へ
    ("path", "GND", ["U1.1", ("U1.1", -1.0, 0.0), ("U1.4", -1.0, 0.0), "U1.4"], 0.2, "B"),
    ("path", "GND", ["U1.2", ("U1.2", -1.0, 0.0)], 0.2, "B"), ("path", "GND", ["U1.3", ("U1.3", -1.0, 0.0)], 0.2, "B"),
    ("path", "GND", [("U1.2", -1.0, 0.0), P(43.1, 48.0)], 0.2, "B"),
    # ---- 西の端: プルアップと WP、電源
    ("path", "ID_SD", ["R5.2", "U1.5"], 0.2, "B"),
    ("path", "ID_SC", ["R6.2", P(38.0, 47.56), "U1.6"], 0.2, "B"),
    ("path", "+3V3_PI", ["R7.1", "U1.8"], 0.3, "B"),
    ("path", "_wp", ["R7.2", P(36.25, 48.33), P(36.47, 48.11), P(38.1, 48.11), "U1.7"], 0.15, "B"),
    ("path", "+3V3_PI", ["R5.1", "R6.1"], 0.2, "B"),
    ("via", "+3V3_PI", P(*HUB)),
    ("path", "+3V3_PI", [P(*HUB), P(35.33, 47.42), P(36.54, 47.42)], 0.2, "B"),
    # 北の段 (Y 49.3) を東へ行って、R7 の東のパッドへ上から入る。途中で C1
    ("path", "+3V3_PI", [P(*HUB), P(35.0, 48.7), "C1.1"], 0.2, "B"),
    ("path", "+3V3_PI", [P(35.0, 48.7), P(35.0, 49.0), P(35.3, 49.3), P(37.53, 49.3), "R7.1"], 0.2, "B"),
    ("via", "GND", P(35.85, 48.0)), ("path", "GND", ["C1.2", P(35.85, 48.0)], 0.2, "B"),
]
DEFER = {"+5V", "GPIO2", "GPIO3", "HDR_GPIO2", "HDR_GPIO3", "+3V3_PI"}
PORTS = {**{net: (P(*RN_SV[net]), "I") for net in RN_X}}
