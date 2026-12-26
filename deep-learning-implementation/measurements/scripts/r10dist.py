"""10.10 거리: 새 자료 분산의 하한 1e-12 을 둔 것과 뺀 것. 첫 층에서 하한에 걸린 채널 수"""
import sys; name=sys.argv[1]; from p10_data import *; torch.set_num_threads(2)
x,y,xt,yt=load(name); n=norm(x)[:400]; m=models.resnet18(weights=W).eval(); B={"bn1":m.bn1}|{f"layer{i}":getattr(m,f"layer{i}")[1].bn2 for i in range(1,5)}; D={}
def hook(k):
    def f(mod,i): h=i[0].double(); D.setdefault(k,[]).append((h.mean((0,2,3)),h.pow(2).mean((0,2,3)),len(h)))
    return f
for k,b in B.items(): b.register_forward_pre_hook(hook(k))
with torch.no_grad():
    for i in range(0,len(n),50): m(n[i:i+50])
for k,b in B.items():
    N=sum(c for *_,c in D[k]); mu=sum(a*c for a,_,c in D[k])/N; v=(sum(q*c for _,q,c in D[k])/N-mu**2).clamp(min=0); rm,rv=b.running_mean.double(),b.running_var.double()
    d=lambda v:(((mu-rm)**2+(v.sqrt()-rv.sqrt())**2)/rv).mean().item(); print(name,k,"하한",round(d(v.clamp(min=1e-12)),3),"하한 없음",round(d(v),3),"걸린 채널",int((v<1e-12).sum()),"저장 분산 최소",f"{rv.min():.1e}")
