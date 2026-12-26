from p10_data import *; torch.set_num_threads(2); name=sys.argv[1]
x,y,xt,yt=load(name)
@torch.no_grad()
def allf(m,x):
    out={k:[] for k in ("layer1","layer2","layer3","layer4")}
    for i in range(0,len(x),50):
        h=m.maxpool(m.relu(m.bn1(m.conv1(norm(x[i:i+50])))))
        for k in out: h=getattr(m,k)(h); out[k].append(h.mean((2,3)))
    return {k:torch.cat(v) for k,v in out.items()}
def rep(tag,m,seeds):
    A,B=allf(m,x),allf(m,xt)
    for k in A:
        for n in (None,10):
            for s in seeds:
                if n: g=torch.Generator().manual_seed(s); j=torch.cat([(y==c).nonzero()[:,0][torch.randperm(int((y==c).sum()),generator=g)[:n]] for c in range(int(y.max())+1)])
                else: j=torch.arange(len(y))
                print("R",f"{name}/{tag}/{k}/{'전부' if not n else '범주당10'}",s,probe(A[k][j],y[j],B[k],yt,s) if len(j)>=64 else probe(A[k][j].repeat(4,1),y[j].repeat(4),B[k],yt,s),flush=True)
rep("사전학습",models.resnet18(weights=W).eval(),range(5))
for r in range(3): torch.manual_seed(100+r); rep("무작위",models.resnet18().eval(),[r])
