import torch, torch.nn as nn, torch.nn.functional as F
from torchvision import models
W=models.ResNet18_Weights.IMAGENET1K_V1
print(W.transforms())
m=models.resnet18(weights=W); x=torch.randn(2,3,224,224)
m.fc=nn.Linear(m.fc.in_features,2); print(m(x).shape, m.fc.in_features)
a=m.eval()(x); m.extra=nn.Linear(2,2); b=m(x); print("없던 층을 붙여도 출력 같음",torch.equal(a,b), "파라미터에는 들어감", any(n.startswith("extra") for n,_ in m.named_parameters()))
m.train(); m(x).sum().backward(); print("extra grad",m.extra.weight.grad); del m.extra
print(m.layer1[0].conv1, [n for n,_ in m.named_children()])
bn=[p for k in m.modules() if isinstance(k,nn.BatchNorm2d) for p in k.parameters(recurse=False)]
by=[p for n,p in m.named_parameters() if "bn" in n]
print("BN 모듈단위",len(bn),"이름 bn",len(by),[n for n,p in m.named_parameters() if any(p is q for q in bn) and "bn" not in n][:4], sum(p.numel() for p in bn))
head=list(m.fc.parameters()); back=[p for n,p in m.named_parameters() if not n.startswith("fc.")]
print(sum(p.numel() for p in head),sum(p.numel() for p in back))
# lr 0 == 고정?
def step(mode):
    torch.manual_seed(0); k=models.resnet18(weights=W); k.fc=nn.Linear(512,2); k.train()
    h=list(k.fc.parameters()); bk=[p for n,p in k.named_parameters() if not n.startswith("fc.")]
    if mode=="frozen":
        for p in bk: p.requires_grad_(False)
        o=torch.optim.SGD(h,lr=1e-2)
    else: o=torch.optim.SGD([dict(params=h,lr=1e-2),dict(params=bk,lr=0.0)])
    w0=k.conv1.weight.clone(); r0=k.bn1.running_mean.clone(); torch.manual_seed(1); X=torch.randn(8,3,224,224); Y=torch.tensor([0,1]*4)
    import time; t=time.time()
    for _ in range(3): o.zero_grad(); F.cross_entropy(k(X),Y).backward(); o.step()
    print(mode,"conv1 그대로",torch.equal(w0,k.conv1.weight),"bn1 이동평균 그대로",torch.equal(r0,k.bn1.running_mean),"초",round(time.time()-t,2)); return k
A,B=step("frozen"),step("lr0"); print("머리 같음",torch.allclose(A.fc.weight,B.fc.weight,atol=1e-7))
try: models.resnet18(weights=W,num_classes=2)
except Exception as e: print(type(e).__name__,e)
k=models.resnet18(weights=W); k.fc=nn.Identity(); print("Identity",k(x).shape)
