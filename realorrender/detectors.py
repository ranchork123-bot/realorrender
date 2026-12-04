from __future__ import annotations
import os, shutil, subprocess, tempfile, glob
from typing import List, Optional, Tuple
from .models import get_pipeline, TEXT_MODEL, IMAGE_MODEL

MIN_WORDS = 50


def text_score(text: str) -> Tuple[Optional[float], List[str]]:
    """Return (ai_likelihood or None, evidence). Averages chunk scores."""
    words = text.split()
    ev: List[str] = [f"{len(words)} words analysed"]
    if len(words) < MIN_WORDS:
        ev.append(f"Too short: need at least {MIN_WORDS} words for any signal. Not scored.")
        return None, ev
    if len(words) < 120:
        ev.append("Short text: the signal is especially unreliable under about 120 words.")
    pipe = get_pipeline("text")
    chunks = [" ".join(words[i:i + 180]) for i in range(0, len(words), 180)]
    chunks = [c for c in chunks if len(c.split()) >= 30] or [" ".join(words)]
    scores = []
    for c in chunks[:12]:
        out = pipe(c, truncation=True, max_length=512)
        out = out[0] if isinstance(out[0], list) else out
        fake = next(x["score"] for x in out if x["label"].lower() == "ai")
        scores.append(fake)
    avg = sum(scores) / len(scores)
    from .report import TEXT_FLAG
    hot = sorted(range(len(scores)), key=lambda i: -scores[i])[:3]
    hot = [i for i in hot if scores[i] > TEXT_FLAG]
    for i in sorted(hot):
        w0 = i * 180 + 1
        w1 = min((i + 1) * 180, len(words))
        start = " ".join(words[i * 180:i * 180 + 8])
        ev.append(f"Passage at words {w0} to {w1} scored {scores[i]*100:.0f}/100, begins \"{start}...\"")
    if hot:
        ev.append("Passages are about 180 words. The score is for the whole passage, not for single sentences. A high passage score is not proof that anyone used AI. See docs/AVOID-FALSE-FLAGS.md.")
    ev.append(f"{len(scores)} chunk(s) scored, per-chunk range {min(scores)*100:.0f} to {max(scores)*100:.0f}")
    if len(scores) > 1 and max(scores) - min(scores) > 0.5:
        ev.append("Chunks disagree strongly. Treat the average as weak.")
    return avg, ev


def image_score(img) -> float:
    pipe = get_pipeline("image")
    img = img.convert("RGB")
    img.thumbnail((1024, 1024))
    out = pipe(img)
    return next(x["score"] for x in out if x["label"] == "LABEL_0")


def video_frames(path: str, n: int = 8) -> List[str]:
    ff = shutil.which("ffmpeg")
    if not ff:
        raise RuntimeError("ffmpeg not found. Install ffmpeg to use experimental video checks.")
    d = tempfile.mkdtemp(prefix="ror_frames_")
    # fps chosen from duration so frames spread across the clip
    dur = 0.0
    fp = shutil.which("ffprobe")
    if fp:
        try:
            dur = float(subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                       capture_output=True, text=True, timeout=30).stdout.strip() or 0)
        except Exception:
            dur = 0.0
    rate = (n / dur) if dur > 0 else 1.0
    subprocess.run([ff, "-v", "error", "-i", path, "-vf", f"fps={rate:.5f},scale='min(1024,iw)':-2",
                    "-frames:v", str(n), os.path.join(d, "f%02d.jpg")], check=True, timeout=180)
    return sorted(glob.glob(os.path.join(d, "*.jpg")))
