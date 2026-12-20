"""ブロックの定義から回路図を作り、確かめる。

    python3 tools/build_sch.py            # 作って、ERC と照合
    python3 tools/build_sch.py --pdf      # さらに out/sch/ に PDF と PNG (シートごと)

照合は 3 つ:
  1. 線から求めたつながりが、ブロックに書いた意図と一致する (sch.py が書き出す前に調べる)
  2. KiCad が出すネットリストが、ブロックに書いた意図と全ピンで一致する
  3. 今の基板の回路図 (debix/debix-hat.kicad_sch) と、部品・値・フットプリント・パッドのつながりが一致する
     (ネットの名前ではなく、つながっているパッドの組で比べる)。ADC のシートの部品 (6xx) は除く:
     2026-11-23 に、v2 だけモジュールをやめて ADS8688A を基板に直接載せたので、そこは回路が違う
  さらに tools/check_netlist.py (仕様から書いた接続表) で 0 件。ADC の行は下の ADC_TABLE に差し替える。
"""
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE.parent / "blocks"), str(ROOT / "tools")]

from sch import G, Project, RAILS  # noqa: E402

NAME = "rpi5-vehicle-io-hat"
# 照合 3 の相手 (比べる元の回路図)。環境変数 REF_SCH で渡す。無ければ、debix-hat リポジトリの古い Pi 5 版 (2026-10 の回路図) が
# 決まった場所にあるときだけ、それと比べる。どちらも無ければ照合 3 は省く
REF_SCH = os.environ.get("REF_SCH") or str(Path.home() / "Projects/my/debix-hat/rpi5/rpi5-hat.kicad_sch")
OUT = HERE.parent / "board"
# (ブロック, シート名, {n}, 最上位での位置, {ポート: 最上位のネット})
BLOCKS = [
    ("host", "HOST", "", G(30, 40), {}),
    ("power_in", "POWER_IN", "", G(110, 40), {}),
    ("power_3v3", "POWER_3V3", "", G(110, 56), {}),
    ("can", "CAN1", "3", G(110, 72), {"TXD": "CAN1_TXD", "RXD": "CAN1_RXD", "CANH": "CAN1_H", "CANL": "CAN1_L"}),
    ("can", "CAN2", "4", G(110, 90), {"TXD": "CAN2_TXD", "RXD": "CAN2_RXD", "CANH": "CAN2_H", "CANL": "CAN2_L"}),
    ("gnss", "GNSS", "", G(110, 108), {}),
    ("adc", "ADC", "", G(110, 140), {}),
    ("sw_in", "SW_IN", "", G(110, 172), {}),
    ("can_ctrl", "CAN_CTRL", "", G(30, 150), {}),
    ("imu", "IMU", "", G(30, 176), {}),
    ("main_conn", "MAIN_CONN", "", G(210, 40), {}),
]


def project():
    pro = Project(OUT, NAME, "Raspberry Pi 5 用の車両 I/O HAT")
    sheets = {}
    for module, name, n, at, nets in BLOCKS:
        if module not in sheets:
            sheets[module] = importlib.import_module(module).schematic()
        pro.box(sheets[module], name, n, at, nets)
    pro.top.text("Raspberry Pi 5 用の車両 I/O HAT。シート 1 枚 = 基板のブロック 1 つ。ブロックのあいだの信号はラベルの名前でつながる", G(20, 20), 2.5)
    for i in range(4):
        # 取付穴は GND (2026-12-20。DEBIX v2 と同じ): 金属のスペーサで Pi の穴のパッドにつながる。両面に φ5.4 mm のパッドを出す
        h = pro.top.part("Mechanical:MountingHole_Pad", f"H{i + 1}", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5_Pad", G(214 + 10 * i, 190), {1: "GND"},
                         fields=((0, -5.2), (0, -3.2)))
        pro.top.power("GND", h[1], "d")
    return pro


def write_support():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sym-lib-table").write_text(
        '(sym_lib_table\n\t(version 7)\n'
        '\t(lib (name "hat")(type "KiCad")(uri "${KIPRJMOD}/../lib/hat.kicad_sym")(options "")(descr "HAT symbols"))\n'
        '\t(lib (name "hat_modules")(type "KiCad")(uri "${KIPRJMOD}/../lib/hat_modules.kicad_sym")(options "")(descr "HAT modules"))\n)\n')
    (OUT / "fp-lib-table").write_text(
        '(fp_lib_table\n\t(version 7)\n'
        '\t(lib (name "hat")(type "KiCad")(uri "${KIPRJMOD}/../lib/hat.pretty")(options "")(descr "HAT footprints"))\n)\n')
    pro = OUT / f"{NAME}.kicad_pro"
    if not pro.exists():
        pro.write_text(json.dumps({"meta": {"filename": pro.name, "version": 3}}, indent=2) + "\n")


