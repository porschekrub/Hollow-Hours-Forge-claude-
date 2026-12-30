#!/usr/bin/env python3
"""The helper's recorded voice: turns the recordings (wav) into the resource pack's sounds and the script's table.

  python3 make_helper_voice.py <folder with th/<id>.wav and en/<id>.wav>     everything
  python3 make_helper_voice.py                                              only the table and sound_definitions.json,
                                                                            from the .ogg files that are there

The recordings are made by the branch helper-voice-gen of this repository (see helper-buddy/voice/README.md)."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "helper-buddy")
sys.path.insert(0, os.path.join(ROOT, "voice"))
from lines import LINES  # noqa: E402

OUT = os.path.join(ROOT, "RP", "sounds", "helper")
RATE, QUALITY = 24000, 0  # clear speech at about 4.5 KB a second (and 4 KB a file): the pack is also for phones
# silence cut off at both ends, the same loudness for every line, no peaks above -1.5 dB
FILTER = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
          "highpass=f=70,{gain}alimiter=limit=0.84:level=false,afade=t=in:d=0.008")


def run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True)


def loudness(wav):
    # short lines are padded: the meter needs a moment of sound to say anything
    t = run("ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", FILTER.format(gain="") + ",aloop=loop=8:size=2e6,atrim=end=12,ebur128", "-f", "null", "-").stderr
    return float(t[t.rindex("I:") + 2:].split("LUFS")[0])


def encode(job):
    wav, ogg = job
    os.makedirs(os.path.dirname(ogg), exist_ok=True)
    gain = max(-20.0, min(20.0, -16.0 - loudness(wav)))
    run("ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", wav, "-af", FILTER.format(gain=f"volume={gain:.2f}dB,"), "-ac", "1", "-ar", str(RATE),
        "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", str(QUALITY), ogg)


def seconds(ogg):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ogg).stdout)


def main():
    pool = ThreadPoolExecutor(os.cpu_count())
    want = {os.path.join(OUT, lang, l["id"] + ".ogg") for lang in ("th", "en") for l in LINES}
    if len(sys.argv) > 1:
        list(pool.map(encode, [(os.path.join(sys.argv[1], os.path.relpath(o, OUT)[:-3] + "wav"), o) for o in sorted(want)]))
    for d, _, files in os.walk(OUT):
        for f in files:
            if os.path.join(d, f) not in want:
                os.remove(os.path.join(d, f))  # a line that no longer exists
    have = sorted(o for o in want if os.path.exists(o))
    if len(have) < len(want):
        print(f"WARNING: {len(want) - len(have)} recordings are missing")
    secs = dict(zip(have, pool.map(seconds, have)))
    ticks = {(lang, l["id"]): max(1, round(20 * secs.get(os.path.join(OUT, lang, l["id"] + ".ogg"), 0))) for lang in ("th", "en") for l in LINES}
    defs = {f"helper.voice.{lang}.{l['id']}": {"category": "neutral", "min_distance": 4.0, "max_distance": 24.0,
                                              "sounds": [{"name": f"sounds/helper/{lang}/{l['id']}", "volume": 1.0, "load_on_low_memory": True}]}
            for lang in ("th", "en") for l in LINES}
    os.makedirs(os.path.join(ROOT, "RP", "sounds"), exist_ok=True)
    with open(os.path.join(ROOT, "RP", "sounds", "sound_definitions.json"), "w", encoding="utf8") as f:
        f.write('{"format_version": "1.14.0", "sound_definitions": {\n' + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in defs.items()) + "\n}}\n")
    j = lambda x: json.dumps(x, ensure_ascii=False)
    with open(os.path.join(ROOT, "BP", "scripts", "voice_data.js"), "w", encoding="utf8") as f:
        f.write("// Made by bedrock/tools/make_helper_voice.py from helper-buddy/voice/lines.py. [id, start of the chat message, ticks in Thai, ticks in English]\n")
        f.write("export const VOICE_LINES = [\n" + "".join(f"    {j([l['id'], l['pat'], ticks['th', l['id']], ticks['en', l['id']]])},\n" for l in LINES if l["pat"][0] != "@") + "];\n")
        f.write("/** \"I am Mochi, your helper\" for every name a helper can be born with. */\n")
        f.write("export const NAME_LINES = {\n" + "".join(f"    {j(l['pat'][1:])}: {j([l['id'], ticks['th', l['id']], ticks['en', l['id']]])},\n" for l in LINES if l["pat"][0] == "@") + "};\n")
    print(f"{len(LINES)} lines, {len(have)} recordings, {sum(secs.values()) / 60:.1f} minutes, {sum(os.path.getsize(o) for o in have) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
