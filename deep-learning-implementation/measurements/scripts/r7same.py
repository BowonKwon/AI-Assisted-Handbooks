"""7.2 세 연산: 입력을 한 번만 뽑아 정밀도만 바꾼다. 하나의 최대 절대차 / allclose 기본값"""
import torch,torch.nn as nn,torch.nn.functional as F
g=torch.Generator().manual_seed(1); Q,K,V=[torch.randn(4,8,50,64,generator=g) for _ in range(3)]; Z=torch.randn(4,100,64,generator=g)*3
def r(n,f):
    for dt in (torch.float32,torch.float64):
        a,b=f(dt); print(n,str(dt)[6:],f"{(a-b).abs().max():.2e}","equal",torch.equal(a,b),"allclose",torch.allclose(a,b))
r("어텐션",lambda d:((Q.to(d)@K.to(d).mT/64**.5).softmax(-1)@V.to(d),F.scaled_dot_product_attention(Q.to(d),K.to(d),V.to(d))))
r("GELU 근사",lambda d:(F.gelu(Z.to(d)),F.gelu(Z.to(d),approximate="tanh")))
r("층정규화 eps",lambda d:(F.layer_norm(Z.to(d),(64,),eps=1e-6),F.layer_norm(Z.to(d),(64,),eps=1e-5)))
