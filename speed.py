import json, os, time, torch, numpy as np, sys, glob
from huggingface_hub import snapshot_download
p = snapshot_download("openbmb/VoxCPM2")
f = os.path.join(p, "config.json"); c = json.load(open(f)); c["dtype"] = "float32"
os.remove(f); json.dump(c, open(f, "w"))
from voxcpm import VoxCPM
m = VoxCPM(p, None, enable_denoiser=False, optimize=False, device="cpu")
sr = m.tts_model.sample_rate
print(next(m.tts_model.base_lm.parameters()).dtype, flush=True)
os.system("grep -m1 'model name' /proc/cpuinfo; grep -m1 -o -E 'avx512_bf16|amx_bf16|avx512f|avx2' /proc/cpuinfo; free -g | head -2; nproc")
for n in (4, 2):
    torch.set_num_threads(n); torch.manual_seed(7); t = time.time()
    w = m.generate(text="ไปหาแร่แล้วนะ เดี๋ยวขุดมาให้เยอะๆ เลย", cfg_value=2.0, inference_timesteps=10)
    print("float32 threads", n, "sec", len(w) / sr, "took", time.time() - t, flush=True)
