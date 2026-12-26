from common import *; import torch.nn as nn; from torchvision.models import resnet18
torch.manual_seed(0); m=resnet18().eval(); x=torch.randn(1,3,224,224)
print([n for n,_ in m.named_children()])
try: nn.Sequential(*m.children())(x)
except Exception as e: print(type(e).__name__,e)
k=list(m.children()); s=nn.Sequential(*k[:-1],nn.Flatten(),k[-1]).eval(); print("펼치기 끼움",torch.equal(s(x),m(x)),list(s.state_dict())[:3],list(m.state_dict())[:3])
class R2(type(m)):
    def __init__(s,*a,**k): super().__init__(*a,**k); s.extra=nn.Linear(1000,10)
    def forward(s,x): return s.extra(super().forward(x))
from torchvision.models.resnet import BasicBlock
r=R2(BasicBlock,[2,2,2,2]); print(r.load_state_dict(m.state_dict(),strict=False))
try: R2(BasicBlock,[2,2,2,2]).load_state_dict(m.state_dict())
except Exception as e: print(str(e)[:200])
L=[nn.Linear(2,2)]*3; print("같은 층 세 번",len(nn.ModuleList(L).state_dict()),sum(p.numel() for p in nn.ModuleList(L).parameters()))
import collections; o=nn.Sequential(collections.OrderedDict(conv=nn.Conv2d(1,2,3),act=nn.ReLU())); print(list(o.state_dict()),o.conv)
