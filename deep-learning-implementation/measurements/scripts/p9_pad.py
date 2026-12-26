from law import *; import torch.nn as nn,torch.nn.functional as F
from torch.nn.utils.rnn import pack_padded_sequence,pad_packed_sequence,pad_sequence
torch.set_num_threads(1); s0,s1=int(sys.argv[1]),int(sys.argv[2])
D=articles(); tr,te=split(D); t=tok(); MAX=128
E=lambda ds:([torch.tensor(t(x,add_special_tokens=False,truncation=True,max_length=MAX)["input_ids"]) for x,_ in ds],torch.tensor([y for _,y in ds]))
A,Y=E(tr); B,Z=E(te); V=t.vocab_size
if s0==0: L=torch.tensor([len(a) for a in A]); print("길이 중앙값",L.median().item(),"평균",L.float().mean().item(),"128로 잘린 비율",(L==MAX).float().mean().item())
class M(nn.Module):
    def __init__(s,mode,cell): super().__init__(); s.e=nn.Embedding(V,64,padding_idx=0); s.r=getattr(nn,cell)(64,64,batch_first=True); s.f=nn.Linear(64,6); s.mode=mode
    def forward(s,x,n):
        if s.mode=="고정128": x=F.pad(x,(0,MAX-x.shape[1]))
        e=s.e(x)
        if s.mode=="길이넘김": _,h=s.r(pack_padded_sequence(e,n,batch_first=True,enforce_sorted=False))
        else: _,h=s.r(e)
        return s.f((h[0] if isinstance(h,tuple) else h)[-1])
def bat(L,j): q=[L[i] for i in j]; return pad_sequence(q,batch_first=True),torch.tensor([len(a) for a in q])
for s in range(s0,s1):
    for cell in ("GRU",):
        for mode in ("길이넘김","묶음최대","고정128"):
            torch.manual_seed(s); m=M(mode,cell); o=torch.optim.Adam(m.parameters(),lr=3e-3); g=torch.Generator().manual_seed(s); t0=time.time()
            for _ in range(5):
                p=torch.randperm(len(A),generator=g).tolist()
                for i in range(0,len(p),32): j=p[i:i+32]; o.zero_grad(); F.cross_entropy(m(*bat(A,j)),Y[j]).backward(); o.step()
            with torch.no_grad(): P=torch.cat([m(*bat(B,range(i,min(i+64,len(B))))).argmax(1) for i in range(0,len(B),64)])
            print("R",f"{cell}/{mode}",s,(P==Z).float().mean().item(),round(time.time()-t0,1),flush=True)
