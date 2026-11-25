"""IMU (ST ASM330LHH、6 軸、車載品)。SPI0 を ADC・スイッチ入力 IC と共有する。仕様は docs/spec.md 3.9 節。

ピンと推奨回路はデータシート DocID031239 Rev 3 (表 2 と 6 章) から:
  1 SDO、2・3 RES (VDDIO か GND へ)、4 INT1 (電源投入時は Low か開放。プルアップ禁止)、5 Vdd_IO (100 nF)、6・7 GND、
  8 Vdd (100 nF + 10 µF)、9 INT2、10・11 NC (開放)、12 CS、13 SPC、14 SDI。SPI はモード 3、10 MHz まで。
記号 `hat:ASM330LHH` は tools/gen_symbols.py で作る。フットプリントは同じ外形の ISM330DHCX 用の KiCad 標準品。
"""
from common import C, G, R
from sch import Sheet


def schematic():
    s = Sheet("imu", "IMU: ASM330LHH (SPI0)", 11)
    s.text("IMU: ASM330LHH。SPI0 を ADC・スイッチ入力 IC と共有 (モード 3)。INT1 は電源投入時に Low である必要があるので 100 kΩ で下げる", G(20, 14), 2.0)
    u = s.part("hat:ASM330LHH", "U1101", "ASM330LHHTR", "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y", G(120, 90),
               {1: "_sdo", 2: "GND", 3: "GND", 4: "IMU_INT", 5: "+3V3", 6: "GND", 7: "GND", 8: "+3V3",
                9: None, 10: None, 11: None, 12: "IMU_CS", 13: "MSPI_SCLK", 14: "MSPI_MOSI"})
    u = {"SDA": u[14], "SDO/SA0": u[1], "SCL": u[13], "CS": u[12], "INT1": u[4], "VDD": u[8], "VDDIO": u[5]}
    row = lambda name: u[name].y / 127
    # SPI
    s.wire(G(70, row("SDA")), u["SDA"])
    s.port("MSPI_MOSI", "input", G(70, row("SDA")), "l")
    s.wire(G(70, row("SCL")), u["SCL"])
    s.port("MSPI_SCLK", "input", G(70, row("SCL")), "l")
    r = R(s, "R1102", "33", G(98, row("SDO/SA0")), "l", "_sdo", "MSPI_MISO")
    s.wire(u["SDO/SA0"], r[1])
    s.wire(r[2], G(70, row("SDO/SA0")))
    s.port("MSPI_MISO", "output", G(70, row("SDO/SA0")), "l")
    # CS と INT1 は、ほかの線より西まで伸ばして、そこにプルアップとプルダウンを置く
    s.wire(G(36, row("CS")), u["CS"])
    s.port("IMU_CS", "input", G(36, row("CS")), "l")
    r = R(s, "R1101", "10k", G(48, row("CS") - 6), "d", "+3V3", "IMU_CS", side="l")
    s.wire(G(36, row("INT1")), u["INT1"])
    s.port("IMU_INT", "output", G(36, row("INT1")), "l")
    r = R(s, "R1103", "100k", G(56, row("INT1")), "d", "IMU_INT", "GND", side="l")
    # 電源: Vdd に 100 nF と 10 µF、Vdd_IO に 100 nF
    s.wire(u["VDD"], G(118, 64), G(140, 64))
    s.wire(u["VDDIO"], G(120, 64))
    s.power("+3V3", G(130, 64))
    C(s, "C1101", "100n", G(108, 64), "d", "+3V3", "GND", side="l")
    s.wire(G(108, 64), G(118, 64))
    C(s, "C1102", "10u", G(140, 64), "d", "+3V3", "GND", fp="C0603")
    C(s, "C1103", "100n", G(130, 64), "d", "+3V3", "GND")
    return s


# ---------------------------------------------------------------- 基板 (これから)
PLACE = {}
ROUTES = []
DEFER = set()
PORTS = {}
