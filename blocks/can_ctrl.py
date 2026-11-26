"""CAN コントローラ (MCP2518FD ×2) と、2 個で共用する 40 MHz の発振器。Pi 5 には CAN が無いので SPI1 につなぐ。
ピン割り当ては docs/pinmap-rpi5.md、部品は docs/parts.md。XSTBY (GPIO0) は使わない (トランシーバの STB はジャンパで固定)。"""
from common import C, G, R
from sch import Sheet

DFN = "Package_DFN_QFN:DFN-14-1EP_3x4.5mm_P0.65mm_EP1.65x4.25mm"


def schematic():
    s = Sheet("can_ctrl", "CAN コントローラ: MCP2518FD ×2 と 40 MHz の発振器", 10)
    s.text("CAN コントローラ: MCP2518FD ×2 (SPI1)。40 MHz の発振器 1 個を 33 Ω で分けて 2 個に配る。CS と INT は 10 kΩ でプルアップ。空きの GPIO は 100 kΩ で GND へ", G(20, 14), 2.0)
    for i, y in ((1, 54), (2, 108)):
        cs, intn, sdo, osc = f"CAN{i}_CS", f"CAN{i}_INT", f"_sdo{i}", f"_osc{i}"
        u = s.part("hat:MCP2518FD_QBB", f"U100{i}", "MCP2518FDT-E/QBB", DFN, G(104, y),
                   {"TXCAN": f"CAN{i}_TXD", "RXCAN": f"CAN{i}_RXD", "CLKO/SOF": None, "~{INT}": intn, "OSC2": None, "OSC1": osc,
                    "VSS": "GND", "GPIO1": f"_gp1{i}", "GPIO0/XSTBY": f"_gp0{i}", "SCK": "CAN_SPI_SCK", "SDI": "CAN_SPI_MOSI", "SDO": sdo,
                    "~{CS}": cs, "VDD": "+3V3", "EP": "GND"})
        row = lambda name: u[name].y / 127
        # SPI (左)
        s.wire(G(44, row("~{CS}")), u["~{CS}"])
        s.port(cs, "input", G(44, row("~{CS}")), "l")
        r = R(s, f"R10{i}1", "10k", G(56, row("~{CS}") - 6), "d", "+3V3", cs)
        s.wire(G(44, row("SCK")), u["SCK"])
        s.port("CAN_SPI_SCK", "input", G(44, row("SCK")), "l")
        s.wire(G(44, row("SDI")), u["SDI"])
        s.port("CAN_SPI_MOSI", "input", G(44, row("SDI")), "l")
        r = R(s, f"R10{i}3", "33", G(80, row("SDO")), "l", sdo, "CAN_SPI_MISO")
        s.wire(u["SDO"], r[1])
        s.wire(r[2], G(44, row("SDO")))
        s.port("CAN_SPI_MISO", "output", G(44, row("SDO")), "l")
        # 発振器からのクロック
        r = R(s, f"R10{i}4", "33", G(80, row("OSC1")), "l", osc, "CLK_40M")
        s.wire(u["OSC1"], r[1])
        s.wire(r[2], G(64, row("OSC1")))
        s.label("CLK_40M", G(65, row("OSC1")))
        # CAN と割り込み (右)
        s.wire(u["~{INT}"], G(164, row("~{INT}")))
        s.port(intn, "output", G(164, row("~{INT}")), "r")
        r = R(s, f"R10{i}2", "10k", G(150, row("~{INT}") - 6), "d", "+3V3", intn)
        s.wire(u["TXCAN"], G(164, row("TXCAN")))
        s.port(f"CAN{i}_TXD", "output", G(164, row("TXCAN")), "r")
        s.wire(u["RXCAN"], G(164, row("RXCAN")))
        s.port(f"CAN{i}_RXD", "input", G(164, row("RXCAN")), "r")
        # 使わない GPIO0・GPIO1 は、リセット後は入力なので 100 kΩ で GND へ (浮かせない。2026-11-26)
        for k, (name, ref) in enumerate((("GPIO0/XSTBY", f"R10{i}5"), ("GPIO1", f"R10{i}6"))):
            x = 138 + 8 * k
            s.wire(u[name], G(x, row(name)))
            R(s, ref, "100k", G(x, row(name)), "d", f"_gp{k}{i}", "GND")
        # 電源
        s.wire(u["VDD"], G(104, y - 22))
        s.power("+3V3", G(104, y - 22))
        c = C(s, f"C100{i}", "100n", G(114, y - 20), "d", "+3V3", "GND")
        s.wire(c[1], G(104, y - 20))
    # 40 MHz の発振器
    yo, xo = 60, 198
    o = s.part("Oscillator:SiT8008xx-2x-xxE", "Y1001", "SiT8924BA-22-33E-40.000000", "Oscillator:Oscillator_SMD_SiT_PQFN-4Pin_3.2x2.5mm",
               G(xo, yo), {"OE": "+3V3", "GND": "GND", "OUT": "CLK_40M", "Vdd": "+3V3"})
    s.wire(o["OUT"], G(xo + 22, yo))
    s.label("CLK_40M", G(xo + 12, yo))
    s.wire(o["Vdd"], G(xo, yo - 12))
    s.power("+3V3", G(xo, yo - 12))
    c = C(s, "C1003", "100n", G(xo - 10, yo - 10), "d", "+3V3", "GND", side="l")
    s.wire(c[1], G(xo, yo - 10))
    c = C(s, "C1004", "10u", G(xo + 10, yo - 10), "d", "+3V3", "GND", fp="C0805")
    s.wire(G(xo, yo - 10), c[1])
    return s


# ---------------------------------------------------------------- 基板 (これから)
PLACE = {}
ROUTES = []
DEFER = set()
PORTS = {}
