import sys,os
from realorrender.analyze import analyze_file
root,out=sys.argv[1],sys.argv[2]
done=set()
if os.path.exists(out):
    done={l.split(",")[0]+"/"+l.split(",")[1] for l in open(out).read().splitlines()[1:]}
else: open(out,"w").write("label,file,score\n")
f=open(out,"a")
for lab in("real","ai"):
    d=f"{root}/{lab}"
    for fn in sorted(os.listdir(d)):
        if f"{lab}/{fn}" in done: continue
        r=analyze_file(f"{d}/{fn}")
        f.write(f"{lab},{fn},{r.ai_likelihood}\n");f.flush()
