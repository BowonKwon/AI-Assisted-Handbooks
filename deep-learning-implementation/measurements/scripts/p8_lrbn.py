from common import *; import torch.nn as nn; torch.set_num_threads(1)
s0,s1=int(sys.argv[1]),int(sys.argv[2])
x,y=mnist(); xt,yt=mnist(False); x,y=x[:2000],y[:2000]; xt,yt=xt[:3000],yt[:3000]
def small(): return nn.Sequential(nn.Conv2d(1,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten(),nn.Linear(32*49,10))
def big():
    L=[];c=1
    for w,k in ((16,2),(32,2),(64,3),(64,3)):
        for _ in range(k): L+=[nn.Conv2d(c,w,3,padding=1),nn.BatchNorm2d(w),nn.ReLU()]; c=w
        if w!=64 or len(L)<23: L.append(nn.MaxPool2d(2))
    return nn.Sequential(*L,nn.AdaptiveAvgPool2d(3),nn.Flatten(),nn.Linear(64*9,128),nn.ReLU(),nn.Linear(128,10))
if s0==0: print("파라미터",[sum(p.numel() for p in m().parameters()) for m in (small,big)],"층",[sum(isinstance(q,(nn.Conv2d,nn.Linear)) for q in m().modules()) for m in (small,big)])
for s in range(s0,s1):
    for lr in (1e-3,1e-2,1e-1,1.):
        for nm,f in (("큰정규화",big),):
            torch.manual_seed(s); m=f(); l=fit(m,x,y,4,lr,opt="sgd",seed=s); print("R",f"{nm}/lr{lr}",s,acc(m,xt,yt),"손실",round(l,3),flush=True)
