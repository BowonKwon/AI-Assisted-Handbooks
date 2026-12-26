from law import *; import collections,torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(1)
D=articles(); tr,te=split(D); W=lambda t:re.findall(r"[가-힣]+",t)
def vocab(ds,mn=1): c=collections.Counter(w for t,_ in ds for w in W(t)); return {w:i+1 for i,(w,k) in enumerate(c.most_common()) if k>=mn}
vt,va=vocab(tr),vocab(D); T=[w for t,_ in te for w in W(t)]
print("학습",len(tr),"평가",len(te),"어휘: 학습만",len(vt),"전부",len(va)); print("평가 어절 중 처음 보는 비율: 학습 사전",f"{sum(w not in vt for w in T)/len(T):.1%}","전부 사전",f"{sum(w not in va for w in T)/len(T):.1%}","종류 기준",f"{len({w for w in T}-set(vt))/len(set(T)):.1%}")
for mn in (1,2,5): v=vocab(tr,mn); print("최소 빈도",mn,"사전",len(v),"평가 미등록",f"{sum(w not in v for w in T)/len(T):.1%}")
def mat(ds,v):
    X=torch.zeros(len(ds),len(v)+1)
    for i,(t,_) in enumerate(ds):
        for w in W(t): X[i,v.get(w,0)]+=1
    return X.clamp(max=1),torch.tensor([y for _,y in ds])
class Bag(nn.Module):
    def __init__(s,n,k): super().__init__(); s.e=nn.EmbeddingBag(n,64,mode="mean"); s.f=nn.Linear(64,k)
    def forward(s,ids,off): return s.f(s.e(ids,off))
def enc(ds,v,known_unk=True):
    out=[]
    for t,_ in ds: out.append([v.get(w,0) for w in W(t)] or [0])
    return out
def run(v,seed):
    torch.manual_seed(seed); m=Bag(len(v)+1,6); o=torch.optim.Adam(m.parameters(),lr=1e-2); A=enc(tr,v); Y=[y for _,y in tr]; r=random.Random(seed)
    def b(L): return torch.tensor([i for a in L for i in a]),torch.tensor([0]+[len(a) for a in L]).cumsum(0)[:-1]
    for _ in range(5):
        idx=list(range(len(A))); r.shuffle(idx)
        for i in range(0,len(idx),64): j=idx[i:i+64]; o.zero_grad(); F.cross_entropy(m(*b([A[k] for k in j])),torch.tensor([Y[k] for k in j])).backward(); o.step()
    with torch.no_grad(): return (m(*b(enc(te,v))).argmax(1)==torch.tensor([y for _,y in te])).float().mean().item()
a=[run(vt,s) for s in range(10)]; b=[run(va,s) for s in range(10)]; print("학습 사전",ms(a),"전부 사전",ms(b),"누수−정상",pair(b,a))
# 정답까지 보고 단어를 고르는 누수: 정답을 무작위로 섞은 두 갈래 문제
Xall,_=mat(D[:400],vocab(D[:400])); Xall=(Xall-Xall.mean(0))
def nb(X,y,Xt): # 최근접 중심 분류
    c0,c1=X[y==0].mean(0),X[y==1].mean(0); return ((Xt-c1).pow(2).sum(1)<(Xt-c0).pow(2).sum(1)).long()
good,bad=[],[]
for s in range(200):
    g=torch.Generator().manual_seed(s); y=torch.randint(0,2,(400,),generator=g); p=torch.randperm(400,generator=g); a_,b_=p[:300],p[300:]
    def top(ix,k=50): d=(Xall[ix][y[ix]==1].mean(0)-Xall[ix][y[ix]==0].mean(0)).abs(); return d.topk(k).indices
    for L,ix in ((good,a_),(bad,p)): f=top(ix); L.append((nb(Xall[a_][:,f],y[a_],Xall[b_][:,f])==y[b_]).float().mean().item())
print("무작위 정답(참 정확도 0.5): 학습 쪽만 보고 고름",ms(good),"전부 보고 고름",ms(bad))
