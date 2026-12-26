"""4부 스니펫 실행 확인 (jucos env, torch CPU)."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
print("torch", torch.__version__)

# --- 4.3 a: 인덱싱 vs 슬라이싱
a = torch.zeros(4, 3, 28, 28)
print("[idx]", tuple(a[1].shape), tuple(a[1:2].shape), tuple(a[:, 0].shape), tuple(a[:, 0:1].shape))

# --- 4.3 b: no_grad vs eval
torch.manual_seed(0)
m = nn.Sequential(nn.Linear(8, 8), nn.Dropout(0.5))
x = torch.randn(2, 8)
for mode in ("train", "eval"):
    getattr(m, mode)()
    for ng in (False, True):
        with torch.set_grad_enabled(not ng):
            y1, y2 = m(x), m(x)
        print(f"[ng/eval] mode={mode:5s} no_grad={ng!s:5s} 같은출력={torch.equal(y1, y2)!s:5s} 그래프={y1.requires_grad}")

# --- 4.3 c: in-place 가 그래프를 끊는다
w = torch.randn(3, requires_grad=True)
s = torch.sigmoid(w)      # sigmoid 는 출력을 저장해 두었다가 역전파에 쓴다
s.add_(1)                 # 그 출력을 제자리에서 바꾼다
try:
    s.sum().backward(); print("[inplace] 통과")
except RuntimeError as e:
    print("[inplace] RuntimeError:", str(e).split(".")[0])
try:
    w.add_(1); print("[inplace-leaf] 통과")
except RuntimeError as e:
    print("[inplace-leaf] RuntimeError:", str(e).split(".")[0])

# --- 4.3 d: from_numpy 메모리 공유
arr = np.zeros(3, dtype=np.float32)
t_share, t_copy = torch.from_numpy(arr), torch.tensor(arr)
arr[0] = 7
print("[numpy] from_numpy:", t_share.tolist(), " tensor():", t_copy.tolist())

# --- 4.3 e: 소프트맥스는 손실 안에 있다
logits = torch.tensor([[2.0, 0.5, -1.0]]); y = torch.tensor([0])
ce = F.cross_entropy(logits, y).item()
manual = F.nll_loss(F.log_softmax(logits, 1), y).item()
double = F.cross_entropy(F.softmax(logits, 1), y).item()
print(f"[softmax] CE={ce:.4f} log_softmax+nll={manual:.4f} softmax후CE={double:.4f}")

# --- 4.4 기울기 누적
lin = nn.Linear(1, 1, bias=False); nn.init.constant_(lin.weight, 1.0)
xx = torch.tensor([[2.0]])
for k in range(3):
    lin(xx).sum().backward()
    print(f"[grad] backward {k+1}회 후 grad={lin.weight.grad.item()}")
# 한 파라미터가 두 경로에 쓰이면 두 경로의 기울기가 더해진다
p = torch.tensor(3.0, requires_grad=True)
(p * 2 + p ** 2).backward()
print("[grad] 두 경로 d/dp(2p+p^2) at 3 =", p.grad.item())

# --- 4.5 __init__/forward: 등록되는 것과 안 되는 것
class Bad(nn.Module):
    def __init__(s):
        super().__init__()
        s.layers = [nn.Linear(4, 4), nn.Linear(4, 2)]          # 파이썬 리스트
class Good(nn.Module):
    def __init__(s):
        super().__init__()
        s.layers = nn.ModuleList([nn.Linear(4, 4), nn.Linear(4, 2)])
cnt = lambda mod: sum(q.numel() for q in mod.parameters())
print("[register] list:", cnt(Bad()), " ModuleList:", cnt(Good()))
class NoSuper(nn.Module):
    def __init__(s):
        s.fc = nn.Linear(4, 2)
try:
    NoSuper()
except AttributeError as e:
    print("[super] AttributeError:", e)

# --- 4.6 일부만 넘기기
torch.manual_seed(0)
net = nn.Sequential(nn.Linear(4, 4), nn.ReLU(), nn.Linear(4, 2))
body0, head0 = net[0].weight.clone(), net[2].weight.clone()
opt = torch.optim.SGD(net[2].parameters(), lr=0.1)
F.cross_entropy(net(torch.randn(8, 4)), torch.randint(0, 2, (8,))).backward()
opt.step()
print("[partial] body 바뀜:", not torch.equal(body0, net[0].weight), " head 바뀜:", not torch.equal(head0, net[2].weight),
      " body.grad 있음:", net[0].weight.grad is not None)
