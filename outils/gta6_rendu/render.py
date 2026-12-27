import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(size, bold=True): return ImageFont.truetype(FONT_B if bold else FONT_R, size)

def lerp(a, b, t): return a + (b - a) * max(0.0, min(1.0, t))
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def gradient(c1, c2):
    img = Image.new("RGB", (W, H), c1)
    px = np.zeros((H, W, 3), dtype=np.float32)
    t = np.linspace(0, 1, H)[:, None]
    for i in range(3):
        px[:, :, i] = c1[i] * (1 - t) + c2[i] * t
    return Image.fromarray(px.astype(np.uint8))

def wrap_center(d, text, font, y, color, max_w=860, spacing=14):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if d.textlength(test, font=font) <= max_w: cur = test
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text(((W - tw) / 2, y), ln, font=font, fill=color)
        y += font.size + spacing
    return y

def controller(d, cx, cy, pressed, glow):
    # body
    d.rounded_rectangle((cx - 360, cy - 170, cx + 360, cy + 170), radius=120, fill=(34, 34, 46), outline=(70, 70, 90), width=4)
    # dpad (left/right/up/down)
    dx, dy = cx - 200, cy
    arm = 46
    def dpad_piece(x0, y0, x1, y1, key):
        col = glow if key in pressed else (58, 58, 74)
        d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=col)
    dpad_piece(dx - arm, dy - 20, dx + arm, dy + 20, "dpad_h")
    dpad_piece(dx - 20, dy - arm, dx + 20, dy + arm, "dpad_v")
    if "dpad_left" in pressed:
        d.rounded_rectangle((dx - arm, dy - 20, dx - 4, dy + 20), radius=12, fill=glow)
    if "dpad_right" in pressed:
        d.rounded_rectangle((dx + 4, dy - 20, dx + arm, dy + 20), radius=12, fill=glow)
    # face buttons
    bx, by, off = cx + 200, cy, 56
    buttons = {"tri": (bx, by - off, (80, 220, 170), "△"), "circle": (bx + off, by, (240, 80, 90), "○"),
               "cross": (bx, by + off, (90, 150, 255), "✕"), "square": (bx - off, by, (230, 110, 200), "□")}
    for key, (x, y, c, _) in buttons.items():
        on = key in pressed
        r = 30
        fill = glow if on else (58, 58, 74)
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
        if on: d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), outline=glow, width=5)

def phone_frame(img):
    # soft shadow + rounded phone outline look
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, H - 1), radius=0, fill=0)
    return img

def bump_glow(img, col, t):
    overlay = Image.new("RGB", (W, H), (0, 0, 0))
    od = ImageDraw.Draw(overlay)
    r = int(260 + 40 * math.sin(t * 6))
    od.ellipse((W / 2 - r, 900 - r, W / 2 + r, 900 + r), fill=col)
    overlay = overlay.filter(ImageFilter.GaussianBlur(120))
    return Image.blend(img, Image.composite(overlay, img, overlay.convert("L").point(lambda v: 255 if v > 2 else 0)), 0.35)

def scene_text_block(d, t, cfg, s):
    pass

def draw_progress(d, x0, y0, x1, y1, frac, col):
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=(40, 40, 52))
    d.rounded_rectangle((x0, y0, x0 + (x1 - x0) * frac, y1), radius=10, fill=col)

def frame_for(cfg, t):
    bg1, bg2, accent, accent2 = cfg["bg1"], cfg["bg2"], cfg["accent"], cfg["accent2"]
    img = gradient(bg1, bg2)
    img = bump_glow(img, accent, t)
    d = ImageDraw.Draw(img)
    # top ribbon with channel tag
    d.rounded_rectangle((70, 80, 420, 140), radius=30, fill=accent)
    d.text((100, 92), cfg["tag"], font=F(36), fill=(10, 10, 14))
    # scene timeline
    for sc in cfg["scenes"]:
        t0, t1 = sc["t"]
        if t0 <= t < t1:
            sc["draw"](d, img, t - t0, t1 - t0, cfg, accent, accent2)
    # progress bar bottom (above safe zone)
    d.rectangle((70, 1480, 70 + int(860 * t / cfg["dur"]), 1490), fill=accent)
    return img