def erc():
    report = ROOT / "out" / "erc.rpt"
    report.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["kicad-cli", "sch", "erc", str(OUT / f"{NAME}.kicad_sch"), "-o", str(report), "--severity-all"],
                   capture_output=True, text=True)
    text = report.read_text()
    lines = [l for l in text.splitlines() if l.startswith("[") or l.strip().startswith("@")]
    count = sum(int(n) for n in re.findall(r"ERC messages: (\d+)", text))
    return count, lines


def kicad_netlist(schematic):
    import sch_netlist
    return sch_netlist.read(schematic)


def check_intent(pro, comps, pad_net):
    """照合 2: KiCad のネットリストと、ブロックに書いた意図。"""
    problems = []
    want = {}       # (ref, pin) → 鍵
    for sheet, name, n, _, nets, _ in pro.boxes:
        for (ref, pin), net in sheet.nets().items():
            ref = ref.replace("{n}", n)
            if net is None:
                key = None
            elif net in RAILS:
                key = net
            elif net in sheet.port_shape:
                key = ("top", nets.get(net, net))
            else:
                key = (name, net)
            want[(ref, pin)] = key
    for (ref, pin), net in pro.top.nets().items():
        want[(ref, pin)] = None if net is None else net if net in RAILS else ("top", net)
    by_net, by_key = {}, {}
    for pad, key in want.items():
        net = pad_net.get(pad)
        if net is None:
            problems.append(f"{pad[0]}.{pad[1]}: ネットリストに無い")
        elif key is None:
            if not net.startswith("unconnected-"):
                problems.append(f"{pad[0]}.{pad[1]}: 未接続のはずが {net}")
        else:
            by_net.setdefault(net, set()).add(key)
            by_key.setdefault(key, set()).add(net)
    for pad in pad_net:
        if pad not in want:
            problems.append(f"{pad[0]}.{pad[1]}: 意図に無いピン")
    problems += [f"ネット {net} に別々の意図 {sorted(map(str, keys))}" for net, keys in by_net.items() if len(keys) > 1]
    problems += [f"意図 {key} が {sorted(nets)} に分かれている" for key, nets in by_key.items() if len(nets) > 1]
    return problems


