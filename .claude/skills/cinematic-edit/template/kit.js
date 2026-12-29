/* cinematic-edit kit: every function only adds tweens to a paused GSAP timeline, so any frame can be rendered on its own. */
const Kit = {
  beat: (n, bpm = 75, offset = 0) => offset + n * 60 / bpm,          // compute from the index, never add up rounded beats
  /* letters for Hebrew/Latin; whole words for joined scripts (Arabic). Hebrew vowels stay on their letter. */
  split(el) {
    const s = el.textContent, joined = /[\u0600-\u07FF]/.test(s);
    el.setAttribute("aria-label", s); el.textContent = "";
    const parts = joined ? s.split(/( )/) : s.match(/[\s\S][\u0591-\u05C7\u0300-\u036F]*/gu) || [];
    return parts.map(p => { const c = document.createElement("span"); c.className = "ch"; c.textContent = p === " " ? "\u00A0" : p; el.append(c); return c; });
  },
  /* the signature entrance: letters surge from below, rotated and blurred, one frame apart, start warm and land white */
  waveIn(tl, el, t, o = {}) {
    const ch = el._ch || (el._ch = Kit.split(el)), d = o.dur || .5, gap = o.gap || .04;
    tl.fromTo(ch, { opacity: 0 }, { opacity: 1, duration: .1, stagger: gap, ease: "none" }, t);
    tl.fromTo(ch, { yPercent: o.y ?? 70, rotation: o.rot ?? 14, scale: .55 }, { yPercent: 0, rotation: 0, scale: 1, duration: d, stagger: gap, ease: "back.out(1.25)" }, t);
    // blur has its own ease: an overshooting ease drives blur below zero and the letters go soft again
    tl.fromTo(ch, { filter: "blur(16px)" }, { filter: "blur(0px)", duration: d * .7, stagger: gap, ease: "power2.out" }, t);
    if (o.warm) tl.fromTo(ch, { color: o.warm }, { color: "#ffffff", duration: d + .25, stagger: gap, ease: "power1.in" }, t);
  },
  /* exits are about half as long as entrances */
  waveOut(tl, el, t, o = {}) {
    const ch = el._ch || (el._ch = Kit.split(el));
    tl.to(ch, { yPercent: o.y ?? -45, opacity: 0, filter: "blur(14px)", duration: .22, stagger: .018, ease: "power2.in" }, t);
  },
  roll(tl, el, from, to, t, dur, ease = "power2.inOut") {
    const p = { v: from }; el.textContent = from;
    tl.to(p, { v: to, duration: dur, ease, onUpdate: () => { el.textContent = Math.round(p.v); } }, t);
  },
  /* keep the shot at scale 1.04+ before a hit, so the pull-back and the shake never show the frame edge */
  /* the hit: anticipation -> punch-in peaking ON the beat -> flash -> shake -> settle. Pair with a music gap before t. */
  impact(tl, cam, flash, t, o = {}) {
    const z = o.zoom || 1.16;
    tl.to(cam, { scale: o.pre || 1.015, duration: .22, ease: "power1.in" }, t - .24);
    tl.to(cam, { scale: z, duration: .08, ease: "power4.in" }, t - .02);
    tl.to(cam, { scale: o.settle || 1.05, duration: .75, ease: "expo.out" }, t + .06);
    tl.fromTo(flash, { opacity: 0 }, { opacity: o.flash || .75, duration: .04, ease: "none", immediateRender: false }, t);
    tl.to(flash, { opacity: 0, duration: .32, ease: "power2.out" }, t + .04);
    [[-16, 9], [13, -8], [-8, -5], [5, 3], [0, 0]].forEach(([x, y], i) => tl.to(cam, { x, y, duration: .045, ease: "none" }, t + .02 + i * .045));
  },
  /* vertical strips slide in alternately from top and bottom, finishing together on the beat */
  stripsIn(tl, strips, t, dur = .55) {
    strips.forEach((s, i) => tl.fromTo(s, { yPercent: i % 2 ? 104 : -104 }, { yPercent: 0, duration: dur * .8, ease: "expo.out" }, t + (i / strips.length) * dur * .3));
  },
  /* show a shot wrapper only for [a, b). Wrappers that hold a <video> must stay untimed (no data-start). */
  shot(tl, el, a, b) { tl.set(el, { autoAlpha: a <= 0 ? 1 : 0 }, 0); if (a > 0) tl.set(el, { autoAlpha: 1 }, a); if (b) tl.set(el, { autoAlpha: 0 }, b); },
  ring(tl, el, t, size = 900) { tl.fromTo(el, { scale: .15, opacity: .9 }, { scale: size / 300, opacity: 0, duration: .7, ease: "expo.out", immediateRender: false }, t); },
  bubbles(tl, els, t) { els.forEach((b, i) => { tl.fromTo(b, { scale: 0 }, { scale: 1, duration: .55, ease: "back.out(1.6)" }, t + i * .05); tl.to(b, { y: -26 - i * 7, duration: 3, ease: "none" }, t); }); }
};
