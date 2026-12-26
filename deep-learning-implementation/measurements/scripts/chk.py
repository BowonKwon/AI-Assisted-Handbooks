"""작은 실행 모음"""
import torch,torch.nn as nn,torch.nn.functional as F,sys
sys.stdout.reconfigure(encoding="utf-8")
def tr(n,f):
    try:r=f()
    except Exception as e:r=type(e).__name__+": "+str(e)[:110]
    print(n,"→",r)
from torch.nn.utils.rnn import pack_sequence,pad_sequence,pack_padded_sequence
tr("A03 pack_sequence",lambda:nn.GRU(2,3)(pack_sequence([torch.randn(3,2),torch.randn(1,2)],enforce_sorted=True))[1].shape)
tr("K04b 3D conv",lambda:nn.Conv2d(3,6,3)(torch.zeros(3,28,28)).shape)
def k():
    p=torch.ones(3,requires_grad=True);(p*2).add_(1).sum().backward();return p.grad
tr("K04c",k)
tr("K04d",lambda:np.zeros(3))
tr("K07b ±0",lambda:(torch.equal(torch.tensor([0.]),torch.tensor([-0.])),torch.equal(torch.tensor([1]),torch.tensor([1.]))))
from torchvision import models
m=models.resnet18(weights=None).eval()
tr("A21 8장",lambda:nn.Sequential(*m.children())(torch.randn(8,3,224,224))); tr("A21 1장",lambda:nn.Sequential(*m.children())(torch.randn(1,3,224,224)))
tr("8.9 train 1장 8px",lambda:m.train()(torch.randn(1,3,8,8)).shape); tr("8.9 train 4장 8px",lambda:m.train()(torch.randn(4,3,8,8)).shape); tr("8.9 eval",lambda:m.eval()(torch.randn(1,3,8,8)).shape)
tr("A32",lambda:nn.Embedding(35000,4)(torch.tensor([39045])))
tr("A35 빈 문장",lambda:pack_padded_sequence(pad_sequence([torch.zeros(3,2),torch.zeros(0,2)],batch_first=True),torch.tensor([3,0]),batch_first=True,enforce_sorted=False))
tr("A35 전부 가림",lambda:torch.zeros(1,3).masked_fill(torch.ones(1,3,dtype=bool),float("-inf")).softmax(-1))
def s():
    t=torch.zeros(4,3);t[:,0::2]=1;t[:,1::2]=torch.zeros(4,2);return t
tr("K09d dim3",s)
def cyc():
    p=nn.Parameter(torch.ones(1));o=torch.optim.SGD([p],lr=.001);c=torch.optim.lr_scheduler.CyclicLR(o,.001,.01,step_size_up=2);r=[]
    for _ in range(5):r.append(round(o.param_groups[0]["lr"],4));o.step();c.step()
    return r
tr("A64",cyc)
def sg():
    p=nn.Parameter(torch.ones(1));o=torch.optim.SGD([{"params":[p],"lr":0.}],momentum=.9);p.grad=torch.ones(1);o.step();return list(o.state[p])
tr("A43",sg)
tr("A37 LSTM",lambda:"tanh(c_t)" in nn.LSTM.__doc__ or [l for l in nn.LSTM.__doc__.splitlines() if "h_t" in l][:3])
