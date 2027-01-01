# The owner's shukr videos (1 Jan 2027)
- **Six light edits** (#421; DJI 0192-0197): captions, hook text, the ayah and hadith box; no music, zooms or effects beyond the box's soft whoosh.
- **Two recuts** (#422; DJI 0200, 0201): mixed and reordered into hook, body, rehook, payoff, ask, with the approved template (`recut.py`).
- Sent back twice: first for air before he speaks at cuts, glances at the phone and loose Arabic; then for repeats left in ("due to" twice), words
  cut off, and the second recut's grain, flicker and different-sounding voice. `takes.py` is the third cut.

Order: `takes.py WORK NAME…` (`SP`: one clean take of every line, chosen by ear) → `tight.py WORK cut NAME` (joins, colour evened, every other piece 8%
closer, the picture led past a glance) → recuts only: `degrain.py` (the speckled doorway softly out of focus) → `final.py WORK config NAME` (captions,
boxes, hook) → recuts only: `../template/reel.py DIR masks` (titles behind his head) → `reel.py DIR layers` → `final.py WORK mux NAME` (the same voice
chain for all eight, effects well under it, crf 12). `tight.py plan` is the old planner: it let the repeats through.
`lines.py` holds the captions, set by hand; `caps.py` times them.

- The long freestyle (0197) opens on "a better 2026", a slip: its first line is 0196's.
- Left out of the recuts: "guaranteed you will have a better 2027" (a promise Allah didn't make in those words); "then it's not about you planning
  and writing" (read off the phone).
- ffmpeg's subtitles draw Arabic unjoined and back to front: draw it in Chromium.
- Check a file's length before sending it: a phone copy still being written was sent once.
- Full-screen cards (`goals`) cover two shots in the recuts: a 0.9 s look at the phone (8, 0:50) and a shot that opens turned away (7, 0:20).
- `reel.py layers` skips frames already drawn: clear `front/` and `back/` after any change to the cut or the captions.
- The masters are on the owner's Drive: Rafiq videos / Shukr, 1 to 8.
- **Video 9, the best-of** (#423): `best.py WORK all` stitches the strongest lines of 194, 193 and 196 (order chosen in `tools/typesafe-exp/shukr_best_script.py`),
  then `reel.py layers` and `final.py WORK mux best`.
