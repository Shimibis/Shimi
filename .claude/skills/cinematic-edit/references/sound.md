# Sound

What the reference does, measured: -14.1 LUFS overall, loudness range only 3.5 LU (dense and steady), so contrast comes from **silence and filtering**, not from volume.

| Moment | Sound | In `cues.json` |
|---|---|---|
| Just before every big hit | music cut for 0.1-0.25 s | `gaps` |
| The hit | impact + low sub drop, music ducks and returns | `file` + `sub`, `duck: true` |
| 1-1.5 s before the hit | riser that ends exactly on it | `file` + `end` + `len` |
| Slider or counter going down / up | a quiet glide falling 5200→3200 Hz / rising 3200→5500 Hz, exactly as long as the movement | `sweep` |
| Dial, zoom wheel, typing | small detent clicks | `ticks` |
| Grey still, "muted", underwater, flashback | everything above ~600 Hz removed, opens on the next beat | `muffle` |
| Shot leaves fast | whoosh, panned in the direction of the move | `file` + `pan` |
| Scene's own world (engine, water, crowd) | the clip's real sound, low under the music | `file`, gain -12 to -18 |

Rules
- A sound needs something visible that causes it. 1-3 per beat, not more.
- Two or three takes of a repeated sound; never the same whoosh on every cut.
- `mix.py` aligns the first strong transient of a file to `t`, so give `t` as the moment on screen.
- Music with energy only under 150 Hz disappears on phones.
- Speech: put it in `voice`; music ducks under it. Titles land on the spoken word (`npx hyperframes transcribe`).
- Bundled effects: `template/assets/sfx` (Pixabay licence, see CREDITS.md). `music.wav` in the template is a rough test bed, not music to publish.
- The person's own music (Suno or a library): check its licence covers their use.
