"""メインコネクタ (JST PUD 40 ピン) と電源のコネクタ (JST XH 2 ピン)。ピン配置は docs/spec.md 3.8 節。

2026-11-29: Harwin Gecko 50 ピンから替えた。12 V の入力は別の 2 ピンへ、GNSS の UART2 は基板のパッドだけにして、
信号を 40 本にした。奇数番が東 (縁の側) の列、偶数番が西の列で、1・2 番が北の端。"""
from common import G
from sch import Sheet

PINS = {1: "+5V_SENS", 2: "GND", 3: "+3V3_EXT", 4: "GND", 5: "CAN1_H", 6: "CAN1_L", 7: "CAN2_H", 8: "CAN2_L",
        17: "GND", 18: "GND", 38: "GND", 39: "GPIO2", 40: "GPIO3"}
PINS.update({9 + 2 * ch: f"AIN_{ch}P" for ch in range(4)})           # 9・11・13・15 番: AIN_0P〜3P
PINS.update({10 + 2 * ch: f"AIN_{4 + ch}P" for ch in range(4)})      # 10・12・14・16 番: AIN_4P〜7P
PINS.update({19 + i: f"SW{i}" for i in range(19)})                   # 19〜37 番: SW0〜SW18 (スイッチ入力 IC の北の列へ行く SW0〜SW12 が
                                                                     # IC より北、南の列へ行く SW13〜SW18 が IC の真東に来る並び)
POWER = {1: "VIN_12V", 2: "GND"}


def schematic():
    s = Sheet("main_conn", "メインコネクタ (JST PUD 40 ピン) と電源", 9)
    s.text("メインコネクタ: JST B40B-PUDSS (2.0 mm ピッチ、2 × 20、スルーホール)。17・18 番はアナログ入力の戻り、38 番はスイッチの共通。"
           "39・40 番は Pi の GPIO2・GPIO3 (I2C1)", G(20, 14), 2.0)
    j = s.part("Connector_Generic:Conn_02x20_Odd_Even", "J901", "B40B-PUDSS",
               "Connector_JST:JST_PUD_B40B-PUDSS_2x20_P2.00mm_Vertical", G(116, 84), PINS)
    for pin, net in PINS.items():
        left = pin % 2 == 1
        at = j[pin]
        y = at.y / 127
        if net == "GND":
            s.wire(at, G(104 if left else 130, y))
        else:
            end = G(92 if left else 142, y)
            s.wire(at, end)
            s.port(net, "passive", end, "l" if left else "r")
    # GND: 左は 17 番、右は 2・4・18・38 番
    ys = sorted(j[p].y / 127 for p, n in PINS.items() if n == "GND" and p % 2 == 1)
    s.wire(G(104, ys[0]), G(104, 116))
    s.power("GND", G(104, 116))
    ys = sorted(j[p].y / 127 for p, n in PINS.items() if n == "GND" and p % 2 == 0)
    s.wire(G(130, ys[-1]), G(130, 52), G(136, 52))
    s.power("GND", G(136, 52))
    # 電源のコネクタ: 12 V の入力と戻り (最大 3.3 A。docs/spec.md 3.1 節)
    # XH にしたのは手に入りやすさ (2026-11-29)。ロックは無く、はめ合いの摩擦で留まる
    s.text("電源: JST B2B-XH-A (2.5 mm ピッチ、2 ピン、3 A)。1 番が +12 V", G(160, 60), 2.0)
    k = s.part("Connector_Generic:Conn_01x02", "J902", "B2B-XH-A",
               "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical", G(206, 80), POWER)
    s.wire(k[1], G(190, k[1].y / 127))
    s.port("VIN_12V", "passive", G(190, k[1].y / 127), "l")
    s.wire(k[2], G(196, k[2].y / 127), G(196, 92))
    s.power("GND", G(196, 92))
    return s
