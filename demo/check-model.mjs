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
ok(/90 MB/.test(html), 'page states the measured download size');

// 3b. The newsletter strip: a real link to the verified subscribe page, a disclosure, and no fake form.
ok(/engagehubtique\.beehiiv\.com\/subscribe/.test(html), 'newsletter strip links to the verified beehiiv subscribe page');
ok(/newsletter provider|our email provider/.test(html), 'newsletter strip says the email goes to the provider');
ok(!/v3\/loader\.js|data-beehiiv-form/.test(html), 'no beehiiv embed form on the page (its submits returned 403, see comment)');
ok(!/<input[^>]*type=["']?email/i.test(html), 'page has no email input of its own, so nothing pretends to collect locally');
{
  const strip = html.indexOf('class="card strip"');
  const promise = html.indexOf('class="card promise"');
  const drop = html.indexOf('id="drop"');
  ok(strip > 0 && strip < promise && promise < drop, 'order is strip, then the photo promise, then the drop zone');
  ok(/90 MB/.test(html), 'promise still states the measured 90 MB');
}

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
