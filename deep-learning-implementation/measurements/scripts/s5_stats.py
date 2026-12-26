"""5.5 표준화 실험 다시 재기. 도형 3분류(학습 600·시험 150, 48×48 → 32×32 RGB), 합성곱 2층(8·16, 3×3, ReLU, 최대 풀링) + 선형, Adam 0.001, 묶음 32, 8바퀴, 씨앗 15. 같은 씨앗은 초기값과 섞는 순서가 같다."""
import torch,torch.nn as nn,torch.nn.functional as F; from common import *; from torchvision import datasets as DS,transforms as T
torch.set_num_threads(2); f=T.Compose([T.Resize((32,32)),T.ToTensor()])
def ld(p): d=DS.ImageFolder(ROOT+"/shapes/"+p,f); return torch.stack([x for x,_ in d]),torch.tensor([y for _,y in d])
x,y=ld("train"); xt,yt=ld("test"); own=(x.mean((0,2,3)),x.std((0,2,3))); inet=(torch.tensor([.485,.456,.406]),torch.tensor([.229,.224,.225])); print("직접",[v.tolist() for v in own],x.shape,xt.shape)
N={"안함":(torch.zeros(3),torch.ones(3)),"빌림":inet,"직접":own}; R={k:[] for k in N}
for s in range(15):
    for k,(m,d) in N.items():
        n=lambda a:(a-m[:,None,None])/d[:,None,None]; a,b=n(x),n(xt); torch.manual_seed(s)
        net=nn.Sequential(nn.Conv2d(3,8,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Conv2d(8,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten(),nn.Linear(1024,3)); o=torch.optim.Adam(net.parameters(),1e-3); g=torch.Generator().manual_seed(s)
        for _ in range(8):
            for i in torch.randperm(600,generator=g).split(32): o.zero_grad(); F.cross_entropy(net(a[i]),y[i]).backward(); o.step()
        with torch.no_grad(): R[k].append((net(b).argmax(1)==yt).float().mean().item())
for k in R: print(k,ms(R[k]))
print("빌림-안함",pair(R["빌림"],R["안함"])); print("직접-안함",pair(R["직접"],R["안함"])); print("직접-빌림",pair(R["직접"],R["빌림"]))
