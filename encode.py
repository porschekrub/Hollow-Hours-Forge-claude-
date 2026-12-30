"""python3 encode.py <wav folder> <ogg folder>: the same encoder as bedrock/tools/make_helper_voice.py, plus one report."""
import glob, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from make_helper_voice import encode
src, dst = sys.argv[1:3]
jobs = [(w, os.path.join(dst, os.path.relpath(w, src)[:-3] + "ogg")) for w in glob.glob(src + "/*/*.wav")]
list(ThreadPoolExecutor(4).map(encode, jobs))
rep = [r for f in sorted(glob.glob(src + "/*/report-*.json")) for r in json.load(open(f))]
json.dump(rep, open(dst + "/report.json", "w"), ensure_ascii=False, indent=0)
print(len(jobs), "files", len(rep), "reports")
