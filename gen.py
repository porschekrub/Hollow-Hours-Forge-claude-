"""python gen.py <th|en> <part> <parts>: records its share of the lines in the voice of ref/<lang>.wav. Every take is
heard by a speech recogniser; a line it gets wrong is said again (up to TAKES times) and the best take is kept."""
import glob, json, os, sys, time
import numpy as np, soundfile as sf, torch
from common import cer, f0
from lines import LINES
from voxcpm import VoxCPM
from faster_whisper import WhisperModel

lang, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
TAKES, GOOD = 5, 0.08
only = set(open("only.txt").read().split()) if os.path.exists("only.txt") else None
todo = [l for l in LINES if only is None or f"{lang}/{l['id']}" in only][part::parts]
os.makedirs(f"out/{lang}", exist_ok=True)
torch.set_num_threads(4)
ref = json.load(open("ref/ref.json"))[lang]
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
sr = m.tts_model.sample_rate
asr = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
f_ref = ref["f0"]

def take(text, seed):
    torch.manual_seed(seed)
    np.random.seed(seed)
    return np.asarray(m.generate(text=text, cfg_value=2.0, inference_timesteps=10, reference_wav_path=ref["wav"], prompt_wav_path=ref["wav"], prompt_text=ref["text"]), dtype=np.float32)

def hear(wav):
    sf.write("/tmp/t.wav", wav, sr)
    return "".join(s.text for s in asr.transcribe("/tmp/t.wav", language=lang, beam_size=5, condition_on_previous_text=False)[0]).strip()

res = []
t0 = time.time()
for l in todo:
    text, best = l[lang], None
    for k in range(TAKES):
        w = take(text, 100 * k + 7)
        heard = hear(w)
        r = {"id": l["id"], "lang": lang, "text": text, "heard": heard, "cer": round(cer(text, heard), 3), "sec": round(len(w) / sr, 2), "f0": round(f0(w, sr)), "take": k}
        # a take in another voice, or one that drags on, counts as a bad one too
        off = abs(np.log2(max(r["f0"], 1) / f_ref))
        r["score"] = round(r["cer"] + max(0, off - 0.35) + max(0, r["sec"] / (0.9 + len(text) * 0.085) - 1.3), 3)
        if best is None or r["score"] < best["score"]:
            best = r
            sf.write(f"out/{lang}/{l['id']}.wav", w, sr, subtype="PCM_16")
        if r["score"] <= GOOD:
            break
    res.append(best)
    print(f"{time.time() - t0:6.0f}s", json.dumps(best, ensure_ascii=False), flush=True)
json.dump(res, open(f"out/{lang}/report-{part}.json", "w"), ensure_ascii=False, indent=1)
