# The owner's shukr videos (1 Jan 2027)
- **Six light edits** (#421; DJI 0192-0197): captions, hook text, the ayah and hadith box; no music, zooms or effects beyond the box's soft whoosh.
- **Two recuts** (#422; DJI 0200, 0201): mixed and reordered into hook, body, rehook, payoff, ask, with the approved template (`recut.py`).
- The first versions were sent back: air before he speaks at cuts, glances at the phone, loose Arabic. This is the redo.

Order: `edit.py` (the takes) → `tight.py plan` (every cut on the voice) → `tight.py cut` (joins, colour evened, every other piece 8% closer,
`LIFT` for eyes coming up from the phone) → `final.py config` (captions, boxes, hook) → `../template/reel.py layers` → `final.py mux`
(the recuts: `reel.py masks layers mix`). `lines.py` holds the captions, set by hand; `caps.py` times them.

- The long freestyle (0197) opens on "a better 2026", a slip: its first line is 0196's.
- Left out of the recuts: "guaranteed you will have a better 2027" (a promise Allah didn't make in those words); "then it's not about you planning
  and writing" (read off the phone).
- ffmpeg's subtitles draw Arabic unjoined and back to front: draw it in Chromium.
- Check a file's length before sending it: a phone copy still being written was sent once.
