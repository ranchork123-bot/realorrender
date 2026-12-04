# RealOrRender: free, local AI content detector and C2PA checker

**Check before you post.** Signals, not proof.

RealOrRender is an open-source AI detector and AI checker. It checks images, text, PDFs, DOCX files and (experimentally) video for AI-likelihood signals, and reads Content Credentials (C2PA) from files that carry them. It runs on your own machine. Built by [Engage Hubtique](https://github.com/ranchork123-bot).

> **Read this first.** The score is an *AI-likelihood score*, not a percentage of AI content and not a verdict. It can be wrong in both directions. **Measured so far: weak.** On public datasets (500 + 500 per set) the photo check caught 49% of AI images and wrongly flagged 24% of real photos, and the text check flagged 47% of human essays. See [Benchmark](#benchmark). Do not use a score on its own to accuse anyone. A result does not tell you whether any platform will or will not label a post.

![RealOrRender demo: a real run on C2PA test files and an AI face with stripped metadata](docs/img/demo.gif)

Real terminal output. `C.jpg` and `CA.jpg` are public C2PA test fixtures; the third file is an AI-made face with its metadata stripped, and the model misses it. That miss is why the [benchmark](#benchmark) is public.

| Home | Image result (our own test image) | Text result (our own text) |
|---|---|---|
| <img src="docs/img/app-home.png" width="220"> | <img src="docs/img/app-image-result.png" width="220"> | <img src="docs/img/app-text-result.png" width="220"> |

## Install (any device)

```bash
pip install "realorrender[all]"
realorrender serve          # open http://127.0.0.1:8000
```

- **Command line:** `realorrender check photo.jpg`, `realorrender check report.pdf`, `realorrender text "paste 50+ words..."`
- **Phone / desktop app:** open the web app in Chrome, Edge or Safari and choose "Install" / "Add to Home Screen". It is a PWA. The app talks to the server you started, so for a phone, run `realorrender serve --host 0.0.0.0` on your computer and open `http://<your-computer-ip>:8000` on the same Wi-Fi.
- **Light install:** `pip install realorrender` gives you the Content Credentials check only (no models, no torch). `realorrender check file.jpg --c2pa-only`.
- **Docker:** `docker build -t realorrender . && docker run -p 8000:8000 realorrender`

Models (about 0.5 GB (text) and 0.66 GB (image)) are downloaded from Hugging Face on first use and cached. Requires Python 3.9+. Video needs `ffmpeg` on your PATH. Tested on a 1 CPU / 2 GB RAM Linux machine; a CPU-only Windows laptop with 8 GB RAM should be fine, but we have not tested Windows yet.

## What it can and cannot detect

| Type | What we do | What it cannot tell you |
|---|---|---|
| Image | Reads C2PA Content Credentials, then runs one image classifier | Misses many images from newer generators (see [sanity check](docs/SANITY-CHECK.md)). Can flag real photos. Metadata is lost when an image is re-saved, screenshotted or uploaded to most sites. |
| Text | Splits into chunks, runs one text classifier, averages | Unreliable under about 120 words, on edited or paraphrased text, and on non-native English. Can flag human writing. Needs 50+ words. |
| PDF | Extracts the text layer, runs the text check, reads C2PA | Scans have no text layer. Images inside the PDF are not checked. |
| DOCX | Extracts paragraph text, runs the text check | Embedded images and tracked changes are not checked. |
| Video (**experimental**) | Samples 8 frames, runs the image classifier per frame, averages | No motion, audio or lip-sync analysis. Weak hint only. |

**Content Credentials (C2PA).** We report only what is present. If credentials are found we show the signer and the tool, and whether they declare generative AI. If none are found the answer is "no provenance data found". That does **not** mean AI, fake or real.

## Privacy

Everything runs on the machine where you start RealOrRender. Uploaded files are written to a temporary file, checked, and deleted right after. Nothing is stored and nothing is sent to us. The only network use is downloading models from Hugging Face the first time. This was checked against the code in `realorrender/server.py` and `realorrender/cli.py` on 2026-12-04.

## Models and credits

Last checked: **2026-12-04** (model names, licenses and behaviour).

| Use | Model | License |
|---|---|---|
| Text | [fakespot-ai/roberta-base-ai-text-detection-v1](https://huggingface.co/fakespot-ai/roberta-base-ai-text-detection-v1) | Apache-2.0 |
| Image / video frames | [umm-maybe/AI-image-detector](https://huggingface.co/umm-maybe/AI-image-detector) | CC-BY-4.0 |
| Content Credentials | [c2pa-python](https://github.com/contentauth/c2pa-python) | MIT / Apache-2.0 |

We also tried `openai-community/roberta-base-openai-detector`, `prithivMLmods/Deep-Fake-Detector-v2-Model` and `dima806/deepfake_vs_real_image_detection`. See [docs/SANITY-CHECK.md](docs/SANITY-CHECK.md) for why they are not the defaults.

## Benchmark

Run date: **2026-12-04**. One run per set, threshold 0.5, 95% confidence intervals are Wilson intervals. Raw per-file scores are in [benchmark/results](benchmark/results).

**Larger run (500 AI + 500 human/real per set)**

| Modality | Dataset (sampled) | AI files flagged | Human/real files wrongly flagged | AUC |
|---|---|---|---|---|
| Text | [artem9k/ai-text-detection-pile](https://huggingface.co/datasets/artem9k/ai-text-detection-pile) (MIT), essays, first 3000 chars | 447 of 500 = 89% (CI 86-92%) | **236 of 500 = 47%** (CI 43-52%) | 0.84 |
| Photos | [TheKernel01/Tiny-GenImage](https://huggingface.co/datasets/TheKernel01/Tiny-GenImage) validation split (CC-BY-NC-SA-4.0), ImageNet real photos vs 7 generators | 246 of 500 = 49% (CI 45-54%) | 122 of 500 = 24% (CI 21-28%) | 0.66 |

Photos, AI files flagged by generator: GLIDE 18/72, Midjourney 25/72, VQDM 30/72, ADM 34/72, BigGAN 43/72, SD1.5 48/72, Wukong 48/68.

**First, smaller run (100 + 100 per set)**

| Modality | Dataset (sampled) | AI files flagged | Human/real files wrongly flagged | AUC |
|---|---|---|---|---|
| Text | artem9k/ai-text-detection-pile | 88 of 100 | 41 of 100 | 0.83 |
| Art images | [Hemg/AI-Generated-vs-Real-Images-Datasets](https://huggingface.co/datasets/Hemg/AI-Generated-vs-Real-Images-Datasets), 256x256 artwork | 45 of 100 | 49 of 100 | 0.52 |

What this means, plainly:

- **Images: weak.** On photos the score separates AI from real only a little (AUC 0.66, where 0.5 is a coin flip). It misses about half the AI images and wrongly flags about one real photo in four. On artwork it was no better than chance.
- **Text: catches most of this AI text but flags nearly half of the human essays.** A score above 0.5 is not evidence that a person used AI. Never use it alone to accuse anyone.
- **Photo set confound:** in this dataset the real photos are JPEG and the AI images are PNG. File format may affect scores, so read the photo numbers with care.
- **Possible overlap:** we have not checked whether either model saw these datasets in training. If it did, real accuracy would be lower.
- **Sampling:** the classes were sampled from separate parts of each dataset, so they may differ in more than AI vs human.
- These numbers do not cover video, PDF, DOCX, edited or paraphrased text, or newer generators.

Reproduce, or run it on your own data:

```bash
# put labelled files in real/ and ai/ folders (images or .txt)
python benchmark/run_to_csv.py path/to/dataset results.csv
python benchmark/score.py results.csv
```

Got better data or a different result? Open a PR with your CSV. That is the most useful contribution you can make.

## Roadmap

- [ ] Windows install test and a one-file installer
- [x] First benchmark on a named public dataset (2026-12-04, weak results, see above)
- [x] Benchmark on photos and a larger, mixed-generator set (2026-12-04, weak results, see above)
- [ ] Better video checks (temporal signals)
- [ ] Audio
- [ ] Browser-only mode (no server)
- [ ] Hosted free-quota version

## Contributing

Pull requests, benchmarks and bug reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## Contributors

Real contributors only, shown automatically from GitHub:

[![Contributors](https://contrib.rocks/image?repo=ranchork123-bot/realorrender)](https://github.com/ranchork123-bot/realorrender/graphs/contributors)

Full list and how to get listed: [CONTRIBUTORS.md](CONTRIBUTORS.md).

## License

MIT. See [LICENSE](LICENSE). Model licenses are listed above.
