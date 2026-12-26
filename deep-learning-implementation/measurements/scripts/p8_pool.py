from common import *; import torch.nn as nn; torch.set_num_threads(1)
x,y=mnist(); xt,yt=mnist(False); x,y=x[:3000],y[:3000]; xt,yt=xt[:5000],yt[:5000]
import sys; a,b=int(sys.argv[1]),int(sys.argv[2])
def net(P,act): return nn.Sequential(nn.Conv2d(1,6,5,padding=2),act(),P(2),nn.Conv2d(6,16,5),act(),P(2),nn.Flatten(),nn.Linear(400,120),act(),nn.Linear(120,84),act(),nn.Linear(84,10))
for s in range(a,b):
    for k,P in (("avg",nn.AvgPool2d),("max",nn.MaxPool2d)):
        for an,A in (("relu",nn.ReLU),("tanh",nn.Tanh)):
            torch.manual_seed(s); m=net(P,A); fit(m,x,y,4,1e-3,seed=s); print("R",f"{k}/{an}",s,acc(m,xt,yt),flush=True)
