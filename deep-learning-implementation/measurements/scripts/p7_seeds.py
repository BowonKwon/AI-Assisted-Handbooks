from common import *; import torch.nn as nn; torch.set_num_threads(3)
x,y=mnist(); xt,yt=mnist(False); x,y=x[:3000],y[:3000]; xt,yt=xt[:5000],yt[:5000]
def net(k):
    body=[nn.Conv2d(1,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten()]
    d=32*49
    head={"base":[nn.Linear(d,10)],"lin":[nn.Linear(d,64),nn.Linear(64,10)],"lin_relu":[nn.Linear(d,64),nn.ReLU(),nn.Linear(64,10)]}[k]
    return nn.Sequential(*body,*head)
R={}
for k in ("base","lin","lin_relu"):
    R[k]=[]
    for s in range(15):
        torch.manual_seed(s); m=net(k); fit(m,x,y,4,1e-3,seed=s); R[k].append(acc(m,xt,yt))
    print(k,ms(R[k]),"range",min(R[k]),max(R[k]),"params",sum(p.numel() for p in m.parameters()),flush=True)
for k in ("lin","lin_relu"):
    print(k,"- base",pair(R[k],R["base"]))
    b,a=R["base"],R[k]; n=len(a)
    print("  짝 없이 씨앗 하나씩: 고친 판이 낮게 나올 비율",sum(p<q for p in a for q in b)/n**2)
print("base 끼리 씨앗 하나씩 비교해 0.5%p 이상 벌어질 비율",sum(abs(p-q)>=.005 for i,p in enumerate(R["base"]) for q in R["base"][i+1:])/(15*14/2))
