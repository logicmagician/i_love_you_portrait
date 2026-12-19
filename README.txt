I LOVE YOU - an interactive typographic portrait
=================================================

RUN IT
  Open index.html in any modern browser (double-click it, or serve the folder
  with any static server). No install, no build step, no network access, no
  external libraries, fonts or CDNs. One self-contained file (~250 KB).

CONTROLS
  Tap / click ........ pause or resume
  Double-tap ......... toggle the closer portrait view (drag to pan while close)
  Buttons (bottom) ... pause/resume, closer view, replay
  Mouse .............. subtle depth parallax
  Keyboard ........... Space = pause, Z = closer view, R = replay
  URL options ........ ?t=8 freezes the animation at 8 s (used for testing),
                       &zoom=1 starts in the closer view.
  Reduced-motion users get the finished portrait immediately; Replay plays it.

THE ANIMATION (about 15 s)
  Stage 1 (0-2.5 s)  Large "I LOVE YOU", "LOVE", "YOU" and heart symbols
                     fill the screen, with dim words behind them for depth.
  Stage 2 (2.5-13 s) Every glyph shrinks (exponentially, as if receding into
                     depth) while moving to its target position. The 42 large
                     "hero" words and hearts each shrink into a real position
                     in the portrait. Thousands of new, smaller glyphs arrive
                     from nearer depth with per-glyph timing, swirl and size,
                     coarse cells first and the finest detail last. Nothing is
                     a whole-picture zoom.
  Stage 3 (13-15 s)  About 25,000 tiny words, letters and hearts settle into
                     the complete portrait. No photograph is ever drawn.

HOW THE PHOTO BECOMES TYPOGRAPHY  (tools/extract.py, run once, offline)
  1. Grayscale, light blur (sigma 1.3) to remove the graphite hatching.
  2. Tonal map = 50% percentile stretch + 50% CLAHE (local contrast), then an
     unsharp mask so fingers, watch and embroidery keep their edges. No single
     global threshold is used.
  3. Edge map (Sobel) and local standard deviation give a detail map, boosted
     by soft importance blobs over the face, the hand and the wristwatch.
  4. Adaptive quadtree: 64 -> 32 -> 16 -> 8 -> 4 px cells. Flat areas stay
     coarse (16 px); detailed areas split down to 4 px. Result: 3,444 / 7,466 /
     13,912 cells at 16 / 8 / 4 px.
  5. Each cell becomes one particle: position (jittered), cell size, tone
     (0-255, local mean with a little min/max bias for line detail) and a glyph.
  6. Particles are packed as 7 bytes each and base64-encoded into index.html.
     Only particle coordinates and tones are embedded; the source photograph
     is not in the app, the ZIP, or anything drawn.

HOW IT RENDERS (index.html)
  - Canvas 2D, requestAnimationFrame, typed arrays, no per-frame allocation.
  - Glyphs are pre-rasterised into a small sprite atlas (8 size tiers x 15
    glyphs) and blitted with drawImage; large hero glyphs are drawn directly.
  - Brightness = per-particle alpha (white/light/mid/dark gray on near-black).
    Glyph size is equalised by measured "ink" so hearts and thin letters
    deposit similar light.
  - Hearts are vector paths (consistent on every device); words use the
    system bold sans-serif.
  - Adaptive pixel ratio (max 2x), and it drops resolution automatically if
    frames run slow. The loop idles when nothing is changing.
  - Responsive: the 3:4 portrait is fit with no cropping at any size.

TESTING DONE (be aware of what this does and does not prove)
  Simulated environment only: headless Chromium (Playwright), viewport 390x844,
  device scale factor 3, touch emulation, software rasteriser (no GPU).
  - Frames inspected at t = 0, 3, 5, 6, 8, 9, 11, 12 and 15.2 s, and in the
    closer view. Opening text is large and readable; glyphs shrink and new ones
    assemble; the end state shows face, smile, hair, hand on cheek, shoulder,
    sleeve and background at phone size. Watch and embroidery are present but
    only partly legible at 390 px width; the closer view shows them better.
  - Tone check: blurred render vs. blurred tone map, correlation about 0.83,
    response close to linear. This number is a sanity check, not proof of
    quality; the visual inspection above is the real judgement.
  - Taps: tap pauses/resumes, double-tap toggles close view, buttons and replay
    work. No script errors.
  - Performance: software-rendered headless Chromium measured about 50 ms per
    frame during the heaviest stage. A real phone GPU is expected to be much
    faster, but that is NOT measured. NOT tested on a real phone, real touch
    hardware, Safari/iOS or Android Chrome. Please try it on your device.

KNOWN LIMITS
  - Fine embroidery and the watch face are suggested rather than crisp; this is
    a limit of roughly 2.5 px glyph cells on a 390 px wide screen.
  - Heart glyphs are drawn as paths, so they resemble rather than reproduce the
    exact Unicode shapes (heart, white heart, heavy heart, rotated heart,
    heart exclamation).

REGENERATING FROM A DIFFERENT PHOTO
  Edit SRC in tools/extract.py, then run tools/build.sh (needs Python with
  numpy and opencv-python). It rewrites index.html from tools/template.html.
