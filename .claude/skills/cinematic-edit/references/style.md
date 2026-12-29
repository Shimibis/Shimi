# What makes this level (measured from the reference film, 55 s, 1920x1080, 24 fps)

The reference: a self-promotional film by the creator Elhanan Portan, edited by an AI agent: 20+ generated shots, one idea ("a crew of one"). Learn the grammar; do not copy its shots, lines or name.

## The five rules under everything

1. **The interface causes the picture.** A "Crew" slider drags 212 → 1 and the title counts with it. A toggle flips and a grey still becomes colour and motion. A colour wheel turns and the dress changes. A prompt box is typed in, the button is pressed, the shot appears. "Muffled / Sound on" changes the actual music. No decoration that does nothing.
2. **Everything lands on one beat grid.** Beat = 0.80 s. Hard cuts at 4.0, 4.8, 5.6, 22.4, 23.2, 24.0, 24.8, 28.8, 32.0. Shots last 1, 2, 3 or 4 beats.
3. **Pull back before a hit.** Four big entries (12.4, 32.0, 46.4, 52.8 s) each come after a dip to near silence. The picture does the same: dark and slow, then bright and fast.
4. **Few words, huge.** 1-4 words a shot, bold grotesque, tight tracking, white. Dark wash under them, soft glow around them.
5. **Every shot leaves through something.** Hard cuts are the minority and sit on the beat.

## Titles

- Letters come in one after another (~0.04 s apart), from below or above, tilted, small and blurred, over ~0.5 s; the word looks like a wave. They often enter warm (yellow/orange) and turn white as they settle.
- Then they stop completely. Exits take half the time.
- Behind the subject: "212 people" behind a car roof; "7 8" on either side of a standing person; "Still" partly behind an animal's head.
- The word can take the material of the scene: knitted letters for a knitted world, lit by lightning, letters filled with footage (end logo).
- A number replaces a sentence whenever it can.

## Glass UI

Pill or rounded card, see-through with blur and slight darkening, a thin bright edge with a faint rainbow, a soft shadow, a glow in the colour of the scene. Slightly tilted in 3D, tilting a little more on hits. One control per shot, lower third or beside the subject.

## Transitions used (use 3-5 kinds in a film)

| Transition | Build |
|---|---|
| Hit: flash + punch-in + shake | `Kit.impact` |
| Strips from top and bottom | `Kit.stripsIn`; the first frame of the next shot in the strips, swap to the playing video once they land |
| Spin: outgoing shot rotates with heavy blur, incoming finishes the same turn | rotation 0→35° `power3.in` + scale 1.4, cut at the fastest frame, next shot -35°→0 `expo.out`; `data-motion-blur="on"` |
| Zoom through an object (watch dial, button) | scale the shot around that point to 8-12x, next shot revealed in a `clip-path: circle()` there |
| Colour takes over from a point | same shot grey and colour, stacked; the colour one opens with a growing mask |
| Something from the scene wipes it (knitting rows, a wave, dust) | the next shot in rows/cells that fill with a stagger |
| Shot shrinks into a wall of all shots | for the ending: "22 worlds" recap grid |

## Shape of the film

0-4 s: the strongest shot is already moving, the idea is stated through one control, first hit at 4 s. Middle: a new trick every 2-4 beats, never the same entrance twice in a row, colour world changes each time. One quiet, dark or muffled stretch around the middle (29-32 s) so the return feels big. Then the largest scale shot (45-49 s), recap wall, logo, the opening idea repeated in three words.

Smaller budget: 15 s with 5 shots and 3 techniques done perfectly beats 30 effects.
