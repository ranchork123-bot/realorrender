// Guards the two things that quietly break this demo.
// Run: node demo/check-model.mjs        (no model download, instant)
//      node demo/check-model.mjs --with-model   (also scores a fixture, needs the model cached)
import fs from 'fs';

const html = fs.readFileSync(new URL('./index.html', import.meta.url), 'utf8');
let failed = 0;
const ok = (cond, msg) => { console.log((cond ? 'ok   ' : 'FAIL ') + msg); if (!cond) failed++; };

// 1. The classification pipeline softmaxes, and this model has one output logit, so softmax
//    always returns 1.0. Anyone who "simplifies" the demo back to the pipeline publishes a
//    detector that calls every image AI. This is the test that stops them.
ok(!/pipeline\s*\(\s*['"]image-classification/.test(html),
   'demo does not use the image-classification pipeline (it softmaxes a single-logit model to 1.0)');
ok(/function sigmoid/.test(html), 'demo applies sigmoid to the raw logit');
ok(/dtype:\s*'fp32'/.test(html), "demo loads fp32 weights (int8 flips verdicts near the boundary, see README)");

// 2. The band lines must stay identical to realorrender/report.py.
const LOW = 0.30, FLAG = 0.50;
ok(new RegExp(`const FLAG = ${FLAG.toFixed(2)}`).test(html), 'flag line matches report.py IMAGE_FLAG');
ok(new RegExp(`const LOW = ${LOW.toFixed(2)}`).test(html), 'low line matches report.py band()');

// 3. The promise the page makes before the visitor drops a file.
ok(/never leaves it/.test(html), 'page states the file never leaves the machine');
ok(/102 MB/.test(html), 'page states the real download size');

// 4. Optional: the model itself.
if (process.argv.includes('--with-model')) {
  const { AutoProcessor, AutoModel, RawImage } = await import('@huggingface/transformers');
  const id = 'buildborderless/CommunityForensics-DeepfakeDet-ViT';
  const cfg = await (await fetch(`https://huggingface.co/${id}/raw/main/config.json`)).json();
  ok(cfg.num_labels === 1, `model has one output logit (num_labels=${cfg.num_labels}), which is why sigmoid is required`);
  const processor = await AutoProcessor.from_pretrained(id);
  const model = await AutoModel.from_pretrained(id, { dtype: 'fp32' });
  const img = await RawImage.read(new URL('./fixtures/real-screenshot.png', import.meta.url));
  const out = await model(await processor(img));
  const p = 1 / (1 + Math.exp(-out.logits.data[0]));
  ok(p < 0.30, `fixture scores low as it does in the desktop tool (p=${p.toExponential(2)})`);
}

process.exit(failed ? 1 : 0);
