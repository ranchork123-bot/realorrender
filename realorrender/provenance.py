"""C2PA Content Credentials check. Reports present/absent only.

No credentials found means "no provenance data found". It never means AI or fake.
"""
from __future__ import annotations
import json
from .report import Provenance

AI_SOURCE_TYPES = ("trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia", "algorithmicMedia")


def check_c2pa(path: str) -> Provenance:
    try:
        import c2pa
    except Exception as e:  # pragma: no cover
        return Provenance(checked=False, summary="C2PA library not available.", error=str(e)[:120])
    try:
        reader = c2pa.Reader(path)
        data = json.loads(reader.json())
    except Exception as e:
        msg = str(e)
        low = msg.lower()
        if "no claim" in low or "jumbf" in low or "not found" in low or "manifest" in low or "unsupported" in low or "mimetype" in low:
            return Provenance(checked=True, present=False,
                              summary="No Content Credentials (C2PA) found. This only means no provenance data was found.")
        return Provenance(checked=False, summary="C2PA check could not run on this file.", error=msg[:120])
    manifests = data.get("manifests", {}) or {}
    active = manifests.get(data.get("active_manifest"), {}) if manifests else {}
    blob = json.dumps(active)
    declares = any(t in blob for t in AI_SOURCE_TYPES)
    issuer = ((active.get("signature_info") or {}).get("issuer"))
    tool = None
    gen = active.get("claim_generator_info") or []
    if gen and isinstance(gen, list) and isinstance(gen[0], dict):
        tool = gen[0].get("name")
    for a in active.get("assertions", []) or []:
        if a.get("label", "").startswith("c2pa.actions"):
            for act in (a.get("data") or {}).get("actions", []) or []:
                sa = act.get("softwareAgent")
                if isinstance(sa, dict) and sa.get("name"):
                    tool = f"{sa.get('name')} {sa.get('version', '')}".strip()
                elif isinstance(sa, str):
                    tool = sa
    state = (data.get("validation_state") or "").lower()
    summary = "Content Credentials (C2PA) found"
    if issuer:
        summary += f", signed by {issuer}"
    if tool:
        summary += f", tool: {tool}"
    summary += "."
    if declares:
        summary += " The credentials declare this was created or edited with generative AI."
    if state and state != "valid":
        summary += f" Validation state: {state}."
    return Provenance(checked=True, present=True, declares_ai=declares, issuer=issuer, tool=tool, summary=summary)
