import math, statistics as st, torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from p4_loop import make_data, MLP
def run(seed, extra, opt_name, lr, epochs):
    xtr, ytr, xte, yte = make_data(seed); torch.manual_seed(seed)
    loader = DataLoader(TensorDataset(xtr, ytr), batch_size=64, shuffle=True)
    model = MLP(20, 64, 10, extra)
    opt = (torch.optim.SGD if opt_name=="sgd" else torch.optim.Adam)(model.parameters(), lr=lr)
    for _ in range(epochs):
        for xb, yb in loader:
            opt.zero_grad(); loss = F.cross_entropy(model(xb), yb); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad():
        out = model(xte); acc = (out.argmax(1)==yte).float().mean().item()
        loss = F.cross_entropy(out, yte).item()
        prob = (out if extra else F.softmax(out,1)).max(1).values.mean().item()
    return acc, loss, prob
for opt_name, lr, ep in [("sgd", 0.1, 10), ("sgd", 0.01, 10)]:
    A=[run(s,False,opt_name,lr,ep) for s in range(15)]; B=[run(s,True,opt_name,lr,ep) for s in range(15)]
    d=[a[0]-b[0] for a,b in zip(A,B)]; m,sd=st.mean(d),st.stdev(d); h=2.145*sd/math.sqrt(15)
    print(f"{opt_name} lr={lr} ep={ep}: 정상 acc {st.mean(a[0] for a in A):.4f} 이중 acc {st.mean(b[0] for b in B):.4f} 차 {100*m:.2f}%p CI[{100*(m-h):.2f},{100*(m+h):.2f}] 승 {sum(x>0 for x in d)}/15 | 시험손실 정상 {st.mean(a[1] for a in A):.3f} 이중 {st.mean(b[1] for b in B):.3f} | 최대확률 정상 {st.mean(a[2] for a in A):.3f} 이중 {st.mean(b[2] for b in B):.3f}")
print("이중 손실 하한 log(1+9/e) =", round(math.log(1+9/math.e),4))
