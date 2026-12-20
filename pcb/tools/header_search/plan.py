"""ヘッダまわりの 20 本を、ネットごとに通る層とすきまを指定して順に探す (結果は trunks.py の _header() に書き写す)。

    NO_HEADER=1 python3 pcb/tools/header_search/prefinish.py out/pre.kicad_pcb      # _header() を抜いた、仕上げ前の基板
    python3 pcb/tools/header_search/plan.py out/pre.kicad_pcb out/header.json        # 探す (3 分ほど)
    python3 pcb/tools/header_search/torows.py out/header.json                        # trunks.py の行の書式で出す
    REDO="/CAN1_INT" python3 pcb/tools/header_search/plan.py out/pre.kicad_pcb out/header2.json - out/header.json   # 一部だけ引き直す

PLAN の順番と禁止の範囲が設計の中身: どの線がどのピンのすきまを、どの層で抜けるか (trunks.py の _header() の上の説明)。
trunks.py に書き写したあとで手で直した所: CAN1_INT の終わり (R1012 の北のパッドへ斜めにまっすぐ入れた)。"""
import sys, json, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maze import Grid, do, commit

GN = [5.5, 12.0, 26.4, 44.6]                    # ZED の下 (GNSS 以外は通さない)
BAND = [5.5, 49.5, 64.6, 55.65]                 # ピンの列と、そのすぐ南
E_IN = [23.9, 49.5, 64.6, 55.65]
NO_I_N = [5.5, 44.0, 64.6, 55.65, "I"]          # 内層 2 の北側は、CAN2・CAN1 CS・IMU・SW_INT の 6 本に空けておく
GNSS_SPI = [[23.9, 50.35, 64.6, 55.65, "IB"], [23.9, 49.4, 64.6, 55.65, "V"]]      # 部品面の列のあいだを西へ行き、22 より西でビア
SIX = [GN, BAND + ["FB"], BAND + ["V"]]         # ピンの列のあたりは内層 2 だけ
W_ONLY = [26.7, 49.5, 64.6, 53.2, "I"]          # 15 番の列より東では下りない
E_ONLY = [5.5, 49.5, 26.7, 53.2, "I"]           # 15 番の列より西では下りない
FREE = [7, 11, 12, 13, 15, 16, 18, 22, 24, 32, 33, 36, 37]
def band(x0, x1): return [x0, 49.5, x1, 53.2, "I"]      # ピンの内側の列のあたりで、内層 2 を通さない X の範囲
def win(xa, xb, ytop):
    """ピンの列を内層 2 で抜ける X を xa〜xb に限る (X 20〜31 の範囲で、ほかの所を禁止)。ytop: 54.6 = 外側の列も、52.0 = 内側の列だけ"""
    return [[20.0, 49.5, xa, ytop, "I"], [xb, 49.5, 31.0, ytop, "I"]]


PLAN = [  # (ネット, 引き始め, ピン, ビアの費用, 禁止)
    ("/HOST/HDR_SW_CS", [[32.5, 38.7, "B"]], 22, 400, [GN, NO_I_N]),
    ("/CAN_SPI_MISO", [[29.85, 44.6, "B"]], 35, 900, [GN, NO_I_N]),
    ("/CAN_SPI_MOSI", [[29.2, 43.3, "B"]], 38, 900, [GN, NO_I_N]),
    ("/CAN_SPI_SCK", [[28.7, 43.3, "B"]], 40, 900, [GN, NO_I_N]),
    ("/GNSS_SPI_MISO", [[25.3, 46.91, "F"]], 29, 250, GNSS_SPI + [NO_I_N]),
    ("/GNSS_SPI_MOSI", [[17.5, 47.11, "B"]], 31, 250, GNSS_SPI + [[18.6, 49.4, 23.9, 55.65, "V"]]),
    ("/GNSS_SPI_CLK", [[18.7, 46.71, "B"]], 26, 250, GNSS_SPI),
    ("/GNSS_SPI_CS", [[20.84, 46.71, "B"]], 11, 160, [E_IN + ["I"]]),
    ("/GNSS_RESET", [[14.3, 44.85, "FIB"]], 7, 160, [E_IN + ["I"]]),
    ("/GNSS_EXTINT", [[12.1, 44.85, "FIB"]], 13, 160, [E_IN + ["I"]]),
    ("/GNSS_UART_TX", [[22.2, 47.7, "FIB"]], 8, 160, [E_IN + ["I"], [16.5, 49.5, 18.0, 53.2, "B"]]),
    ("/GNSS_PPS", [[9.9, 43.9, "F"]], 12, 160, [E_IN + ["I"]]),
    ("/GNSS_UART_RX", [[26.95, 42.9, "F"]], 10, 160, [NO_I_N]),
    # ここから内層 2 の 6 本。西から: 36 番 (外側の列の北を回って 13・15 番のあいだの西寄り)、16 番 (同じすきまの東寄り)、15 番 (真下)、
    # 32 番 (北を回って 15・17 番のあいだの西寄り)、18 番 (同じすきまの東寄り)、37 番 (列のあいだを来て 17・19 番のあいだ)
    ("/CAN1_CS", [[30.35, 40.6, "FIB"]], 15, 160, SIX),
    ("/SW_INT", [[31.4, 41.0, "I"]], 32, 160, SIX + win(27.1, 27.32, 54.6)),
    ("/IMU_CS", [[31.7, 41.6, "I"]], 18, 160, SIX + win(27.5, 27.7, 52.0)),
    ("/IMU_INT", [[32.0, 42.2, "I"]], 37, 160, SIX + win(29.7, 29.9, 52.0)),
    ("/CAN2_INT", [[27.85, 34.6, "I"]], 36, 160, SIX + win(24.6, 24.76, 54.6) + [[28.0, 34.0, 28.45, 43.0, "I"], [33.0, 20.0, 64.6, 49.4]]),
    ("/CAN2_CS", [[28.15, 34.6, "I"]], 16, 160, SIX + win(24.97, 25.2, 52.0) + [[27.6, 34.6, 28.0, 43.0, "I"], [33.0, 20.0, 64.6, 49.4]]),
    ("/CAN1_INT", [[29.4, 34.06, "B"]], 33, 160, [GN, [32.8, 31.3, 34.6, 33.3, "B"]]),      # 終端抵抗 R304 のパッドのあいだは通さない
]
REDO = set(os.environ.get("REDO", "").split())
if __name__ == "__main__":
    board, out_file = sys.argv[1:3]; upto = sys.argv[3] if len(sys.argv) > 3 else None
    t0 = time.time(); g = Grid(board, set(FREE)); print("grid %.0fs" % (time.time() - t0), flush=True)
    result = {}
    prev = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}       # [ここまで] [前の結果]: 前の結果にある線は引き直さない
    for net, tg, k, via, av in PLAN:
        if net in prev and net != upto and upto != "-":
            commit(g, net, prev[net]); result[net] = prev[net]; continue
        if net in prev and upto == "-" and net not in REDO:
            commit(g, net, prev[net]); result[net] = prev[net]; continue
        t0 = time.time()
        r = do(g, net, tg, [k], [k], via=via, avoid=av, max_exp=12_000_000)
        if r is None: print("NG %-18s pin %2d  %.0fs" % (net, k, time.time() - t0), flush=True); continue
        commit(g, net, r); result[net] = r
        print("OK %-18s pin %2d vias %d len %.1f  %.0fs" % (net, k, r["vias"], r["len"], time.time() - t0), flush=True)
        if net == upto: break
    json.dump(result, open(out_file, "w"), indent=1)
