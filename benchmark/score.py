"""Score a results CSV (label,file,score). Prints counts, AUC and 95% Wilson intervals.
Optional: --by-prefix groups AI files by the filename prefix before the first underscore."""
import csv,sys,math,collections
TH=0.5
if '--threshold' in sys.argv:
    i=sys.argv.index('--threshold');TH=float(sys.argv[i+1]);del sys.argv[i:i+2]
def auc(pos,neg):
    pos=sorted(pos);neg=sorted(neg);import bisect
    tot=0.0
    for p in pos:
        lo=bisect.bisect_left(neg,p);hi=bisect.bisect_right(neg,p);tot+=lo+0.5*(hi-lo)
    return tot/(len(pos)*len(neg))
def wilson(k,n,z=1.96):
    if n==0:return (0,0)
    p=k/n;d=1+z*z/n;c=p+z*z/(2*n);m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-m)/d,(c+m)/d)
def fmt(k,n):
    lo,hi=wilson(k,n);return f"{k}/{n} = {100*k/n:.0f}% (95% CI {100*lo:.0f}-{100*hi:.0f}%)"
args=[a for a in sys.argv[1:] if not a.startswith("--")];by="--by-prefix" in sys.argv
for fn in args:
    rows=[r for r in csv.DictReader(open(fn)) if r["score"] not in("None","")]
    ai=[(float(r["score"]),r["file"]) for r in rows if r["label"]=="ai"];re_=[float(r["score"]) for r in rows if r["label"]=="real"]
    a=[s for s,_ in ai]
    print(fn,"| AI n =",len(a),"| real n =",len(re_))
    print(" AI flagged (>threshold):      ",fmt(sum(s>TH for s in a),len(a)))
    print(" real wrongly flagged:   ",fmt(sum(s>TH for s in re_),len(re_)))
    print(" AUC: %.3f (0.5 = coin flip)"%auc(a,re_))
    if by:
        g=collections.defaultdict(list)
        for s,f in ai:g[f.split("_")[0]].append(s)
        for k,v in sorted(g.items()):print(f"   {k}: flagged {sum(s>TH for s in v)}/{len(v)}")