# 古い Pi 5 版と回路が違う所 (照合 3 から外す): ADC のシート (モジュール → 直接実装) と、新しく足した IMU のシート
ADC_REF = re.compile(r"^(U|C|R|RN|TP|FB)(6|11)\d\d$")
# IMU に割り当てたので、つなぎ先が変わったパッド (古い版では J1 の 32・36 番がメインコネクタの 10・35 番へ出ていた)
MOVED_PADS = {("J1", "32"), ("J1", "36"), ("J901", "10"), ("J901", "35")}
# GPIO として使うヘッダのピンを、基板の通り道に合わせて割り当て直した (2026-11-28)。古い版の番号 → 今の番号
J1_MOVE = {7: 11, 13: 7, 15: 13, 16: 12, 12: 15, 11: 16, 22: 33, 18: 36, 33: 32, 37: 22}
MOVED_PADS |= {("J1", str(n)) for n in set(J1_MOVE) | set(J1_MOVE.values()) | {18, 37}}
# レビューで足した部品 (2026-11-26): GPIO2・GPIO3 の保護の直列抵抗 (両端を同じ信号とみなす)、ZED の RESET のプルアップ、
# MCP2518FD の空きの GPIO のプルダウン。値を変えた部品: LDO の NR のコンデンサ
PROTECT = {"R8", "R9", "R519", "R520"}       # R520: PPS の直列 1 kΩ (2026-11-29)
NEW_REFS = PROTECT | {"R518", "R1015", "R1016", "R1025", "R1026"}
CHANGED = {"C202"}
# 外へ出す電源と UART2 の保護 (2026-11-26): センサ用 5V に理想ダイオード (Q201・U204・C209・C210)、外部用 3.3V は
# 電流制限スイッチをトラッキング LDO に替えた (U203 は別の IC。R204・R206・TP202 は無くなり、C207 は +5V 側へ)、
# UART2 は TXD に R519、RXD 側の R515・R516 は値だけ変更
NEW_REFS |= {"Q201", "U204", "C209", "C210", "U203"}
REMOVED = {"R204", "R206", "TP202"}
CHANGED |= {"R515", "R516", "C208"}
CHANGED |= {"J501"}      # USB-C を横向きの USB4105 に替えた (2026-12-20)
CHANGED |= {"Q101", "L101"}      # JLC に在庫のある品に型番を替えた (2026-12-20): NVTFS5C670NLTAG、XAL6060-472MEC。外形は同じ
CHANGED |= {"U501"}      # フットプリントをメーカーの推奨寸法の自作の版に替えた (2026-12-21): ZED は hat:ublox_ZED-X20P、Q101 は hat:onsemi_WDFN-8_...CASE511AB
CHANGED |= {"C101", "C107"}        # 基板に置くときに 0603 → 0402 にした (C101 は FET と TVS のあいだに入れる。C107 は DEBIX v2 と同じ。2026-11-28)
MOVED_PADS |= {("C207", "1")}
# 基板に置くときに変えた所 (2026-11-28): SPI0 の直列抵抗 R1〜R4 (0402 ×4) → 4 素子のアレイ RN1 (DEBIX v2 と同じ)。
# ID EEPROM (U1) とそのまわり (C1、R5〜R7、TP1) は載せないことにした (2026-11-28)。27・28 番と 1 番は未接続
NEW_REFS |= {"RN1"}
NEW_REFS |= {"H1", "H2", "H3", "H4"}      # 取付穴: GND につながるパッド付きにした (2026-12-20)
NEW_REFS |= {"J903"}                     # CAN2 の分岐のコネクタ (CAN2 と +12 V。2026-12-20)
# メインコネクタを JST PUD の 40 ピンに替えた (2026-11-29)。ピン番号が全部変わるので、照合 3 では比べない (仕様の接続表で確かめる)。
# 12 V は別の 2 ピン J902、GNSS の UART2 はテストパッド TP502・TP503
NEW_REFS |= {"J901", "J902", "TP502", "TP503"}
REMOVED |= {"R1", "R2", "R3", "R4", "U1", "C1", "R5", "R6", "R7", "TP1"}
SERIES_ARRAYS = {"RN1"}
# 古い版では 1 本の線だった所に入れた直列の部品 (両端を同じ信号とみなす): 保護の抵抗と、理想ダイオードの FET (ソース → ドレイン)
SERIES_PADS = [((ref, "1"), (ref, "2")) for ref in sorted(PROTECT)] + [(("Q201", "2"), ("Q201", "3"))]
# IMU の接続表 (データシート DocID031239 の表 2 と、OR ゲート 74LVC1G32 のデータシートの表 3 のピン番号から書いた。回路図を作るスクリプトは見ない)
IMU_TABLE = [
    ("IMU CS", "J1.18 U1101.12 R1101.2 U1102.1"), ("IMU INT1", "J1.37 U1101.4 R1103.1"),
    ("ADC・SW SCLK", "U1102.2"), ("IMU SPC", "U1102.4 U1101.13"), ("ADC・SW MOSI", "U1101.14"), ("ADC・SW MISO", "U1101.1"),
    ("3V3", "U1101.5 U1101.8 R1101.1 C1101.1 C1102.1 C1103.1 C1104.1 U1102.5"),
    ("GND", "U1101.2 U1101.3 U1101.6 U1101.7 R1103.2 C1101.2 C1102.2 C1103.2 C1104.2 U1102.3"),
]

# ADC の接続表 (tools/check_netlist.py の表の U601 の行の代わり)。IC のピン番号は ADS8688A のデータシート (SBAS680) の
# DBT パッケージのピン表から、抵抗アレイは「k 番ピンの向かいが 9 − k 番」(1〜4 番が IC の側) として書いた。
# 回路図を作るスクリプト (blocks/adc.py) の表は見ない
_P = {0: 16, 1: 18, 2: 21, 3: 23, 4: 25, 5: 27, 6: 12, 7: 14}
_G = {0: 17, 1: 19, 2: 20, 3: 22, 4: 24, 5: 26, 6: 13, 7: 15}
_RN_P = {0: "RN601.1", 1: "RN601.3", 2: "RN602.2", 3: "RN602.4", 4: "RN603.3", 5: "RN603.1", 6: "RN604.4", 7: "RN604.2"}
_RN_G = {0: "RN601.2", 1: "RN601.4", 2: "RN602.1", 3: "RN602.3", 4: "RN603.4", 5: "RN603.2", 6: "RN604.3", 7: "RN604.1"}


