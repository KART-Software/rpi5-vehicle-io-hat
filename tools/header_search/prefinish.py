"""仕上げ (GND のビア・ベタ) の前の基板を保存する: prefinish.py <出力>"""
import sys
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [R + "/tools", R, R + "/blocks"]
import build_pcb
b, r, used, failed = build_pcb.build()
for name, rows in failed.items():
    for i, row, why in rows: print("FAILED", name, i, why)
print(b.save(sys.argv[1]))
