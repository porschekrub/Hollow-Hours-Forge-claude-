#!/usr/bin/env python3
"""CI helper for Fell & Vein: the log must show the marker and no error from our package."""
import sys

path, marker = sys.argv[1], sys.argv[2]
try:
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
except OSError as e:
    print(f"::error::no log ({e})")
    sys.exit(1)
problems = []
if not any(marker in l for l in lines):
    problems.append(f"never reached '{marker}'")
for i, l in enumerate(lines):
    window = "\n".join(lines[i:i + 8])
    if ("FELLVEIN" in l and "FAIL" in l) or (("Exception" in l or "/ERROR]" in l) and ("fellvein" in window)):
        problems.append(window)
if problems:
    for p in problems[:30]:
        print("::error::" + p.replace("\n", " | ")[:1500])
    sys.exit(1)
print("passed")