# ---------- video A : radio + clignotants ----------
def A_hook(d, img, u, dur, cfg, a, a2):
    f = F(96)
    y = 560 + int(30 * (1 - ease(u / 0.3)))
    wrap_center(d, "TU COUPES LA", f, y, (255, 255, 255))
    wrap_center(d, "RADIO COMME ÇA ?", f, y + 130, a)

def A_radio(d, img, u, dur, cfg, a, a2):
    pulses = (0.9, 1.9)
    pressed = []
    for p in pulses:
        if p <= u <= p + 0.18: pressed.append("dpad_left")
    cx, cy = 540, 760
    controller(d, cx, cy, pressed, a)
    wrap_center(d, "Double-tape ← (croix gauche)", F(60), 1020, (255, 255, 255))
    on = u > 2.3
    txt = "RADIO COUPÉE" if on and u < 3.6 else ("RADIO REVIENT" if u >= 3.6 else "")
    if u > 2.6:
        wrap_center(d, "Instantané, sans menu", F(52, False), 1150, (200, 200, 215))
    if txt:
        wrap_center(d, txt, F(88), 1300, a2 if "COUPÉE" in txt else a)

def A_blinkers(d, img, u, dur, cfg, a, a2):
    pressed = []
    if 0.6 < u < 0.8 or 1.1 < u < 1.3: pressed.append("dpad_left")
    if 1.8 < u < 2.0 or 2.3 < u < 2.5: pressed.append("dpad_right")
    controller(d, 540, 760, pressed, a2)
    wrap_center(d, "Clignotants : tape ← ou →", F(60), 960, (255, 255, 255))
    wrap_center(d, "Pour dire où tu vas aux autres voitures", F(46, False), 1190, (200, 200, 215))

def A_outro(d, img, u, dur, cfg, a, a2):
    wrap_center(d, "Tu le savais ?", F(104), 640, (255, 255, 255))
    wrap_center(d, "Dis-moi laquelle en commentaire 👇".replace("👇", ""), F(64), 800, a)
    wrap_center(d, "Abonne-toi pour la suite", F(52, False), 1000, (200, 200, 215))

CFG_A = dict(tag="GTA 6 · ASTUCE", dur=14.0, bg1=(20, 6, 36), bg2=(4, 4, 12), accent=(255, 46, 136), accent2=(0, 229, 255),
             scenes=[dict(t=(0.0, 2.6), draw=A_hook), dict(t=(2.6, 8.0), draw=A_radio),
                     dict(t=(8.0, 11.5), draw=A_blinkers), dict(t=(11.5, 14.0), draw=A_outro)])

# ---------- video B : mur (Rond) + roulade (X en visée) ----------
def B_hook(d, img, u, dur, cfg, a, a2):
    wrap_center(d, "LE JEU NE", F(100), 560, (255, 255, 255))
    wrap_center(d, "TE LE DIT PAS", F(100), 690, a2)

def B_wall(d, img, u, dur, cfg, a, a2):
    frac = min(1.0, u / 1.6)
    controller(d, 540, 760, ["circle"] if u > 0.2 else [], a2)
    wrap_center(d, "Près d'un mur : maintiens ROND", F(60), 960, (255, 255, 255))
    draw_progress(d, 170, 1290, 910, 1326, frac, a2)
    if u > 1.7:
        wrap_center(d, "Tu t'appuies et tu attends", F(46, False), 1380, (200, 200, 215))

def B_roll(d, img, u, dur, cfg, a, a2):
    pressed = ["cross"] if (0.8 < u < 1.0 or 1.8 < u < 2.0) else []
    controller(d, 540, 760, pressed, a)
    wrap_center(d, "En visée, tape X : roulade", F(60), 960, (255, 255, 255))
    wrap_center(d, "Tu esquives et tu continues de tirer", F(46, False), 1190, (200, 200, 215))

