from common import *; import torch.nn as nn,torch.nn.functional as F,os
from torchvision import models,transforms as T,datasets as DS
from PIL import Image
W=models.ResNet18_Weights.IMAGENET1K_V1; MEAN=torch.tensor([.485,.456,.406])[:,None,None]; STD=torch.tensor([.229,.224,.225])[:,None,None]
def load(name):   # 0~1 텐서, 224x224
    raw=T.Compose([T.Resize(256),T.CenterCrop(224),T.ToTensor()])
    if name=="hymenoptera":
        r="../dl/hy/hymenoptera_data/"; out=[]
        for s in ("train","val"): d=DS.ImageFolder(r+s,raw); out+= [torch.stack([d[i][0] for i in range(len(d))]),torch.tensor(d.targets)]
        return out
    if name=="cifar10":
        a,b=DS.CIFAR10("../dl/cf",True),DS.CIFAR10("../dl/cf",False)
        f=lambda d,n:(F.interpolate(torch.tensor(d.data[:n]).permute(0,3,1,2)/255.,224,mode="bilinear"),torch.tensor(d.targets[:n]))
        return [*f(a,1000),*f(b,1000)]
    if name=="mnist":
        f=lambda t,n:(lambda x,y:(F.interpolate(x[:n]*.3081+.1307,224,mode="bilinear").repeat(1,3,1,1),y[:n]))(*mnist(t))
        return [*f(True,1000),*f(False,1000)]
    if name=="shapes":
        out=[]
        for s in ("train","test"): d=DS.ImageFolder(ROOT+"/shapes/"+s,T.Compose([T.Lambda(lambda i:i.convert("RGB")),raw])); out+=[torch.stack([d[i][0] for i in range(len(d))]),torch.tensor(d.targets)]
        return out
norm=lambda x:(x-MEAN)/STD
@torch.no_grad()
def feats(m,x,bs=50):
    m=nn.Sequential(*list(m.children())[:-1],nn.Flatten()).eval(); return torch.cat([m(x[i:i+bs]) for i in range(0,len(x),bs)])
def probe(a,y,b,z,seed=0,epochs=60,lr=1e-2,wd=1e-3):
    mu,sd=a.mean(0),a.std(0)+1e-6; a,b=(a-mu)/sd,(b-mu)/sd; torch.manual_seed(seed); f=nn.Linear(a.shape[1],int(y.max())+1); fit(f,a,y,epochs,lr,bs=64,seed=seed,wd=wd); return acc(f,b,z)
