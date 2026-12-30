"""Candidates for the helper's voice, designed from a description: one job per language and description."""
import json, os, sys, time
import numpy as np, soundfile as sf, torch
from common import cer, f0
from model import load
lang, kind = sys.argv[1], sys.argv[2]
DESC = {
    "bright": "A cheerful young man with a bright, light, friendly voice, lively pace",
    "cartoon": "A cute energetic cartoon sidekick, high-pitched playful boyish voice, excited",
    "robotbuddy": "A friendly little game companion, clear youthful tenor voice, upbeat and warm, natural pace",
}
TEXT = {"th": "สวัสดีครับ! วันนี้ให้ผมช่วยอะไรดี ขุดแร่ ตัดไม้ หรือสร้างบ้าน บอกมาได้เลยครับ", "en": "Hey there! What should we do today? Mining, chopping wood, or building a house? Just tell me!"}
TEST = {"th": ["ไปหาแร่แล้วนะ! เดี๋ยวขุดมาให้", "งอนแล้วนะ!"], "en": ["Off to find some ores!", "Now I'm upset!"]}
m, sr = load()
os.makedirs("out", exist_ok=True)
res = []
for seed in (1, 2, 3):
    n = f"{lang}_{kind}_{seed}"
    torch.manual_seed(seed); np.random.seed(seed)
    w = m.generate(text=f"({DESC[kind]}){TEXT[lang]}", cfg_value=2.0, inference_timesteps=10)
    sf.write(f"out/{n}.wav", w, sr)
    r = {"name": n, "text": TEXT[lang], "sec": len(w) / sr, "f0": f0(w, sr), "tests": []}
    for i, x in enumerate(TEST[lang]):
        torch.manual_seed(5); np.random.seed(5)
        t = time.time()
        w = m.generate(text=x, cfg_value=2.0, inference_timesteps=10, reference_wav_path=f"out/{n}.wav")
        sf.write(f"out/{n}_t{i}.wav", w, sr)
        r["tests"].append({"text": x, "sec": len(w) / sr, "f0": f0(w, sr), "took": time.time() - t})
    res.append(r)
    print(r, flush=True)
del m
from faster_whisper import WhisperModel
a = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
hear = lambda f: "".join(s.text for s in a.transcribe(f, language=lang, beam_size=5)[0]).strip()
for r in res:
    r["heard"] = hear(f"out/{r['name']}.wav"); r["cer"] = cer(r["text"], r["heard"])
    for i, t in enumerate(r["tests"]):
        t["heard"] = hear(f"out/{r['name']}_t{i}.wav"); t["cer"] = cer(t["text"], t["heard"])
    print(r, flush=True)
json.dump(res, open(f"out/{lang}_{kind}.json", "w"), ensure_ascii=False, indent=1)
