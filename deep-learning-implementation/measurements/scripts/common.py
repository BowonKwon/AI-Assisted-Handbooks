import torch, math, statistics as st, sys, time
sys.stdout.reconfigure(encoding="utf-8")
from torchvision import datasets
import os; ROOT=os.environ.get("DL_DATA","../data")   # MNIST · shapes · statutes 가 든 폴더
def mnist(train=True):
    d=datasets.MNIST(ROOT,train=train,download=False)
    return ((d.data.float()/255-0.1307)/0.3081).unsqueeze(1), d.targets
T975={1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,11:2.201,14:2.145,19:2.093,29:2.045}
def ms(a): return f"{st.mean(a):.4f} ± {st.stdev(a):.4f}" if len(a)>1 else f"{a[0]:.4f}"
def pair(a,b):
    d=[x-y for x,y in zip(a,b)]; m=st.mean(d); se=st.stdev(d)/math.sqrt(len(d)); t=T975[len(d)-1]
    return f"diff {100*m:+.2f}%p [{100*(m-t*se):+.2f}, {100*(m+t*se):+.2f}] wins {sum(x>0 for x in d)}/{len(d)}"
def fit(model,x,y,epochs,lr,bs=64,opt="adam",seed=0,wd=0.0):
    import torch.nn.functional as F
    o=(torch.optim.Adam if opt=="adam" else torch.optim.SGD)(model.parameters(),lr=lr,weight_decay=wd)
    g=torch.Generator().manual_seed(seed)
    model.train()
    for _ in range(epochs):
        p=torch.randperm(len(x),generator=g)
        for i in range(0,len(x)-bs+1,bs):
            j=p[i:i+bs]; o.zero_grad(); l=F.cross_entropy(model(x[j]),y[j]); l.backward(); o.step()
    return l.item()
@torch.no_grad()
def acc(model,x,y,bs=1000):
    model.eval(); return sum((model(x[i:i+bs]).argmax(1)==y[i:i+bs]).sum().item() for i in range(0,len(x),bs))/len(x)
