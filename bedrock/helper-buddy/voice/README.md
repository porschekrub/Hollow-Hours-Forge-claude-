# The helper's voice

A Bedrock add-on can only play sounds that are in its own resource pack, so everything the helper says was recorded beforehand.

- `lines.py`: every line in Thai and English, and which chat message it belongs to.
- The recordings are made on the branch `helper-voice-gen` (GitHub Actions) with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) by OpenBMB, licence Apache-2.0. The two voices were designed from a written description; they are not copies of anybody's voice. A speech recogniser (Whisper large-v3) listens to every take and lines it does not understand are recorded again.
- `python3 bedrock/tools/make_helper_voice.py <folder with th/ and en/>` turns the recordings into `RP/sounds/helper`, `RP/sounds/sound_definitions.json` and `BP/scripts/voice_data.js`.

A new or changed message: add it to `lines.py`, record it, run the tool.
