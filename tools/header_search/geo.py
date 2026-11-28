"""基板を shapely の形に直す (基板座標 mm: 左下が原点)。読み取りだけ。"""
import collections, math, pickle, os, sys
import pcbnew
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union
MM = pcbnew.ToMM
def xy(p): return (MM(p.x) - 100.0, 106.0 - MM(p.y))
def poly_set(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i); ext = [xy(o.CPoint(j)) for j in range(o.PointCount())]
        holes = []
        for k in range(ps.HoleCount(i)):
            h = ps.Hole(i, k); holes.append([xy(h.CPoint(j)) for j in range(h.PointCount())])
        if len(ext) >= 3:
            p = Polygon(ext, [h for h in holes if len(h) >= 3])
            out.append(p if p.is_valid else p.buffer(0))
    return out
LAYERS = {"F.Cu": "F", "In1.Cu": "G", "In2.Cu": "I", "B.Cu": "B"}
def load(path):
    cache = path + ".geo.pkl"
    b = pcbnew.LoadBoard(path)
    lid = {b.GetLayerID(k): v for k, v in LAYERS.items()}
    D = dict(tracks=[], vias=[], pads=[], fps={}, fill={}, holes=[])
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.Type() == pcbnew.PCB_VIA_T:
            D["vias"].append(dict(net=n, p=xy(t.GetPosition()), size=MM(t.GetWidth(pcbnew.F_Cu)), drill=MM(t.GetDrill())))
        else:
            D["tracks"].append(dict(net=n, layer=lid[t.GetLayer()], a=xy(t.GetStart()), b=xy(t.GetEnd()), w=MM(t.GetWidth())))
    for f in b.GetFootprints():
        r = f.GetReference()
        cy = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
        cyp = poly_set(cy)
        bb = f.GetBoundingBox(False, False) if hasattr(f, "GetBoundingBox") else None
        D["fps"][r] = dict(ref=r, value=f.GetValue(), side="B" if f.IsFlipped() else "F", p=xy(f.GetPosition()), rot=f.GetOrientationDegrees(),
                          court=unary_union(cyp) if cyp else None, fpid=str(f.GetFPID().GetLibItemName()))
        for pd in f.Pads():
            for L, name in lid.items():
                if pd.IsOnLayer(L):
                    ps = pcbnew.SHAPE_POLY_SET()
                    pd.TransformShapeToPolygon(ps, L, 0, 5000, pcbnew.ERROR_INSIDE)
                    pp = poly_set(ps)
                    if pp:
                        D["pads"].append(dict(ref=r, num=pd.GetNumber(), net=pd.GetNetname(), layer=name, poly=pp[0], p=xy(pd.GetPosition()),
                                              drill=MM(pd.GetDrillSize().x), smd=pd.GetAttribute() == pcbnew.PAD_ATTRIB_SMD))
            if pd.GetDrillSize().x > 0:
                D["holes"].append(dict(ref=r, num=pd.GetNumber(), p=xy(pd.GetPosition()), drill=MM(pd.GetDrillSize().x), net=pd.GetNetname()))
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        for L, name in lid.items():
            if z.IsOnLayer(L):
                D["fill"].setdefault(name, []).extend(poly_set(z.GetFilledPolysList(L)))
    for k in D["fill"]: D["fill"][k] = unary_union(D["fill"][k])
    return D
def line(t): return LineString([t["a"], t["b"]])
def copper(t): return line(t).buffer(t["w"] / 2)
