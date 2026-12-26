from common import *
import torch.nn as nn, torch.nn.functional as F, copy, warnings; warnings.filterwarnings("ignore")
from torchvision.models import resnet18, ResNet18_Weights
from torchvision.ops.misc import FrozenBatchNorm2d
torch.manual_seed(0)
m=resnet18(weights=ResNet18_Weights.DEFAULT).eval()
x=torch.randn(8,3,224,224)
def cmp(name,a,b):
    d=(a-b).abs(); 
    print(f"{name:42s} max|d|={d.max():.2e} rel={(d.max()/b.abs().max()):.1e} equal={torch.equal(a,b)} default={torch.allclose(a,b)} atol1e-5={torch.allclose(a,b,atol=1e-5)} rtol1e-3/atol1e-5={torch.allclose(a,b,rtol=1e-3,atol=1e-5)}")
def block(b,x,relu_in=True,relu_out=True):
    i=x if b.downsample is None else b.downsample(x)
    h=b.bn1(b.conv1(x)); h=b.relu(h) if relu_in else h
    h=b.bn2(b.conv2(h)); h=h+i
    return b.relu(h) if relu_out else h
def unrolled(m,x,skip=None,norelu=False):
    h=m.maxpool(m.relu(m.bn1(m.conv1(x))))
    for li,L in enumerate([m.layer1,m.layer2,m.layer3,m.layer4]):
        for bi,b in enumerate(L): h=block(b,h,relu_in=not(norelu and (li,bi)==(3,1)))
    return m.fc(torch.flatten(m.avgpool(h),1))
with torch.no_grad():
    y=m(x); print("출력 크기 범위",y.abs().max().item(), y.shape)
    for dt in (torch.float32,torch.float64):
        mm=copy.deepcopy(m).to(dt); xx=x.to(dt); y=mm(xx); print("==",dt)
        cmp("같은 모델 두 번",mm(xx),y)
        cmp("손으로 푼 판(같은 연산 순서)",unrolled(mm,xx),y)
        cmp("한 장씩 넣어 이어 붙임",torch.cat([mm(xx[i:i+1]) for i in range(8)]),y)
        t=torch.get_num_threads(); torch.set_num_threads(1); y1=mm(xx); torch.set_num_threads(t); cmp("스레드 1 vs 8",y1,y)
        fz=copy.deepcopy(mm)
        from torch.nn.utils.fusion import fuse_conv_bn_eval
        fz.conv1=fuse_conv_bn_eval(fz.conv1,fz.bn1); fz.bn1=nn.Identity()
        for L in (fz.layer1,fz.layer2,fz.layer3,fz.layer4):
            for b in L:
                b.conv1=fuse_conv_bn_eval(b.conv1,b.bn1); b.bn1=nn.Identity(); b.conv2=fuse_conv_bn_eval(b.conv2,b.bn2); b.bn2=nn.Identity()
                if b.downsample is not None: b.downsample=nn.Sequential(fuse_conv_bn_eval(b.downsample[0],b.downsample[1]))
        cmp("합성곱+배치정규화를 합친 판",fz(xx),y)
        cmp("[버그] 마지막 블록 안쪽 ReLU 빠뜨림",unrolled(mm,xx,norelu=True),y)
        e=copy.deepcopy(mm)
        for q in e.modules():
            if isinstance(q,nn.BatchNorm2d): q.eps=1e-3
        cmp("[버그] 배치정규화 eps 1e-5→1e-3",e(xx),y)
        e6=copy.deepcopy(mm)
        for q in e6.modules():
            if isinstance(q,nn.BatchNorm2d): q.eps=1.1e-5
        cmp("[버그] 배치정규화 eps 1e-5→1.1e-5",e6(xx),y)
        tr=copy.deepcopy(mm).train(); cmp("[버그] eval() 빠뜨림",tr(xx),y)
        # 어텐션
        torch.manual_seed(1); q=torch.randn(4,8,50,64,dtype=dt); k=torch.randn(4,8,50,64,dtype=dt); v=torch.randn(4,8,50,64,dtype=dt)
        man=((q@k.transpose(-1,-2))/math.sqrt(64)).softmax(-1)@v
        cmp("어텐션 손구현 vs 내장",man,F.scaled_dot_product_attention(q,k,v))
        z=torch.randn(4,100,64,dtype=dt)*3
        cmp("[버그] GELU 근사식(tanh) vs 정확식",F.gelu(z,approximate="tanh"),F.gelu(z))
        cmp("[버그] 층 정규화 eps 1e-5 vs 1e-6",F.layer_norm(z,(64,),eps=1e-5),F.layer_norm(z,(64,),eps=1e-6))
