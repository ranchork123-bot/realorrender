import csv,sys
def auc(pos,neg):
    n=sum((p>q)+0.5*(p==q) for p in pos for q in neg);return n/(len(pos)*len(neg))
for fn in sys.argv[1:]:
    rows=[r for r in csv.DictReader(open(fn)) if r["score"] not in("None","")]
    ai=[float(r["score"]) for r in rows if r["label"]=="ai"];re=[float(r["score"]) for r in rows if r["label"]=="real"]
    print(fn,"ai n",len(ai),"real n",len(re))
    print(" ai flagged >0.5:",sum(s>0.5 for s in ai)," ai missed:",sum(s<=0.5 for s in ai))
    print(" real flagged >0.5:",sum(s>0.5 for s in re)," real passed:",sum(s<=0.5 for s in re))
    print(" AUC %.3f"%auc(ai,re)," mean ai %.2f real %.2f"%(sum(ai)/len(ai),sum(re)/len(re)))
    for lo,hi in((0,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1.01)):
        a=sum(lo<=s<hi for s in ai);r=sum(lo<=s<hi for s in re);print(f"  [{lo},{hi}) ai={a} real={r}")
