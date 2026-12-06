#!/bin/bash
# Mixes the single-take narration over rhythmic music with sidechain ducking -> narration.wav (26s)
# Usage: ./mix.sh [music.mp3]
set -e
cd "$(dirname "$0")"
M=${1:-audio/music.mp3}
ffmpeg -loglevel error -y -i audio/vo3.mp3 -i "$M" -filter_complex "
[0]adelay=300|300,apad=whole_dur=26,atrim=0:26,asplit=2[vo][vo2];
[1]atrim=0:26,afade=t=in:d=0.5,afade=t=out:st=24.3:d=1.7,volume=0.5[mus];
[mus][vo2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];
[vo]volume=1.4[vol];
[duck][vol]amix=inputs=2:normalize=0,alimiter=limit=0.95[o]" -map "[o]" narration.wav
