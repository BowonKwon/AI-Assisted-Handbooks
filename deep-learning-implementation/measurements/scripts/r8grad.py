from common import *; import torch.nn as nn, torch.nn.functional as F
sys.argv=["x","0","1"]; torch.set_num_threads(2)
class B(nn.Module):
    def __init__(s,c,skip,bn):
        super().__init__(); s.c1=nn.Conv2d(c,c,3,padding=1); s.c2=nn.Conv2d(c,c,3,padding=1); s.b1=nn.BatchNorm2d(c) if bn else nn.Identity(); s.b2=nn.BatchNorm2d(c) if bn else nn.Identity(); s.skip=skip
    def forward(s,x): h=s.b2(s.c2(F.relu(s.b1(s.c1(x))))); return F.relu(h+x) if s.skip else F.relu(h)
x,y=mnist(); x,y=x[:64,:,::2,::2],y[:64]
for bn in (False,True):
    for skip in (False,True):
        row=[]
        for d in (2,8,32):
            r=[]
            for s in range(5):
                torch.manual_seed(s); m=nn.Sequential(nn.Conv2d(1,16,3,padding=1),*[B(16,skip,bn) for _ in range(d)],nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Linear(16,10))
                F.cross_entropy(m(x),y).backward(); ga=m[1].c1.weight.grad; gd=m[d].c1.weight.grad; r.append((ga.double().norm()/gd.double().norm()).item()); nz=(ga!=0).sum().item(); g=ga.abs().max().item()
            row.append(f"블록{d}: 첫/끝 중앙값 {st.median(r):.2e} (0 아닌 원소 {nz}/{ga.numel()}, 원소 최대 {g:.1e})")
        print("배치정규화" if bn else "정규화 없음","지름길" if skip else "일자",row)
