# RealOrRender in the browser

Live at **https://ranchork123-bot.github.io/realorrender/** (published from `demo/` only, by `.github/workflows/pages.yml`).

A single static page that scores a photo for AI-image signals **entirely in the visitor's tab**. The model is
downloaded to their machine and cached; the image is never uploaded, stored or logged. No server, no account, no build
step, no dependency at runtime except a CDN copy of `@huggingface/transformers`.

Open `demo/index.html` from any static server:

```bash
python3 -m http.server 8123      # then open http://127.0.0.1:8123/demo/index.html
```

## What a visitor downloads

Measured in a browser with an empty cache on 2026-12-11 (transferred bytes, after compression):

| Piece | Weight |
|---|---|
| Image model, fp32 ONNX (`onnx/model.onnx` from the model's own repo) | 87.5 MB |
| onnxruntime-web wasm (the build the browser actually picks) | 3.0 MB |
| transformers.js | 0.2 MB |
| This page itself | 3.7 KB |
| **Total, first load** | **90.7 MB**, cached after that |

The int8 weights would cut this to roughly 25 MB (22 MB model) and the q4 weights to roughly 19 MB, both estimates. Both are rejected below.

## Parity with the desktop tool: measured, not assumed

200 images from the [Tiny-GenImage](https://huggingface.co/datasets/TheKernel01/Tiny-GenImage) validation split
(CC-BY-NC-SA-4.0), 100 real photos and 100 AI images, run on 2026-12-11 through (a) the shipped tool, PyTorch fp32,
(b) the same ONNX graph in fp32 in the browser stack, (c) the int8 quantised graph in the browser stack. Same band
lines (low under 0.30, elevated above 0.50).

| | AI flagged (of 100) | Real wrongly flagged (of 100) | Verdict disagreements vs the tool (of 200) | Median abs diff | Max abs diff |
|---|---|---|---|---|---|
| Desktop tool, PyTorch fp32 | 70 | 0 | — | — | — |
| Browser, ONNX fp32 | 68 | 0 | **2** | 0.000011 | 0.322 |
| Browser, ONNX int8 | 71 | 0 | **3** | 0.000081 | 0.545 |

Seven images sit in the desktop tool's 0.30 to 0.70 range. Both browser paths flip two of those seven. Examples, all
AI images:

| Desktop (fp32) | Browser fp32 | Browser int8 |
|---|---|---|
| 0.687 | 0.466 (flips to not flagged) | 0.754 |
| 0.574 | 0.253 (flips to not flagged) | 0.464 (flips to not flagged) |
| 0.416 | 0.925 | 0.925 |
| 0.176 | — | 0.722 (flips to flagged) |

So the browser path is **the same model and the same band lines, but not bit-identical to the desktop tool**. Two
causes, both measured:

1. **Preprocessing.** The desktop tool shrinks to at most 1024 px with Pillow, then the model's own processor resizes
   to 440 and centre-crops 384. The page does the same shape of thing with `sharp` and the same processor config, but
   the resampling is not byte-identical: on one sample the pixel arrays had mean absolute difference 0.02 and
   correlation 0.993, which moved the logit by 0.4. That alone can flip a borderline image.
2. **Quantisation.** int8 moves logits by up to ~6 on individual images (one sample went from a logit of -10.35 to
   -3.97, a 600x change in probability, without changing the band).

The page therefore ships **fp32** and states its agreement rather than claiming parity.

## Why the classification pipeline is not used

`pipeline('image-classification', ...)` applies softmax to the output. This model has **one** output logit
(`num_labels: 1`), so softmax over a single value is always 1.0 and the pipeline reports "AI, score 1.0" for every
image, including real ones. The desktop tool reads the raw logit and applies a sigmoid; so does this page.
`demo/check-model.mjs` fails if anyone swaps it back.

```bash
node demo/check-model.mjs                # static guards, instant
node demo/check-model.mjs --with-model   # also scores the fixture (needs the model cached)
```

## What is deliberately not here

- **Text, PDF, DOCX, video.** The text model has no published ONNX build and is ~125 MB at int8 on its own, three
  times the weight of everything else in this demo.
- **Content Credentials (C2PA).** The desktop tool reads them; the browser path (`@contentauth/c2pa-web`, its own
  wasm) has not been measured or tested here.
- **Any deployment.** Nothing is published, no GitHub Pages, no host.
