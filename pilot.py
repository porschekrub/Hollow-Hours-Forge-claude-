"""Three designed voices, a few lines each: how long it takes, what a speech recogniser hears."""
import os, sys, time, json
import numpy as np, soundfile as sf, torch
from common import cer, f0
from voxcpm import VoxCPM
os.makedirs("out", exist_ok=True)
torch.set_num_threads(4)
VOICES = {
    "bright": "A cheerful young man with a bright, light, friendly voice, lively pace",
    "cartoon": "A cute energetic cartoon sidekick, high-pitched playful boyish voice, excited",
    "warm": "A calm, warm and polite young man with a soft voice",
}
TH0 = "สวัสดีครับ ผมเป็นผู้ช่วยของคุณ วันนี้ให้ผมช่วยอะไรดี ขุดแร่ ตัดไม้ หรือสร้างบ้าน บอกมาได้เลยครับ"
TESTS = [("th", "ไปหาแร่แล้วนะ เดี๋ยวขุดมาให้เยอะๆ เลย"), ("th", "ผมสลบแล้ว เอาอาหารอะไรก็ได้มาให้กินหน่อย"), ("th", "งอนแล้วนะ!"), ("en", "Leveled up! I'm stronger now, let's keep going!")]
v = sys.argv[1]
t = time.time()
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
sr = m.tts_model.sample_rate
print(torch.__version__, flush=True); print("load", time.time() - t, "sr", sr, flush=True)
res = []
def say(name, text, **k):
    torch.manual_seed(7); np.random.seed(7)
    t = time.time()
    w = m.generate(text=text, cfg_value=2.0, inference_timesteps=10, **k)
    d = time.time() - t
    sf.write(f"out/{name}.wav", w, sr)
    res.append({"name": name, "text": text, "sec": len(w) / sr, "took": d, "f0": f0(w, sr)})
    print(res[-1], flush=True)
say(f"{v}_ref", f"({VOICES[v]}){TH0}")
for i, (lang, x) in enumerate(TESTS):
    say(f"{v}_{i}_{lang}", x, reference_wav_path=f"out/{v}_ref.wav")
say(f"{v}_0_cont", TESTS[0][1], reference_wav_path=f"out/{v}_ref.wav", prompt_wav_path=f"out/{v}_ref.wav", prompt_text=TH0)
del m
from faster_whisper import WhisperModel
a = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
for r in res:
    lang = "en" if "_en" in r["name"] else "th"
    ref = r["text"].split(")", 1)[-1]
    r["heard"] = "".join(s.text for s in a.transcribe(f"out/{r['name']}.wav", language=lang, beam_size=5)[0])
    r["cer"] = cer(ref, r["heard"])
    print(r, flush=True)
json.dump(res, open(f"out/{v}.json", "w"), ensure_ascii=False, indent=1)
