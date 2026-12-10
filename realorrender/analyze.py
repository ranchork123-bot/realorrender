from __future__ import annotations
import os, shutil
from typing import Optional
from .report import Result
from .provenance import check_c2pa
from . import detectors

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".heic", ".avif"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
TEXT_EXT = {".txt", ".md", ".rst", ".csv"}


def kind_of(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in IMAGE_EXT: return "image"
    if ext in VIDEO_EXT: return "video"
    if ext == ".pdf": return "pdf"
    if ext == ".docx": return "docx"
    if ext in TEXT_EXT: return "text"
    return "unknown"


def analyze_text(text: str, filename: Optional[str] = None, kind: str = "text") -> Result:
    r = Result(kind=kind, filename=filename, models=[detectors.TEXT_MODEL + " (Apache-2.0)"],
               words=len(text.split()))
    r.provenance.summary = "Not applicable to pasted or extracted text."
    score, ev = detectors.text_score(text)
    r.ai_likelihood, r.evidence = score, ev
    r.summary = _s(r) if r.ai_likelihood is not None else "No score. See evidence."
    return r.finalize()


def _s(r: Result) -> str:
    from .report import band, SHORT_TEXT_WORDS
    b = band(r.ai_likelihood, r.kind, r.words)
    return {
        "low": "The model sees few AI patterns. That does not show the content is human-made.",
        "inconclusive": "Mixed or weak signal. Nothing can be said either way.",
        "elevated": "The model sees AI-like patterns. That is a reason to look closer, not a finding.",
        "not enough text to tell": f"Not enough text here to tell either way. The check needs about {SHORT_TEXT_WORDS} words.",
    }[b]


def analyze_file(path: str, c2pa_only: bool = False) -> Result:
    kind = kind_of(path)
    name = os.path.basename(path)
    if kind == "unknown":
        r = Result(kind="unknown", filename=name, summary="Unsupported file type.")
        r.provenance = check_c2pa(path)
        return r.finalize()
    if kind in ("text", "pdf", "docx"):
        if kind == "text":
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        elif kind == "pdf":
            from pdfminer.high_level import extract_text
            text = extract_text(path) or ""
        else:
            import docx
            text = "\n".join(p.text for p in docx.Document(path).paragraphs)
        if c2pa_only:
            r = Result(kind=kind, filename=name, summary="C2PA only.")
        else:
            if kind != "text" and not text.strip():
                r = Result(kind=kind, filename=name, models=[],
                           summary="No text layer found (maybe a scan). Not scored.")
            else:
                r = analyze_text(text, name, kind)
        r.kind = kind
        if kind == "pdf":
            r.provenance = check_c2pa(path)
        return r.finalize()
    if kind == "image":
        from PIL import Image
        r = Result(kind="image", filename=name, models=[detectors.IMAGE_MODEL + " (MIT)"])
        r.provenance = check_c2pa(path)
        if not c2pa_only:
            r.ai_likelihood = detectors.image_score(Image.open(path))
            r.evidence.append("Single-image classifier score. Metadata is stripped by many apps and sites, so a missing credential tells you little.")
        r.summary = _s(r) if r.ai_likelihood is not None else "C2PA only."
        if r.provenance.declares_ai:
            r.summary = "The file's own Content Credentials declare generative AI. That is a stated fact from the file, separate from the model score. " + r.summary
        return r.finalize()
    if kind == "video":
        r = Result(kind="video", filename=name, experimental=True, models=[detectors.IMAGE_MODEL + " (MIT), per frame"])
        r.provenance = check_c2pa(path)
        if not c2pa_only:
            from PIL import Image
            frames = detectors.video_frames(path)
            scores = [detectors.image_score(Image.open(f)) for f in frames]
            shutil.rmtree(os.path.dirname(frames[0]), ignore_errors=True) if frames else None
            if scores:
                r.ai_likelihood = sum(scores) / len(scores)
                r.evidence.append(f"{len(scores)} frames sampled, per-frame range {min(scores)*100:.0f} to {max(scores)*100:.0f}")
            else:
                r.evidence.append("No frames could be read. Not scored.")
        r.summary = (_s(r) if r.ai_likelihood is not None else "No score.") + " Video is experimental."
        if r.provenance.declares_ai:
            r.summary = "The file's own Content Credentials declare generative AI. " + r.summary
        return r.finalize()
    raise AssertionError(kind)
