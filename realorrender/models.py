"""Lazy model loading. Nothing heavy is imported until a check needs it."""
from __future__ import annotations
from functools import lru_cache

TEXT_MODEL = "fakespot-ai/roberta-base-ai-text-detection-v1"  # Apache-2.0; label 'AI' = machine-written
IMAGE_MODEL = "buildborderless/CommunityForensics-DeepfakeDet-ViT"  # MIT; single output LABEL_0 = AI-generated probability; needs transformers>=5.4


def _need_models():
    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401
    except Exception as e:
        raise RuntimeError(
            'Model extras not installed. Run: pip install "realorrender[models] @ '
            'git+https://github.com/ranchork123-bot/realorrender.git" '
            "(Content Credentials checks work without them)."
        ) from e


@lru_cache(maxsize=None)
def get_pipeline(kind: str):
    _need_models()
    from transformers import pipeline
    import transformers
    transformers.logging.set_verbosity_error()
    if kind == "text":
        return pipeline("text-classification", model=TEXT_MODEL, top_k=None)
    if kind == "image":
        return pipeline("image-classification", model=IMAGE_MODEL, top_k=None)
    raise ValueError(kind)
