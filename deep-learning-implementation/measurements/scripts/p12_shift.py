"""12.4 [실측] 분포 밖 입력에 대한 세 처방 비교 (MNIST, CPU)."""
import sys, math, statistics as st, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
import torchvision.transforms as T
from torchvision.datasets import MNIST
from torch.utils.data import TensorDataset, DataLoader

ROOT = sys.argv[1]
tr = MNIST(ROOT, train=True, download=False); te = MNIST(ROOT, train=False, download=False)
Xtr = tr.data[:20000].float().div(255).unsqueeze(1); Ytr = tr.targets[:20000]
Xte = te.data.float().div(255).unsqueeze(1); Yte = te.targets

SHIFT = T.RandomAffine(degrees=0, translate=(0.2, 0.2), scale=(0.5, 0.8))     # 「내 손글씨」 흉내: 작고 치우침
AUG = T.RandomAffine(degrees=0, translate=(0.15, 0.15), scale=(0.6, 1.1))     # 학습 때 늘리기(범위를 일부러 다르게)

def apply(tf, X, seed):
    torch.manual_seed(seed)
    return torch.stack([tf(x) for x in X])

def recenter(X, thr=0.1):
    """MNIST 배포 페이지가 밝힌 전처리 흉내: 20×20 상자에 맞춰 줄이고 무게중심을 28×28 가운데로."""
    out = torch.zeros_like(X)
    for i, x in enumerate(X[:, 0]):
        ys, xs = torch.nonzero(x > thr, as_tuple=True)
        if len(ys) == 0:
            continue
        crop = x[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = crop.shape; s = 20.0 / max(h, w)
        nh, nw = max(1, round(h * s)), max(1, round(w * s))
        crop = F.interpolate(crop[None, None], size=(nh, nw), mode="bilinear", align_corners=False)[0, 0]
        canvas = torch.zeros(28, 28)
        gy, gx = torch.meshgrid(torch.arange(nh), torch.arange(nw), indexing="ij")
        m = crop.sum()
        cy, cx = (gy * crop).sum() / m, (gx * crop).sum() / m
        oy, ox = int(round(14 - cy.item())), int(round(14 - cx.item()))
        oy, ox = min(max(oy, 0), 28 - nh), min(max(ox, 0), 28 - nw)
        canvas[oy:oy + nh, ox:ox + nw] = crop
        out[i, 0] = canvas
    return out

class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1 = nn.Conv2d(1, 16, 3, padding=1); self.c2 = nn.Conv2d(16, 32, 3, padding=1)
        self.fc = nn.Linear(32 * 7 * 7, 10)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2)
        x = F.max_pool2d(F.relu(self.c2(x)), 2)
        return self.fc(x.flatten(1))

def train(X, Y, seed, augment=False, epochs=3):
    torch.manual_seed(seed)
    m = CNN(); opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    for ep in range(epochs):
        Xe = apply(AUG, X, 10_000 * seed + ep) if augment else X
        for xb, yb in DataLoader(TensorDataset(Xe, Y), batch_size=128, shuffle=True):
            opt.zero_grad(); F.cross_entropy(m(xb), yb).backward(); opt.step()
    return m.eval()

@torch.no_grad()
def acc(m, X, Y):
    return (m(X).argmax(1) == Y).float().mean().item()

if __name__ == "__main__":
    torch.set_num_threads(8)
    Xte_s = apply(SHIFT, Xte, 777)                       # 분포 밖 시험셋(고정)
    Xte_s_rc = recenter(Xte_s); Xte_rc = recenter(Xte)
    Xextra = apply(SHIFT, tr.data[20000:21000].float().div(255).unsqueeze(1), 555)   # 목표 분포 1,000장
    Yextra = tr.targets[20000:21000]
    Xtr_rc = recenter(Xtr)
    rows = {k: [] for k in ("기준", "(a) 전처리 맞추기", "(b) 학습 때 늘리기", "(c) 목표 분포 1천 장 섞기")}
    t0 = time.time()
    for seed in range(5):
        base = train(Xtr, Ytr, seed)
        rows["기준"].append((acc(base, Xte, Yte), acc(base, Xte_s, Yte)))
        rc = train(Xtr_rc, Ytr, seed)                    # 학습·추론 모두 같은 재정렬을 거친다
        rows["(a) 전처리 맞추기"].append((acc(rc, Xte_rc, Yte), acc(rc, Xte_s_rc, Yte)))
        aug = train(Xtr, Ytr, seed, augment=True)
        rows["(b) 학습 때 늘리기"].append((acc(aug, Xte, Yte), acc(aug, Xte_s, Yte)))
        mix = train(torch.cat([Xtr, Xextra]), torch.cat([Ytr, Yextra]), seed)
        rows["(c) 목표 분포 1천 장 섞기"].append((acc(mix, Xte, Yte), acc(mix, Xte_s, Yte)))
        print("seed", seed, "done", round(time.time() - t0), "s", flush=True)
    for k, v in rows.items():
        a = [x for x, _ in v]; b = [y for _, y in v]
        print(f"{k}: 원래 시험셋 {st.mean(a):.4f}±{st.stdev(a):.4f} / 분포 밖 시험셋 {st.mean(b):.4f}±{st.stdev(b):.4f}")
    base_b = [y for _, y in rows["기준"]]
    for k in list(rows)[1:]:
        d = [y - z for (_, y), z in zip(rows[k], base_b)]
        h = 2.776 * st.stdev(d) / math.sqrt(5)
        print(f"  {k} − 기준 (분포 밖): {100*st.mean(d):+.1f}%p [{100*(st.mean(d)-h):+.1f}, {100*(st.mean(d)+h):+.1f}]")
