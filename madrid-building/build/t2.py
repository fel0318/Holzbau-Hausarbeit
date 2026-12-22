import sys; from prev import *; import levels2 as L2, time
SP='preview/'; k=sys.argv[1]; t=time.time(); s=L2.ALL[k]()
T=sum(len(a[4]) for v in s.p.values() for a in v); print(k,'tris',T,'charts',len(s.charts),'lights',len(s.lights),round(time.time()-t,1),'s'); by={m:sum(len(a[4]) for a in v) for m,v in s.p.items()}; print(sorted(by.items(),key=lambda x:-x[1])[:14])
b=Bucket()
for (m,lm),v in s.p.items():
    mm,l=m.split('@')
    if l=='ceil' or mm in('glass','curtain'): continue
    b.p.setdefault((mm,False),[]).extend([(a[0],a[1],a[2],a[3],a[4],None) for a in v])
shot(b,SP+f'plan_{k}.png',(15,6,34),(15,10.6,0),(1200,900),12,35,False)
