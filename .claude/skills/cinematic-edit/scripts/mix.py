#!/usr/bin/env python3
"""Build the finished soundtrack from a cue sheet:  python mix.py cues.json mix.wav
{ "duration": 9.6, "lufs": -14,
  "music": {"file": "music.mp3", "start": 0, "gain": 0},          start = seconds into the track, gain in dB
  "gaps":   [[2.95, 3.2]],      music cut to silence just BEFORE a hit: this is what makes the hit feel big
  "muffle": [[4.0, 4.8]],       low-pass the music (picture is frozen / grey / under water), opens on the hit
  "voice": {"file": "vo.wav", "start": 0},                          optional; music ducks under it
  "sfx": [ {"file": "impact-bass-1.mp3", "t": 3.2, "gain": 0, "duck": true},   first transient is aligned to t
           {"file": "riser.mp3", "end": 3.2, "len": 1.5},           riser that ENDS on the hit
           {"sweep": [5200, 3200], "t": 1.6, "len": 0.8},           quiet glide that follows a slider / counter
           {"ticks": 14, "t": 1.6, "len": 0.8},                     detent clicks of a dial
           {"sub": 48, "t": 3.2, "len": 0.9, "duck": true} ] }      low drop under an impact
Needs: pip install numpy scipy ; ffmpeg on PATH. Paths are relative to the cue sheet."""
import json, os, re, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 48000; cs, dst = sys.argv[1:3]; C = json.load(open(cs, encoding="utf-8")); base = os.path.dirname(os.path.abspath(cs))
N = int(C["duration"]*SR); db = lambda d: 10**(d/20)
def load(f):
    r = subprocess.run(["ffmpeg","-v","error","-i",os.path.join(base, f),"-vn","-ac","2","-ar",str(SR),"-f","f32le","-"], capture_output=True)
    if r.returncode or not r.stdout: sys.exit(f"cannot read {f}: {r.stderr.decode(errors='replace')}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
def place(bus, x, t):
    i = int(round(t*SR)); s = max(0, -i); e = min(len(x), N - i)
    if e > s: bus[i+s:i+e] += x[s:e]
def ramp(points):                      # [(time, value)] -> smooth curve
    return np.interp(np.arange(N)/SR, *zip(*sorted(points)))
def fade(x, a=.004, b=.03):
    a, b = int(a*SR), min(int(b*SR), len(x)//2); x = x.copy(); x[:a] *= np.linspace(0,1,a)[:,None]; x[-b:] *= np.linspace(1,0,b)[:,None]; return x
music, fx, voice, duck = np.zeros((N,2)), np.zeros((N,2)), np.zeros((N,2)), np.ones(N); placed = []
if C.get("music"):
    m = C["music"]; x = load(m["file"])[int(m.get("start",0)*SR):]
    if len(x) < N: print(f"note: music is {N/SR-len(x)/SR:.1f}s shorter than the film", file=sys.stderr)
    place(music, x, 0); music *= db(m.get("gain", 0))
    if C.get("muffle"):
        low = sosfiltfilt(butter(4, 600, fs=SR, output="sos"), music, axis=0); w = np.zeros(N)
        for a, b in C["muffle"]: w = np.maximum(w, ramp([(0,0),(max(a-.08,0),0),(a+.001,1),(b-.012,1),(b,0),(N/SR+1,0)]))
        music = music*(1-w)[:,None] + low*1.25*w[:,None]
    for a, b in C.get("gaps", []): music *= ramp([(-1,1),(a-.05,1),(a,0.0),(b-.006,0.0),(b,1),(N/SR+1,1)])[:,None]
rng = np.random.default_rng(7)
for s in C.get("sfx", []):
    t, n = s.get("t", 0), int(s.get("len", .5)*SR); tt = np.arange(n)/SR
    if "file" in s:
        x = load(s["file"]); env = np.abs(x).max(1); pk = env.max() or 1; x = x/pk*.7
        if "end" in s:                 # ends on the hit: keep the tail that leads into its loudest point
            p = int(env.argmax()); L = min(n, p); x = x[p-L:p]*np.linspace(0,1,L)[:,None]**1.5; t = s["end"] - L/SR
        else:
            on = int(np.argmax(env > .35*pk)); lead = min(on, int(.012*SR)); x = x[on-lead:]; t -= lead/SR
            if "len" in s: x = x[:n]
        x = fade(x)
    elif "sweep" in s:
        f = np.geomspace(*s["sweep"], n); ph = 2*np.pi*np.cumsum(f)/SR
        x = (np.sin(ph)+.25*np.sin(2*ph))*np.sin(np.pi*tt/tt[-1])**.5*.05; x = fade(np.stack([x, x], 1), .02, .06)
    elif "ticks" in s:
        x = np.zeros((n+2400,2)); k = np.exp(-np.arange(900)/110)[:,None]
        for i in range(s["ticks"]):   # eased spacing, tiny level changes, so it never sounds like a machine gun
            p = int(n*(1-np.cos(np.pi*i/max(1,s["ticks"]-1)))/2); c = rng.normal(0,1,(900,1))*k*np.sin(2*np.pi*3100*np.arange(900)/SR)[:,None]; x[p:p+900] += c*.11*rng.uniform(.7,1)
    elif "sub" in s:
        f = s["sub"]*(1+1.6*np.exp(-tt*18)); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.2/s.get("len",.5)); x = np.tanh(x*1.8)*.6; x = fade(np.stack([x,x],1), .002, .1)
    else: sys.exit(f"unknown cue {s}")
    x = x*db(s.get("gain", 0)); pan = s.get("pan", 0); x = x*[min(1,1-pan), min(1,1+pan)]
    place(fx, x, t); placed.append([round(t,3), s.get("file") or next(iter(s))])
    if s.get("duck"): h = s.get("t", 0); duck = np.minimum(duck, ramp([(-1,1),(h-.01,1),(h+.005,.45),(h+.35,1),(N/SR+1,1)]))
if C.get("voice"):
    v = C["voice"]; place(voice, load(v["file"]), v.get("start", 0)); e = np.convolve(np.abs(voice).max(1), np.ones(9600)/9600, "same")
    duck = np.minimum(duck, 1 - .72*np.clip(e/(.25*(e.max() or 1)), 0, 1))
mix = music*duck[:,None] + fx + voice; mix[-int(.05*SR):] *= np.linspace(1,0,int(.05*SR))[:,None]
if not np.abs(mix).max(): sys.exit("the mix is silent")
def ffrun(x, af, *o): return subprocess.run(["ffmpeg","-hide_banner","-nostats","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af",af,*o], input=x.astype(np.float32).tobytes(), capture_output=True)
def loud(x):
    log = ffrun(x, "ebur128=peak=true", "-f","null","-").stderr.decode(errors="replace").split("Summary:")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+)", log)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", log)[1])
target = C.get("lufs", -14); g = target - loud(mix)[0]
for _ in range(3):                     # the limiter eats some level: measure again and correct
    y = np.frombuffer(ffrun(mix*db(g), "aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000", "-f","f32le","-ar",str(SR),"-").stdout, np.float32).reshape(-1,2)[:N]; L, P = loud(y); g += target - L
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s16le",dst], input=y.tobytes(), check=True)
print(json.dumps({"lufs": L, "true_peak_db": P, "seconds": round(len(y)/SR,2), "cues": sorted(placed)}))
