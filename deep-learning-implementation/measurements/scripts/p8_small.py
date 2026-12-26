from common import *; import torch.nn as nn; torch.set_num_threads(1)
s0,s1=int(sys.argv[1]),int(sys.argv[2])
yy,xx=torch.meshgrid(torch.arange(64.),torch.arange(64.),indexing="ij")
def data(n,size,seed):   # 원·정사각형·십자, 지름 size, 자리 무작위, 잡음 0.1
    g=torch.Generator().manual_seed(seed); y=torch.randint(0,3,(n,),generator=g); r=size/2
    c=torch.rand(n,2,generator=g)*(64-size-2)+r+1; X=torch.empty(n,1,64,64)
    for i in range(n):
        dy,dx=(yy-c[i,0]),(xx-c[i,1])
        if y[i]==0: m=dy**2+dx**2<=r*r
        elif y[i]==1: m=(dy.abs()<=r*.886)&(dx.abs()<=r*.886)   # 원과 넓이를 맞춘다
        else: m=((dy.abs()<=r)&(dx.abs()<=r*.45))|((dx.abs()<=r)&(dy.abs()<=r*.45))
        X[i,0]=m.float()
    return X+.1*torch.randn(X.shape,generator=g),y
def net(k,st):
    return nn.Sequential(nn.Conv2d(1,16,k,stride=st,padding=k//2),nn.BatchNorm2d(16),nn.ReLU(),nn.Conv2d(16,32,3,stride=2,padding=1),nn.BatchNorm2d(32),nn.ReLU(),nn.Conv2d(32,32,3,stride=2,padding=1),nn.BatchNorm2d(32),nn.ReLU(),nn.AdaptiveMaxPool2d(1),nn.Flatten(),nn.Linear(32,3))
for size in (8,32):
    x,y=data(900,size,1); xt,yt=data(900,size,2)
    for s in range(s0,s1):
        for nm,(k,st) in {"3x3 보폭1":(3,1),"7x7 보폭2":(7,2),"7x7 보폭4":(7,4),"3x3 보폭4":(3,4)}.items():
            torch.manual_seed(s); m=net(k,st); fit(m,x,y,8,3e-3,seed=s); print("R",f"{size}px/{nm}".replace(" ","_"),s,acc(m,xt,yt),flush=True)
