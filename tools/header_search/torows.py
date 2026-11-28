"""探索の結果 (JSON) を trunks.py の行の書式にする: torows.py out.json > rows.txt
端はピンの中心・引き始めの正確な座標に合わせる。"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan
r = json.load(open(sys.argv[1]))
exact = {net: [(x, y) for x, y, _ in tg] for net, tg, k, via, av in plan.PLAN}
EXTRA = {"/GNSS_PPS": (9.9, 43.25)}        # パッドの中心まで延ばす
NOTE = {"/HOST/HDR_SW_CS": "SW_CS (RN1 の 1 番へ)", "/CAN_SPI_MISO": "SPI1 MISO", "/CAN_SPI_MOSI": "SPI1 MOSI", "/CAN_SPI_SCK": "SPI1 SCK"}
def pin(k): return (round(8.37 + 2.54 * ((k - 1) // 2), 2), 51.23 if k % 2 else 53.77)
for net, tg, k, via, av in plan.PLAN:
    v = r[net]; segs = v["segs"]
    paths = [s for s in segs if s[0] == "path"]
    first, last = paths[0], paths[-1]
    p0 = tuple(first[2][0]); best = min(exact[net], key=lambda q: abs(q[0] - p0[0]) + abs(q[1] - p0[1]))
    assert abs(best[0] - p0[0]) + abs(best[1] - p0[1]) < 0.08, (net, p0, best)
    first[2][0] = list(best)
    if net in EXTRA: first[2].insert(0, list(EXTRA[net]))
    pk = pin(v["pin"]); assert abs(last[2][-1][0] - pk[0]) + abs(last[2][-1][1] - pk[1]) < 0.08, (net, last[2][-1], pk)
    last[2][-1] = "pin(%d)" % v["pin"]
    print("        # %s: %d 番ピン、ビア %d、長さ %.1f" % (NOTE.get(net, net.split("/")[-1]), v["pin"], v["vias"], v["len"]))
    for s in reversed(segs):
        if s[0] == "via":
            print('        ("via", "%s", (%g, %g)),' % (net, s[1][0], s[1][1]))
        else:
            pts = ", ".join(p if isinstance(p, str) else "(%g, %g)" % tuple(p) for p in reversed(s[2]))
            print('        ("path", "%s", [%s], W, "%s"),' % (net, pts, s[1]))
