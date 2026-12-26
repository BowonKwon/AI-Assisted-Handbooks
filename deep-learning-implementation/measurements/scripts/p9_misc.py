from law import *; import torch.nn as nn
D=articles(); t=tok(); L=[len(t(x,add_special_tokens=False)["input_ids"]) for x,_ in D]; L.sort(); print("조각 수 중앙값",L[len(L)//2],"90%",L[int(.9*len(L))],"최대",L[-1],{k:round(sum(l>k for l in L)/len(L),3) for k in (64,128,256,510)})
def clean(s):
    s=re.sub(r"<[^>]+>"," ",s); s=re.sub(r"[\u200b-\u200d\ufeff]","",s); s=s.replace("\u00a0"," "); s=re.sub(r"(?<=[가-힣])-\n(?=[가-힣])","",s); return re.sub(r"\s+"," ",s).strip()
for s in ("  손해배상액을<br>산정할   수\u00a0없다. ","특허발\n명의 보호범위","특허발-\n명의 보호범위"): print(repr(clean(s)),t.tokenize(clean(s)))
x=torch.randn(4,20,16); a=nn.MultiheadAttention(16,2,batch_first=True).eval()
import torch.nn.functional as F
print("검증",a(x,x,x)[1].shape, a(x,x,x)[1].sum(-1).unique()[:3])
# 직접 구현 어텐션 = 내장
def attention(q,k,v,mask=None):
    s=q@k.transpose(-1,-2)/k.shape[-1]**.5
    if mask is not None: s=s.masked_fill(~mask,float("-inf"))
    return s.softmax(-1)@v
q=torch.randn(2,5,8).double(); m=torch.ones(5,5,dtype=torch.bool).tril(); print(torch.allclose(attention(q,q,q,m),F.scaled_dot_product_attention(q,q,q,attn_mask=m),atol=1e-10))
