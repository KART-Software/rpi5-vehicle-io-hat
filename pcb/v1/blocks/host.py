"""ホスト (Raspberry Pi 5 の 40 ピンヘッダ) と、そのそばの部品: SPI0 の直列抵抗 (アレイ RN1)、GPIO2・GPIO3 の保護の直列抵抗。
HAT の ID EEPROM は載せない (2026-11-28。理由は docs/spec.md)。27・28 番 (ID_SD・ID_SC) は HAT の決まりどおり何もつながない。
ピン配置は docs/pinmap-rpi5.md。"""
from common import G, R
from sch import Sheet

J1 = {
    1: None,                                      # Pi の 3.3 V。つながない (HAT の 3.3 V は 5 V から自分で作る)
    # GPIO として使うピン (CS、割り込み、RESET、PPS) は、基板の通り道に合わせて 2026-11-28 に割り当て直した (trunks.py の _header)。
    # SPI0・SPI1・SPI3・UART0 のピンはハードウェアで決まっているので動かしていない
    2: "+5V", 3: "HDR_GPIO2", 4: "+5V", 5: "HDR_GPIO3", 6: "GND", 7: "GNSS_RESET", 8: "GNSS_UART_TX", 9: "GND",
    10: "GNSS_UART_RX", 11: "GNSS_SPI_CS", 12: "GNSS_PPS", 13: "GNSS_EXTINT", 14: "GND", 15: "CAN1_CS", 16: "CAN2_CS",
    17: None,                                     # Pi の 3.3 V (2 本目)。つながない
    18: "IMU_CS", 19: "HDR_MSPI_MOSI", 20: "GND", 21: "MSPI_MISO", 22: "HDR_SW_CS", 23: "HDR_MSPI_SCLK", 24: "HDR_ADC_CS",
    25: "GND", 26: "GNSS_SPI_CLK", 27: None, 28: None, 29: "GNSS_SPI_MISO", 30: "GND", 31: "GNSS_SPI_MOSI",
    32: "SW_INT", 33: "CAN1_INT", 34: "GND", 35: "CAN_SPI_MISO", 36: "CAN2_INT", 37: "IMU_INT", 38: "CAN_SPI_MOSI",
    39: "GND", 40: "CAN_SPI_SCK",
}
# SPI0 の直列抵抗のアレイ (k 番の向かいが 9 − k 番)。1〜4 番がヘッダの側
RN1 = {1: "HDR_SW_CS", 8: "SW_CS", 2: "HDR_MSPI_SCLK", 7: "MSPI_SCLK", 3: "HDR_MSPI_MOSI", 6: "MSPI_MOSI", 4: "HDR_ADC_CS", 5: "ADC_CS"}
# このシートの中だけで使うネット (ヘッダのピンにはラベルが付く)
LOCAL = {"HDR_MSPI_MOSI", "HDR_MSPI_SCLK", "HDR_ADC_CS", "HDR_SW_CS", "HDR_GPIO2", "HDR_GPIO3"}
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

    # メインコネクタへ出る GPIO2・GPIO3 (I2C1) の保護の直列抵抗。Pi 側のプルアップは 1.8 kΩ、Pi の Low の上限は 0.8 V。
    # 220 Ω なら、外の機器が 0 V まで引いて 0.36 V (3.3 V × 220 / 2020)、機器の Low が 0.4 V でも 0.72 V。
    # 470 Ω (2026-11-30 まで) は 0.68 V / 1.00 V で、機器の Low の電圧を入れると上限を超えた
    s.text("メインコネクタへ出る GPIO2・GPIO3 の保護の直列抵抗 (ハーネスから入る電流を抑える)", G(214, 96), 1.8)
    for i, (ref, a, b) in enumerate((("R8", "HDR_GPIO2", "GPIO2"), ("R9", "HDR_GPIO3", "GPIO3"))):
        y = 106 + 8 * i
        r = R(s, ref, "220", G(232, y), "r", a, b)
        s.wire(G(214, y), r[1])
        s.label(a, G(215, y))
        s.wire(r[2], G(250, y))
        s.port(b, "bidirectional", G(250, y), "r")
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
# ヘッダのピン → RN1 の北のビア (内層 2)。SCLK は MOSI の西へ回り、斜め (x + y = 一定) に東へ寄る。
# 斜めの 2 本は MISO (trunks.py。x + y = 77.95) に 0.3 mm で寄せて、南西側を CAN1 の CS と IMU・SW_INT の 4 本に空ける
SPI_IN = {
    # SCLK (23 番、内側): 2 列のあいだ (Y 52.35) を西へ行き、17・18 番と 19・20 番のあいだを南へ
    "MSPI_SCLK": [pin(23), (35.19, 52.35), (30.41, 52.35), (30.11, 52.05), (30.11, 46.85), (33.0, 43.96), (33.0, 39.3)],
    # MOSI (19 番、内側): 真南へ
    "MSPI_MOSI": [pin(19), (31.23, 50.0), (31.95, 49.28), (31.95, 45.57), (33.5, 44.02), (33.5, 39.9)],
}
# 裏面のまま RN1 まで行く線 (ビア無し)。SW_CS (22 番) は trunks.py の _header() にある
# ADC_CS (24 番、外側): 21・22 番と 23・24 番のあいだを南へ抜けて西へ寄り、ビーズ FB101 の西 (X 33.3) を RN1 の 4 番まで
ADC_CS_IN = [pin(24), (35.04, 52.5), (35.04, 50.05), (34.74, 49.75), (33.6, 49.75), (33.3, 49.45), (33.3, 41.0), (34.0, 40.3)]

