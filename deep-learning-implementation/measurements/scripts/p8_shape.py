import re
src=open("p8_lr.py",encoding="utf-8").read(); print("big의 풀링 수 점검")
import torch.nn as nn
for f in ("p8_lr.py","p8_lrbn.py"):
    s=open(f,encoding="utf-8").read(); d=s[s.index("def big"):s.index("if s0==0")]; e={"nn":nn}; exec(d,e); m=e["big"](); print(f,[type(q).__name__ for q in m if "Pool" in type(q).__name__],len(m))
