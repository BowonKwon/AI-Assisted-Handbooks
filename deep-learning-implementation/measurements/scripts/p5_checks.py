"""5부 스니펫 실행 확인 (jucos). 합성 이미지를 임시 폴더에 만들어 적재 방식·작업자 수를 잰다."""
import os, sys, time, random, statistics as st, pathlib
import torch
from torch.utils.data import Dataset, DataLoader, random_split
from PIL import Image
import torchvision.transforms as T

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "imgs")
N = 2000

def make_images():
    if ROOT.exists() and len(list(ROOT.glob("*/*.png"))) == N:
        return
    g = torch.Generator().manual_seed(0)
    for c in ("cat", "dog"):
        (ROOT / c).mkdir(parents=True, exist_ok=True)
    for i in range(N):
        c = "cat" if i % 2 == 0 else "dog"
        arr = (torch.rand(128, 128, 3, generator=g) * 255).to(torch.uint8).numpy()
        Image.fromarray(arr).save(ROOT / c / f"{i:05d}.png")

# ---- 5.3 A1: 목록만 들고 있다가 요청받으면 읽는 Dataset
class FolderDataset(Dataset):
    def __init__(self, root, transform=None):
        self.classes = sorted(p.name for p in pathlib.Path(root).iterdir() if p.is_dir())
        self.to_idx = {c: i for i, c in enumerate(self.classes)}      # 문자열 정답 → 숫자
        self.items = [(p, self.to_idx[p.parent.name])
                      for p in sorted(pathlib.Path(root).glob("*/*.png"))]
        self.transform = transform
    def __len__(self):
        return len(self.items)                    # 몇 번째까지 시킬 수 있는지 알려 준다
    def __getitem__(self, i):
        path, label = self.items[i]
        img = Image.open(path).convert("RGB")     # 요청받은 하나만 읽는다
        return (self.transform(img) if self.transform else img), label

class PreloadDataset(FolderDataset):
    def __init__(self, root, transform=None):
        super().__init__(root, transform)
        self.cache = [Image.open(p).convert("RGB") for p, _ in self.items]   # 처음에 다 읽는다
    def __getitem__(self, i):
        img = self.cache[i]
        return (self.transform(img) if self.transform else img), self.items[i][1]

TF = T.Compose([T.Resize(64), T.ToTensor(), T.Normalize([0.5] * 3, [0.25] * 3)])

def epoch_time(loader):
    t = time.perf_counter()
    for xb, yb in loader:
        pass
    return time.perf_counter() - t

def main():
    make_images()
    ds = FolderDataset(ROOT, TF)
    x0, y0 = ds[0]
    print("[A1] len", len(ds), "classes", ds.classes, "x", tuple(x0.shape), "y", y0)

    # ---- 전처리 순서: 표준화가 텐서 변환보다 앞서면
    try:
        T.Compose([T.Normalize([0.5] * 3, [0.25] * 3), T.ToTensor()])(Image.open(ds.items[0][0]))
    except Exception as e:
        print("[order]", type(e).__name__ + ":", str(e)[:90])
    # ---- 크기 조절에 값 하나 → 짧은 변 기준
    im = Image.new("RGB", (200, 100))
    print("[resize] Resize(64) on 200x100 ->", T.Resize(64)(im).size, " Resize((64,64)) ->", T.Resize((64, 64))(im).size)

    # ---- 5.4 적재 방식: 준비 시간 + 바퀴당 시간 (3회 반복)
    res = {}
    for name, cls in (("lazy", FolderDataset), ("preload", PreloadDataset)):
        prep, ep1, ep2 = [], [], []
        for rep in range(3):
            t = time.perf_counter(); d = cls(ROOT, TF); prep.append(time.perf_counter() - t)
            ld = DataLoader(d, batch_size=64, shuffle=True, num_workers=0)
            ep1.append(epoch_time(ld)); ep2.append(epoch_time(ld))
        res[name] = (prep, ep1, ep2)
        f = lambda v: f"{st.mean(v):.2f}±{st.stdev(v):.2f}"
        print(f"[load] {name:8s} 준비 {f(prep)}s  1바퀴 {f(ep1)}s  2바퀴 {f(ep2)}s")

    # ---- 작업자 수 (Windows: 하위 프로세스는 spawn → 이 파일을 다시 import)
    for nw in (0, 2, 4):
        ts = []
        for rep in range(3):
            ld = DataLoader(FolderDataset(ROOT, TF), batch_size=64, shuffle=True, num_workers=nw)
            ts.append(epoch_time(ld))
        print(f"[workers] num_workers={nw}: 1바퀴 {st.mean(ts):.2f}±{st.stdev(ts):.2f}s (반복 3)")
    ts = []
    for rep in range(3):
        ld = DataLoader(FolderDataset(ROOT, TF), batch_size=64, shuffle=True, num_workers=4, persistent_workers=True)
        epoch_time(ld); ts.append(epoch_time(ld))
    print(f"[workers] num_workers=4 persistent, 2바퀴째: {st.mean(ts):.2f}±{st.stdev(ts):.2f}s")

if __name__ == "__main__":
    main()