PLACE = {
    "RN1": ("abs", 33.25, 38.2, 90, "B"),
    # GPIO2・GPIO3 の保護の 220 Ω: メインコネクタの東の縁 (裏面)。1 番ピン (ヘッダの側) が北。
    # ヘッダからの線は東の縁を回って来る (trunks.py。DEBIX v2 の ONOFF・SYS_nRST と同じ道)
    # GPIO2・GPIO3 の保護抵抗: メインコネクタの 39・40 番 (南の端、Y 9) のすぐ東。2 番 (コネクタの側) が西
    "R8": ("abs", 62.75, 9.0, 0, "B"), "R9": ("abs", 62.75, 7.6, 0, "B"),
}


def _spi_in():
    rows = []
    for net, pts in SPI_IN.items():
        x = RN_X[net]
        rows += [("path", "HDR_" + net, [P(*q) for q in pts], 0.15, "I"),
                 ("via", "HDR_" + net, P(x, RN_N[net])), ("path", "HDR_" + net, [P(x, RN_N[net]), f"RN1.{RN_PIN[net]}"], 0.2, "B")]
    for net in RN_X:
        if net == "ADC_CS":
            rows.append(("path", "HDR_ADC_CS", [P(*q) for q in ADC_CS_IN] + ["RN1.4"], 0.15, "B"))
            continue                # ADC_CS は南のビアを打たず、裏面のまま ADC へ行く (trunks.py。2026-11-30)
        rows += [("via", net, P(*RN_SV[net])),
                 ("path", net, [f"RN1.{9 - RN_PIN[net]}"] + [P(*q) for q in RN_STUB[net]] + [P(*RN_SV[net])], 0.15, "B")]
    # アレイのビアのそばに置ける GND のビアは、東のこの 1 か所だけ (西は内層 2 の幹線、北と東は電源入力の部品)
    rows.append(("via", "GND", P(35.3, 36.4)))      # 2026-11-30: 0.1 mm 南へ (すぐ北を ADC_CS が裏面で東へ通る。trunks.py)
    return rows


ROUTES = _spi_in()
DEFER = {"+5V", "GPIO2", "GPIO3", "HDR_GPIO2", "HDR_GPIO3", "HDR_SW_CS"}
PORTS = {**{net: (P(*RN_SV[net]), "I") for net in RN_X}}
