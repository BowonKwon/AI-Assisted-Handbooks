from common import *; import re,random,glob,os,torch
os.environ["HF_HUB_OFFLINE"]="1"
NAMES=["민법","민사소송법","상법","행정소송법","형법","형사소송법"]
def articles(min_words=5):
    D=[]
    for i,n in enumerate(NAMES):
        for l in open(f"{ROOT}/statutes/{n}.txt",encoding="utf-8"):
            m=re.match(r"제\d+조(의\d+)?\s*(\([^)]*\))?\s*(.*)",l.strip())
            if m and len(m[3].split())>=min_words: D.append((m[3],i))
    return D
def split(D,seed=0,frac=.25):
    r=random.Random(seed); tr,te=[],[]
    for c in range(len(NAMES)):
        L=[d for d in D if d[1]==c]; r.shuffle(L); k=round(len(L)*frac); te+=L[:k]; tr+=L[k:]
    r.shuffle(tr); return tr,te
def tok(name="monologg/koelectra-small-v3-discriminator"):
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(name,local_files_only=True)
