from p10_data import *; torch.set_num_threads(int(sys.argv[3])); s0,s1=int(sys.argv[1]),int(sys.argv[2])
x,y,xt,yt=load("hymenoptera"); sm=lambda q:F.interpolate(norm(q),112,mode="bilinear"); x,xt=sm(x),sm(xt)
def run(kind,seed,ep=4):
    torch.manual_seed(seed); m=models.resnet18(weights=None if kind=="처음부터" else W); m.fc=nn.Linear(512,2)
    head=list(m.fc.parameters()); back=[p for k,p in m.named_parameters() if not k.startswith("fc")]
    g={"고정":[dict(params=head,lr=1e-2)],"전부1e-2":[dict(params=head+back,lr=1e-2)],"머리1e-2·몸1e-4":[dict(params=head,lr=1e-2),dict(params=back,lr=1e-4)],"머리1e-2·몸1e-3":[dict(params=head,lr=1e-2),dict(params=back,lr=1e-3)],"전부1e-1":[dict(params=head+back,lr=1e-1)],"머리1e-1·몸1e-3":[dict(params=head,lr=1e-1),dict(params=back,lr=1e-3)],"처음부터":[dict(params=head+back,lr=1e-2)]}[kind]
    if kind=="고정":
        for p in back: p.requires_grad=False
    o=torch.optim.SGD(g,momentum=.9); G=torch.Generator().manual_seed(seed)
    for _ in range(ep):
        m.train(); 
        if kind=="고정": m.eval()
        q=torch.randperm(len(x),generator=G)
        for i in range(0,len(q)-15,16): j=q[i:i+16]; o.zero_grad(); F.cross_entropy(m(x[j]),y[j]).backward(); o.step()
    return acc(m,xt,yt,51)
for s in range(s0,s1):
    for k in ("고정","전부1e-2","머리1e-2·몸1e-3","머리1e-2·몸1e-4","전부1e-1","머리1e-1·몸1e-3","처음부터"): print("R",k,s,run(k,s),flush=True)