def _across(pin):
    ref, n = pin.split(".")
    return f"{ref}.{9 - int(n)}"


ADC_TABLE = [
    ("GND", "U601.4 U601.6 U601.8 U601.10 U601.11 U601.28 U601.29 U601.31 U601.32 U601.33 "
            + " ".join(_across(_RN_G[k]) for k in range(8))),
    ("5V", "FB601.1"), ("ADC AVDD", "FB601.2 U601.9 U601.30 C601.1 C603.1 C604.1"),
    ("3V3", "U601.34 C605.1 R601.1 R602.1"),
    ("ADC・SW SCLK", "U601.37"), ("ADC・SW MOSI", "U601.1"), ("ADC・SW MISO", "R604.2"), ("ADC SDO", "U601.36 R604.1"),
    ("ADC CS", "U601.38 R601.2"), ("ADC RST", "U601.2 R602.2"), ("GND", "U601.3"),
    ("ADC REFIO", "U601.5 C607.1"), ("ADC REFCAP", "U601.7 C608.1 C609.1"),
    ("GND", "C601.2 C603.2 C604.2 C605.2 C607.2 C608.2 C609.2"),
]
for _k in range(8):
    _cp, _cg = (2, 1) if 2 <= _k <= 5 else (1, 2)         # 10 nF は 1 番が上の足の側 (ch2〜5 は GND が上)
    ADC_TABLE += [(f"AIN_{_k}P", _across(_RN_P[_k])),
                  (f"AIN_{_k} フィルタ後 P", f"{_RN_P[_k]} U601.{_P[_k]} C61{_k + 1}.{_cp}"),
                  (f"AIN_{_k} フィルタ後 GND", f"{_RN_G[_k]} U601.{_G[_k]} C61{_k + 1}.{_cg}")]


def check_same_as_old(comps, pad_net, only=None):
    """照合 3: 今の基板の回路図と同じ回路か。only を渡すと、その部品番号だけで比べる (作りかけの確認用)。
    ADC のシートの部品は除いて比べる (ADC につながる相手のパッドの組が同じことは、これで確かめられる)。"""
    old_comps, old_pads = kicad_netlist(Path(REF_SCH))
    problems = []
    refs = set(only) if only else set(old_comps) | set(comps)
    refs = {r for r in refs if not ADC_REF.match(r) and r not in NEW_REFS and r not in REMOVED}
    for ref in sorted(refs):
        a, b = old_comps.get(ref), comps.get(ref)
        if not a or not b:
            problems.append(f"{ref}: {'新しい回路図に無い' if a else '今の回路図に無い'}")
        elif (a["value"], a["footprint"]) != (b["value"], b["footprint"]) and ref not in CHANGED:
            problems.append(f"{ref}: 値かフットプリントが違う {a['value']} {a['footprint']} / {b['value']} {b['footprint']}")

    def groups(pads):
        alias = {}          # 足した直列抵抗の 2 番ピンのネット → 1 番ピンのネット (古い版では 1 本の線)
        for a, b in SERIES_PADS:
            if a in pads and b in pads:
                alias[pads[b]] = pads[a]
        nets = {}
        for (ref, pin), net in pads.items():
            if ref in refs and (ref, pin) not in MOVED_PADS:
                nets.setdefault(alias.get(net, net), set()).add((ref, pin))
        return {frozenset(v) for v in nets.values()}

    if only:        # 一部だけのとき: 同じネットにいるパッドの組が、その部品の範囲で同じか
        old, new = groups(old_pads), groups(pad_net)
    else:
        old, new = groups(old_pads), groups(pad_net)
    for g in sorted(old - new, key=sorted):
        problems.append("今の回路図だけにあるつながり: " + " ".join(f"{r}.{p}" for r, p in sorted(g))[:300])
    for g in sorted(new - old, key=sorted):
        problems.append("新しい回路図だけにあるつながり: " + " ".join(f"{r}.{p}" for r, p in sorted(g))[:300])
    return problems


