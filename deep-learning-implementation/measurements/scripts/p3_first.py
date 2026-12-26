"""3.9 첫 손실의 범위. 4.2의 데이터 · 모델 · 묶음(64)에서 갱신하기 전 첫 묶음의 손실."""
import math, torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader

def make_data(seed, n=3000, d=20, k=10):
    g = torch.Generator().manual_seed(1000 + seed)
    centers = torch.randn(k, d, generator=g) * 1.5
    y = torch.randint(0, k, (n,), generator=g)
    return (centers[y] + torch.randn(n, d, generator=g) * 2.0)[:2400], y[:2400]

class MLP(nn.Module):
    def __init__(self, d_in, d_hidden, n_class):
        super().__init__()
        self.fc1 = nn.Linear(d_in, d_hidden); self.fc2 = nn.Linear(d_hidden, n_class)
    def forward(self, x):
        return self.fc2(F.relu(self.fc1(x)))

r = []
for seed in range(15):
    x, y = make_data(seed); torch.manual_seed(seed)
    loader = DataLoader(TensorDataset(x, y), batch_size=64, shuffle=True); model = MLP(20, 64, 10)
    xb, yb = next(iter(loader)); out = model(xb); r.append(nn.CrossEntropyLoss()(out, yb).item())
print("log 10 = %.3f" % math.log(10), "| 출력 모양", tuple(out.shape))
print("첫 손실 최소 %.2f 평균 %.2f 최대 %.2f" % (min(r), sum(r) / len(r), max(r)))
