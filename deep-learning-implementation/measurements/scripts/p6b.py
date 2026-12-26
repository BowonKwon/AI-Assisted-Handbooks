"""6.4 · 6.9 확인. 이어 학습의 복원(최고 점수 포함, 바이트 비교)과 SGD 10의 마지막 손실."""
import json, math, pathlib, sys, tempfile
import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from p4_loop import make_data, MLP

xtr, ytr, _, _ = make_data(0)
CFG = {"d_in": 20, "d_hidden": 64, "n_class": 10, "lr": 1e-2, "batch_size": 64, "seed": 0}
def one_epoch(model, opt, epoch, cfg):
    g = torch.Generator().manual_seed(cfg["seed"] * 1000 + epoch)
    for xb, yb in DataLoader(TensorDataset(xtr, ytr), batch_size=cfg["batch_size"], shuffle=True, generator=g):
        opt.zero_grad(); F.cross_entropy(model(xb), yb).backward(); opt.step()
def build(cfg):
    torch.manual_seed(cfg["seed"]); m = MLP(cfg["d_in"], cfg["d_hidden"], cfg["n_class"])
    return m, torch.optim.Adam(m.parameters(), lr=cfg["lr"])
def save_ckpt(path, model, opt, epoch, cfg, best):
    path.mkdir(parents=True, exist_ok=True)
    (path / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(), "epoch": epoch, "best_acc": best}, path / "checkpoint.pt")
def load_ckpt(path, with_opt=True):
    cfg = json.loads((path / "config.json").read_text(encoding="utf-8")); model, opt = build(cfg)
    ck = torch.load(path / "checkpoint.pt", weights_only=True); model.load_state_dict(ck["model"])
    if with_opt: opt.load_state_dict(ck["optimizer"])
    return model, opt, ck["epoch"], ck["best_acc"], cfg

with tempfile.TemporaryDirectory() as t:
    run = pathlib.Path(t) / "run"
    ma, oa = build(CFG)
    for e in range(4): one_epoch(ma, oa, e, CFG)
    mb, ob = build(CFG)
    for e in range(2): one_epoch(mb, ob, e, CFG)
    save_ckpt(run, mb, ob, 1, CFG, best=0.75)
    for w in (True, False):
        mc, oc, last, best, cfg = load_ckpt(run, w)
        for e in range(last + 1, 4): one_epoch(mc, oc, e, cfg)
        P = list(zip(ma.parameters(), mc.parameters()))
        print("옵티마이저 상태", "불러옴" if w else "불러오지 않음", "| 최대 차이 %.3f" % max((a - b).abs().max().item() for a, b in P),
              "| 바이트 같음", all(a.detach().numpy().tobytes() == b.detach().numpy().tobytes() for a, b in P), "| epoch", last, "best", best)
    ck = torch.load(run / "checkpoint.pt", weights_only=True); del ck["optimizer"]; torch.save(ck, run / "checkpoint.pt")
    try: load_ckpt(run)
    except KeyError as e: print("저장에서 뺀 파일을 불러오면 KeyError", e)

for name, make, lr in (("SGD 10", torch.optim.SGD, 10.0), ("Adam 1", torch.optim.Adam, 1.0)):
    for s in range(5):
        a, b, c, d = make_data(s); torch.manual_seed(s); m = MLP(20, 64, 10); opt = make(m.parameters(), lr=lr); first = None
        for _ in range(10):
            for xb, yb in DataLoader(TensorDataset(a, b), batch_size=64, shuffle=True):
                opt.zero_grad(); loss = F.cross_entropy(m(xb), yb); loss.backward(); opt.step()
                if first is None and not math.isfinite(loss.item()): first = loss.item()
        with torch.no_grad(): o = m(c)
        print(name, "씨앗", s, "| 첫 비유한 손실", first, "| 마지막 손실 %.3f" % loss.item(), "| 유한한 출력 %d/%d" % (o.isfinite().sum(), o.numel()),
              "| 모두 0번이라고 답함", bool((o.argmax(1) == 0).all()), "| 정확도 %.3f" % (o.argmax(1) == d).float().mean())
