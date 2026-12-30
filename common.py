import re, unicodedata, time, os
import numpy as np

def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w\u0e00-\u0e7f]", "", s).replace("ๆ", "").replace("ํา", "ำ").replace("เเ", "แ")

def cer(ref, hyp):
    a, b = norm(ref), norm(hyp)
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return float(d[-1]) / max(1, len(a))

def f0(wav, sr):
    import librosa
    y = librosa.resample(np.asarray(wav, dtype=np.float32), orig_sr=sr, target_sr=16000)
    v = librosa.yin(y, fmin=70, fmax=500, sr=16000)
    r = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
    n = min(len(v), len(r))
    k = r[:n] > 0.3 * r.max()
    return float(np.median(v[:n][k]))
