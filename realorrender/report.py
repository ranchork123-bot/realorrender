"""Result structure and the honesty rules that every result carries."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Optional, List

DISCLAIMER = (
    "This is an AI-likelihood signal, not proof. It can be wrong in both directions. "
    "Do not use a score on its own to accuse anyone. It does not tell you whether any "
    "platform will or will not label a post."
)

BENCHMARK_NOTE = "Benchmark (2026-12-04, held-out sets): photos 70% of AI caught, under 1% of real photos flagged. Text 56% of AI caught, 7% of human essays flagged. Newer or unseen generators will do worse. See README Benchmark."

LIMITS = {
    "image": "Finds AI-image patterns learned from many generators. Still misses images from newer or unseen generators and can flag real photos. Edits, resizing, compression and screenshots change results.",
    "text": "A small RoBERTa classifier. Can miss text from newer or unknown models, is unreliable on short, edited or paraphrased text, and can flag human writing, especially by non-native English writers.",
    "pdf": "Reads the text layer only, then runs the text check. Scanned PDFs have no text layer. Images inside the PDF are not checked.",
    "docx": "Reads paragraph text only, then runs the text check. Embedded images are not checked.",
    "video": "EXPERIMENTAL. Samples a few frames and runs the image check on each. Does not look at motion, audio or lip sync. Treat as a weak hint.",
    "unknown": "File type not supported in v0.1.",
}


# Text raw scores are very high for many human essays, so the text flag line is 0.95
# (chosen on a dev slice, measured on held-out data; see README Benchmark).
TEXT_FLAG = 0.95
IMAGE_FLAG = 0.50

# Below this many words the text model has too little to work with. The band says so
# instead of asserting a verdict, and the score is shown as a weak signal only.
SHORT_TEXT_WORDS = 120


def band(score: Optional[float], kind: str = "image", words: Optional[int] = None) -> str:
    if score is None:
        return "not scored"
    if kind in ("text", "pdf", "docx"):
        if words is not None and words < SHORT_TEXT_WORDS:
            return "not enough text to tell"
        if score < 0.50:
            return "low"
        if score <= TEXT_FLAG:
            return "inconclusive"
        return "elevated"
    if score < 0.30:
        return "low"
    if score <= IMAGE_FLAG:
        return "inconclusive"
    return "elevated"


@dataclass
class Provenance:
    checked: bool = False
    present: bool = False
    declares_ai: bool = False
    issuer: Optional[str] = None
    tool: Optional[str] = None
    summary: str = "Not checked."
    error: Optional[str] = None


@dataclass
class Result:
    kind: str
    filename: Optional[str] = None
    ai_likelihood: Optional[float] = None  # 0..1, model signal only
    words: Optional[int] = None  # text only: how much evidence the score rests on
    band: str = "not scored"
    summary: str = ""
    evidence: List[str] = field(default_factory=list)
    provenance: Provenance = field(default_factory=Provenance)
    models: List[str] = field(default_factory=list)
    experimental: bool = False
    limits: str = ""
    benchmark: str = BENCHMARK_NOTE
    disclaimer: str = DISCLAIMER
    processed: str = "locally on this machine; nothing uploaded or stored"

    def finalize(self) -> "Result":
        self.band = band(self.ai_likelihood, self.kind, self.words)
        self.limits = self.limits or LIMITS.get(self.kind, "")
        self.experimental = self.experimental or self.kind == "video"
        return self

    def to_dict(self) -> dict:
        d = asdict(self)
        if self.ai_likelihood is not None:
            d["ai_likelihood"] = round(self.ai_likelihood, 3)
        return d

    def to_text(self) -> str:
        lines = [f"RealOrRender result ({self.kind}{' - EXPERIMENTAL' if self.experimental else ''})"]
        if self.filename:
            lines.append(f"File: {self.filename}")
        if self.ai_likelihood is None:
            lines.append("AI-likelihood score: not scored")
        elif self.band == "not enough text to tell":
            lines.append(f"AI-likelihood score: not enough text to tell ({self.words} words; the text check needs about {SHORT_TEXT_WORDS})")
            lines.append(f"  Model score at this length: {self.ai_likelihood*100:.0f}/100. Weak signal, not a finding.")
        else:
            lines.append(f"AI-likelihood score: {self.ai_likelihood*100:.0f}/100 ({self.band}), can be wrong")
        lines.append(f"Provenance (C2PA): {self.provenance.summary}")
        if self.summary:
            lines.append(self.summary)
        for e in self.evidence:
            lines.append(f"  - {e}")
        lines.append(f"Limits: {self.limits}")
        lines.append(f"Accuracy: {self.benchmark}")
        lines.append(self.disclaimer)
        return "\n".join(lines)
