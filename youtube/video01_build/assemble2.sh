#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 -c "
import os, sys
from edl import SHOTS
from engine import shot_key
miss=[k for k,s in enumerate(SHOTS) if not os.path.exists('shots/'+shot_key(s)+'.mp4')]
if miss: print('MISSING', miss); sys.exit(1)
open('concat.txt','w').write(''.join(f\"file 'shots/{shot_key(s)}.mp4'\\n\" for s in SHOTS))
" 2>/dev/null || { echo "missing shots"; exit 1; }
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy video_only.mp4
# audio: VO -> -16 LUFS-ish, music ducked under VO, SFX on top, final loudnorm -14 LUFS
ffmpeg -v error -y -i vo_all.wav -i music2.wav -i sfx2.wav -filter_complex "\
[0:a]aformat=sample_rates=44100:channel_layouts=stereo,apad=pad_dur=15,asplit=2[vo][key];\
[1:a]volume=-4dB[mus];[mus][key]sidechaincompress=threshold=0.04:ratio=3:attack=80:release=600:makeup=1[musd];\
[2:a]volume=-2.5dB[fx];\
[vo][musd][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]" \
-map "[out]" -c:a pcm_s16le -t $(ffprobe -v error -show_entries format=duration -of csv=p=0 video_only.mp4) mix.wav
ffmpeg -v error -y -i video_only.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart final2.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 final2.mp4
