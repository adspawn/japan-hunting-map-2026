import numpy as np,re
P={}
for l in open('/home/claude/w/tky/tky2jgd/data/TKY2JGD.par',encoding='latin1'):
    q=l.split()
    if len(q)==3 and q[0].isdigit() and len(q[0])==8 and q[0][:2] in('48','49','50','51'): P[q[0]]=(float(q[1]),float(q[2]))
# regular 30"x45" grid over Fukuoka: i=lat*120, j=(lon-100)*80
I0,J0=int(32.8*120),int(29.8*80);NI,NJ=int(1.7*120),int(1.7*80);G=np.full((NI,NJ,2),np.nan)
for c,v in P.items():
    i=int(c[:2])*80+int(c[4])*10+int(c[6]);j=int(c[2:4])*80+int(c[5])*10+int(c[7])
    if 0<=i-I0<NI and 0<=j-J0<NJ:G[i-I0,j-J0]=v
OK=~np.isnan(G[...,0])
yy,xx=np.nonzero(OK);A=np.c_[np.ones(len(yy)),yy,xx,yy*xx,yy**2,xx**2];C=np.linalg.lstsq(A,G[OK],rcond=None)[0]
y2,x2=np.nonzero(~OK);G[~OK]=np.c_[np.ones(len(y2)),y2,x2,y2*x2,y2**2,x2**2]@C   # sea cells: smooth fit
def tk(lon,lat):
    lon=np.asarray(lon,float);lat=np.asarray(lat,float);y=lat*120-I0;x=(lon-100)*80-J0
    i=np.clip(np.floor(y).astype(int),0,NI-2);j=np.clip(np.floor(x).astype(int),0,NJ-2);u=(y-i)[...,None];v=(x-j)[...,None]
    d=G[i,j]*(1-u)*(1-v)+G[i+1,j]*u*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j+1]*u*v
    return lon+d[...,1]/3600,lat+d[...,0]/3600
def inv(lon,lat):
    a,b=lon,lat
    for _ in range(4):
        p,q=tk(a,b);a,b=a+(lon-p),b+(lat-q)
    return a,b
