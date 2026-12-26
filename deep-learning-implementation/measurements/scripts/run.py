# 병렬 실행기: run.py N 스크립트 "인자들" ...  (각 프로세스 스레드 1)
import subprocess,sys,os,time; sys.stdout.reconfigure(encoding="utf-8")
from concurrent.futures import ThreadPoolExecutor
n=int(sys.argv[1]); out="../out/"; env=dict(os.environ,OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONIOENCODING="utf-8")
def go(c):
    t=time.time(); p=c.split(); f=out+c.replace(" ","_").replace(".py","")+".txt"
    with open(f,"w",encoding="utf-8") as h: r=subprocess.run([sys.executable,*p],stdout=h,stderr=subprocess.STDOUT,env=env).returncode
    return f,r,round(time.time()-t)
with ThreadPoolExecutor(n) as ex:
    for f,r,t in ex.map(go,sys.argv[2:]): print(f"### {f} rc={r} {t}s"); print(open(f,encoding="utf-8").read(),flush=True)
