"""IMU (ST ASM330LHH、6 軸、車載品)。SPI0 を ADC・スイッチ入力 IC と共有する。仕様は docs/spec.md 3.9 節。

ピンと推奨回路はデータシート DocID031239 Rev 3 (表 2 と 6 章) から:
  1 SDO、2・3 RES (VDDIO か GND へ)、4 INT1 (電源投入時は Low か開放。プルアップ禁止)、5 Vdd_IO (100 nF)、6・7 GND、
  8 Vdd (100 nF + 10 µF)、9 INT2、10・11 NC (開放)、12 CS、13 SPC、14 SDI。SPI はモード 3、10 MHz まで。
CS が High のあいだは I2C の回路が動いている (初期設定) ので、クロックを OR ゲート (74LVC1G32) で止める。理由は docs/spec.md 3.9 節。
記号 `hat:ASM330LHH` は tools/gen_symbols.py で作る。フットプリントは同じ外形の ISM330DHCX 用の KiCad 標準品。
"""
from common import C, G, R
from sch import Sheet


def schematic():
    s = Sheet("imu", "IMU: ASM330LHH (SPI0)", 11)
    s.text("IMU: ASM330LHH。SPI0 を ADC・スイッチ入力 IC と共有 (モード 3)。INT1 は電源投入時に Low である必要があるので 100 kΩ で下げる", G(20, 14), 2.0)
    s.text("U1102: IMU に入るクロックを「SCLK または CS」にする。CS が High のあいだクロックを止めて、ほかの IC との通信を I2C と読み違えさせない", G(20, 20), 2.0)
    u = s.part("hat:ASM330LHH", "U1101", "ASM330LHHTR", "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y", G(120, 90),
               {1: "_sdo", 2: "GND", 3: "GND", 4: "IMU_INT", 5: "+3V3", 6: "GND", 7: "GND", 8: "+3V3",
                9: None, 10: None, 11: None, 12: "IMU_CS", 13: "_spc", 14: "MSPI_MOSI"})
    u = {"SDA": u[14], "SDO/SA0": u[1], "SCL": u[13], "CS": u[12], "INT1": u[4], "VDD": u[8], "VDDIO": u[5]}
    row = lambda name: u[name].y / 127
    # SPI。MOSI と MISO は直結、クロックは OR ゲート U1102 を通す
    s.wire(G(70, row("SDA")), u["SDA"])
    s.port("MSPI_MOSI", "input", G(70, row("SDA")), "l")
    r = R(s, "R1102", "33", G(98, row("SDO/SA0")), "l", "_sdo", "MSPI_MISO")
    s.wire(u["SDO/SA0"], r[1])
    s.wire(r[2], G(70, row("SDO/SA0")))
    s.port("MSPI_MISO", "output", G(70, row("SDO/SA0")), "l")
    # クロックのゲート: SPC = SCLK または CS。CS が High のあいだ SPC は High のまま動かないので、ADC とスイッチ入力 IC の通信
    # (モード 1) を IMU の I2C の回路が読めない。ピンは Nexperia のデータシート (表 3): 1 B、2 A、3 GND、4 Y、5 VCC
    g = s.part("74xGxx:74LVC1G32", "U1102", "74LVC1G32GW", "Package_TO_SOT_SMD:SOT-353_SC-70-5", G(84, 108),
               {1: "MSPI_SCLK", 2: "IMU_CS", 3: "GND", 4: "_spc", 5: "+3V3"})
    s.wire(G(64, g[1].y / 127), g[1])
    s.port("MSPI_SCLK", "input", G(64, g[1].y / 127), "l")
    s.wire(g[4], G(104, row("SCL")), u["SCL"])
    s.wire(g[5], G(84, 98), G(96, 98))
    s.power("+3V3", G(90, 98))
    C(s, "C1104", "100n", G(96, 98), "d", "+3V3", "GND")
    # CS と INT1 は IC の脇で南へ下ろし、ゲートの下を西へ伸ばして、そこにプルアップとプルダウンを置く
    s.wire(u["CS"], G(106, row("CS")), G(106, 122), G(36, 122))
    s.port("IMU_CS", "input", G(36, 122), "l")
    s.wire(G(68, 122), G(68, g[2].y / 127), g[2], bend="vh")
    r = R(s, "R1101", "10k", G(48, 116), "d", "+3V3", "IMU_CS", side="l")
    s.wire(u["INT1"], G(108, row("INT1")), G(108, 130), G(36, 130))
    s.port("IMU_INT", "output", G(36, 130), "l")
    r = R(s, "R1103", "100k", G(56, 130), "d", "IMU_INT", "GND", side="l")
    # 電源: Vdd に 100 nF と 10 µF、Vdd_IO に 100 nF
    s.wire(u["VDD"], G(118, 64), G(140, 64))
    s.wire(u["VDDIO"], G(120, 64))
    s.power("+3V3", G(130, 64))
    C(s, "C1101", "100n", G(108, 64), "d", "+3V3", "GND", side="l")
    s.wire(G(108, 64), G(118, 64))
    C(s, "C1102", "10u", G(140, 64), "d", "+3V3", "GND", fp="C0603")
    C(s, "C1103", "100n", G(130, 64), "d", "+3V3", "GND")
    return s


