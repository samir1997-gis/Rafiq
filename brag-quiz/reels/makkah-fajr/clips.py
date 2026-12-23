"""Six clips from the owner's Makkah Fajr recording (25 Nov 2026), Surah at-Tawbah: captions and a title, nothing else.
   python3 clips.py SRC.mp4 QURAN.json OUT_DIR [n ...] [--still]
QURAN.json: https://api.alquran.cloud/v1/quran/quran-uthmani . English: Saheeh International, as on the site.
Each caption: (second it's recited in SRC, ayah, first word, last word, English). Repeated phrases are where he repeats them."""
import sys, json, re, base64, subprocess, tempfile, pathlib, numpy as np
from playwright.sync_api import sync_playwright
W, H, FPS = 1080, 1920, 30
CLIPS = [
 ("1-afraid", 548.5, 573.3, "What were the hypocrites <b>afraid of?</b>", "9:64", [
  (549.0, 64, 1, 2, "The hypocrites are apprehensive"), (551.5, 64, 3, 6, "lest a surah be revealed about them,"),
  (556.8, 64, 7, 10, "informing them of what is in their hearts."), (562.9, 64, 11, 12, "Say, “Mock [as you wish];"),
  (565.3, 64, 13, 17, "indeed, Allah will expose that which you fear.”")]),
 ("2-joked", 573.3, 622.4, "They joked about Allah. <b>Then came this.</b>", "9:65-66", [
  (573.9, 65, 1, 3, "And if you ask them, they will surely say,"), (579.0, 65, 4, 7, "“We were only conversing and playing.”"),
  (585.4, 65, 8, 11, "Say, “Is it Allah and His verses and His Messenger"), (590.9, 65, 12, 13, "that you were mocking?”"),
  (596.2, 66, 1, 2, "Make no excuse;"), (598.3, 66, 3, 6, "you have disbelieved after your belief."),
  (605.0, 66, 7, 11, "If We pardon one faction of you –"), (611.6, 66, 12, 13, "We will punish another faction"),
  (616.9, 66, 14, 16, "because they were criminals.")]),
 ("3-forgot", 622.4, 664.5, "What happens when you <b>forget Allah?</b>", "9:67", [
  (622.9, 67, 1, 2, "The hypocrite men and hypocrite women"), (626.8, 67, 3, 5, "are of one another."),
  (633.7, 67, 1, 2, "The hypocrite men and hypocrite women"), (637.5, 67, 3, 5, "are of one another."),
  (642.9, 67, 6, 7, "They enjoin what is wrong"), (645.9, 67, 8, 10, "and forbid what is right"),
  (649.1, 67, 11, 12, "and close their hands."), (653.1, 67, 13, 14, "They have forgotten Allah,"),
  (654.7, 67, 15, 15, "so He has forgotten them [accordingly]."), (657.1, 67, 16, 17, "Indeed, the hypocrites –"),
  (660.4, 67, 18, 19, "it is they who are the defiantly disobedient.")]),
 ("4-nations", 890.3, 932.9, "What happened to the <b>nations before us?</b>", "9:70", [
  (891.5, 70, 1, 6, "Has there not reached them the news of those before them –"), (896.6, 70, 7, 8, "the people of Noah"),
  (898.5, 70, 9, 10, "and [the tribes of] ʿAad and Thamud"), (901.0, 70, 11, 12, "and the people of Abraham"),
  (906.5, 70, 13, 14, "and the companions of Madyan"), (908.6, 70, 15, 15, "and the towns overturned?"),
  (912.0, 70, 16, 18, "Their messengers came to them with clear proofs."), (916.4, 70, 19, 22, "And Allah would never have wronged them,"),
  (921.6, 70, 19, 22, "And Allah would never have wronged them,"), (925.4, 70, 23, 26, "but they were wronging themselves.")]),
 ("5-believers", 932.9, 978.2, "What do true <b>believers do?</b>", "9:71", [
  (933.4, 71, 1, 2, "The believing men and believing women"), (936.8, 71, 3, 5, "are allies of one another."),
  (943.2, 71, 6, 7, "They enjoin what is right"), (945.9, 71, 8, 10, "and forbid what is wrong"),
  (949.5, 71, 11, 12, "and establish prayer"), (953.8, 71, 11, 12, "and establish prayer"),
  (956.5, 71, 13, 14, "and give zakah"), (959.0, 71, 15, 17, "and obey Allah and His Messenger."),
  (964.0, 71, 18, 20, "Those – Allah will have mercy upon them."), (970.8, 71, 21, 24, "Indeed, Allah is Exalted in Might and Wise.")]),
 ("6-greater", 978.2, 1016.3, "What is greater <b>than Paradise?</b>", "9:72", [
  (979.2, 72, 1, 4, "Allah has promised the believing men and believing women"), (983.7, 72, 5, 9, "gardens beneath which rivers flow,"),
  (989.6, 72, 10, 11, "wherein they abide eternally,"), (994.3, 72, 10, 11, "wherein they abide eternally,"),
  (996.2, 72, 12, 13, "and pleasant dwellings"), (999.4, 72, 14, 16, "in gardens of perpetual residence;"),
  (1002.8, 72, 17, 20, "but approval from Allah is greater."), (1008.3, 72, 21, 24, "It is that which is the great attainment.")]),
]
args = [a for a in sys.argv[1:] if a != "--still"]; STILL = "--still" in sys.argv
SRC, QUR, OUT = args[0], args[1], pathlib.Path(args[2]); OUT.mkdir(parents=True, exist_ok=True); PICK = args[3:]
AY = json.load(open(QUR))["data"]["surahs"][8]["ayahs"]
# The source writes the open tanween as tanween + a small meem; a real small meem (iqlab: مِّنۢ, طَآئِفَةًۢ) stays.
OPEN = {"\u064c\u06ed": "\u08f1", "\u064b\u06ed": "\u08f0", "\u064d\u06e2": "\u08f2", "\u064b\u06e2": "\u064e\u06e2"}
def arabic(a, i, j):                                         # words i..j; the pause marks between words are left out
    ws = [w for w in AY[a-1]["text"].replace("\ufeff", "").split() if re.search(r"[ء-يٱ]", w)]
    t = " ".join(ws[i-1:j])
    for k, v in OPEN.items(): t = t.replace(k, v)
    return t
