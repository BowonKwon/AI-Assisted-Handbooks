from common import *; import torch.nn as nn, torch.nn.functional as F, torchvision, warnings; warnings.filterwarnings("ignore")
n=lambda m:sum(p.numel() for p in m.parameters())
# 8.1 소벨 필터 되찾기
torch.manual_seed(0); x,_=mnist(); x=x[:512]
sob=torch.tensor([[-1.,0,1],[-2,0,2],[-1,0,1]])[None,None]; tgt=F.conv2d(x,sob,padding=1)
c=nn.Conv2d(1,1,3,padding=1,bias=False); print("처음",[[round(v,2) for v in r] for r in c.weight[0,0].tolist()])
o=torch.optim.Adam(c.parameters(),lr=.05)
for i in range(400): o.zero_grad(); l=F.mse_loss(c(x),tgt); l.backward(); o.step()
print("학습 뒤",[[round(v,3) for v in r] for r in c.weight[0,0].tolist()],"손실",l.item(),"최대 차이",(c.weight-sob).abs().max().item())
# 8.2 수용 영역: 가운데 출력 한 칸의 입력 기울기
for name,ks in (("3x3 한 겹",[3]),("3x3 두 겹",[3,3]),("3x3 세 겹",[3,3,3]),("5x5 한 겹",[5]),("7x7 한 겹",[7]),("3x3-풀링-3x3-3x3",[3,"M",3,3])):
    L=[]
    for k in ks:
        if k=="M": L.append(nn.AvgPool2d(2))
        else:
            q=nn.Conv2d(1,1,k,padding=k//2,bias=False); nn.init.constant_(q.weight,1.); L.append(q)
    m=nn.Sequential(*L); z=torch.zeros(1,1,33,33,requires_grad=True); r=m(z); r[0,0,r.shape[2]//2,r.shape[3]//2].backward()
    a=z.grad[0,0]!=0; print(name,"영역",a.any(1).sum().item(),"x",a.any(0).sum().item(),"파라미터",n(m), "채널64(편향 없음)",sum(64*64*k*k for k in ks if k!="M"))
z=torch.zeros(1,1,33,33,requires_grad=True); m=nn.Sequential(*[nn.Conv2d(1,1,3,padding=1,bias=False) for _ in range(3)])
for q in m: nn.init.constant_(q.weight,1.)
m(z)[0,0,16,16].backward(); g=z.grad[0,0,13:20,13:20]; print("세 겹 가운데행",g[3].tolist(),"모서리",g[0,0].item(),"3x3 중심이 차지하는 비중",(g[2:5,2:5].sum()/g.sum()).item())
# 8.4
p=torch.tensor([[[[100.,0],[0,0]]]]); print("평균",F.avg_pool2d(p,2).item(),"최대",F.max_pool2d(p,2).item()); p=torch.tensor([[[[25.,25],[25,25]]]]); print("고른 25: 평균",F.avg_pool2d(p,2).item(),"최대",F.max_pool2d(p,2).item())
# 8.8 병목 셈
C=lambda i,o,k:nn.Conv2d(i,o,k,bias=False)
print("기본 64",n(nn.Sequential(C(64,64,3),C(64,64,3))),"병목 256-64-64-256",[n(C(256,64,1)),n(C(64,64,3)),n(C(64,256,1))],n(nn.Sequential(C(256,64,1),C(64,64,3),C(64,256,1))),"기본 256",n(nn.Sequential(C(256,256,3),C(256,256,3))))
# 파라미터·연산량
def macs(m,s):
    t=[0]
    def h(mod,i,o):
        if isinstance(mod,nn.Conv2d): t[0]+=o.numel()*mod.weight[0].numel()
        elif isinstance(mod,nn.Linear): t[0]+=o.numel()*mod.in_features
    hs=[q.register_forward_hook(h) for q in m.modules()]; m(s); [q.remove() for q in hs]; return t[0]
with torch.device("meta"):
    for k in ("resnet18","resnet34","resnet50","resnet101","resnet152","vgg11","vgg16","vgg19","vgg19_bn"):
        m=getattr(torchvision.models,k)().eval(); w=sum(isinstance(q,(nn.Conv2d,nn.Linear)) for q in m.modules())
        print(f"{k:9s} 파라미터 {n(m):>11,} 곱셈-덧셈 {macs(m,torch.zeros(1,3,224,224))/1e9:.2f}G 가중치 층 {w}")
    print("펼치기 머리 7*7*512→4096",512*49*4096+4096,"VGG16 머리",n(torchvision.models.vgg16().classifier),"평균풀링 머리 512→1000",512*1000+1000)
# 8.8 크기 어긋남
a=torch.randn(1,64,56,56); b=nn.Conv2d(64,128,3,stride=2,padding=1)(a); print(tuple(b.shape))
for d,nm in ((a,"그대로"),(nn.Conv2d(64,64,1,stride=2)(a),"보폭만"),(nn.Conv2d(64,128,1)(a),"채널만"),(nn.Conv2d(64,128,1,stride=2)(a),"둘 다")):
    try: b+d; print(nm,"OK")
    except Exception as e: print(nm,e)
# 조용한 방송(broadcast)
print("1채널 지름길:",tuple((b+nn.Conv2d(64,1,1,stride=2)(a)).shape))
# 8.9 작은 입력
r=torchvision.models.resnet18().eval(); v=torchvision.models.vgg11().eval(); vf=nn.Sequential(v.features,nn.Flatten(),v.classifier)
for s in (224,64,32,16,8):
    z=torch.zeros(1,3,s,s); f=nn.Sequential(*list(r.children())[:-2])(z); 
    out=[]
    for nm,mm in (("ResNet",r),("VGG+적응풀링",v),("VGG 펼치기",vf)):
        try: out.append(f"{nm} {tuple(mm(z).shape)}")
        except Exception as e: out.append(f"{nm} 오류: {str(e)[:90]}")
    print(s,"마지막 특징지도",tuple(f.shape),out)
