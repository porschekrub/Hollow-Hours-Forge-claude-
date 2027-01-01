#!/usr/bin/env python3
"""Zips addon/BP + addon/RP into Runewilds-<version>.mcaddon.    python3 tools/pack.py dist"""
import json, os, sys, zipfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "addon")
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ver = ".".join(map(str, json.load(open(f"{root}/BP/manifest.json", encoding="utf8"))["header"]["version"]))
dst = f"{out}/Runewilds-{ver}.mcaddon"; n = 0
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for sub in ("BP", "RP"):
        for d, _, files in sorted(os.walk(f"{root}/{sub}")):
            for f in sorted(files):
                p = os.path.join(d, f)
                if f.endswith(".json"): json.load(open(p, encoding="utf8"))
                z.write(p, f"Runewilds_{sub}/" + os.path.relpath(p, f"{root}/{sub}")); n += 1
print(dst, n, "files", os.path.getsize(dst) // 1024, "KB")
