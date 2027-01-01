#!/usr/bin/env python3
"""tools/version.py 1.4.0 : writes the version into both manifests"""
import json, os, re, sys
v = sys.argv[1]; n = [int(x) for x in v.split(".")]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "addon")
for p in ("BP", "RP"):
    f = f"{A}/{p}/manifest.json"; d = json.load(open(f, encoding="utf8")); h = d["header"]; h["version"] = n; h["name"] = re.sub(r"v[\d.]+", "v" + v, h["name"])
    for m in d["modules"]: m["version"] = n
    for m in d.get("dependencies", []):
        if "uuid" in m: m["version"] = n
    json.dump(d, open(f, "w", encoding="utf8"), indent=1, ensure_ascii=False); print(p, h["name"], n)