# LSTM 셀 반복 vs nn.LSTM
torch.manual_seed(0); L=nn.LSTM(16,32,batch_first=True); c=nn.LSTMCell(16,32)
with torch.no_grad():
    for a,b in (("weight_ih","weight_ih_l0"),("weight_hh","weight_hh_l0"),("bias_ih","bias_ih_l0"),("bias_hh","bias_hh_l0")): getattr(c,a).copy_(getattr(L,b))
    x=torch.randn(4,200,16); o,_=L(x); h=cc=torch.zeros(4,32); outs=[]
    for t in range(200): h,cc=c(x[:,t],(h,cc)); outs.append(h)
    cmp("LSTM 셀 200번 반복 vs nn.LSTM",torch.stack(outs,1),o)
# ModuleList / Sequential
print("== ModuleList/Sequential")
ml=nn.ModuleList([nn.Linear(4,4),nn.ReLU(),nn.Linear(4,2)]); sq=nn.Sequential(nn.Linear(4,4),nn.ReLU(),nn.Linear(4,2))
print(list(ml.state_dict()),list(sq.state_dict()))
sq.load_state_dict(ml.state_dict())
try: ml(torch.randn(1,4))
except Exception as e: print(type(e).__name__,str(e)[:200])
print("params",sum(p.numel() for p in ml.parameters()),sum(p.numel() for p in sq.parameters()))
class Two(nn.Module):
    def forward(s,x,n): return x
try: nn.Sequential(nn.Linear(4,4),Two())(torch.randn(1,4))
except Exception as e: print(type(e).__name__,str(e)[:200])
# VGG 구성표 → 코드
cfg={"A":[64,"M",128,"M",256,256,"M",512,512,"M",512,512,"M"],"B":[64,64,"M",128,128,"M",256,256,"M",512,512,"M",512,512,"M"],"D":[64,64,"M",128,128,"M",256,256,256,"M",512,512,512,"M",512,512,512,"M"],"E":[64,64,"M",128,128,"M",256,256,256,256,"M",512,512,512,512,"M",512,512,512,512,"M"]}
import torchvision
def feats(c,ch=3):
    L=[]
    for v in c:
        if v=="M": L.append(nn.MaxPool2d(2))
        else: L+= [nn.Conv2d(ch,v,3,padding=1),nn.ReLU()]; ch=v
    return nn.Sequential(*L)
with torch.device("meta"):
    for k,tv in (("A","vgg11"),("B","vgg13"),("D","vgg16"),("E","vgg19")):
        f=feats(cfg[k]); h=nn.Sequential(nn.Linear(512*7*7,4096),nn.ReLU(),nn.Linear(4096,4096),nn.ReLU(),nn.Linear(4096,1000))
        n=lambda m:sum(p.numel() for p in m.parameters())
        print(k,tv,"features",n(f),"head",n(h),"total",n(f)+n(h),"torchvision",n(getattr(torchvision.models,tv)()), "첫 선형층",n(h[0]))
    s=torch.zeros(1,3,224,224); 
    for l in feats(cfg["D"]):
        s=l(s)
        if isinstance(l,nn.MaxPool2d): print(tuple(s.shape),end=" ")
