from law import *; import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence,pad_packed_sequence,pad_sequence
S=[torch.tensor(a) for a in ([11,12],[21,22,23,24],[31,32,33])]; x=pad_sequence(S,batch_first=True); n=torch.tensor([2,4,3])
p=pack_padded_sequence(x,n,batch_first=True,enforce_sorted=False); print("채운 텐서",x.tolist()); print("data",p.data.tolist(),"batch_sizes",p.batch_sizes.tolist(),"sorted",p.sorted_indices.tolist())
try: pack_padded_sequence(x,n,batch_first=True)
except Exception as e: print(type(e).__name__,str(e)[:200])
torch.manual_seed(0); r=nn.GRU(8,16,batch_first=True); e=torch.randn(1,5,8); base=r(e)[1][-1]
for k in (0,1,5,20,100):
    z=torch.cat([e,torch.zeros(1,k,8)],1); h=r(z)[1][-1]; hp=r(pack_padded_sequence(z,torch.tensor([5]),batch_first=True))[1][-1]
    print("채운 칸",k,"안 넘김: 차이",round((h-base).norm().item()/base.norm().item(),3),"코사인",round(torch.cosine_similarity(h,base).item(),3),"넘김: 최대차",(hp-base).abs().max().item())
# 길이 자리의 출력 고르기 = 압축
x=torch.randn(6,30,8); n=torch.randint(3,31,(6,)); o,_=r(x); g=o[torch.arange(6),n-1]; hp=r(pack_padded_sequence(x,n,batch_first=True,enforce_sorted=False))[1][-1]; print("골라내기 vs 압축 allclose",torch.allclose(g,hp,atol=1e-6),(g-hp).abs().max().item())
b=nn.GRU(8,16,batch_first=True,bidirectional=True); h1=b(x)[1]; h2=b(pack_padded_sequence(x,n,batch_first=True,enforce_sorted=False))[1]; print("양방향 역방향 상태: 안 넘김과의 차이",(h1[1]-h2[1]).abs().max().item())
# 층 설정과 크기
for nm,m in (("기본",nn.LSTM(8,16,batch_first=True)),("양방향",nn.LSTM(8,16,batch_first=True,bidirectional=True)),("2층 양방향",nn.LSTM(8,16,num_layers=2,batch_first=True,bidirectional=True))):
    o,(h,c)=m(torch.randn(4,10,8)); print(nm,"출력",tuple(o.shape),"마지막 상태",tuple(h.shape))
o,_=nn.LSTM(8,16)(torch.randn(4,10,8)); print("batch_first 빠뜨림: 오류 없이",tuple(o.shape))
N=lambda m:sum(q.numel() for q in m.parameters())
for h in (64,128,256): a,b,c=(N(f(128,h)) for f in (nn.RNN,nn.GRU,nn.LSTM)); print("은닉",h,"RNN",a,"GRU",b,"LSTM",c,"GRU/LSTM",b/c)
