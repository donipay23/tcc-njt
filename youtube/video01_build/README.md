# Video 01 — Channel Tunnel: build pipeline

Pipeline used to edit the first video (documentary style, real footage + motion graphics).

1. `recog.py` + `match.py` — align narration script with the ElevenLabs voice-over (pocketsphinx) → `sents.json` (per-sentence timings).
2. `fetch.py` / `fetch3.py` — download footage & photos from Wikimedia Commons into `assets/` (not committed).
3. `mg.py` — motion graphics (maps, geological cross-sections, TBM diagrams, timelines) drawn with skia-python.
4. `edl.py` — edit decision list: 112 shots timed to the narration; `engine.py` renders footage (grade, Ken Burns, overlays).
5. `render_shots.py` — renders each shot; `audio.py` — synthesised SFX + ambient score; `assemble.sh` — concat + mix (VO, ducked music, SFX, loudnorm −14 LUFS).

`CREDITS.md` lists every Commons file used with author and licence — paste into the YouTube description.
