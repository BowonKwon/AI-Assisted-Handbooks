import sys,torch,torch.nn.functional as F,torchvision,psutil,subprocess
sys.stdout.reconfigure(encoding="utf-8"); MB=2**20
if len(sys.argv)>1:
    kind,bs,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]; pr=psutil.Process()
    torch.manual_seed(0); m=getattr(torchvision.models,kind)(); x=torch.randn(bs,3,224,224); y=torch.randint(0,1000,(bs,))
    m(torch.randn(2,3,64,64)); r0=pr.memory_info().rss; pt=[0]; ids={}
    params={p.data.untyped_storage().data_ptr() for p in m.parameters()}
    def pack(t):
        s=t.untyped_storage()
        if s.data_ptr() not in params: ids[s.data_ptr()]=s.nbytes()
        return t
    o=(torch.optim.Adam if mode=="adam" else torch.optim.SGD)(m.parameters(),lr=1e-3)
    if mode=="infer":
        m.eval()
        with torch.no_grad(): m(x)
    elif mode=="evalgrad":
        m.eval()
        with torch.autograd.graph.saved_tensors_hooks(pack,lambda t:t): out=m(x)
    else:
        with torch.autograd.graph.saved_tensors_hooks(pack,lambda t:t): l=F.cross_entropy(m(x),y)
        l.backward(); o.step()
    b=lambda L:sum(t.numel()*t.element_size() for t in L)/MB
    g=b([p.grad for p in m.parameters() if p.grad is not None]); s=b([v for st in o.state.values() for v in st.values() if torch.is_tensor(v)])
    print(f"{kind:8s} 묶음{bs:3d} {mode:8s} 파라미터 {b(m.parameters()):.0f} 기울기 {g:.0f} 옵티마이저 {s:.0f} 붙잡힌 활성값 {sum(ids.values())/MB:.0f} 입력 {b([x]):.0f} | 최대 상주 증가 {(pr.memory_info().peak_wset-r0)/MB:.0f} MiB")
else:
    for a in (("resnet18",1,"adam"),("resnet18",8,"infer"),("resnet18",8,"evalgrad"),("resnet18",8,"sgd"),("resnet18",8,"adam"),("resnet18",16,"adam"),("resnet18",32,"adam"),("resnet50",8,"adam"),("vgg16",8,"adam")):
        print(subprocess.run([sys.executable,"p8_mem.py",*map(str,a)],capture_output=True,text=True,encoding="utf-8").stdout.strip(),flush=True)
