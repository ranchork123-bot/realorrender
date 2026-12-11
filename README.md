# RealOrRender

**Check an image, a text, a PDF, a DOCX or a video for AI signals before you post it, on your own machine.** Free, MIT, no account, nothing uploaded. You get an AI-likelihood score from 0 to 100, the file's Content Credentials (C2PA) if it has any, and the published benchmark that shows where the score fails.

Built for people who have to decide whether to trust a file: editors and fact-checkers, community moderators, teachers, and anyone who has been told "this looks AI".

[![CI](https://github.com/ranchork123-bot/realorrender/actions/workflows/ci.yml/badge.svg)](https://github.com/ranchork123-bot/realorrender/actions/workflows/ci.yml) v0.1, first published 2026-12-04. Python 3.10+. MIT.

**Try it in your browser, nothing to install:** [check a photo at ranchork123-bot.github.io/realorrender](https://ranchork123-bot.github.io/realorrender/). The model downloads to your machine (about 102 MB, once); the image never leaves it.

![RealOrRender demo: a real run on C2PA test files and an AI face with stripped metadata](docs/img/demo.gif)

Real terminal output. `C.jpg` and `CA.jpg` are public C2PA test fixtures; the third file is an AI-made face with its metadata stripped, and the model misses it. That miss is why the [benchmark](#benchmark) is public.

**Read this first.** The score is an *AI-likelihood score*, not a percentage of AI content, and not a verdict. It is wrong in both directions, and **measured so far it is weak**. On public datasets the photo check catches about 70% of AI photos and wrongly flags under 1% of real photos. The text check misses 44% of AI essays and flags 7% of human ones, and under 120 words it refuses to give a verdict at all (see [Short text](#short-text-the-tool-will-not-call-a-short-text-ai)). Do not use a score on its own to accuse anyone. A result does not tell you whether any platform will or will not label a post. Numbers, raw CSVs and the models that did not make it: [Benchmark](#benchmark).

## Why this exists

Most AI detectors ask you to trust an accuracy number. This one publishes the datasets it was measured on, the score of every individual file, and the runs where it failed, including the miss in the clip above. If it is wrong on your file, that is the most useful thing you can send us.

## Try it

There is no hosted demo. It runs on the machine you start it on, which is the point: nothing you check is uploaded. The shortest path to a real result is three commands. Expect a few minutes on a normal connection, and almost all of it is the one-time model download.

```bash
# 1. CPU build of torch (Linux and Windows). On macOS, skip this line.
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 2. RealOrRender. Not on PyPI yet, so it installs from this repo.
pip install "realorrender[all] @ git+https://github.com/ranchork123-bot/realorrender.git"

# 3. Real output
realorrender text "paste 120+ words here"
realorrender check path/to/photo.jpg
realorrender serve        # web app and installable PWA on http://127.0.0.1:8000
```

- **Needs:** Python 3.10 or newer, any CPU (no GPU), about 2 GB of disk with both models, `ffmpeg` for video. Tested on a 1 CPU / 2 GB RAM Linux machine, including a clean install from scratch on 2026-12-10. **Windows and macOS are untested.** If you try one, an issue saying what broke is a real contribution.
- **First run** downloads about 0.5 GB (text model) and 0.66 GB (image model) from Hugging Face, then caches them. After that a check takes a second or two.
- **No models, installs in seconds:** `pip install "realorrender @ git+https://github.com/ranchork123-bot/realorrender.git"` gives you the Content Credentials check only: `realorrender check file.jpg --c2pa-only`.
- **Phone or desktop app:** open the web app in Chrome, Edge or Safari and choose "Install" / "Add to Home Screen". It is a PWA that talks to the server you started. For a phone on the same Wi-Fi, run `realorrender serve --host 0.0.0.0` and open `http://YOUR-COMPUTER-IP:8000` on the phone.
- **Docker:** `docker build -t realorrender . && docker run -p 8000:8000 realorrender`

Screenshots from the local app. All three are real runs, and the middle one is a miss:

| Home | Image result | Text result |
|---|---|---|
| ![App home](docs/img/app-home.png) | ![Image result: an AI face with its metadata stripped, scored 0 out of 100](docs/img/app-image-result.png) | ![Text result: an AI-written sample, scored 100 out of 100](docs/img/app-text-result.png) |

The text screenshot was captured on 2026-12-04, before the short-text rule below. A text under 120 words now shows "not enough text to tell" instead of a score.

## What it can and cannot detect

| Type | What we do | What it cannot tell you |
|---|---|---|
| Image | Reads C2PA Content Credentials, then runs one image classifier | Misses many images from newer generators (see [sanity check](docs/SANITY-CHECK.md)). Can flag real photos. Metadata is lost when an image is re-saved, screenshotted or uploaded to most sites. |
| Text | Splits into chunks, runs one text classifier, averages | Unreliable on edited or paraphrased text and on non-native English. Can flag human writing. Under 120 words it gives no verdict, only "not enough text to tell"; under 50 words it does not score at all. |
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
| Image / video frames | [buildborderless/CommunityForensics-DeepfakeDet-ViT](https://huggingface.co/buildborderless/CommunityForensics-DeepfakeDet-ViT) | MIT |
| Content Credentials | [c2pa-python](https://github.com/contentauth/c2pa-python) | MIT / Apache-2.0 |

We also tried `openai-community/roberta-base-openai-detector`, `prithivMLmods/Deep-Fake-Detector-v2-Model` and `dima806/deepfake_vs_real_image_detection`. See [docs/SANITY-CHECK.md](docs/SANITY-CHECK.md) for why they are not the defaults.

## Benchmark

Run date: **2026-12-04**. One run per set, 95% confidence intervals are Wilson intervals. Raw per-file scores are in [benchmark/results](benchmark/results). On 2026-12-04 we also replaced the default image model and changed the text flag line, after the first benchmark showed weak results. Both "before" and "after" numbers are kept below.

**Current defaults (after the change)**

Image model: [CommunityForensics-DeepfakeDet-ViT](https://huggingface.co/buildborderless/CommunityForensics-DeepfakeDet-ViT) (MIT), flag at score above 0.5. Text model unchanged, but the flag line moved from 0.5 to 0.95. We chose the model and the line on a random 100+100 dev slice per set ([dev-split.json](benchmark/results/dev-split.json)), then measured on the other 400+400 (held-out).

| Modality | Set | AI flagged | Human/real wrongly flagged | AUC |
|---|---|---|---|---|
| Photos, JPEG q90 applied to both classes (fairest) | Tiny-GenImage val, 500+500 | 352 of 500 = 70% (CI 66-74%) | 3 of 500 = 0.6% (CI 0-2%) | 0.98 |
| Photos, held-out part only, same setting | 400+400 | 278 of 400 = 70% (CI 65-74%) | 2 of 400 = 0.5% (CI 0-2%) | 0.98 |
| Photos, files as shipped (confounded, see below) | 500+500 | 461 of 500 = 92% | 1 of 500 = 0.2% | 0.998 |
| Art images, files as shipped | Hemg, 100+100 | 28 of 100 | 2 of 100 | 0.90 |
| Text, flag line 0.95, held-out only | artem9k, 400+400 | 56% | 7.0% | 0.84 |
| Text, flag line 0.50 (old setting), held-out only | artem9k, 400+400 | 88.5% | 46.3% | 0.84 |

Two more text sets, scored with the same model and the 0.95 line (150 AI + 150 human each, random draw, first 350 words, nothing tuned on them):

| Set | AI flagged at 0.95 | Human wrongly flagged at 0.95 | Notes |
|---|---|---|---|
| [Hello-SimpleAI/HC3](https://huggingface.co/datasets/Hello-SimpleAI/HC3) (CC-BY-SA-4.0), ChatGPT vs human answers (Reddit, finance, medicine, wiki), 60+ words | 150 of 150 | 2 of 150 (at 0.5: 11 of 150) | AUC 1.00 |
| [dmitva/human_ai_generated_text](https://huggingface.co/datasets/dmitva/human_ai_generated_text) (CC-BY-4.0), student essays vs AI essays, 60+ words | 150 of 150 | 1 of 150 (at 0.5: 3 of 150) | AUC 1.00. Human texts are longer on average (433 vs 217 words), so length may help the model here |

These sets are much easier than the artem9k set. The AI text is plain output from ChatGPT-era models, with no editing or paraphrasing. Treat them as the best case, not as typical accuracy. Newer models, edited text and paraphrased text will do worse. The 0.95 line was chosen on the artem9k dev slice only.

Text models we tried and did not switch to: desklib/ai-text-detector-v1.01 (too slow on CPU), Oxidane/tmr-ai-text-detector (AUC 0.79 on the artem9k dev slice, current model 0.84), jaspai/modernbert-ai-text-detector (0.80), rasbt/ai-text-detector-modernbert (0.66). tabularisai/ai-text-detection (MIT) scored 0.999 on the artem9k dev slice, but its model card lists artem9k/ai-text-detection-pile in its training data, so that number says nothing about new text. On the two independent sets above it scored AUC 0.99 to 1.00 with 0.7% to 5.3% of human text flagged at 0.5, about the same as the current model, so we kept the current one.

The text trade-off at other lines (held-out, 400+400): 0.90 flags 64% of AI text and 10.7% of human text. 0.99 flags 40% and 2.8%. 0.999 flags 19% and 0%. At the default 0.95, the check misses about 44% of the AI text in this set. Text AUC did not change, because the model did not change; only the line did.

**Before the change (earlier, same sets)**

**Earlier run with the old defaults (500 AI + 500 human/real per set, flag at 0.5, umm-maybe image model)**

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

- **Images: much better than before, but still a signal.** The old model separated photos only a little (AUC 0.66). The new one scores AUC 0.98 on the fairest setting and wrongly flagged under 1% of real photos here. It still misses about 30% of the AI photos, so a low score does not show an image is real.
- **Photo set confound:** in this dataset the real photos are JPEG and the AI images are PNG. File format can leak the answer, so the "as shipped" row is inflated. We use the JPEG q90 row as the main number. A separate check on a 256x256 resize also gave AUC 0.99 on the dev slice, but we have not removed every possible leak.
- **Training overlap is unchecked.** The image model was trained on 2.7M images from 4,803 generators. It may have seen data or generators close to these test sets, and then real accuracy on new images would be lower. Its model card is from a small open project, and it needs transformers 5.4 or newer.
- **Text: still weak.** Even at 0.95, 7% of human essays are flagged and 44% of AI essays are missed. A flag is not evidence that a person used AI. Never use it alone to accuse anyone. We tried a larger text model (desklib, 434M parameters) and dropped it: about 10 seconds per essay on a CPU, and it flagged 3 of the first 10 human essays.
- **Sampling:** the classes were sampled from separate parts of each dataset, so they may differ in more than AI vs human.
- These numbers do not cover video, PDF, DOCX, edited or paraphrased text, or newer generators.

Reproduce, or run it on your own data:

```bash
# put labelled files in real/ and ai/ folders (images or .txt)
python benchmark/run_to_csv.py path/to/dataset results.csv
python benchmark/score.py results.csv
```

Got better data or a different result? Open a PR with your CSV. That is the most useful contribution you can make.

## Short text: the tool will not call a short text AI

**Below 120 words the text check says "not enough text to tell" and shows no verdict.** The raw model number is still printed, labelled as a weak signal. This is deliberate: 120 words is the point under which this tool already said its text signal is unreliable, and the score now follows that statement. The cost is that **short AI text is never flagged: on the sample below, 9 of 9 short ChatGPT answers that the old rule flagged now read "not enough text to tell".**

Run date 2026-12-10, [Hello-SimpleAI/HC3](https://huggingface.co/datasets/Hello-SimpleAI/HC3) (CC-BY-SA-4.0), first 170 questions, first human answer and first ChatGPT answer of each, 50+ words scored (59 of 340 answers were under 50 words and not scored), flag line 0.95, 95% Wilson intervals. Small sample, one dataset, plain ChatGPT output.

| Length | AI text | Human text |
|---|---|---|
| Under 120 words, old rule | flagged 9 of 9 (CI 70-100%) | wrongly flagged 2 of 53 = 4% (CI 1-13%) |
| Under 120 words, **new rule** | **flagged 0 of 9. All read "not enough text to tell"** | **wrongly flagged 0 of 53** |
| 120 words or more (unchanged) | flagged 153 of 160 = 96% (CI 91-98%) | wrongly flagged 0 of 59 (CI 0-6%) |

The trade: the old rule false-flagged 2 of 53 short human answers here and caught 9 of 9 short AI answers. The new rule does neither. Only 9 short AI answers were available, so the old short-AI catch rate is poorly estimated. The old rule also gave 97/100 to a 75-word paragraph written by hand for testing, which is what prompted the change.

The earlier results above were not re-run under the new rule, and they are not uniformly unaffected. A 20-row check of artem9k found every text over 300 words, so those rows should stand. dmitva does not: across its first 500 rows, 10% of the AI texts (first 350 words, the same method as that run) are under 120 words, shortest 67, so part of its 150-of-150 row would read "not enough text to tell" today. Its human texts go down to 48 words. Treat every number above this section as measured under the old rule.

## How to avoid false AI detection flags

Real work gets flagged too. Our [guide to avoiding false AI detection flags](docs/AVOID-FALSE-FLAGS.md) covers: labeling AI content the way each platform asks (with sources for Meta, YouTube and TikTok), keeping C2PA Content Credentials intact, writing and editing in your own voice (the text check now points to the highest-scoring passages), keeping drafts and original files as proof, and what to do if real content is flagged. It does not tell you how to hide AI content.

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

---

Built by [Engage Hubtique](https://engagehubtique.com).
