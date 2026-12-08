#!/bin/bash
# Mix v4: narration + ducked music + synthetic impact/whoosh SFX -> narration4.wav
set -e
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -i audio/vo3.mp3 -i audio/music.mp3 -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/boom.wav -i audio/whoosh.wav -i audio/whoosh.wav -i audio/whoosh.wav -i audio/whoosh.wav -filter_complex "[0]adelay=300|300,apad=whole_dur=26,atrim=0:26,asplit=2[vo][vo2];
[1]atrim=0:26,afade=t=in:d=0.5,afade=t=out:st=24.3:d=1.7,volume=0.5[mus];
[mus][vo2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];
[2]adelay=350|350,volume=0.55[h2];
[3]adelay=1300|1300,volume=0.55[h3];
[4]adelay=4550|4550,volume=0.55[h4];
[5]adelay=6300|6300,volume=0.55[h5];
[6]adelay=9300|9300,volume=0.55[h6];
[7]adelay=10200|10200,volume=0.55[h7];
[8]adelay=11650|11650,volume=0.55[h8];
[9]adelay=13000|13000,volume=0.55[h9];
[10]adelay=14700|14700,volume=0.55[h10];
[11]adelay=16650|16650,volume=0.55[h11];
[12]adelay=18100|18100,volume=0.55[h12];
[13]adelay=19050|19050,volume=0.55[h13];
[14]adelay=20700|20700,volume=0.55[h14];
[15]adelay=22000|22000,volume=0.55[h15];
[16]adelay=4050|4050,volume=0.5[h16];
[17]adelay=8850|8850,volume=0.5[h17];
[18]adelay=11150|11150,volume=0.5[h18];
[19]adelay=16849|16849,volume=0.5[h19];
[vo]volume=1.4[vol];
[duck][vol][h2][h3][h4][h5][h6][h7][h8][h9][h10][h11][h12][h13][h14][h15][h16][h17][h18][h19]amix=inputs=20:normalize=0,alimiter=limit=0.95,atrim=0:26[o]" -map "[o]" narration4.wav
