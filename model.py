import json, os, torch
from huggingface_hub import snapshot_download

def load(threads=4):
    """VoxCPM2 on the processor. The weights are bfloat16; these machines are much faster with float32."""
    from voxcpm import VoxCPM
    p = snapshot_download("openbmb/VoxCPM2")
    f = os.path.join(p, "config.json")
    c = json.load(open(f))
    if c.get("dtype") != "float32":
        c["dtype"] = "float32"
        os.remove(f)
        json.dump(c, open(f, "w"))
    torch.set_num_threads(threads)
    m = VoxCPM(p, None, enable_denoiser=False, optimize=False, device="cpu")
    return m, m.tts_model.sample_rate
