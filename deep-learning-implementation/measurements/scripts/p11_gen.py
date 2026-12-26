from common import *; import torch.nn as nn,torch.nn.functional as F; torch.set_num_threads(1); s0,s1=int(sys.argv[1]),int(sys.argv[2])
C=torch.tensor([[math.cos(k*math.pi/4)*2,math.sin(k*math.pi/4)*2] for k in range(8)])
real=lambda n:C[torch.randint(0,8,(n,))]+.12*torch.randn(n,2)
mk=lambda i,o,h=128:nn.Sequential(nn.Linear(i,h),nn.SiLU(),nn.Linear(h,h),nn.SiLU(),nn.Linear(h,o)); IT=2500; B=256
def gan():
    G,D=mk(2,2),mk(2,1); a=torch.optim.Adam(G.parameters(),1e-3,betas=(.5,.9)); b=torch.optim.Adam(D.parameters(),1e-3,betas=(.5,.9)); bc=F.binary_cross_entropy_with_logits
    for _ in range(IT):
        f=G(torch.randn(B,2)); r,q=D(real(B)),D(f.detach()); b.zero_grad(); (bc(r,torch.ones_like(r))+bc(q,torch.zeros_like(q))).backward(); b.step(); q=D(f); a.zero_grad(); bc(q,torch.ones_like(q)).backward(); a.step()
    return lambda n:G(torch.randn(n,2))
def vae():
    E,D=mk(2,4),mk(2,2); o=torch.optim.Adam([*E.parameters(),*D.parameters()],1e-3); s=.12
    for _ in range(IT): x=real(B); m,l=E(x).chunk(2,1); z=m+(l/2).exp()*torch.randn_like(m); L=((D(z)-x)**2).sum(1).mean()/(2*s*s)-.5*(1+l-m**2-l.exp()).sum(1).mean(); o.zero_grad(); L.backward(); o.step()
    return lambda n:(lambda h:h+s*torch.randn_like(h))(D(torch.randn(n,2)))
def ar(K=60):
    q=lambda v:((v+3)/6*K).long().clamp(0,K-1); f=nn.Parameter(torch.zeros(K)); g=nn.Embedding(K,64); h=nn.Sequential(nn.SiLU(),nn.Linear(64,K)); o=torch.optim.Adam([f,*g.parameters(),*h.parameters()],1e-2)
    for _ in range(IT): x=q(real(B)); L=F.cross_entropy(f.expand(B,-1),x[:,0])+F.cross_entropy(h(g(x[:,0])),x[:,1]); o.zero_grad(); L.backward(); o.step()
    def smp(n): i=torch.multinomial(f.softmax(0),n,True); j=torch.multinomial(h(g(i)).softmax(1),1)[:,0]; return (torch.stack([i,j],1)+torch.rand(n,2))/K*6-3
    return smp
def flow():
    N=nn.ModuleList([mk(1,2,64) for _ in range(8)]); o=torch.optim.Adam(N.parameters(),1e-3)
    for _ in range(IT):
        x=real(B); ld=0
        for i,f in enumerate(N): a,b=x[:,i%2:i%2+1],x[:,1-i%2:2-i%2]; s,t=f(a).chunk(2,1); s=2*torch.tanh(s); b=b*s.exp()+t; ld=ld+s.sum(1); x=torch.cat([a,b],1) if i%2==0 else torch.cat([b,a],1)
        o.zero_grad(); (.5*(x**2).sum(1)-ld).mean().backward(); o.step()
    def smp(n):
        x=torch.randn(n,2)
        for i,f in reversed(list(enumerate(N))): a,b=x[:,i%2:i%2+1],x[:,1-i%2:2-i%2]; s,t=f(a).chunk(2,1); s=2*torch.tanh(s); b=(b-t)*(-s).exp(); x=torch.cat([a,b],1) if i%2==0 else torch.cat([b,a],1)
        return x
    return smp
def diff(T=100):
    be=torch.linspace(1e-4,.1,T); al=1-be; ab=al.cumprod(0); N=mk(4,2); o=torch.optim.Adam(N.parameters(),1e-3); te=lambda t:torch.stack([t/T,(1-ab[t]).sqrt()],1)
    for _ in range(IT): x=real(B); t=torch.randint(0,T,(B,)); e=torch.randn_like(x); z=ab[t].sqrt()[:,None]*x+(1-ab[t]).sqrt()[:,None]*e; o.zero_grad(); F.mse_loss(N(torch.cat([z,te(t)],1)),e).backward(); o.step()
    def smp(n):
        x=torch.randn(n,2)
        for t in range(T-1,-1,-1): e=N(torch.cat([x,te(torch.full((n,),t))],1)); x=(x-be[t]/(1-ab[t]).sqrt()*e)/al[t].sqrt()+(be[t].sqrt()*torch.randn_like(x) if t else 0)
        return x
    return smp
def score(x): d=torch.cdist(x,C); m,k=d.min(1); ok=m<.36; return ok.float().mean().item(),int((torch.bincount(k[ok],minlength=8)>=len(x)*.02).sum())
torch.manual_seed(9); print("진짜",score(real(4000)),"표준정규",score(torch.randn(4000,2)))
for s in range(s0,s1):
    for nm,f in (("GAN",gan),("VAE",vae),("자기회귀",ar),("흐름",flow),("확산",diff)):
        torch.manual_seed(s); t=time.time(); g=f(); t1=time.time()-t
        with torch.no_grad(): t=time.time(); x=g(4000); t2=time.time()-t
        a,b=score(x); print("R",nm+"/뭉치근처",s,a); print("R",nm+"/덮은뭉치",s,b); print("R",nm+"/뽑기초",s,round(t2,4),flush=True)
