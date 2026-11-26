"""ホスト (Raspberry Pi 5 の 40 ピンヘッダ) と、そのそばの部品: SPI0 の直列抵抗、HAT の ID EEPROM。
ピン配置は docs/pinmap-rpi5.md。"""
from common import C, G, R, TP
from sch import Sheet

J1 = {
    1: "+3V3_PI", 2: "+5V", 3: "HDR_GPIO2", 4: "+5V", 5: "HDR_GPIO3", 6: "GND", 7: "GNSS_SPI_CS", 8: "GNSS_UART_TX", 9: "GND",
    10: "GNSS_UART_RX", 11: "CAN2_CS", 12: "CAN1_CS", 13: "GNSS_RESET", 14: "GND", 15: "GNSS_EXTINT", 16: "GNSS_PPS",
    17: None,                                     # Pi の 3.3 V (2 本目)。つながない
    18: "CAN2_INT", 19: "HDR_MSPI_MOSI", 20: "GND", 21: "MSPI_MISO", 22: "CAN1_INT", 23: "HDR_MSPI_SCLK", 24: "HDR_ADC_CS",
    25: "GND", 26: "GNSS_SPI_CLK", 27: "ID_SD", 28: "ID_SC", 29: "GNSS_SPI_MISO", 30: "GND", 31: "GNSS_SPI_MOSI",
    32: "IMU_INT", 33: "SW_INT", 34: "GND", 35: "CAN_SPI_MISO", 36: "IMU_CS", 37: "HDR_SW_CS", 38: "CAN_SPI_MOSI",
    39: "GND", 40: "CAN_SPI_SCK",
}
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

    # SPI0 の直列抵抗 (ヘッダのそばに置く)
    s.text("SPI0 の直列抵抗 (駆動側の終端。ヘッダのそばに置く)", G(214, 46), 1.8)
    for i, (ref, a, b) in enumerate((("R1", "HDR_MSPI_SCLK", "MSPI_SCLK"), ("R2", "HDR_MSPI_MOSI", "MSPI_MOSI"),
                                     ("R3", "HDR_ADC_CS", "ADC_CS"), ("R4", "HDR_SW_CS", "SW_CS"))):
        y = 56 + 8 * i
        r = R(s, ref, "33", G(232, y), "r", a, b)
        s.wire(G(214, y), r[1])
        s.label(a, G(215, y))
        s.wire(r[2], G(250, y))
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
    s.text("HAT の ID EEPROM: CAT24C32 (アドレス 0x50)。Pi の 1 番ピンの 3.3 V で動かす。WP は 1 kΩ で上げてテストパッドに出す", G(30, 46), 1.8)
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


# ---------------------------------------------------------------- 基板 (これから)
PLACE = {}
ROUTES = []
DEFER = set()
PORTS = {}
