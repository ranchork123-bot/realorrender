# Contributing to RealOrRender

Thanks for helping. This project is about honest signals, so the bar for claims is high and the bar for contributions is low.

## Ground rules (these are what keep the project trustworthy)

1. Say "AI-likelihood score". Never present a score as "% AI content" or as proof.
2. No accuracy claim without a named dataset, the date and the script to reproduce it. Otherwise: "not benchmarked yet".
3. Never claim a result means a platform will or will not label a post.
4. C2PA reports present or absent only. No credentials means "no provenance data found".
5. Keep everything local by default. No telemetry, no uploads, no storing files.
6. New models need a real license listed in the README table and compatible with MIT distribution of this repo (the model is downloaded by users, not bundled).

## Good first contributions

- Run the benchmark on a public dataset and open a PR with results (see `benchmark/`).
- Windows and macOS install testing. Report what broke.
- Add test fixtures (your own images and text only, never copyrighted or other people's content).
- Improve the limits wording if something is unclear or too strong.
- Better chunking for long text, better frame sampling for video.

## Setup

```bash
git clone https://github.com/ranchork123-bot/realorrender
cd realorrender
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
realorrender serve
```

## Pull requests

- One change per PR. Describe what you tested.
- Add or update tests. `pytest` must pass (model tests are skipped if models are not installed).
- Add yourself to `CONTRIBUTORS.md` in the same PR.
- If your change touches wording shown to users, keep the ground rules above.

## Reporting a wrong result

Open an issue with the "wrong result" template. Only attach files you own. Do not post other people's private content.