def B_outro(d, img, u, dur, cfg, a, a2):
    wrap_center(d, "Tu le savais ?", F(104), 640, (255, 255, 255))
    wrap_center(d, "Dis-moi laquelle en commentaire", F(64), 800, a2)
    wrap_center(d, "Abonne-toi pour la suite", F(52, False), 1000, (200, 200, 215))

CFG_B = dict(tag="GTA 6 · ASTUCE", dur=14.0, bg1=(6, 26, 28), bg2=(2, 4, 8), accent=(190, 255, 60), accent2=(255, 150, 40),
             scenes=[dict(t=(0.0, 2.6), draw=B_hook), dict(t=(2.6, 7.8), draw=B_wall),
                     dict(t=(7.8, 11.5), draw=B_roll), dict(t=(11.5, 14.0), draw=B_outro)])

# ---------- synthesized original music (no copyrighted material) ----------
def make_music(path, dur, bpm, seed, root_hz):
    sr = 44100
    n = int(dur * sr)
    rng = np.random.default_rng(seed)
    out = np.zeros(n, dtype=np.float32)
    beat = 60.0 / bpm
    t_all = np.arange(n) / sr
    # kick on every beat
    for k in range(int(dur / beat) + 1):
        t0 = k * beat
        i0 = int(t0 * sr)
        L = int(0.25 * sr)
        if i0 >= n: break
        tt = np.arange(min(L, n - i0)) / sr
        f = 50 + 90 * np.exp(-tt * 30)
        out[i0:i0 + len(tt)] += 0.9 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 9)
    # hats on 8ths
    for k in range(int(dur / (beat / 2)) + 1):
        i0 = int(k * beat / 2 * sr)
        L = int(0.05 * sr)
        if i0 >= n: break
        ln = min(L, n - i0)
        noise = rng.standard_normal(ln).astype(np.float32)
        env = np.exp(-np.arange(ln) / sr * 120)
        out[i0:i0 + ln] += 0.12 * noise * env
    # bass line (minor, 2 bars cycle)
    notes = [0, 0, 3, 5, 7, 5, 3, 0]
    step = beat / 2
    for k in range(int(dur / step) + 1):
        i0 = int(k * step * sr)
        if i0 >= n: break
        ln = min(int(step * sr), n - i0)
        tt = np.arange(ln) / sr
        f = root_hz * (2 ** (notes[k % len(notes)] / 12))
        env = np.exp(-tt * 4)
        out[i0:i0 + ln] += 0.22 * np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 * env
    # bright pluck arpeggio on off-beats
    arp = [0, 7, 12, 15]
    for k in range(int(dur / (beat / 2)) + 1):
        i0 = int(k * beat / 2 * sr)
        if i0 >= n: break
        ln = min(int(0.3 * sr), n - i0)
        tt = np.arange(ln) / sr
        f = root_hz * 4 * (2 ** (arp[k % len(arp)] / 12))
        out[i0:i0 + ln] += 0.07 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 12)
    # fades
    fade = int(0.3 * sr)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = np.clip(out * 0.8, -1, 1)
    pcm = (out * 32767).astype(np.int16)
    stereo = np.stack([pcm, pcm], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(stereo.tobytes())

def render(cfg, out_mp4, music_wav):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", music_wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(cfg["dur"] * FPS)
    for i in range(n):
        img = frame_for(cfg, i / FPS)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    return p.returncode

if __name__ == "__main__":
    which = sys.argv[1]
    outdir = sys.argv[2]
    cfg, bpm, seed, root = (CFG_A, 140, 1, 55.0) if which == "A" else (CFG_B, 150, 2, 49.0)
    wav = f"{outdir}/music_{which}.wav"
    make_music(wav, cfg["dur"], bpm, seed, root)
    name = {"A": "radio-clignotants-gta6.mp4", "B": "mur-roulade-gta6.mp4"}[which]
    rc = render(cfg, f"{outdir}/{name}", wav)
    print("rc", rc, f"{outdir}/{name}")
