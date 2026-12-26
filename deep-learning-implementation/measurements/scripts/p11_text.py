import sys; sys.stdout.reconfigure(encoding="utf-8")
from law import *
import random, collections, inspect
import law
T=[a for a,_ in articles()]
print(len(T),T[0][:60])
n=5; C=collections.defaultdict(collections.Counter)
for t in T:
    t="^"*n+t+"$"
    for i in range(n,len(t)): C[t[i-n:i]][t[i]]+=1
def gen(seed=None,L=70):
    r=random.Random(seed); s="^"*n
    while len(s)<L+n:
        c=C[s[-n:]]; k=c.most_common(1)[0][0] if seed is None else r.choices(list(c),list(c.values()))[0]
        if k=="$": break
        s+=k
    return s[n:]
print("최빈1",gen()); print("최빈2",gen())
for s in range(5): print("뽑기",s,gen(s))
g=[gen(s,60) for s in range(1000)]; print("1000번 중 서로 다른 것",len(set(g)),"학습 글의 일부 그대로",sum(any(x in t for t in T) for x in g[:200]),"/200")
