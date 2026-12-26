import sys,glob,collections; sys.path.insert(0,"."); from common import ms,pair
R=collections.OrderedDict()
for f in sorted(glob.glob("../out/"+sys.argv[1])):
    for l in open(f,encoding="utf-8"):
        if l.startswith("R "): _,k,s,v=l.split()[:4]; R.setdefault(k,{})[int(s)]=float(v)
for k,d in R.items(): a=[d[s] for s in sorted(d)]; print(f"{k:32s} n={len(a)} {ms(a)} [{min(a):.3f}, {max(a):.3f}]")
for p in sys.argv[2:]:
    a,b=p.split(":"); s=sorted(set(R[a])&set(R[b])); print(p,pair([R[a][i] for i in s],[R[b][i] for i in s]))
