import sys, math
from PIL import Image, ImageDraw, ImageFont
import render as R
import render2 as R2

BPM = 150
BEAT = 60.0 / BPM
FONTS = {}
def FS(size):
    if size not in FONTS: FONTS[size] = ImageFont.truetype(R.FONT_B, size)
    return FONTS[size]

def snap(t):
    # snap to half-beat grid so words land on the rhythm
    g = BEAT / 2
    return round(t / g) * g

def word_timeline(which):
    """Returns list of (t_show, line_index, word, segment_text_words_layout) per segment."""
    segs = []
    subs = R2.SUBS[which]
    for i, (start, text) in enumerate(subs):
        end = subs[i + 1][0] if i + 1 < len(subs) else R.CFG_A["dur"] if which == "A" else R.CFG_B["dur"]
        words = text.split()
        span = end - start
        step = span / max(1, len(words))
        times = [snap(start + k * step) for k in range(len(words))]
        times[0] = start
        segs.append(dict(start=start, end=end, words=words, times=times))
    return segs

def layout(words, size=56, maxw=800):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = FS(size)
    lines, cur, idx = [], [], []
    for k, w in enumerate(words):
        test = " ".join(cur + [w])
        if d.textlength(test, font=f) <= maxw or not cur:
            cur.append(w)
        else:
            lines.append(cur); cur = [w]
    if cur: lines.append(cur)
    return lines

def draw_words(img, which, t, accent):
    d = ImageDraw.Draw(img)
    for seg in word_timeline(which):
        if not (seg["start"] <= t < seg["end"]):
            continue
        lines = layout(seg["words"])
        lh = 70
        h = len(lines) * lh + 44
        top = 240
        d.rounded_rectangle((90, top, 990, top + h), radius=28, fill=(0, 0, 0))
        k = 0
        y = top + 22
        for ln in lines:
            # width of the line at base size
            widths = [d.textlength(w, font=FS(56)) for w in ln]
            total = sum(widths) + 16 * (len(ln) - 1)
            x = (R.W - total) / 2
            for w, wd in zip(ln, widths):
                ts = seg["times"][k]
                if t >= ts:
                    age = t - ts
                    pop = 1.0 + 0.22 * max(0.0, 1 - age / 0.12)   # pop on appear
                    size = int(56 * pop)
                    col = accent if (t - ts) < 0.25 else (255, 255, 255)
                    f = FS(size)
                    wdt = d.textlength(w, font=f)
                    d.text((x + (wd - wdt) / 2, y + (56 - size) * 0.5), w, font=f, fill=col)
                k += 1
                x += wd + 16
            y += lh
    return img

def kick_flash(img, t, accent):
    phase = t % BEAT
    env = math.exp(-phase * 14)
    if env < 0.02: return img
    overlay = Image.new("RGB", (R.W, R.H), accent)
    return Image.blend(img, overlay, 0.06 * env)

def frame3(cfg, which, t):
    img = R.frame_for(cfg, t)
    img = kick_flash(img, t, cfg["accent"])
    img = draw_words(img, which, t, cfg["accent"])
    return img

def render3(cfg, which, out_mp4, wav):
    import subprocess
    cmd = ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{R.W}x{R.H}","-r","30","-i","-",
           "-i",wav,"-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r","30",
           "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(cfg["dur"] * 30)):
        p.stdin.write(frame3(cfg, which, i / 30).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    which, outdir = sys.argv[1], sys.argv[2]
    cfg = R.CFG_A if which == "A" else R.CFG_B
    wav = f"{outdir}/music2_{which}.wav"  # same music as v2
    render3(cfg, which, f"{outdir}/anim-{which}.mp4", wav)
    print("done", which)
