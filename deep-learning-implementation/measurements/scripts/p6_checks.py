"""6부 스니펫 실행 확인 (jucos)."""
import json, math, time, pathlib, statistics as st, sys
import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from p4_loop import make_data, MLP

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
xtr, ytr, xte, yte = make_data(0)
CFG = {"d_in": 20, "d_hidden": 64, "n_class": 10, "lr": 1e-2, "batch_size": 64, "seed": 0}

def one_epoch(model, opt, epoch, cfg):
    g = torch.Generator().manual_seed(cfg["seed"] * 1000 + epoch)     # 바퀴마다 정해진 섞기
    for xb, yb in DataLoader(TensorDataset(xtr, ytr), batch_size=cfg["batch_size"], shuffle=True, generator=g):
        opt.zero_grad(); F.cross_entropy(model(xb), yb).backward(); opt.step()

def build(cfg):
    torch.manual_seed(cfg["seed"])
    m = MLP(cfg["d_in"], cfg["d_hidden"], cfg["n_class"])
    return m, torch.optim.Adam(m.parameters(), lr=cfg["lr"])

def save_ckpt(path, model, opt, epoch, cfg, best):
    path.mkdir(parents=True, exist_ok=True)
    (path / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")   # 사람이 읽는 설정
    torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(),
                "epoch": epoch, "best_acc": best}, path / "checkpoint.pt")

def load_ckpt(path, with_opt=True):
    cfg = json.loads((path / "config.json").read_text(encoding="utf-8"))
    model, opt = build(cfg)                                   # 설정으로 설계도를 다시 세운다
    ck = torch.load(path / "checkpoint.pt", weights_only=True)
    model.load_state_dict(ck["model"])
    if with_opt:
        opt.load_state_dict(ck["optimizer"])
    return model, opt, ck["epoch"], cfg

# A) 쉬지 않고 4바퀴
ma, oa = build(CFG)
for e in range(4): one_epoch(ma, oa, e, CFG)
# B) 2바퀴 → 저장 → 새 프로세스처럼 불러와 2바퀴
mb, ob = build(CFG)
for e in range(2): one_epoch(mb, ob, e, CFG)
save_ckpt(OUT / "run", mb, ob, 1, CFG, best=0.0)
for with_opt in (True, False):
    mc, oc, last, cfg = load_ckpt(OUT / "run", with_opt)
    for e in range(last + 1, 4): one_epoch(mc, oc, e, cfg)
    d = max((p - q).abs().max().item() for p, q in zip(ma.parameters(), mc.parameters()))
    print(f"[resume] 옵티마이저 상태 {'포함' if with_opt else '제외'}: 4바퀴 연속 대비 최대 차이 {d:.2e}")
print("[ckpt] state_dict keys:", list(ma.state_dict().keys()), " optimizer keys:", list(oa.state_dict().keys()))

# 6.7·6.8) 클래스별 정확도와 정확도의 한계
def per_class_report(pred, y, n_class):
    rows = []
    for c in range(n_class):
        tp = ((pred == c) & (y == c)).sum().item()
        fp = ((pred == c) & (y != c)).sum().item()
        fn = ((pred != c) & (y == c)).sum().item()
        prec = tp / (tp + fp) if tp + fp else float("nan")
        rec = tp / (tp + fn) if tp + fn else float("nan")      # = 그 범주의 정확도
        rows.append((c, int((y == c).sum()), prec, rec))
    return rows
y = torch.tensor([0] * 950 + [1] * 50)                # 불량 5%
pred_all0 = torch.zeros_like(y)                        # 「전부 정상」이라고 답하는 모델
print("[imb] 전부-0 모델 정확도 %.3f" % (pred_all0 == y).float().mean().item(),
      per_class_report(pred_all0, y, 2))
g = torch.Generator().manual_seed(1)
u = torch.rand(1000, generator=g)
pred_mix = torch.where(y == 0, (u < 0.08).long(), (u < 0.80).long())   # 정상 8%를 불량으로 오경보, 불량 80%를 잡는 모델
print("[imb] 오경보8%%·검출80%% 모델 정확도 %.3f" % (pred_mix == y).float().mean().item(),
      [(c, n, round(p, 3), round(r, 3)) for c, n, p, r in per_class_report(pred_mix, y, 2)])

# 6.9) 학습률을 자릿수로 훑기 (씨앗 5)
def acc_at(lr, seed, opt_name):
    xtr2, ytr2, xte2, yte2 = make_data(seed); torch.manual_seed(seed)
    m = MLP(20, 64, 10)
    opt = (torch.optim.SGD if opt_name == "sgd" else torch.optim.Adam)(m.parameters(), lr=lr)
    for _ in range(10):
        for xb, yb in DataLoader(TensorDataset(xtr2, ytr2), batch_size=64, shuffle=True):
            opt.zero_grad(); loss = F.cross_entropy(m(xb), yb); loss.backward(); opt.step()
    with torch.no_grad():
        out = m(xte2)
        return (out.argmax(1) == yte2).float().mean().item(), math.isfinite(loss.item())
for opt_name, lrs in (("sgd", [1e-4, 1e-3, 1e-2, 1e-1, 1e0, 1e1]), ("adam", [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1e0])):
    for lr in lrs:
        r = [acc_at(lr, s, opt_name) for s in range(5)]
        a = [x for x, _ in r]
        print(f"[lr] {opt_name} {lr:g}: 정확도 {st.mean(a):.3f} (범위 {min(a):.3f}~{max(a):.3f}) 손실 유한 {sum(f for _, f in r)}/5")

# 6.11) 측정: 첫 호출과 반복
conv = nn.Conv2d(3, 64, 3, padding=1); x = torch.randn(32, 3, 64, 64)
ts = []
with torch.no_grad():
    for i in range(31):
        t = time.perf_counter(); conv(x); ts.append((time.perf_counter() - t) * 1000)
rest = sorted(ts[1:])
print(f"[time] 첫 호출 {ts[0]:.1f}ms / 이후 30회 중앙값 {st.median(rest):.1f}ms, 최소 {rest[0]:.1f}, 최대 {rest[-1]:.1f}, 사분위 {rest[7]:.1f}~{rest[22]:.1f}")
print("threads", torch.get_num_threads())
