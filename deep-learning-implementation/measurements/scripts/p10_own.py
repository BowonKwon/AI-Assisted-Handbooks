from p10_data import *; torch.set_num_threads(3)
IM,IS=torch.tensor([.485,.456,.406])[None,:,None,None],torch.tensor([.229,.224,.225])[None,:,None,None]
for name in sys.argv[1:]:
    x,y,xt,yt=load(name); m=models.resnet18(weights=W).eval(); m.fc=nn.Identity()
    om,os_=x.mean((0,2,3))[None,:,None,None],x.permute(1,0,2,3).flatten(1).std(1)[None,:,None,None]
    @torch.no_grad()
    def f(q,a,b): return torch.cat([m((q[i:i+50]-a)/b) for i in range(0,len(q),50)])
    for tag,a,b in (("사전학습값",IM,IS),("직접구한값",om,os_)):
        A,B=f(x,a,b),f(xt,a,b)
        for s in range(5):
            print("R",f"{name}/{tag}",s,probe(A,y,B,yt,s),flush=True)