def check_spec():
    """仕様から書いた接続表 (tools/check_netlist.py) との照合。"""
    import check_netlist
    table = []
    for label, pins in check_netlist.EXPECT["rpi5"][1]:
        if label in ("余り GPIO12", "余り GPIO16"):          # IMU に割り当てた (IMU_TABLE)
            continue
        if label in ("Pi の 3.3V (ID EEPROM 用)", "ID_SD", "ID_SC"):      # ID EEPROM は載せない (2026-11-28)
            continue
        pins = " ".join(p for p in pins.split() if not p.startswith("U601.") and not p.startswith("U1."))
        if label not in ("GND", "5V"):          # 割り当て直したピンの読み替え (仕様の表は古い番号で書いてある)
            pins = " ".join(f"J1.{J1_MOVE.get(int(p[3:]), int(p[3:]))}" if p.startswith("J1.") else p for p in pins.split())
        pins = {"U202.6 J901.11": "Q201.3 U204.4 C210.1 J901.11", "U203.6 J901.12": "U203.4 C208.1 J901.12"}.get(pins, pins)
        if label == "5V":
            pins += " U203.3 C207.1"
        if pins:
            table.append((label, pins))
    # センサ用 5V の理想ダイオード (LM74700 の DBV: 1 VCAP、2 GND、3 EN、4 CATHODE、5 GATE、6 ANODE。AO3404A: 1 G、2 S、3 D)
    table += [("センサ用 5V (スイッチの出力)", "U202.6 C206.1 Q201.2 U204.6 U204.3 C209.2"),
              ("理想ダイオードのゲート", "U204.5 Q201.1"), ("理想ダイオードの VCAP", "U204.1 C209.1")]
    check_netlist.EXPECT["v2"] = (str(OUT / f"{NAME}.kicad_sch"), table + ADC_TABLE + IMU_TABLE)
    read = check_netlist.read_netlist

    def read_series(path):          # 保護の直列抵抗 (220 Ω) も、道具には直列抵抗 (0 Ω) として見せる
        comps, pad_net = read(path)
        # 直列抵抗のアレイ RN1 (k 番と 9 − k 番が 1 素子) は、2 ピンの抵抗 4 個として見せる
        for ref in SERIES_ARRAYS:
            comp = comps.pop(ref)
            for k in range(1, 5):
                comps[f"{ref}_{k}"] = comp
                pad_net[(f"{ref}_{k}", "1")] = pad_net.pop((ref, str(k)))
                pad_net[(f"{ref}_{k}", "2")] = pad_net.pop((ref, str(9 - k)))
        for ref in PROTECT:
            comps[ref] = {**comps[ref], "value": "0"}
        return comps, pad_net

    check_netlist.read_netlist = read_series
    try:
        return check_netlist.check("v2")
    finally:
        check_netlist.read_netlist = read


def pdf():
    out = ROOT / "out" / "sch"
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{NAME}.pdf"
    subprocess.run(["kicad-cli", "sch", "export", "pdf", str(OUT / f"{NAME}.kicad_sch"), "-o", str(target)],
                   capture_output=True, text=True)
    subprocess.run(["pdftoppm", "-png", "-r", "110", str(target), str(out / "page")], capture_output=True, text=True)
    return sorted(out.glob("page-*.png"))


def main():
    write_support()
    pro = project()
    pro.write()
    count, lines = erc()
    print(f"ERC: {count} 件")
    for l in lines[:40]:
        print("   ", l)
    comps, pad_net = kicad_netlist(OUT / f"{NAME}.kicad_sch")
    print(f"部品 {len(comps)} 個、ピン {len(pad_net)} 本")
    p2 = check_intent(pro, comps, pad_net)
    print(f"照合 2 (意図とネットリスト): {len(p2)} 件")
    for l in p2[:30]:
        print("   ", l)
    partial = len(comps) < 229
    if REF_SCH and Path(REF_SCH).exists():
        p3 = check_same_as_old(comps, pad_net, only=set(comps) if partial else None)
        print(f"照合 3 ({REF_SCH} と同じか{'、できた分だけ' if partial else ''}): {len(p3)} 件")
    else:
        p3 = []
        print("照合 3: 省いた (比べる元の回路図を REF_SCH で渡していない)")
    for l in p3[:30]:
        print("   ", l)
    spec = check_spec() if not partial else True
    if "--pdf" in sys.argv:
        for png in pdf():
            print(png)
    return 0 if not (count or p2 or p3) and spec else 1


if __name__ == "__main__":
    sys.exit(main())
