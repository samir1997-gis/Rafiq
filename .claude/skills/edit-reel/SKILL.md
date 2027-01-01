---
name: edit-reel
description: Edit a talking-head video the owner sends (a Drive link or an upload) into a finished Rafiq reel with the owner's approved template. Use whenever the owner sends footage to edit, asks for a reel or a video edit, or says "edit this".
---

# Edit a reel (the owner's approved method, 8 Oct 2026)

Every talking-head clip goes through `brag-quiz/reels/template/reel.py`. Read `brag-quiz/reels/template/README.md`
and `brag-quiz/VIDEO-STYLE.md` first. Don't change the method unless the owner asks; their feedback is already built in.

1. Work in a folder outside the repo (e.g. `/tmp/reel-NAME`). Run `fetch` (Drive id) or copy the upload to `clip.mp4`.
2. Run `words`, then `cut`. Check the cut transcript: no word clipped, re-takes removed.
3. Run `base`, then `plan`, then fill in `config.json` from the transcript:
   - **Hook:** a flicker at 0 (2-3 s, under the first line), titled with the hook. Also one at the end, and one at
     every camera-angle change.
   - **Titles behind the head:** one per section of the script.
   - **Steps:** for counting or building phrases ("these · three · things").
   - **Punches:** the 6-9 biggest moments, with the gold pops on the words that matter (drop fillers).
   - **Split frame:** one, if the script has a list or a "how".
4. Run `zoom`, `masks`, `layers` and `mix`. Check stills at the hook, each title, the steps and the end, and
   measure the loudness: about -14.5 LUFS, true peak under -0.5 dBFS.
5. **Put the full-quality master on the owner's Drive, every time, without being asked** (owner, 1 Jan 2027): run `mix` with `full` (crf 12, no
   bitrate cap), then `python3 tools/drive-upload.py --sub "Name of the batch" <files>`, and give the link. The chat copy is only a preview.
6. Send the reel to the owner with a short note, and write a caption by the posting rule in `brag-quiz/IDEAS.md`.
   Check the caption with TypeSafe.

## Cuts, glances and the ayah box (owner, 1 Jan 2027: a batch was sent back for these)

- **One clean take of every line** (owner: "mistakes I make and then re-say it, and the pre-mistake is still in there"). A tidy transcript (whisper)
  hides stumbles, repeats and clipped words, so never trust it alone: `python3 brag-quiz/reels/shukr/listen.py WORK NAME` writes every sound as
  heard, at both edges of every piece, next to the raw clip. Read all of it. Any word that differs between "raw" and "cut", a word said twice,
  or a sliver of the next word is a fault to fix. Then listen to the finished file the same way.
- **Every cut is bang on**: it starts on the first sound of the word, never on a breath or dead air, and ends as the last word dies away. Soft
  starts count ("s-top", "sh-ukr"). `reels/shukr/takes.py` (the cut list) and `tight.py cut` do it. Silence at a join stays under about 0.3 s;
  pauses for effect stay, thinking pauses go.
- **Never looking down at the phone**: look at the eyes through the whole finished video (a sheet of his face, 6 frames a second), not only at the
  cuts. Fix the picture (`tight.py cut` leads it past a glance by a few frames), cover a longer one with a full-screen card that shows what he's
  saying (panel kind `goals`), or drop the line. Never shorten a word to hide a glance, and no flicker to cover one.
- **Every video sounds the same**: one voice chain for all (`reels/shukr/final.py mux`), with the effects well under the voice.
- **Natural picture**: no heavy grade or big zoom on phone footage, they bring up grain. Zoom into dark corners of a finished frame to check.
- **An ayah or hadith always goes in the cream pop-up box** with the Arabic, the meaning and the reference: panel kind `card` in
  `reels/template/layers.html`. Never loose Arabic. Captions carry on underneath it.
- **Captions sit around mid-screen**, and hook text is measured to fit the width (900 px at most).

The approved result is `reels/3-things` v5 (`config-v4.json`, rendered with the current template).
