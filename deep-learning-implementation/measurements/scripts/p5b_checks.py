"""5.7 collate 최소 구현 + 패딩 비용, 5.6 나누기(씨앗·범주 비율)."""
import random, statistics as st, torch
from torch.utils.data import DataLoader, random_split

PAD, MAX_LEN = 0, 64

def collate(batch):
    """batch: [(토큰 번호 리스트, 정답), ...] → (채운 텐서, 길이, 정답)"""
    seqs = [s[:MAX_LEN] for s, _ in batch]             # 나누기 + 자르기
    labels = torch.tensor([y for _, y in batch])
    lengths = torch.tensor([len(s) for s in seqs])     # 길이 모으기 (9.6에서 쓴다)
    width = int(lengths.max())                          # 묶음 안의 최대에 맞춘다
    padded = torch.full((len(seqs), width), PAD, dtype=torch.long)
    for i, s in enumerate(seqs):                        # 채우기
        padded[i, :len(s)] = torch.tensor(s)
    return padded, lengths, labels

rng = random.Random(0)
# 합성 문장 길이: 로그정규(중앙값 약 20토큰, 긴 꼬리) — 실제 말뭉치가 아님
lens = [max(1, int(rng.lognormvariate(3.0, 0.6))) for _ in range(5000)]
data = [([rng.randint(1, 999) for _ in range(L)], rng.randint(0, 1)) for L in lens]

xb, lb, yb = next(iter(DataLoader(data[:8], batch_size=8, collate_fn=collate)))
print("[collate] padded", tuple(xb.shape), "lengths", lb.tolist())
print("[lens] 중앙값", st.median(lens), "최대", max(lens), "MAX_LEN 넘는 비율 %.1f%%" % (100 * sum(L > MAX_LEN for L in lens) / len(lens)))

def pad_ratio(batches):
    real = sum(min(L, MAX_LEN) for b in batches for L in b)
    total = sum(len(b) * max(min(L, MAX_LEN) for L in b) for b in batches)
    return 1 - real / total, total
B = 32
cut = [min(L, MAX_LEN) for L in lens]
glob_total = len(cut) * MAX_LEN
glob_ratio = 1 - sum(cut) / glob_total
rs = []
for seed in range(10):
    idx = list(range(len(lens))); random.Random(seed).shuffle(idx)
    rs.append(pad_ratio([[lens[i] for i in idx[k:k + B]] for k in range(0, len(idx), B)]))
srt = sorted(range(len(lens)), key=lambda i: lens[i])
bucket = pad_ratio([[lens[i] for i in srt[k:k + B]] for k in range(0, len(srt), B)])
print("[pad] 전체 고정 길이 %d: 채운 칸 비율 %.1f%%" % (MAX_LEN, 100 * glob_ratio))
print("[pad] 묶음별 최대(무작위, 씨앗 10): %.1f%% ± %.1f" % (100 * st.mean(r for r, _ in rs), 100 * st.stdev(r for r, _ in rs)))
print("[pad] 길이순 정렬 후 묶음: %.1f%%" % (100 * bucket[0]))
emb = 300; byte = 4
print("[pad] 임베딩 300차원 float32 기준 활성값 메모리: 고정 %.1f MB / 묶음별 %.1f MB / 정렬 %.1f MB" %
      (glob_total * emb * byte / 1e6, st.mean(t for _, t in rs) * emb * byte / 1e6, bucket[1] * emb * byte / 1e6))

# ---- 5.6 나누기: 불균형 데이터(양성 10%, 300건)에서 무작위 분할 vs 범주 비율 유지
labels = [1] * 30 + [0] * 270
def stratified_split(labels, test_frac, seed):
    g = random.Random(seed); tr, te = [], []
    for c in sorted(set(labels)):
        idx = [i for i, y in enumerate(labels) if y == c]; g.shuffle(idx)
        k = round(len(idx) * test_frac); te += idx[:k]; tr += idx[k:]
    return tr, te
plain, strat = [], []
for seed in range(1000):
    _, te = random_split(range(len(labels)), [240, 60], generator=torch.Generator().manual_seed(seed))
    plain.append(sum(labels[i] for i in te))
    _, te2 = stratified_split(labels, 0.2, seed)
    strat.append(sum(labels[i] for i in te2))
print("[split] 평가셋 60건 중 양성 수 — 무작위: 평균 %.2f, 범위 %d~%d, 3건 이하 %.1f%% / 범주비율유지: 항상 %s" %
      (st.mean(plain), min(plain), max(plain), 100 * sum(p <= 3 for p in plain) / 1000, sorted(set(strat))))
a = random_split(range(10), [8, 2], generator=torch.Generator().manual_seed(42))[1].indices
b = random_split(range(10), [8, 2], generator=torch.Generator().manual_seed(42))[1].indices
print("[split] 같은 씨앗 두 번:", a, b)
