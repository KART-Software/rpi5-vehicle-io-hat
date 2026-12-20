"""仕上げ (GND のビア・ベタ) の前の基板を保存する: prefinish.py <出力>"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths  # noqa: E402,F401  (設計と blocks の場所を sys.path に足す)
import build_pcb
b, r, used, failed = build_pcb.build()
for name, rows in failed.items():
    for i, row, why in rows: print("FAILED", name, i, why)
print(b.save(sys.argv[1]))
