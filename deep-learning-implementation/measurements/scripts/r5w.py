"""5.2 유지한 작업자의 첫 바퀴까지"""
import sys; sys.stdout.reconfigure(encoding="utf-8")
from p5_checks import *
if __name__=="__main__":
    make_images()
    for nw in (0,2,4):
        a,b=[],[]
        for _ in range(3):
            ld=DataLoader(FolderDataset(ROOT,TF),batch_size=64,shuffle=True,num_workers=nw,persistent_workers=nw>0); a.append(epoch_time(ld)); b.append(epoch_time(ld)); del ld
        print(nw,"첫",f"{st.mean(a):.2f} ± {st.stdev(a):.2f}","둘째",f"{st.mean(b):.2f} ± {st.stdev(b):.2f}",flush=True)
