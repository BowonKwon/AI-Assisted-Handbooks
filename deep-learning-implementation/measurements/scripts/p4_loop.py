"""4.2 최소 한 바퀴 + 4.3 [실측] 소프트맥스를 한 번 더 걸면."""
import sys, math, statistics as st
import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader

def make_data(seed, n=3000, d=20, k=10):
    g = torch.Generator().manual_seed(1000 + seed)
    centers = torch.randn(k, d, generator=g) * 1.5
    y = torch.randint(0, k, (n,), generator=g)
    x = centers[y] + torch.randn(n, d, generator=g) * 2.0
    return x[:2400], y[:2400], x[2400:], y[2400:]

class MLP(nn.Module):
    def __init__(self, d_in, d_hidden, n_class, extra_softmax=False):
        super().__init__()                       # 4.5: 상위 클래스를 먼저 깨운다
        self.fc1 = nn.Linear(d_in, d_hidden)     # 층을 등록한다
        self.fc2 = nn.Linear(d_hidden, n_class)
        self.extra_softmax = extra_softmax
    def forward(self, x):                        # 통과하는 순서를 적는다
        z = self.fc2(F.relu(self.fc1(x)))
        return F.softmax(z, dim=1) if self.extra_softmax else z   # 4.3: 틀린 판은 여기서 한 번 더

def run(seed, extra_softmax, epochs=10, lr=1e-2):
    xtr, ytr, xte, yte = make_data(seed)
    torch.manual_seed(seed)
    loader = DataLoader(TensorDataset(xtr, ytr), batch_size=64, shuffle=True)   # ① 데이터
    model = MLP(20, 64, 10, extra_softmax)                                        # ② 모델
    loss_fn = nn.CrossEntropyLoss()                                               # ③ 손실
    opt = torch.optim.Adam(model.parameters(), lr=lr)                             # ④ 옵티마이저
    for _ in range(epochs):                                                       # ⑤ 반복
        model.train()
        for xb, yb in loader:
            opt.zero_grad()              # 4.4: 지난 기울기를 지운다
            loss = loss_fn(model(xb), yb)
            loss.backward()
            opt.step()
    model.eval()
    with torch.no_grad():
        acc = (model(xte).argmax(1) == yte).float().mean().item()
    return acc

if __name__ == "__main__":
    seeds = range(15)
    a = [run(s, False) for s in seeds]
    b = [run(s, True) for s in seeds]
    diff = [x - y for x, y in zip(a, b)]
    m, sd = st.mean(diff), st.stdev(diff)
    half = 2.145 * sd / math.sqrt(len(diff))     # t(0.975, 14)
    print("정상  평균 정확도 %.4f (sd %.4f)" % (st.mean(a), st.stdev(a)))
    print("이중  평균 정확도 %.4f (sd %.4f)" % (st.mean(b), st.stdev(b)))
    print("차이(정상-이중) %.2f%%p  95%% CI [%.2f, %.2f]  정상 승 %d/15" %
          (100*m, 100*(m-half), 100*(m+half), sum(d > 0 for d in diff)))
