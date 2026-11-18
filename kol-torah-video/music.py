# Original synthwave soundtrack + "mitzvah complete" jingles, synced to scene.html timeline.
import numpy as np, wave
SR = 44100; DUR = 79.0
N = int(SR * DUR); out = np.zeros(N)
bpm = 100; beat = 60 / bpm; bar = beat * 4
def f(n): return 440 * 2 ** ((n - 69) / 12)
def env(n, a=.005, r=.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e
def add(sig, t0, gain=1.):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i] * gain
def saw(fr, n): t = np.arange(n) / SR; return 2 * ((t * fr) % 1) - 1
def sq(fr, n): t = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * fr * t))
def smooth(x, k): return np.convolve(x, np.ones(k) / k, mode='same')
prog = [57, 53, 48, 55]  # A F C G
def chord(r): return [r, r + (3 if r in (57,) else 4), r + 7] if r != 57 else [r, r + 3, r + 7]
music_start, music_end = 6.0, 72.0
# pad from start (intro suspense)
t = 0.0
while t < DUR - 1:
    r = prog[int(t / bar) % 4]
    n = int(bar * SR)
    sig = sum(saw(f(m), n) + saw(f(m) * 1.004, n) for m in chord(r + 12 if r < 55 else r))
    e = np.minimum(1, np.arange(n) / (SR * .4)) * np.minimum(1, (n - np.arange(n)) / (SR * .4))
    add(smooth(sig * e, 18), t, .035)
    t += bar
# drums, bass, arp during main section
t = music_start
k = 0
while t < music_end:
    b = int((t - music_start) / bar) % 4; r = prog[b]
    pos = k % 8
    # bass eighths
    n = int(beat / 2 * SR)
    add(smooth(saw(f(r - 24), n) * env(n, .003, .12), 30), t, .28)
    if pos % 2 == 0:  # kick on beats
        nk = int(.25 * SR); tt = np.arange(nk) / SR
        kick = np.sin(2 * np.pi * (50 + 120 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
        add(kick, t, .9)
    if pos in (2, 6):  # snare
        ns = int(.2 * SR); add(smooth(np.random.randn(ns), 3) * env(ns, .001, .06), t, .35)
    add(np.random.randn(int(.03 * SR)) * env(int(.03 * SR), .001, .01), t, .08)  # hat
    if t > 13:  # arp lead
        notes = chord(r + 24)
        m = notes[pos % 3] + (12 if pos >= 6 else 0)
        add(smooth(sq(f(m), n) * env(n, .003, .09), 6), t, .07)
    t += beat / 2; k += 1
def jingle(t0, big=False):
    seq = [72, 76, 79, 84] + ([88, 91] if big else [])
    for i, m in enumerate(seq):
        n = int((.5 if i == len(seq) - 1 else .14) * SR)
        add(smooth(sq(f(m), n) * env(n, .003, .35 if i == len(seq) - 1 else .1), 4), t0 + i * .1, .18)
        add(saw(f(m - 12), n) * env(n, .003, .3), t0 + i * .1, .06)
for tj in (34.9, 45.2, 55.1): jingle(tj)
jingle(64.6, True)
for i in range(5):  # star pings in finale
    n = int(.25 * SR); add(np.sin(2*np.pi*f(84+i*2)*np.arange(n)/SR)*env(n,.002,.08), 64 + 1.4 + i*.25, .25)
# fade out tail
fade = np.ones(N); a, b_ = int(72 * SR), int(78.5 * SR); fade[a:b_] = np.linspace(1, 0, b_ - a); fade[b_:] = 0
out *= fade
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
