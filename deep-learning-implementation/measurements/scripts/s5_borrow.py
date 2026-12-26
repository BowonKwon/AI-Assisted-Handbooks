"""5.5 마지막 표: n장으로 구한 평균·표준편차와 ImageNet 값 가운데 어느 쪽이 전체 값에 가까운가(400회).
   오차 = 채널별 |평균차| 3개와 |표준편차차| 3개의 평균. 사용: python s5_borrow.py <데이터 폴더> <CIFAR 폴더>"""
import sys,torch; from torchvision import datasets as DS,transforms as T
sys.stdout.reconfigure(encoding="utf-8"); R,C=sys.argv[1:3]
B=torch.tensor([.485,.456,.406,.229,.224,.225],dtype=torch.float64)
def mom(x): x=x.double()/255; return torch.stack([x.mean((1,2)),(x**2).mean((1,2))],1)   # 장마다 (2,3)
def stat(m): a,b=m.mean(-3).unbind(-2); return torch.cat([a,(b-a**2).sqrt()],-1)
d=DS.ImageFolder(R+"/shapes/train"); shp=torch.stack([T.functional.pil_to_tensor(T.functional.resize(d[i][0].convert("RGB"),(32,32))).permute(1,2,0) for i in range(len(d))])
D={"도형":shp,"MNIST":DS.MNIST(R,True).data[...,None],"CIFAR-10":torch.tensor(DS.CIFAR10(C,True).data)}
for k,x in D.items():
    m=torch.cat([mom(c) for c in x.split(5000)]); m=m.expand(-1,2,3); t=stat(m); br=(B-t).abs().mean().item(); r=[]
    for n in (10,30,100,300):
        g=torch.Generator().manual_seed(n); e=torch.stack([(stat(m[torch.randperm(len(m),generator=g)[:n]])-t).abs().mean() for _ in range(400)])
        r.append(f"{n}장 {(e<br).double().mean()*100:.1f}% (중앙값 {e.median():.4f})")
    print(k,len(m),f"빌린 값의 오차 {br:.3f}"," | ".join(r),flush=True)
