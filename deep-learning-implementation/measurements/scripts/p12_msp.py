import sys, statistics as st, torch, torch.nn.functional as F
from p12_shift import Xtr, Ytr, Xte, Yte, SHIFT, apply, train
Xs = apply(SHIFT, Xte, 777)
g = torch.Generator().manual_seed(3)
noise = torch.rand(2000, 1, 28, 28, generator=g)
inv = 1 - Xte[:2000]
res = {k: [] for k in ("MNIST 시험", "치우친 손글씨", "균일 잡음", "흑백 반전")}
for seed in range(3):
    m = train(Xtr, Ytr, seed)
    with torch.no_grad():
        for k, X in zip(res, (Xte, Xs, noise, inv)):
            p = F.softmax(m(X), 1).max(1).values
            res[k].append(((p > 0.9).float().mean().item(), p.median().item()))
for k, v in res.items():
    print(f"{k}: 최대확률>0.9 비율 {st.mean(a for a,_ in v):.3f} (씨앗별 {[round(a,3) for a,_ in v]}), 중앙값 {st.mean(b for _,b in v):.3f}")
