"""11.5 글 단위 검정의 임계값을 자유도에 맞춰 다시"""
import numpy as np,sys; T={19:2.093,49:2.010,99:1.984,299:1.968}
sys.stdout.reconfigure(encoding="utf-8"); g=np.random.default_rng(0)
def run(I,J,mu,n=20000):
    l=g.normal(mu,1,(n,I)); p=1/(1+np.exp(-l)); k=g.binomial(J,p)/J; sd=k.std(1,ddof=1); t=(k.mean(1)-.5)/np.where(sd>0,sd,1e-9)*np.sqrt(I); z=(k.mean(1)-.5)/np.sqrt(.25/(I*J))
    return (abs(z)>1.96).mean(),(abs(t)>1.984).mean(),(abs(t)>T[I-1]).mean()
for I,J in ((100,1),(300,1),(100,3),(50,6),(20,15),(20,5),(100,5)): print(I,J,"귀무(판정z, 고정1.984, 자유도 맞춤)",[round(v,3) for v in run(I,J,0)],"대립",[round(v,3) for v in run(I,J,.4)])
