"""12.4 추론 입력만 고친 경우 + 12.5 확신한 오답"""
import os,sys; sys.argv=["x",os.environ.get("DL_DATA","../data")]; sys.stdout.reconfigure(encoding="utf-8")
from p12_shift import *; torch.set_num_threads(4)
Xs=apply(SHIFT,Xte,777); Xs_rc=recenter(Xs); Xrc=recenter(Xte); g=torch.Generator().manual_seed(3); noise=torch.rand(2000,1,28,28,generator=g)
A=[];B=[]
for s in range(5):
    m=train(Xtr,Ytr,s); A.append((acc(m,Xte,Yte),acc(m,Xs,Yte),acc(m,Xrc,Yte),acc(m,Xs_rc,Yte)))
    if s<3:
        with torch.no_grad():
            r=[]
            for X,Y in ((Xte,Yte),(Xs,Yte),(1-Xte[:2000],Yte[:2000]),(noise,None)):
                p=F.softmax(m(X),1); q,c=p.max(1); h=q>.9; r.append((h.float().mean().item(),)+(() if Y is None else ((c==Y).float().mean().item(),(h&(c!=Y)).float().mean().item(),(c[h]!=Y[h]).float().mean().item() if h.any() else 0)))
            B.append(r)
    print(s,[round(v,4) for v in A[-1]],flush=True)
for i,n in enumerate(("기준/원래","기준/분포밖","추론만 고침/원래","추론만 고침/분포밖")): v=[a[i] for a in A]; print(n,f"{st.mean(v):.4f} ± {st.stdev(v):.4f}")
d=[a[3]-a[1] for a in A]; h=2.776*st.stdev(d)/math.sqrt(5); print(f"차이 {100*st.mean(d):.1f} [{100*(st.mean(d)-h):.1f},{100*(st.mean(d)+h):.1f}]")
for i,n in enumerate(("시험","치우침","반전","잡음")): print(n,"(>0.9 비율, 정답률, 확신한 오답/전체, 확신한 것 중 오답)",[[round(v,3) for v in b[i]] for b in B],[round(st.mean(b[i][j] for b in B),3) for j in range(len(B[0][i]))])
