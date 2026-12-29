#!/usr/bin/env python3
"""Measure a video: cuts, beat grid, drops, silences, loudness + contact sheet.
Run it on a REFERENCE to learn its rhythm, on MUSIC to get the beat grid, and on YOUR RENDER to check it.
  python analyze.py video.mp4 [--sheet sheet.jpg] [--fps 2]
Needs: pip install librosa numpy ; ffmpeg + ffprobe on PATH."""
import argparse, json, re, subprocess
import numpy as np
a = argparse.ArgumentParser(); a.add_argument("input"); a.add_argument("--sheet"); a.add_argument("--fps", type=float, default=2); a = a.parse_args()
ff = lambda *x: subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",a.input,*x], capture_output=True, text=True, errors="replace").stderr
info = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,r_frame_rate","-of","json",a.input]))
kinds = [s["codec_type"] for s in info["streams"]]; out = {"duration": float(info["format"]["duration"]), "streams": info["streams"]}
if "video" in kinds:
    out["hard_cuts"] = [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", ff("-an","-vf","select='gt(scene,0.25)',showinfo","-f","null","-"))]
    out["black"] = re.findall(r"black_start:\S+ black_end:\S+", ff("-an","-vf","blackdetect=d=0.1:pix_th=0.05","-f","null","-"))
    if a.sheet: subprocess.run(["ffmpeg","-v","error","-y","-i",a.input,"-frames:v","1","-vf",f"fps={a.fps},scale=480:-2,tile=5x{max(1,int(np.ceil(out['duration']*a.fps/5)))}",a.sheet], check=True)
if "audio" in kinds:
    import librosa
    raw = subprocess.run(["ffmpeg","-v","error","-i",a.input,"-vn","-ac","1","-ar","22050","-f","f32le","-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32).copy(); sr = 22050
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
    out["bpm"] = round(float(np.atleast_1d(tempo)[0]), 1); out["beats"] = [round(float(b), 2) for b in beats]
    if len(beats) > 3: out["beat_seconds"] = round(float(np.median(np.diff(beats))), 3)
    db = 20*np.log10(librosa.feature.rms(y=y)[0] + 1e-6); t = librosa.times_like(db, sr=sr); med = np.median(db)
    o = librosa.onset.onset_strength(y=y, sr=sr); pk = librosa.util.peak_pick(o, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=2, wait=8)
    out["hits"] = [round(float(librosa.frames_to_time(i, sr=sr)), 2) for i in pk]
    # a drop = a clear dip in level followed within 0.35 s by a strong onset
    out["drops"] = [round(float(librosa.frames_to_time(i, sr=sr)), 2) for i in pk if o[i] > np.percentile(o, 98) and any(d < med-10 for d, tt in zip(db, t) if 0 < librosa.frames_to_time(i, sr=sr)-tt < .35)]
    log = ff("-vn","-af","ebur128=peak=true","-f","null","-").split("Summary:")[-1]
    g = lambda k: (re.search(k + r":\s+(-?[\d.]+|-inf)", log) or [None, None])[1]
    out["lufs"], out["true_peak_db"], out["loudness_range"] = g("I"), g("Peak"), g("LRA")
    if out.get("hard_cuts") and len(beats): out["cuts_off_beat"] = [c for c in out["hard_cuts"] if np.min(np.abs(beats-c)) > .1]
print(json.dumps(out, ensure_ascii=False))
