import math
from shapely.geometry import box
def mb(b):
    nx=(b[2]-b[0])*111320*math.cos(math.radians((b[1]+b[3])/2))/20;ny=(b[3]-b[1])*110900/20;return nx*ny*2/1e6
def pad(b,p=.01):
    f=lambda v:math.floor(v*100)/100;c=lambda v:math.ceil(v*100)/100
    return (f(b[0]-p/2),f(b[1]-p/2),c(b[2]+p/2),c(b[3]+p/2))
def blocks(G,cap=160):
    parts=list(G.geoms) if hasattr(G,'geoms') else [G]
    B=[pad(p.bounds) for p in parts]
    U=lambda a,b:(min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3]))
    while True:
        best=None
        for i in range(len(B)):
            for j in range(i+1,len(B)):
                u=U(B[i],B[j]);m=mb(u)
                if m>cap:continue
                waste=m-mb(B[i])-mb(B[j])+box(*B[i]).intersection(box(*B[j])).area*0  # overlap ignored
                if waste<max(4,0.5*m) and (best is None or waste<best[0]):best=(waste,i,j,u)
        if not best:break
        _,i,j,u=best;B=[b for k,b in enumerate(B) if k not in(i,j)]+[u]
    return sorted(B,key=lambda b:-b[3])
