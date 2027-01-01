import sys, importlib, shutil, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
mods = [a for a in sys.argv[1:] if a.startswith("wild") or a in ("bosses", "lords", "dragons", "drakes", "bits")] or [m for m in ("wild1", "wild2", "wild3", "bosses", "lords", "dragons", "drakes", "bits") if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + ".py"))]
only = [a[1:] for a in sys.argv[1:] if a.startswith("=")]
for m in mods: importlib.import_module(m)
bad = 0
for f in core.ALL:
    if only and f.__name__ not in only: continue
    try: f()
    except Exception as e:
        bad += 1; import traceback; print("FAIL", f.__name__, repr(e)); traceback.print_exc(limit=-2)
print("made", len(core.ALL) - bad, "of", len(core.ALL)); sys.exit(1 if bad else 0)
