from law import *; import torch.nn as nn,torch.nn.functional as F
from torch.nn.utils.rnn import pad_sequence
torch.set_num_threads(1); s0,s1=int(sys.argv[1]),int(sys.argv[2]); what=sys.argv[3]
D=articles(); tr,te=split(D); t=tok(); CLS,SEP=t.cls_token_id,t.sep_token_id
E=lambda ds:([torch.tensor([CLS]+t(x,add_special_tokens=False,truncation=True,max_length=62)["input_ids"]+[SEP]) for x,_ in ds],torch.tensor([y for _,y in ds]))
A,Y=E(tr); B,Z=E(te); V=t.vocab_size
def table():
    import glob
    from safetensors.torch import load_file
    f=glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--monologg--koelectra-small-v3-discriminator/snapshots/*/"))[0]
    import pathlib; p=[q for q in pathlib.Path(f).iterdir() if q.suffix in (".safetensors",".bin")][0]
    sd=load_file(p) if p.suffix==".safetensors" else torch.load(p,weights_only=True); return [v for k,v in sd.items() if "word_embeddings" in k][0]
W=table() if what=="emb" else None
class M(nn.Module):
    def __init__(s,pool,emb=None,freeze=False):
        super().__init__(); d=128 if emb is not None or what=="emb" else 64
        s.e=nn.Embedding(V,d,padding_idx=0); s.pool=pool
        if emb is not None: s.e.weight.data.copy_(emb); s.e.weight.data[0]=0
        s.e.weight.requires_grad=not freeze; s.pos=nn.Embedding(64,d); s.t=nn.TransformerEncoderLayer(d,4,128,dropout=.1,batch_first=True) if what=="pool" else None; s.f=nn.Linear(d,6)
    def forward(s,x):
        pad=x==0; h=s.e(x)
        if s.t is not None: h=s.t(h+s.pos(torch.arange(x.shape[1])),src_key_padding_mask=pad)
        k=(~pad).float()[...,None]
        if s.pool=="CLS": h=h[:,0]
        elif s.pool=="평균(채움 뺌)": h=(h*k).sum(1)/k.sum(1)
        elif s.pool=="평균(채움 포함)": h=h.mean(1)
        elif s.pool=="최대": h=h.masked_fill(pad[...,None],-1e9).max(1).values
        return s.f(h)
bat=lambda L,j:pad_sequence([L[i] for i in j],batch_first=True)
R=W.mean(0) if W is not None else None
if what=="pool": cfg={p:(p,None,False) for p in ("CLS","평균(채움 뺌)","평균(채움 포함)","최대")}
else:
    g=torch.Generator().manual_seed(0); rnd=torch.randn(W.shape,generator=g)*W.std()
    miss=torch.rand(V,generator=g)<.3; miss[:5]=False   # 사전에 없는 단어를 흉내: 30% 를 지운다
    def fill(v): X=W.clone(); X[miss]=v[miss] if v.dim()==2 else v; return X
    cfg={"무작위·고정":(0,rnd,True),"무작위·학습":(0,rnd,False),"사전학습·고정":(0,W,True),"사전학습·학습":(0,W,False),"30%없음→0·고정":(0,fill(torch.zeros(W.shape[1])),True),"30%없음→평균·고정":(0,fill(R),True),"30%없음→무작위·고정":(0,fill(rnd),True)}
    cfg={k:("평균(채움 뺌)",)+v[1:] for k,v in cfg.items()}
for s in range(s0,s1):
    for nm,(p,e,fr) in cfg.items():
        torch.manual_seed(s); m=M(p,e,fr); o=torch.optim.Adam([q for q in m.parameters() if q.requires_grad],lr=1e-3 if what=="pool" else 3e-3); g=torch.Generator().manual_seed(s)
        for _ in range(5):
            q=torch.randperm(len(A),generator=g).tolist()
            for i in range(0,len(q),32): j=q[i:i+32]; o.zero_grad(); F.cross_entropy(m(bat(A,j)),Y[j]).backward(); o.step()
        m.eval()
        with torch.no_grad(): r=torch.cat([m(bat(B,range(i,min(i+64,len(B))))).argmax(1) for i in range(0,len(B),64)])
        print("R",nm.replace(" ","_"),s,(r==Z).float().mean().item(),flush=True)
