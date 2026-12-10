const $ = id => document.getElementById(id);
let file = null;
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function pick(f){ file = f; $("fname").textContent = f ? "Selected: " + f.name : ""; }
$("drop").onclick = () => $("file").click();
$("file").onchange = e => pick(e.target.files[0]);
["dragover","dragenter"].forEach(t => $("drop").addEventListener(t, e => { e.preventDefault(); $("drop").classList.add("on"); }));
["dragleave","drop"].forEach(t => $("drop").addEventListener(t, e => { e.preventDefault(); $("drop").classList.remove("on"); }));
$("drop").addEventListener("drop", e => pick(e.dataTransfer.files[0]));
$("go").onclick = async () => {
  const fd = new FormData();
  if (file) fd.append("file", file); else if ($("text").value.trim()) fd.append("text", $("text").value); else { $("out").innerHTML = '<div class="card">Add a file or some text first.</div>'; return; }
  fd.append("c2pa_only", $("c2pa").checked ? "true" : "false");
  $("go").disabled = true; $("go").textContent = "Checking... first run downloads models";
  try {
    const r = await fetch("/api/analyze", { method: "POST", body: fd });
    const d = await r.json();
    $("out").innerHTML = r.ok ? render(d) : '<div class="card">' + esc(d.error || d.detail || "Error") + "</div>";
  } catch (e) { $("out").innerHTML = '<div class="card">Could not reach the local server.</div>'; }
  $("go").disabled = false; $("go").textContent = "Check";
};
function render(d){
  const sc = d.ai_likelihood;
  const short = d.band === "not enough text to tell";
  const cls = short ? "inconclusive" : (d.band || "not scored").replace(/ /g, "");
  const pct = sc == null ? "Not scored" : Math.round(sc*100) + "/100";
  return `<div class="card">${d.experimental ? '<div class="exp">EXPERIMENTAL</div>' : ""}
  <div class="mut">AI-likelihood score (${esc(d.kind)})</div>
  ${short ? `<div class="score">Not enough text to tell</div>
  <p class="mut">${d.words} words. The text check needs about 120 before a score means anything.</p>
  <div class="mut">Model score at this length: ${pct}. Weak signal, not a finding.</div>`
  : `<div class="score">${pct} <span class="pill ${cls}">${esc(d.band)}</span></div>
  ${sc == null ? "" : `<div class="bar"><i style="width:${Math.round(sc*100)}%"></i></div>`}`}
  <p class="warn">Can be wrong in both directions. ${esc(d.benchmark)}</p>
  <p>${esc(d.summary)}</p>
  <p><b>Provenance (C2PA):</b> ${esc(d.provenance.summary)}</p>
  ${d.evidence.length ? "<b>Evidence</b><ul>" + d.evidence.map(e => "<li>" + esc(e) + "</li>").join("") + "</ul>" : ""}
  <p><b>Limits:</b> ${esc(d.limits)}</p>
  <p class="mut">${esc(d.disclaimer)}</p>
  <small>Models: ${esc(d.models.join(", ") || "none")}</small></div>`;
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
