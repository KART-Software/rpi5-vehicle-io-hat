"""ブロックのあいだの配線 (段階 4): 幹線、層の乗り換え、電源の木。まだ空 (2026-11-28)。

座標は基板座標 (mm)。ネットは基板のネット名 ("/MSPI_MISO"、"+5V" など)。行の書式はブロックの ROUTES と同じで、
点は (x, y) か "REF.pad"。

    ("path", ネット, [点, ...], 幅, 層)      ("via", ネット, 点[, "big"])

段階 3 で決まっていること (README の「段階 4 へ持ち越すこと」も見る):
- RN1 (33.25, 38.2) から南の SPI の幹線、ADC の北の帯、ADC の下の電源の木、メインコネクタの東の縁を回る線は、
  DEBIX v2 の trunks.py (debix-hat リポジトリ) と同じ座標で引ける (東と南のブロックを同じ位置に置いたため)。
- CAN1・CAN2 の TXD・RXD は、幹線を越えた先のビア (34.0, 34.45)・(34.0, 33.8)・(34.0, 33.15)・(34.0, 31.6) から東が未配線。
- +5V: 電源入力の出口は (40.4, 49.27) の部品面。ここから西へヘッダの 2・4 番まで。
- +3V3_PI: 17 番ピンから部品面 (Y 47.6 前後) を東へ行って、ID EEPROM のビア (35.0, 47.75) へ。
"""
import route

W = 0.15            # 信号の幅
ROUTES = []


def _pt(board, p):
    if isinstance(p, str):
        ref, num = p.split(".")
        return board.pad(ref, num)
    return (round(p[0], 4), round(p[1], 4))


def apply(board, router, stop_on_error=False, quiet=False):
    """ROUTES を順に置く。置けなかった行を [(行番号, 行, 理由)] で返す。"""
    failed = []
    for i, row in enumerate(ROUTES):
        try:
            kind, net = row[0], row[1]
            if kind == "path":
                router.path(net, [_pt(board, p) for p in row[2]], row[3], row[4])
            elif kind == "via":
                x, y = _pt(board, row[2])
                router.via(net, x, y, route.BIG_VIA if len(row) > 3 and row[3] == "big" else route.VIA)
            elif kind == "route":
                pts = [_pt(board, p) for p in row[2]]
                opts = row[5] if len(row) > 5 else {}
                for a, b in zip(pts, pts[1:]):
                    router.link(net, a, b, row[3], row[4], **opts)
            else:
                raise KeyError(f"行の種類 {kind} が分からない")
        except (route.RouteError, KeyError) as e:
            failed.append((i, row, str(e)))
            if stop_on_error:
                break
    return failed
