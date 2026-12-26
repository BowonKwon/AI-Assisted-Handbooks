from common import *; import torch.nn as nn, torch.nn.functional as F; torch.set_num_threads(1)
s0,s1=int(sys.argv[1]),int(sys.argv[2])
x,y=mnist(); xt,yt=mnist(False); x,y=x[:2000],y[:2000]; xt,yt=xt[:3000],yt[:3000]
class B(nn.Module):
    def __init__(s,c,mode): super().__init__(); s.c1=nn.Conv2d(c,c,3,padding=1,bias=False); s.b1=nn.BatchNorm2d(c); s.c2=nn.Conv2d(c,c,3,padding=1,bias=False); s.b2=nn.BatchNorm2d(c); s.mode=mode
    def forward(s,x):
        h=s.b2(s.c2(F.relu(s.b1(s.c1(x)))))
        if s.mode=="after": return F.relu(h+x)
        if s.mode=="inside": return F.relu(h)+x
        if s.mode=="both": return F.relu(F.relu(h)+x)
        if s.mode=="plain": return F.relu(h)
def net(depth,mode,c=16): return nn.Sequential(nn.Conv2d(1,c,3,stride=4,padding=1,bias=False),nn.BatchNorm2d(c),nn.ReLU(),*[B(c,mode) for _ in range(depth)],nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Linear(c,10))
if __name__=="__main__":
  for depth in (4,16):
    for s in range(s0,s1):
        for mode in ("after","inside","plain"):
            torch.manual_seed(s); m=net(depth,mode); l=fit(m,x,y,4,1e-2,seed=s); print("R",f"블록{depth}/{mode}",s,acc(m,xt,yt),flush=True)
