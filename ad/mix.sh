#!/bin/bash
# Mixes timed narration (v2) over rhythmic music with sidechain ducking -> narration.wav
# Usage: ./mix.sh audio/music.mp3
set -e
cd "$(dirname "$0")"
M=${1:-audio/music.mp3}
ffmpeg -loglevel error -y -i audio/v2_l0.mp3 -i audio/v2_l1.mp3 -i audio/v2_l2.mp3 -i audio/v2_l3.mp3 -i audio/v2_l4.mp3 -i "$M" -filter_complex "
[0]adelay=900|900[a];[1]adelay=4700|4700[b];[2]adelay=10000|10000[c];[3]adelay=14500|14500[d];[4]adelay=24200|24200[e];
[a][b][c][d][e]amix=inputs=5:normalize=0,apad=whole_dur=30,atrim=0:30,asplit=2[vo][vo2];
[5]atrim=0:30,afade=t=in:d=0.5,afade=t=out:st=28.5:d=1.5,volume=0.55[mus];
[mus][vo2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];
[vo]volume=1.5[vol];
[duck][vol]amix=inputs=2:normalize=0,alimiter=limit=0.95[o]" -map "[o]" narration.wav