font = lambda n: base64.b64encode((pathlib.Path(__file__).parents[2]/"fonts"/n).read_bytes()).decode()
CSS = "".join(f"@font-face{{font-family:{f};src:url(data:font/woff2;base64,{font(n)})}}" for f, n in
  (("Q", "amiri-quran-arabic-400-normal.woff2"), ("T", "anton-latin-400-normal.woff2"), ("E", "fredoka-latin-600-normal.woff2"))) + """
*{margin:0;box-sizing:border-box} body{width:1080px;height:1920px;position:relative;text-align:center;color:#FBF6EA}
div{position:absolute;left:44px;width:660px;text-shadow:0 2px 14px rgba(0,0,0,.75)}
.t{top:150px;font:400 74px/1.14 T;text-transform:uppercase;letter-spacing:.5px} .t span{display:block;text-wrap:balance} .t b{font-weight:400;color:#E9B949;display:block}
.r{top:0;font:600 30px/1 E;opacity:.85} .c{top:440px;height:390px;display:flex;flex-direction:column;justify-content:center;gap:28px}
.a{font:400 62px/1.95 Q;direction:rtl} .e{font:600 42px/1.25 E;text-wrap:balance}"""
def shots(clip):                                             # the title, then one picture per caption, transparent
    import io; from PIL import Image
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=W, height=H)); out = []
        def snap(h):
            pg.set_content(f"<style>{CSS}</style>{h}"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(80)
            pg.evaluate("()=>{const t=document.querySelector('.t'),r=document.querySelector('.r');if(t)r.style.top=t.offsetTop+t.offsetHeight+18+'px'}")
            for s in (".c .a", ".c .e"):
                bad = pg.evaluate("s=>{const e=document.querySelector(s);return e&&(e.scrollWidth>660||e.parentNode.scrollHeight>390)}", s)
                if bad: raise SystemExit(f"too big: {h}")
            return np.asarray(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA")).astype(np.float32)
        out = [snap(f'<div class=t><span>{clip[3].replace(" <b>", "</span><b>")}</div><div class=r>Surah at-Tawbah {clip[4]}</div>')]
        out += [snap(f'<div class=c><p class=a>{arabic(a, i, j)}</p><p class=e>{e}</p></div>') for _, a, i, j, e in clip[5]]
        b.close(); return out
ease = lambda x: 1-(1-min(1, max(0, x)))**3
def lay(f, im, al, dy=0):
    y0, y1 = 120, 860
    if al <= 0: return
    s = im[y0-dy:y1-dy, :760]; m = s[..., 3:]/255*al; r = f[y0:y1, :760]; r[:] = (r*(1-m)+s[..., :3]*m).astype(np.uint8)
for clip in CLIPS:
    name, a, b, _, _, caps = clip
    if PICK and name[0] not in PICK: continue
    P = shots(clip); n = round((b-a)*FPS); st = [0 if i == 0 else c[0]-a-.12 for i, c in enumerate(caps)]+[b-a+9]
    lufs = float(re.findall(r"I:\s+(-[\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(a), "-t", str(b-a), "-i", SRC, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a), "-i", SRC, "-map", "0:v:0", "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24", "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    wr = None if STILL else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(a), "-t", str(b-a), "-i", SRC, "-map", "0:v", "-map", "1:a:0",
        "-af", f"volume={-14-lufs:.2f}dB,afade=t=in:d=0.15,afade=t=out:st={b-a-.5}:d=0.5", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-threads", "2", str(OUT/f"{name}.mp4")], stdin=subprocess.PIPE)
    got = 0
    for k in range(n):
        buf = rd.stdout.read(W*H*3)
        if len(buf) < W*H*3: break
        got += 1; t = k/FPS; f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); lay(f, P[0], 1)
        i = max(j for j in range(len(caps)) if st[j] <= t); u = t-st[i]
        al = (1 if i == 0 else ease(u/.35))*(1-ease((t-(st[i+1]-.18))/.18)); lay(f, P[i+1], al, 0 if i == 0 else round(14*(1-ease(u/.45))))
        if STILL:
            from PIL import Image; Image.fromarray(f).save(OUT/f"{name}.png"); rd.kill(); break
        wr.stdin.write(f.tobytes())
    if wr: wr.stdin.close(); wr.wait(); print(name, f"{got}/{n} frames", f"source {lufs} LUFS", flush=True); assert got >= n-1
    if STILL:                                                # a sheet of every caption, to read
        from PIL import Image; r = []
        for q in P[1:]:
            g = f.copy(); g[430:840, :760] = g[1000:1001, 10:11]*0+18; lay(g, q, 1); r.append(Image.fromarray(g[430:840, :760]).resize((380, 205)))
        s = Image.new("RGB", (380*4, 205*((len(r)+3)//4))); [s.paste(q, (380*(i%4), 205*(i//4))) for i, q in enumerate(r)]; s.save(OUT/f"{name}-caps.png")
