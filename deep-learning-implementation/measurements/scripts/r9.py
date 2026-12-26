from law import *; import random
from transformers import AutoTokenizer as A; import torch.nn as nn
a=A.from_pretrained("kykim/bert-kor-base",local_files_only=True); b=A.from_pretrained("monologg/koelectra-small-v3-discriminator",local_files_only=True)
D=articles(); tr,te=split(D)
from collections import Counter
for n,W in (("한글연속",lambda t:re.findall(r"[가-힣]+",t)),("공백",str.split)):
    c=Counter(w for t in tr for w in W(t if isinstance(t,str) else t[0])); al=Counter(w for t in D for w in W(t if isinstance(t,str) else t[0])); q=[w for t in te for w in W(t if isinstance(t,str) else t[0])]
    print(n,"학습",len(c),"전체",len(al),"미등록률",round(100*sum(w not in c for w in q)/len(q),2),"종류",round(100*len({w for w in q if w not in c})/len(set(q)),2))
print(b.vocab_size); 
