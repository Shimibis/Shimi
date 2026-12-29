#!/usr/bin/env python3
"""Cut the main subject (person, animal, car, product) out of a clip -> transparent WebM.
Put it as the TOP layer, text in the middle, the same source clip at the bottom = text behind the subject.

  python matte.py clip.mp4 subject.webm                      # fast (isnet)
  python matte.py clip.mp4 subject.webm --model quality      # birefnet_lite: best edges, much slower
  python matte.py clip.mp4 subject.webm --start 2 --dur 3 --preview check.jpg
Needs: pip install onnxruntime opencv-python-headless numpy ; ffmpeg + ffprobe on PATH.
Models download once to ~/.cache/cinematic-edit.
"""
import argparse, json, os, subprocess, sys, urllib.request
import cv2, numpy as np, onnxruntime as ort
MODELS = {
 "fast": ("isnet-general-use.onnx", "https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx", (.5,.5,.5), (1,1,1)),
 "quality": ("birefnet_lite.onnx", "https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx", (.485,.456,.406), (.229,.224,.225)),
}
def model_path(key):
    name, url, *_ = MODELS[key]
    d = os.path.join(os.path.expanduser("~"), ".cache", "cinematic-edit"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    if not os.path.exists(p):
        print("downloading", name, file=sys.stderr)
        urllib.request.urlretrieve(url, p + ".part"); os.replace(p + ".part", p)
    return p
def guided(gray, a, r, eps=1e-4):
    """Edge-aware upsample: snaps the soft 1024px mask to real edges in the full-size frame."""
    b = lambda x: cv2.boxFilter(x, -1, (r, r))
    mi, ma = b(gray), b(a); k = (b(gray*a) - mi*ma) / (b(gray*gray) - mi*mi + eps)
    return np.clip(b(k)*gray + b(ma - k*mi), 0, 1)
def main():
    p = argparse.ArgumentParser(); p.add_argument("input"); p.add_argument("output")
    p.add_argument("--model", choices=MODELS, default="fast"); p.add_argument("--start", type=float, default=0)
    p.add_argument("--dur", type=float); p.add_argument("--smooth", type=float, default=.3, help="0-0.6: flicker removal; lower for fast motion")
    p.add_argument("--keep-parts", action="store_true", help="keep small detached blobs (default: only the big subject)")
    p.add_argument("--preview", help="JPG contact sheet of the cutout on magenta"); a = p.parse_args()
    s = json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",a.input]))["streams"][0]
    w, h, fps = s["width"]//2*2, s["height"]//2*2, s["r_frame_rate"]
    cut = ["-ss", str(a.start)] + (["-t", str(a.dur)] if a.dur else [])
    rd = subprocess.Popen(["ffmpeg","-v","error",*cut,"-i",a.input,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r",fps,"-i","-","-c:v","libvpx-vp9","-pix_fmt","yuva420p","-crf","18","-b:v","0","-row-mt","1","-cpu-used","4","-auto-alt-ref","0",a.output], stdin=subprocess.PIPE)
    sess = ort.InferenceSession(model_path(a.model), providers=[x for x in ("CUDAExecutionProvider","CoreMLExecutionProvider","CPUExecutionProvider") if x in ort.get_available_providers()])
    name = sess.get_inputs()[0].name; mean, std = (np.array(x, np.float32) for x in MODELS[a.model][2:])
    prev, n, sheet, cover = None, 0, [], []
    while True:
        buf = rd.stdout.read(w*h*3)
        if len(buf) < w*h*3: break
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        x = ((cv2.resize(f, (1024,1024), interpolation=cv2.INTER_AREA).astype(np.float32)/255 - mean)/std).transpose(2,0,1)[None]
        m = np.asarray(sess.run(None, {name: x})[0][0,0], np.float32)
        if a.model == "quality": m = 1/(1+np.exp(-m)) if m.min() < 0 or m.max() > 1 else m
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
        m = guided(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)/255, m, max(3, w//240*2+1))
        if not a.keep_parts:
            c, lab, st, _ = cv2.connectedComponentsWithStats((m > .3).astype(np.uint8))
            if c > 2:
                big = st[1:, 4].max(); keep = [i for i in range(1, c) if st[i,4] > .08*big]
                k = cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((9,9), np.uint8)); m = m*k
        # smooth only where the frame barely changed, so moving edges never ghost
        if prev is not None and a.smooth:
            still = 1 - np.clip(cv2.absdiff(f, pf).max(2).astype(np.float32)/24, 0, 1)
            m = m*(1 - a.smooth*still) + prev*(a.smooth*still)
        prev, pf = m, f; al = np.clip((m - .08)/.84, 0, 1); cover.append(float((al > .5).mean()))
        wr.stdin.write(np.dstack([f, (al*255).astype(np.uint8)]).tobytes())
        if a.preview and n % 12 == 0:
            c3 = al[..., None]; sheet.append(cv2.resize((f*c3 + np.array([255,0,255])*(1-c3)).astype(np.uint8), (480, 480*h//w)))
        n += 1
    wr.stdin.close(); wr.wait(); rd.wait()
    if not n: sys.exit("no frames read")
    if a.preview:
        while len(sheet) % 3: sheet.append(np.zeros_like(sheet[0]))
        cv2.imwrite(a.preview, cv2.cvtColor(np.vstack([np.hstack(sheet[i:i+3]) for i in range(0, len(sheet), 3)]), cv2.COLOR_RGB2BGR))
    jump = max((abs(x-y) for x, y in zip(cover, cover[1:])), default=0)
    print(json.dumps({"frames": n, "size": [w,h], "fps": fps, "subject_area": round(float(np.mean(cover)),3), "max_area_jump": round(jump,3), "warning": "mask jumps - look at the preview" if jump > .06 else ("no clear subject" if np.mean(cover) < .01 else None)}))
if __name__ == "__main__": main()
