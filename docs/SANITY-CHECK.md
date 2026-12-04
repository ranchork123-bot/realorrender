# Sanity check, 2026-12-04

**This is NOT a benchmark.** It is 9 images and 2 texts, run once, to choose default models and to show honestly how weak the signals are. No accuracy figure should be quoted from it.

Update: umm-maybe/AI-image-detector was the default when this was written. After the 500+500 benchmark it was replaced by buildborderless/CommunityForensics-DeepfakeDet-ViT. See the README Benchmark section.

Test content (all ours): 6 real photos from picsum.photos (random seeds 10-60, 800x600) and 3 images we generated with an AI image tool on 2026-12-04 (a portrait, a landscape, a night market). Two short texts: one written by an AI model, one written by us.

## Image models: AI-likelihood each model gave (1.00 = most AI-like)

| File | Truth | Deep-Fake-Detector-v2 | dima806 deepfake_vs_real | umm-maybe AI-image-detector (default) |
|---|---|---|---|---|
| r10 | real | 0.50 | 0.40 | 0.29 |
| r20 | real | 0.68 | 0.31 | 0.59 |
| r30 | real | 0.70 | 0.16 | 0.07 |
| r40 | real | 0.56 | 0.14 | 0.21 |
| r50 | real | 0.49 | 0.51 | 0.01 |
| r60 | real | 0.59 | 0.23 | 0.07 |
| ai_face | AI | 0.78 | 0.00 | 0.10 |
| ai_food | AI | 0.68 | 0.29 | 0.10 |
| ai_land | AI | 0.60 | 0.58 | 0.04 |

What this shows: the two "deepfake" models are built for face swaps, not general AI images. One scored every image, real or AI, in the same 0.5 to 0.8 range (no separation). The other rated the AI portrait as real with full confidence. The default (umm-maybe) separated nothing in the AI direction either: **it scored all 3 modern AI images low**. We chose it because it is general-purpose (not face-only) and does not flag real photos as often. It is still a weak signal, and image generators change faster than these models.

## Content Credentials (C2PA)

All 3 generated images carried C2PA credentials declaring generative AI (signer shown by the tool). The same portrait re-saved as a JPEG with a normal image library had **no credentials left** ("no provenance data found"). That is why the check is useful when present and why its absence means nothing.

## Text models (one AI-written paragraph, one human paragraph)

| Model | AI text | Human text |
|---|---|---|
| openai-community/roberta-base-openai-detector | 0.00 | 0.00 |
| fakespot-ai/roberta-base-ai-text-detection-v1 (default) | 1.00 | 0.04 |

The OpenAI detector (built for GPT-2 text) gave 0 to both, so it is useless on modern AI text. The default gave sensible values on these two samples. Two samples prove nothing about real-world accuracy.

Reproduce with your own data: `python benchmark/run_benchmark.py DATASET_DIR`.
