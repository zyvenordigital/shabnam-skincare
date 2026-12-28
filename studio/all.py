import sys,time; sys.path.insert(0,'/home/claude/studio'); from studio import *
import traceback
def go(n,f):
    if os.path.exists(D+f'out/final/{n}.png'): return
    t=time.time()
    try: f(D+f'out/final/{n}.png')
    except Exception: traceback.print_exc()
    print('DONE',n,round(time.time()-t),flush=True)
os.makedirs(D+'out/final',exist_ok=True); L=5.0
go('heroL',lambda o:hero(True,0,o,72,1)); go('heroP',lambda o:hero(False,0,o,64,.8)); go('familyL',lambda o:family(True,o,80,1)); go('familyP',lambda o:family(False,o,72,.8))
for k in PR: go(k,lambda o:product(PR[k],o,spp=64,scale=.8))
for i in range(1,17):
    e=i/16; l=L*(e*e*(3-2*e)); go(f'L{i:02d}',lambda o:hero(True,l,o,44,.85,(.60,.92,.12,1))); go(f'P{i:02d}',lambda o:hero(False,l,o,40,.72,(.12,1,.42,1)))
print('ALL')
