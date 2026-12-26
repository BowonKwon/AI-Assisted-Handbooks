from p10_data import *; torch.set_num_threads(2); name=sys.argv[1]
print("전처리",W.transforms())
x,y,xt,yt=load(name); print(name,tuple(x.shape),tuple(xt.shape),"원값 평균",[round(v,3) for v in x.mean((0,2,3)).tolist()],"표준편차",[round(v,3) for v in x.std((0,2,3)).tolist()])
n=norm(x); print("정규화 뒤 채널 평균",[round(v,3) for v in n.mean((0,2,3)).tolist()],"표준편차",[round(v,3) for v in n.std((0,2,3)).tolist()])
m=models.resnet18(weights=W).eval(); torch.manual_seed(0); r=models.resnet18().eval()
# 층별 분포 거리: 배치 정규화에 저장된 ImageNet 평균·분산과 견준다
D={}
def hook(nm,bn):
    def f(mod,i): h=i[0]; D.setdefault(nm,[]).append((h.mean((0,2,3)),h.pow(2).mean((0,2,3)),len(h)))
    return bn.register_forward_pre_hook(f)
B={"bn1":m.bn1,"layer1":m.layer1[1].bn2,"layer2":m.layer2[1].bn2,"layer3":m.layer3[1].bn2,"layer4":m.layer4[1].bn2}
hs=[hook(k,v) for k,v in B.items()]
with torch.no_grad():
    for i in range(0,min(len(n),400),50): m(n[i:i+50])
[h.remove() for h in hs]; o=[]
for k,bn in B.items():
    N=sum(c for *_,c in D[k]); mu=sum(a*c for a,_,c in D[k])/N; v=(sum(b*c for _,b,c in D[k])/N-mu**2).clamp(min=1e-12); s0,s1=bn.running_var.sqrt(),v.sqrt()
    o.append(f"{k} {(((mu-bn.running_mean)**2+(s0-s1)**2)/bn.running_var).mean().item():.3f}")
print("DIST",name,o)
A,Bt=feats(m,n),feats(m,norm(xt)); print("PROBE",name,"사전학습",ms([probe(A,y,Bt,yt,s) for s in range(5)]),"무작위 초기값",ms([probe(feats(r,n),y,feats(r,norm(xt)),yt,s) for s in range(1)]))
if name=="hymenoptera":
    for nm,f in (("정규화 안 함(0~1)",lambda q:q),("0~255 그대로",lambda q:q*255),("채널 순서 뒤집음",lambda q:norm(q.flip(1))),("평균 .5 표준편차 .5",lambda q:(q-.5)/.5)):
        a,b=feats(m,f(x)),feats(m,f(xt)); print("학습·평가 모두",nm,ms([probe(a,y,b,yt,s) for s in range(5)]),"| 평가만",ms([probe(A,y,b,yt,s) for s in range(5)]))
    # ImageNet 1000 범주 머리 그대로: ant 310, bee 309
    with torch.no_grad():
        for nm,f in (("맞는 전처리",norm),("정규화 안 함",lambda q:q),("0~255",lambda q:q*255),("채널 뒤집음",lambda q:norm(q.flip(1)))):
            p=torch.cat([m(f(xt[i:i+50])) for i in range(0,len(xt),50)]); print("그대로 쓰기",nm,"1000범주 중 정답",(p.argmax(1)==torch.tensor([310,309])[yt]).float().mean().item(),"둘 중 정답",((p[:,309]>p[:,310]).long()==yt).float().mean().item())
