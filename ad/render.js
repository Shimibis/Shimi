// Renders index.html frame by frame (deterministic seek) and muxes into MP4 with ffmpeg.
// Usage: node render.js [audio.wav|mp3]
const { chromium } = require('playwright');
const { spawnSync } = require('child_process');
const fs = require('fs'), path = require('path');
const FPS = 30, DUR = 26;
(async () => {
  const dir = path.join(__dirname, 'frames');
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + path.join(__dirname, process.env.HTML || 'index.html'));
  await pg.evaluate(() => document.fonts.ready);
  const only = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;
  const n = FPS * DUR;
  for (let i = 0; i < n; i++) {
    if (only && !only.includes(i)) continue;
    await pg.evaluate(t => window.seek(t), i / FPS);
    await pg.screenshot({ path: path.join(dir, `f${String(i).padStart(4, '0')}.png`) });
  }
  await b.close();
  if (only) return;
  const audio = process.argv[2];
  const args = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.png')];
  if (audio) args.push('-i', audio);
  args.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18');
  if (audio) args.push('-c:a', 'aac', '-shortest');
  args.push(path.join(__dirname, process.env.OUT || (audio ? 'itay-chick-ad.mp4' : 'itay-chick-ad-silent.mp4')));
  const r = spawnSync('ffmpeg', args, { stdio: 'inherit' });
  process.exit(r.status);
})();