# ---------------------------------------------------------------- 基板
# 部品面、南の縁の中ほど (X 31〜36、Y 2〜9。西の縦の幹線の南の端のすぐ東で、SPI0 の線が南へ下りる X 36.7〜38.1 のすぐ西)。座標は基板座標。
# IMU (U1101) は回転 180: 西の列が上から VDD・INT2・NC・NC、東の列が上から INT1・GND・GND・SDO、
#   北の列が西から GND・GND・VDDIO、南の列が西から CS・SPC・SDI。
# OR ゲート (U1102) は IMU の真南で回転 90: 北の列が西から VCC・Y、南の列が西から B (SCLK)・A (CS)・GND。Y は真北の SPC へ。


def P(x, y):
    return ("abs", round(x, 4), round(y, 4))


UX, UY = 33.5, 6.0
PLACE = {
    "U1101": ("abs", UX, UY, 180, "F"), "U1102": ("abs", 32.85, 3.0, 90, "F"),
    # 西: Vdd の 100 nF (南のパッドが +3V3、Vdd の足と同じ高さ) と 10 µF (北のパッドが +3V3)、ゲートの 100 nF (南のパッドが +3V3)
    "C1101": ("abs", 31.25, 7.23, 90, "F"), "C1102": ("abs", 31.0, 4.8, 270, "F"), "C1104": ("abs", 31.25, 2.35, 90, "F"),
    "C1103": ("abs", 34.0, 8.45, 90, "F"),             # Vdd_IO の 100 nF (IMU の真北)
    "R1102": ("abs", 36.2, 5.25, 0, "F"),              # SDO の直列 33 Ω (西のパッドが IMU の側)
    "R1103": ("abs", 36.2, 6.75, 0, "F"),              # INT1 のプルダウン
    "R1101": ("abs", 31.2, 0.95, 0, "F"),              # CS のプルアップ (ゲートの南西。東のパッドが CS)
}
ROUTES = [
    ("path", "_spc", ["U1102.4", "U1101.13"], 0.15, "F"),
    ("path", "IMU_CS", ["U1101.12", P(33.0, 4.7), P(32.85, 4.55), "U1102.2"], 0.15, "F"),
    ("path", "IMU_CS", ["U1102.2", P(32.85, 1.45), P(32.35, 0.95), "R1101.2"], 0.15, "F"),
    ("path", "_sdo", ["U1101.1", "R1102.1"], 0.15, "F"),
    ("path", "IMU_INT", ["U1101.4", "R1103.1"], 0.15, "F"),
    # ---- +3V3: 西のビアから Vdd と 2 個のコンデンサ、IC の西を南へ下りてゲートの VCC とそのコンデンサ。Vdd_IO は北東のビアから
    ("via", "+3V3", P(30.4, 6.75)), ("path", "+3V3", [P(30.4, 6.75), "C1101.1", "U1101.8"], 0.25, "F"),
    ("path", "+3V3", ["C1101.1", P(31.25, 6.2), P(31.0, 5.95), "C1102.1"], 0.25, "F"),
    ("path", "+3V3", ["C1102.1", P(31.8, 5.58), P(31.8, 3.84), "U1102.5"], 0.15, "F"),
    ("path", "+3V3", [P(31.8, 3.84), P(31.8, 2.14), P(31.53, 1.87), "C1104.1"], 0.15, "F"),
    ("path", "+3V3", ["U1101.5", "C1103.1"], 0.25, "F"),
    ("via", "+3V3", P(34.75, 7.97)), ("path", "+3V3", ["C1103.1", P(34.75, 7.97)], 0.25, "F"),
    # ---- GND
    ("via", "GND", P(33.1, 7.85)),
    ("path", "GND", ["U1101.6", P(33.5, 7.35), P(33.0, 7.35), "U1101.7"], 0.2, "F"),
    ("path", "GND", [P(33.0, 7.35), P(33.0, 7.75), P(33.1, 7.85)], 0.2, "F"),
    ("via", "GND", P(35.72, 6.0)), ("path", "GND", ["U1101.2", "U1101.3"], 0.2, "F"),
    ("path", "GND", [P(34.66, 6.0), P(36.68, 6.0), "R1103.2"], 0.2, "F"),
    ("via", "GND", P(31.25, 8.55)), ("path", "GND", ["C1101.2", P(31.25, 8.55)], 0.25, "F"),
    ("via", "GND", P(30.2, 4.03)), ("path", "GND", ["C1102.2", P(30.2, 4.03)], 0.3, "F"),
    ("via", "GND", P(30.45, 2.83)), ("path", "GND", ["C1104.2", P(30.45, 2.83)], 0.25, "F"),
    ("via", "GND", P(34.2, 2.8)), ("path", "GND", ["U1102.3", P(33.9, 2.5), P(34.2, 2.8)], 0.2, "F"),      # (南の縁沿いは内層 2 の +3V3 の幹)
    ("path", "+3V3", ["R1101.1", P(30.72, 1.3), P(31.0, 1.58), "C1104.1"], 0.2, "F"),
    ("via", "GND", P(34.0, 9.75)), ("path", "GND", ["C1103.2", P(34.0, 9.75)], 0.25, "F"),
]
DEFER = {"+3V3", "GND", "MSPI_SCLK", "MSPI_MOSI", "MSPI_MISO", "IMU_CS", "IMU_INT"}
PORTS = {}
