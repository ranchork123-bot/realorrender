# How to avoid false AI detection flags (an honest guide)

This guide is for people whose real work gets flagged as AI, and for people who use AI and want to post it the right way. It does **not** help you hide AI content. If AI made it, say so. Platforms now ask for that, and the ways to hide it are against their rules.

RealOrRender gives an AI-likelihood score. It is a signal, not a verdict. Our own [benchmark](../README.md#benchmark) shows it can be wrong in both directions.

## 1. Label AI content the way the platform asks

Rules change, so check the platform page before you post. What each one said when we checked on 2026-12-04:

- **Instagram and Facebook (Meta), announced 2026-12-02.** AI content that someone could mistake for a real photo needs an AI disclosure. Clearly stylized content (cartoons, digital art) and minor AI edits do not. Realistic AI content without a label can be left out of recommendations, and profiles that often skip the label can lose recommendation eligibility. Creators are told, and can add the label or ask for a review if they think it was a mistake. Meta also gives a heads-up before posting when a file carries industry-standard AI signals. Source: [TechCrunch, 2026-12-02](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/). Meta's own pages: [Transparency for AI-generated media](https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/), [Labeling AI content](https://transparency.meta.com/en-us/governance/tracking-impact/labeling-ai-content).
- **YouTube.** Creators must disclose realistic AI-made or AI-altered content: a real person shown saying or doing something they did not, altered footage of a real event or place, a realistic scene that did not happen, or music as the main focus. Not required: clearly unrealistic content, beauty or color filters, captions, script or thumbnail help, and similar minor edits. You set it in YouTube Studio ("AI use"). Source: [YouTube Help, Disclosing use of GenAI content](https://support.google.com/youtube/answer/14328491).
- **TikTok.** Creators must label AI-generated content that shows realistic-looking scenes or people. TikTok also reads Content Credentials (C2PA) to label content from some other platforms. Source: [TikTok, Supporting responsible, transparent AI-generated content](https://www.tiktok.com/safety/en/policies-and-engagement/supporting-responsible-transparent-ai-generated-content).

If a rule is not clear to you, label it. A label is informational on Meta ("AI content labels are informational and don't affect distribution", per the TechCrunch report above). Skipping a required label is what costs reach.

## 2. Keep your Content Credentials intact

[Content Credentials (C2PA)](https://c2pa.org/) are metadata that record where a file came from and how it was edited. Cameras, editing tools and some AI tools add them. Platforms read them.

- Do not strip metadata from files you made or edited. Exporting through some apps, screenshots and some uploads remove it.
- Work from the original file, then export. Keep the original.
- Check a file with RealOrRender: `realorrender check photo.jpg`. It reports only whether credentials are present and what they say. Missing credentials prove nothing, because many apps remove them.
- Credentials that declare AI are a fact stated by the file. They are separate from the model score.

## 3. Write and edit in your own voice

AI text detectors guess from style. Plain, formulaic or very polished writing can look "AI-like" to them even when a person wrote it. Research found these detectors are biased against non-native English writers: [Liang et al., 2023](https://arxiv.org/abs/2304.02819).

If RealOrRender flags your text, here is what to look at. These are honest edits that make the writing more yours. They are not tricks.

1. **Look at the passages it points to.** The text check lists the highest-scoring passages (about 180 words each, with the first words so you can find them). It scores whole passages, not single sentences, so work paragraph by paragraph.
2. **Add what only you know.** Names, places, dates, numbers, what you saw, what went wrong. Specific detail is the strongest sign of a real author, and it makes the text better.
3. **Cut filler.** Openers like "In today's fast-paced world", stacked summaries ("In conclusion, overall"), and sentences that say nothing.
4. **Say it the way you would say it.** Use your own wording, your own order, your own opinions. Read it aloud. If it does not sound like you, change it.
5. **If you used AI to draft, edit it for real, then disclose where the rules ask.** Rewriting a few words does not change who wrote it. This guide is not about making AI text pass.
6. **Re-run the check.** A lower score is not proof that you wrote it, and a high score is not proof that you did not. Use it as a prompt to review, nothing more.

For images, the check scores the whole picture, so we cannot point to a region. Practical steps: keep the original camera file (with its EXIF data and any Content Credentials) and export copies from it. Do not post only a screenshot of your own work. If the image is AI-made or heavily AI-altered, label it.

## 4. Keep proof of how you made it

If your work is questioned, the best answer is a record, not a score.

- **Text:** keep drafts, notes and the version history of your document (most editors keep one). Keep your sources.
- **Images and video:** keep the original files, RAW files, project files, and the camera or phone metadata. Keep raw footage of anything you filmed.
- **Credentials:** keep the C2PA data on exports when your tools support it.
- Date and store them somewhere you control.

## 5. If real content gets flagged

1. Do not delete it and repost. That can look worse.
2. Use the platform's review or appeal option. On Instagram, creators can ask for a review if they think a post was flagged by mistake (TechCrunch link above). YouTube, TikTok and others have their own appeal forms in their help pages.
3. Send your proof from section 4: original files, drafts, metadata, Content Credentials. Say plainly what is human-made and what, if anything, used AI tools.
4. For school or work, offer your drafts and version history and ask for a conversation. Point out that detectors are signals that can be wrong, and that research shows bias against non-native English writers.
5. To report a false flag to us, open an issue with the (non-private) file or text and the score. Our benchmark improves from real misses. Please do not post private work.

## 6. Why a score is a signal, not a verdict

- Our latest published benchmark (2026-12-04, held-out sets): the photo check caught about 70% of AI photos and wrongly flagged under 1% of real photos. The text check at its flag line caught 56% of AI essays on our hardest set and wrongly flagged 7% of human essays. See the [README benchmark](../README.md#benchmark) for sets, dates and caveats.
- New models, edited text, paraphrased text, compression and screenshots all change scores.
- No score tells you whether any platform will or will not label a post.
- Never use a score on its own to accuse someone.

## What this guide will not tell you

How to remove AI traces, add noise to fool detectors, strip Content Credentials, or paraphrase until the score drops. Those are ways to mislead people and they break platform rules. If you want to use AI, label it, keep your proof, and edit so the work is yours.

---

Built by [Engage Hubtique](https://engagehubtique.com).
