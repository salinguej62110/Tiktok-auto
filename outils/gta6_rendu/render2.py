import sys, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw
import render as R

SR = 44100
SUBS = {
 "A": [(0.2, "Tu coupes la radio comme ça ?"), (3.0, "Double-tape la flèche gauche de la croix : la radio s'éteint, tu la rallumes pareil."),
       (8.2, "Clignotants : tape gauche ou droite en conduisant. Les autres voient où tu vas."), (11.7, "Tu le savais ? Dis-moi laquelle en commentaire.")],
 "B": [(0.2, "Le jeu ne te le dit pas."), (3.0, "Près d'un mur, maintiens ROND : tu t'appuies dessus et tu attends."),
       (8.0, "En visée, tape X : tu fais une roulade et tu continues de tirer."), (11.7, "Tu le savais ? Dis-moi laquelle en commentaire.")],
}

def sub_at(which, t):
    cur = None
    for start, text in SUBS[which]:
        if t >= start: cur = text
    return cur

def draw_sub(img, text):
    d = ImageDraw.Draw(img)
    f = R.F(56)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= 800: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    lh = f.size + 12
    h = len(lines) * lh + 40
    top = 240
    d.rounded_rectangle((90, top, 990, top + h), radius=28, fill=(0, 0, 0))
    y = top + 20
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((R.W - tw) / 2, y), ln, font=f, fill=(255, 255, 255))
        y += lh
    return img

def music2(path, dur, bpm, root):
    rng = np.random.default_rng(7)
    n = int(dur * SR); out = np.zeros(n, dtype=np.float32); beat = 60.0 / bpm
    # 808-style kick + bass glide on every beat
    k = 0
    while k * beat < dur:
        i0 = int(k * beat * SR); L = int(0.45 * SR)
        if i0 < n:
            ln = min(L, n - i0); tt = np.arange(ln) / SR
            f = 45 + 80 * np.exp(-tt * 14)
            out[i0:i0+ln] += 0.85 * np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-tt * 5)
        k += 1
    # snare on beats 2 and 4
    k = 1
    while k * beat < dur:
        if k % 2 == 1:
            i0 = int(k * beat * SR)
            if i0 < n:
                ln = min(int(0.18 * SR), n - i0)
                nz = rng.standard_normal(ln).astype(np.float32)
                out[i0:i0+ln] += 0.22 * nz * np.exp(-np.arange(ln) / SR * 28)
        k += 1
    # 16th hats with accent
    k = 0
    while k * beat / 4 < dur:
        i0 = int(k * beat / 4 * SR)
        if i0 < n:
            ln = min(int(0.04 * SR), n - i0)
            nz = rng.standard_normal(ln).astype(np.float32)
            amp = 0.10 if k % 4 == 0 else 0.05
            out[i0:i0+ln] += amp * nz * np.exp(-np.arange(ln) / SR * 150)
        k += 1
    # minor bass riff, 8ths
    notes = [0, 0, 3, 0, 5, 3, 7, 5]
    step = beat / 2; k = 0
    while k * step < dur:
        i0 = int(k * step * SR)
        if i0 < n:
            ln = min(int(step * SR), n - i0); tt = np.arange(ln) / SR
            f = root * 2 ** (notes[k % len(notes)] / 12)
            out[i0:i0+ln] += 0.16 * np.sign(np.sin(2*np.pi*f*tt)) * 0.5 * np.exp(-tt * 6)
        k += 1
    # bright synth stab every 2 bars
    bar = beat * 4; k = 0
    while k * bar < dur:
        i0 = int(k * bar * SR); ln = min(int(0.5 * SR), n - i0)
        if ln > 0:
            tt = np.arange(ln) / SR
            for semi in (0, 3, 7):
                out[i0:i0+ln] += 0.05 * np.sin(2*np.pi*root*4*2**(semi/12)*tt) * np.exp(-tt * 7)
        k += 1
    # riser into the hook
    r = np.linspace(0, 1, int(0.8 * SR))
    out[:len(r)] += 0.07 * r * rng.standard_normal(len(r)).astype(np.float32)
    fade = int(0.4 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.clip(out * 0.85, -1, 1)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], axis=1).tobytes())

def frame2(cfg, which, t):
    img = R.frame_for(cfg, t)
    s = sub_at(which, t)
    if s: img = draw_sub(img, s)
    return img

def render2(cfg, which, out_mp4, wav):
    cmd = ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{R.W}x{R.H}","-r","30","-i","-",
           "-i",wav,"-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r","30",
           "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(cfg["dur"] * 30)):
        p.stdin.write(frame2(cfg, which, i / 30).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    which, outdir = sys.argv[1], sys.argv[2]
    cfg, bpm, root = (R.CFG_A, 150, 55.0) if which == "A" else (R.CFG_B, 150, 49.0)
    wav = f"{outdir}/music2_{which}.wav"
    music2(wav, cfg["dur"], bpm, root)
    render2(cfg, which, f"{outdir}/viral-{which}.mp4", wav)
    print("done", which)
