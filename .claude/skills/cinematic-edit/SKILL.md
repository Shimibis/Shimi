---
name: cinematic-edit
description: Edit or build short videos at high-end launch-film level - big glowing titles that sit BEHIND the person or object, letters that surge in one by one, glass sliders and toggles that drive the picture, beat-locked cuts, impacts, strip transitions, and a full sound mix (silence before the hit, muffled sections, risers, whooshes, UI ticks). Use for any request to edit a clip, make a reel, ad or promo, add captions or titles behind a person, add effects or sound design, or "make it look like that video". Works in Hebrew (RTL) and English. Hebrew triggers - ערוך לי סרטון, כתוביות מאחורי הדמות, אפקטים, סאונד, רילס, פרומו.
---

# Cinematic edit

HTML + GSAP rendered to MP4 by HyperFrames, with three scripts of its own: `matte.py` (cut the subject out), `mix.py` (soundtrack), `analyze.py` (measure a reference, music, or your own render). `template/` is a finished 8.8 s film using every technique here: start from a copy of it, never from a blank page.

Read before starting: `references/style.md` (what makes this level, with numbers) and `references/sound.md`.

## Setup (once per computer)

Check, and install only what is missing, telling the person what you install: Node 22+, FFmpeg + ffprobe on PATH, Python 3.10+.
Make a venv and use its Python for the scripts: `pip install onnxruntime opencv-python-headless numpy scipy librosa`.
Render with `npx hyperframes`. It sends usage statistics; set `HYPERFRAMES_NO_TELEMETRY=1` unless the person wants that. If the official `hyperframes` skills are installed, use them for its file format; the rules here win on style.

## Workflow

1. **Brief.** Know: the one idea of the film, length, 9:16 or 16:9, language, what footage and music exist. Ask only for what is missing. If they give a reference video, run `analyze.py ref.mp4 --sheet s.jpg` and look at the sheet.
2. **Material.** Their footage first. If shots must be generated, use whichever video generator they have, and ask before spending credits. Prompt for: one clear subject, empty space where the title goes, one strong action, camera movement that can continue into the next shot.
3. **Music first.** The music is the clock. `analyze.py music.mp3` gives `bpm`, `beat_seconds`, `beats`, `drops`. No music: ask for a track (their Suno or library file); never pass off a synthetic bed as finished music.
4. **Beat sheet, in writing, before any code.** One row per shot: start-end in beats | picture | words (1-4) | the UI object and what it *does* to the picture | how it leaves | sounds. Every row needs a cause and an effect. Show it to the person if the film is over 20 s.
5. **Cutouts.** `matte.py clip.mp4 subject.webm --preview check.jpg`, then LOOK at check.jpg: ears, hair, hands, held objects. Parts missing or flickering: `--model quality` (about 7 s a frame on a CPU), or move the title so the bad edge is not over a letter. Trim the clip first; matte only the seconds that carry a title.
6. **Build** from a copy of `template/`. Compute every time with `Kit.beat(n, bpm, offset)`.
7. **Mix.** Write `cues.json`, run `mix.py`, put the one WAV in the film.
8. **Check, fix, render** (below). Deliver the MP4 with a short note on what to look at.

## The layers that put text behind someone

Inside one `.cam` so they move together: `plate` (the clip) → `dim` (dark wash) → `behind` (title) → `subject` (the cutout) → `front` (bubbles). UI sits outside `.cam`.

- Plate and cutout need the SAME `data-start`, `data-duration`, `data-media-start` and `data-playback-rate`, or the edge doubles. If the matte was cut with `--start/--dur`, cut the plate with the same values.
- Fade the dim in ~0.12 s BEFORE the title. It sits under the subject, so the person stays bright and pops forward. This is most of the effect.
- Cover 15-35% of the word: enough to read depth, never so much that it can't be read. Hide the middle of a letter, not a whole short letter (י, ו, i, l).
- Title size 20-28% of the frame height for 1-2 words.

## Kit (`kit.js`, `kit.css`)

`Kit.waveIn / waveOut` letters · `Kit.roll` counting numbers · `Kit.impact` the hit · `Kit.stripsIn` strip transition · `Kit.ring` shockwave · `Kit.bubbles` · `Kit.shot` show a shot for a time window. CSS: `.glow .glass .slider .toggle .bubble .grey`. `template/index.html` shows each in use.

Traps already hit once:
- A wrapper that contains a `<video>` must have no `data-start`; show it with `Kit.shot`.
- Never animate `filter: blur` with `back.out`/`elastic`: overshoot blurs a landed letter again.
- Move things with `x/y/scale`, not `left/top`.
- Keep a shot at scale 1.04+ before `impact`, or the frame edge shows.
- Hebrew: `dir="rtl"` on the text, `dir="ltr"` on numbers and slider tracks; letters may animate one by one. Arabic letters join, so the kit animates whole words. Fonts: Heebo ships in `assets/fonts` (Hebrew + Latin, 500 and 800).
- 9:16: set the root to 1080x1920, titles at 200-260 px on two lines, keep text out of the top 220 px and bottom 380 px (app buttons).

## Before you say it is done

1. `npx hyperframes lint` : 0 errors.
2. Draft render (`-q draft`), then a sheet at 5 frames a second, and look at it. Look at single frames 2-3 frames after every title lands and at each transition at full frame rate.
3. Ask of every shot: does the title cover a face? Is a landed title dead still? Can each line be read in time (0.5 s + 0.3 s a word)? Is anything on screen without a cause?
4. `analyze.py render.mp4`: `cuts_off_beat` empty or intended, `lufs` about -14, `true_peak_db` at or under -1, `black` empty.
5. Final: `-q delivery`. You cannot hear: say the sound was measured, and ask the person to listen once with headphones and once on a phone.

When the person says what they like or dislike, add it as one line to `references/taste.md` (create it) and read that file at the start of every film. That is how the reference creator's editor got good.
