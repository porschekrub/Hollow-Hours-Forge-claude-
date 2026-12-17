"""Reads every line of lines.json with each listed Kokoro voice. Usage: python speak.py lines.json outdir"""
import json, os, sys
import numpy as np
import soundfile as sf
from kokoro import KPipeline

cfg = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
pipe = KPipeline(lang_code='a')
for voice in cfg['voices']:
    for name, text in cfg['lines'].items():
        chunks = [a for _, _, a in pipe(text, voice=voice, speed=cfg.get('speed', 1.0))]
        audio = np.concatenate([np.asarray(c) for c in chunks])
        sf.write(f'{out}/{voice}_{name}.wav', audio, 24000)
        print(voice, name, round(len(audio) / 24000, 2), 's')
