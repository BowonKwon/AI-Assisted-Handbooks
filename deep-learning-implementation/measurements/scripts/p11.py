from common import *; import torch.nn as nn,torch.nn.functional as F,random; torch.set_num_threads(2)
# 답이 여럿인 문제: 같은 입력에 정답이 -1 또는 +1 (반반)
torch.manual_seed(0); x=torch.rand(4000,1); y=torch.sign(torch.randn(4000,1))*(1+.5*x)+.05*torch.randn(4000,1)
mk=lambda i,o,h=64:nn.Sequential(nn.Linear(i,h),nn.ReLU(),nn.Linear(h,h),nn.ReLU(),nn.Linear(h,o))
m=mk(1,1); o=torch.optim.Adam(m.parameters(),lr=3e-3)
for _ in range(600): o.zero_grad(); F.mse_loss(m(x),y).backward(); o.step()
p=m(x).detach(); print("회귀 예측 범위",p.min().item(),p.max().item(),"정답 |y| 최소",y.abs().min().item(),"예측에서 가장 가까운 정답까지 평균",(p.abs()-(1+.5*x)).abs().mean().item())
g=mk(1,6); o=torch.optim.Adam(g.parameters(),lr=3e-3)
def par(q): w,mu,s=g(q).chunk(3,1); return w.log_softmax(1),mu,s.clamp(-5,2)
for _ in range(1500): o.zero_grad(); w,mu,s=par(x); (-torch.logsumexp(w-s-.5*((y-mu)/s.exp())**2,1)).mean().backward(); o.step()
with torch.no_grad(): w,mu,s=par(x); k=torch.multinomial(w.exp(),1); z=mu.gather(1,k)+s.gather(1,k).exp()*torch.randn_like(mu[:,:1])
print("혼합 분포에서 뽑음: + 쪽 비율",(z>0).float().mean().item(),"정답 곡선까지 거리 평균",(z.abs()-(1+.5*x)).abs().mean().item(),"정답 쪽 잡음",(y.abs()-(1+.5*x)).abs().mean().item())
# 범주 밖 입력
a,b=mnist(); at,bt=mnist(False); torch.manual_seed(0); c=nn.Sequential(nn.Flatten(),mk(784,10,128)); fit(c,a[:20000],b[:20000],3,1e-3)
from torchvision import datasets as DS,transforms as T; sh=DS.ImageFolder(ROOT+"/shapes/test",T.Compose([T.Grayscale(),T.Resize((28,28)),T.ToTensor(),T.Normalize(.1307,.3081)])); S=torch.stack([q for q,_ in sh])
with torch.no_grad():
    for nm,q in (("숫자",at),("도형",S),("도형 반전",(1-(S*.3081+.1307)-.1307)/.3081)): r=c(q).softmax(1).max(1).values; print(nm,"가장 큰 확률 중앙값",r.median().item(),"0.9 이상 비율",(r>.9).float().mean().item(),"원값 평균",(q*.3081+.1307).mean().item())
print("숫자 정확도",acc(c,at,bt))
# 짝 선호 검정력
random.seed(0)
from math import comb
def power(n,p,al=.05):
    pmf=[comb(n,k)*.5**n for k in range(n+1)]; c=n+1; t=0
    while c>0 and 2*(t+pmf[c-1])<=al: c-=1; t+=pmf[c]
    f=lambda k:comb(n,k)*p**k*(1-p)**(n-k); return sum(f(k) for k in range(c,n+1))+sum(f(k) for k in range(0,n-c+1))
for q in (.55,.6,.65,.7): print("참 선호",q,{n:round(power(n,q),2) for n in (20,50,100,200,400,800)})
def sim(n_item,n_rater,sd,mu,R=2000):   # 글마다 선호 기울기가 다르다
    hi=0; naive=0
    t=torch.randn(R,n_item)*sd+mu; pr=torch.sigmoid(t); v=torch.binomial(torch.full_like(pr,n_rater),pr)/n_rater
    d=v-.5; T_=d.mean(1)/(d.std(1)/n_item**.5); hi=(T_.abs()>1.984).float().mean().item(); tot=v.mean(1)-.5; naive=(tot.abs()/(.25/(n_item*n_rater))**.5>1.96).float().mean().item(); return round(hi,3),round(naive,3)
for it,ra in ((100,1),(100,3),(100,10),(20,15),(20,50),(300,1)): print("글",it,"평가자",ra,"차이 없음(글 단위, 판정 단위)",sim(it,ra,1.,0.),"차이 있음",sim(it,ra,1.,.4))
