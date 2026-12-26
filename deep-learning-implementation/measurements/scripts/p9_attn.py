from common import *; import torch.nn as nn,torch.nn.functional as F; torch.set_num_threads(2)
N=lambda m:sum(q.numel() for q in m.parameters())
# 손계산
q=torch.tensor([1.,0]); K=torch.tensor([[1.,0],[0,1],[1,1]]); Vv=torch.tensor([[10.,0],[0,10],[5,5]])
sc=K@q; w=(sc/2**.5).softmax(0); print("점수",sc.tolist(),"나눔",(sc/2**.5).tolist(),"비율",[round(v,3) for v in w.tolist()],"합",(w@Vv).tolist())
torch.manual_seed(0)
for d in (4,64,512):
    a=torch.randn(2000,d); b=torch.randn(2000,10,d); s=(b@a[:,:,None]).squeeze(-1); print("차원",d,"점수 표준편차",round(s.std().item(),2),"가장 큰 비율 평균: 안 나눔",round(s.softmax(-1).max(-1).values.mean().item(),3),"나눔",round((s/d**.5).softmax(-1).max(-1).values.mean().item(),3))
for h in (1,4,8): print("머리",h,"파라미터",N(nn.MultiheadAttention(64,h)))
# 순서
m=nn.MultiheadAttention(32,4,batch_first=True).eval(); x=torch.randn(1,12,32); p=torch.randperm(12)
a=m(x,x,x)[0]; b=m(x[:,p],x[:,p],x[:,p])[0]; print("위치 없음: 섞은 출력 = 출력의 섞음",torch.allclose(a[:,p],b,atol=1e-6),"평균 차",(a.mean(1)-b.mean(1)).abs().max().item())
def pe(L,d): pos=torch.arange(L)[:,None].float(); k=torch.exp(-math.log(1e4)*torch.arange(0,d,2)/d); P=torch.zeros(L,d); P[:,0::2]=torch.sin(pos*k); P[:,1::2]=torch.cos(pos*k); return P
P=pe(128,32); a=m(x+P[:12],x+P[:12],x+P[:12])[0]; y=x[:,p]+P[:12]; b=m(y,y,y)[0]; print("위치 있음: 평균 차",(a.mean(1)-b.mean(1)).abs().max().item())
print("위치 0",[round(v,3) for v in P[0,:6].tolist()],"위치 1",[round(v,3) for v in P[1,:6].tolist()],"위치 2",[round(v,3) for v in P[2,:6].tolist()]); print("내적 PE(10)·PE(10+k)",[round((P[10]@P[10+k]).item(),2) for k in (0,1,2,5,20,50)],"PE(60)·",[round((P[60]@P[60+k]).item(),2) for k in (0,1,2,5,20,50)],"길이",P.norm(dim=1).unique().tolist()[:3])
# 앞뒤 판별: 1과 2 가운데 무엇이 먼저 나왔나
class Enc(nn.Module):
    def __init__(s,mode,V=20,d=32,L=16):
        super().__init__(); s.e=nn.Embedding(V,d); s.mode=mode; s.register_buffer("P",pe(L,d)); s.lp=nn.Embedding(L,d) if mode=="학습" else None
        s.t=nn.TransformerEncoderLayer(d,4,64,dropout=0.,batch_first=True); s.f=nn.Linear(d,2)
    def forward(s,x):
        h=s.e(x); L=x.shape[1]
        if s.mode=="사인": h=h*32**.5*.2+s.P[:L]
        if s.mode=="학습": h=h+s.lp(torch.arange(L))
        return s.f(s.t(h).mean(1))
def data(n,seed):
    g=torch.Generator().manual_seed(seed); x=torch.randint(3,20,(n,16),generator=g); i=torch.rand(n,16,generator=g).argsort(1)[:,:2]; x[torch.arange(n),i[:,0]]=1; x[torch.arange(n),i[:,1]]=2; return x,(i[:,0]<i[:,1]).long()
x,y=data(3000,1); xt,yt=data(2000,2)
for mode in ("없음","사인","학습"):
    r=[]
    for s in range(8): torch.manual_seed(s); m=Enc(mode); fit(m,x,y,8,3e-3,seed=s); r.append(acc(m,xt,yt))
    print("앞뒤 판별 위치",mode,ms(r),min(r),max(r),flush=True)
print("등록된 이름",[k for k in Enc("사인").state_dict() if "P" in k],"학습 대상에 있나",any("P"==n for n,_ in Enc("사인").named_parameters()))
class Bad(nn.Module):
    def __init__(s): super().__init__(); s.P=pe(4,4); s.f=nn.Linear(4,4)
b=Bad(); print("그냥 속성: state_dict",list(b.state_dict())); print("double() 뒤 dtype: 속성",b.double().P.dtype,"버퍼",Enc("사인").double().P.dtype)
# 정규화
x=torch.randn(4,6,8)*3+2; print("층 정규화 뒤 (표본0 토큰0) 평균·표준편차",F.layer_norm(x,(8,))[0,0].mean().item(),F.layer_norm(x,(8,))[0,0].std(unbiased=False).item())
ln=nn.LayerNorm(8); bn=nn.BatchNorm1d(8)
print("묶음 짝이 바뀌면: 층",(ln(x[:1])-ln(x)[:1]).abs().max().item(),"배치",(bn(x[:2].transpose(1,2))[:1]-bn(x.transpose(1,2))[:1]).abs().max().item())
