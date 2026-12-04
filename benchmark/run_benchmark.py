"""Measure the detectors on YOUR labelled data.

Usage: python benchmark/run_benchmark.py DATASET_DIR
DATASET_DIR must contain `real/` and `ai/` folders of images (.jpg/.png/...) or text files (.txt).
Prints counts at the 0.5 threshold. Name your dataset and the date if you publish results.
"""
import sys, os, datetime
from realorrender.analyze import analyze_file, kind_of

def main(root):
    rows = []
    for label in ("real", "ai"):
        d = os.path.join(root, label)
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if kind_of(p) in ("image", "text", "pdf", "docx", "video"):
                r = analyze_file(p)
                if r.ai_likelihood is not None:
                    rows.append((label, r.kind, r.ai_likelihood))
    for kind in sorted({k for _, k, _ in rows}):
        sub = [(l, s) for l, k, s in rows if k == kind]
        tp = sum(1 for l, s in sub if l == "ai" and s > 0.5)
        fn = sum(1 for l, s in sub if l == "ai" and s <= 0.5)
        fp = sum(1 for l, s in sub if l == "real" and s > 0.5)
        tn = sum(1 for l, s in sub if l == "real" and s <= 0.5)
        print(f"{kind}: n={len(sub)} | ai flagged={tp} ai missed={fn} | real flagged={fp} real passed={tn}")
    print(f"Dataset: {os.path.abspath(root)}  Run date: {datetime.date.today()}  (threshold 0.5)")

if __name__ == "__main__":
    main(sys.argv[1])
