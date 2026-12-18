import cv2,numpy as np,json,pickle
from skimage.segmentation import watershed
from seg import A
z=np.load('cls2.npz');org,blu,red,pur,dbl,drk,mag=[z[f'arr_{i}'] if i not in(3,5,6) else 0 for i in range(7)];unk=z['unk']
_a=dict(np.load('aux0.npz'))
_q=np.zeros_like(unk)
for x0,x1,y0,y1 in ((7400,8600,5100,6300),(4700,5700,9400,10100),(2080,2260,6600,6820),(9200,9340,5080,5170),(5690,5790,5190,5560),(4980,5130,8140,8310),(5230,5400,5600,5760),(9000,9110,7040,7260)): _q[y0:y1,x0:x1]=1
for x,y in ((7788,5817),): cv2.circle(_q,(x,y),36,0,-1)
_a['arr_0']&=_q
blu=blu|(_a['arr_0']&(1-unk));del pur,drk,mag
def tr(o,k,pts): return np.array([[o[0]+x/k,o[1]+y/k] for x,y in pts])
BAR=[tr((9150,3250),1.4286,[(290,205),(298,212),(310,228),(380,225),(425,245),(475,232),(515,248),(548,240),(578,290),(590,300)]),
tr((5840,6030),3.846,[(262,225),(270,235),(300,250),(360,250),(410,315),(470,360),(520,405),(560,450),(610,475),(670,495),(680,560),(700,640),(708,715),(732,770),(690,850),(645,940),(632,1030)]),
tr((5230,6440),1.7857,[(135,25),(145,35),(185,90),(235,122),(290,122),(335,145),(380,162),(430,152),(460,180),(500,210),(525,255),(570,262),(640,245),(690,217),(730,217),(790,193),(860,190),(915,180),(930,205),(950,240)])]
BARB=[tr((7740,5330),3.846,[(395,470),(490,449)]),tr((7940,5560),3.846,[(665,917),(722,887)])]
P1=[tr((4180,5520),2,[(112,155),(150,125),(185,105),(240,85),(300,87),(370,73),(420,30),(490,17),(640,22),(665,50),(668,82),(698,88),(705,160),(695,195),(680,183),(650,212),(610,238),(570,238),(553,250),(165,262),(130,205),(113,180)]),
tr((4200,5950),1.818,[(510,215),(492,252),(525,285),(530,345),(557,355),(572,335),(575,315),(660,330),(722,377),(725,355),(640,295),(620,272),(590,270),(555,235)])]
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
HA=.0090726
def pg(p,x,y,s=3.341):   # sheet/page px -> mosaic
    a=A(p);u=np.linalg.solve(a[:,:2],np.array([x*s,y*s])-a[:,2]);return int(u[0]),int(u[1])
def discs(U):
    n,l,s,c=cv2.connectedComponentsWithStats(unk);out=U.copy();part=[]
    for i in range(1,n):
        if s[i,4]<100: continue
        x,y,w,h=s[i,:4];P=8;x0,y0=max(x-P,0),max(y-P,0);q=(l[y0:y+h+P,x0:x+w+P]==i).astype(np.uint8)
        an=cv2.dilate(q,E(4))&(1-cv2.dilate(q,E(1)));v=U[y0:y+h+P,x0:x+w+P]
        f=(v&an).sum()/max(an.sum(),1)
        if f>.85: out[y0:y+h+P,x0:x+w+P]|=cv2.dilate(q,E(2))
        elif f>.12:
            g=cv2.dilate(q,E(5))&v; p=cv2.findNonZero(g); hull=cv2.convexHull(p); t=np.zeros_like(q);cv2.fillPoly(t,[hull],1)
            out[y0:y+h+P,x0:x+w+P]|=t&cv2.dilate(q,E(2)); part.append((int(c[i,0]),int(c[i,1]),round(float(f),2)))
    return out,part
def fillh(m,mx):
    n,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4);k=s[:,4]<mx;k[0]=False;return m|k[l].astype(np.uint8)
def keep(m,mn):
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8);k=s[:,4]>=mn;k[0]=False;return k[l].astype(np.uint8)
# ---- orange
O=cv2.morphologyEx(org,cv2.MORPH_CLOSE,E(3));
near=cv2.dilate(keep(cv2.morphologyEx(O,cv2.MORPH_OPEN,E(2)),60),E(3))
O=cv2.morphologyEx(O|(red&near),cv2.MORPH_CLOSE,E(2))
Hh=np.zeros_like(O)
for x0,x1,y0,y1 in ((7450,8500,3450,4750),(9150,9620,7750,8140),(4100,4650,8250,8650)):
    q=red[y0:y1,x0:x1]; q=cv2.morphologyEx(cv2.copyMakeBorder(q,40,40,40,40,0),cv2.MORPH_CLOSE,E(9))
    q=cv2.morphologyEx(q,cv2.MORPH_OPEN,E(5))[40:-40,40:-40]; Hh[y0:y1,x0:x1]=fillh(q,900)
O5=cv2.morphologyEx(org,cv2.MORPH_CLOSE,E(1))
core=cv2.morphologyEx(cv2.morphologyEx(org,cv2.MORPH_CLOSE,E(3)),cv2.MORPH_OPEN,E(2))
Sp=keep(cv2.morphologyEx(Hh&(1-core),cv2.MORPH_OPEN,E(5)),500)
O=fillh(O|Sp,2600); O,po=discs(O); O=fillh(cv2.morphologyEx(O,cv2.MORPH_OPEN,E(2)),2600)
# ---- blue
B=cv2.morphologyEx(blu,cv2.MORPH_CLOSE,E(3)); near=cv2.dilate(keep(cv2.morphologyEx(B,cv2.MORPH_OPEN,E(1)),40),E(3))
B=cv2.morphologyEx(B|(dbl&near),cv2.MORPH_CLOSE,E(3)); B=fillh(B,2600);B,pb=discs(B)
_rv=B[5100:6300,7400:8600].copy();_ex=[(a,cv2.morphologyEx(B[a[2]:a[3],a[0]:a[1]],cv2.MORPH_OPEN,E(1))) for a in ((4980,5130,8140,8310),(5230,5400,5600,5760),(9000,9110,7040,7260))];_m=cv2.morphologyEx(_rv,cv2.MORPH_OPEN,E(1));cv2.circle(_m,(7788-7400,5817-5100),36,0,-1)
B=fillh(cv2.morphologyEx(B,cv2.MORPH_OPEN,E(2)),2600);B[5100:6300,7400:8600]|=_m;[B[a[2]:a[3],a[0]:a[1]].__ior__(q) for a,q in _ex]
def lab_close(x0,x1,y0,y1,r):
    q=cv2.copyMakeBorder(B[y0:y1,x0:x1],40,40,40,40,cv2.BORDER_REPLICATE);B[y0:y1,x0:x1]=cv2.morphologyEx(q,cv2.MORPH_CLOSE,E(r))[40:-40,40:-40]
lab_close(9400,9530,2790,2890,22);lab_close(9400,9520,3260,3340,22);lab_close(7610,7700,5770,5850,20);lab_close(2120,2215,6600,6720,26);lab_close(8850,8990,4660,4800,22);lab_close(3325,3440,7130,7245,22);lab_close(1470,1620,6640,6720,22);lab_close(8190,8300,2800,2880,22)
cv2.circle(B,(5300,9721),37,0,-1);cv2.circle(B,(2232,6714),33,0,-1)
for o,k,pts,t in (((7850,5640),6.667,[(160,0),(215,150),(240,300),(265,450),(340,650),(430,850),(510,1030),(560,1160),(590,1290),(605,1400)],5),
 ((5380,5420),7.692,[(385,150),(430,230),(395,310),(375,430),(355,520),(330,620)],5),
 ((5680,5290),10,[(300,10),(310,120),(390,190),(410,260),(410,350),(450,440),(490,560),(520,700),(560,830)],6),
 ((7950,5750),1.6667,[(560,450),(590,462),(620,497),(665,540),(730,560),(775,590),(810,630),(830,670),(850,710),(900,757)],6)):
    cv2.polylines(B,[np.round(tr(o,k,pts)).astype(np.int32)],False,1,t)
B&=1-cv2.erode(O,E(1))
B&=1-cv2.erode(O,E(1))
SO={3:[(3240,7901)],4:[(5172,2988)],5:[(2569,5480),(2450,5616),(2503,5616),(2490,5632)],6:[(10145,4987)],7:[(7206,6023)],8:[(7411,8495)],9:[(5848,10027)],10:[(782,6840)],
11:[(5316,7285)],12:[pg(5,404,480)],13:[(6620,3885)],14:[(6928,11366)],15:[(5349,11764)],16:[(7279,7962)],17:[(7777,2996)],18:[pg(8,422,340)],19:[(9796,2438)],20:[(8496,3343)],21:[(6166,8547)],22:[(7608,10692)],23:[(4896,13238)],
25:[(11633,6275)],26:[(8019,3861)],27:[(4668,12677)],28:[(10174,2441)],29:[(6071,7003)],30:[(7730,6763)],31:[(4388,8630)],32:[(9047,8017)],33:[pg(5,318,550)],34:[(6683,7761)],35:[(8689,11437)],36:[(8345,6779)],37:[(5267,7854)],38:[(8309,6232)],39:[pg(8,228,530)],
40:[(10039,7472),(10147,7242)],42:[pg(8,253,460)],43:[(3865,6437),(4851,5825),(2557,6020),(2503,6156),(2553,6280)],44:[(8004,11516)],45:[(8039,5034)],46:[(4827,4188)]}
SB={1:[(8266,7100)],2:[(7330,6102)],3:[(7523,4737)],4:[(7216,4872)],5:[(6083,4037)],6:[(7323,3187)],7:[(7380,4276)],8:[(7288,3761)],9:[(4961,4231)],10:[(2642,6571),(2735,6622)],11:[(5037,10605)],12:[(5711,8497)],13:[pg(5,552,760)],14:[(9510,2936)],15:[(9021,4733)],16:[(7098,3012)],17:[(7415,2808)],18:[pg(5,450,480)],19:[(5417,10277)],20:[pg(10,14,395)],
22:[(1671,6673),(1538,6661)],23:[(8137,2691)],24:[(8115,9920)],25:[(5804,3272)],26:[(9465,6109)],27:[(4784,4954)],28:[(7836,4982)],29:[(6680,10808)],30:[(10137,5620),(10211,5571)],31:[(9571,5977)],32:[pg(3,1110,772,2.0675)],33:[(5440,9690),(4978,9986),(5319,9727)],34:[(6881,3346)],35:[(7855,5465),(7975,5660)],36:[(5246,4906)],37:[(5383,5537)],38:[pg(8,122,308)],39:[(5221,5678)],40:[(5054,4367)],
41:[(5753,5464)],42:[pg(4,72,1507,2.0675)],43:[(9544,4817)],44:[(6240,11018)],45:[(9283,5128)],46:[(6378,5505)],47:[pg(8,108,340)],48:[(5259,3578)],49:[(6050,8082)],50:[(8524,7403)],51:[(5298,6123)],52:[pg(10,275,820)],53:[(9051,7150)],54:[(5033,8237)],55:[(4967,7890)],56:[(2704,7651)],57:[(8151,6502)],58:[(7158,4137)],59:[(5487,3976),(5481,3791)],60:[(4432,5193)],
61:[(5347,6040)],62:[(10169,5731)],63:[(5956,8475)],64:[(6121,5202)],65:[(3334,7384)],66:[(4816,5519)],67:[(5373,4603)],68:[(9478,5256)],69:[(6287,9793)],70:[(6659,6553)],71:[(7547,5878)],72:[(10490,5540)],73:[(8748,6821)],74:[(5741,3908)],75:[(5729,8221)],76:[(7754,5263),(7838,5420)],77:[(8130,5831),(8145,5890)],78:[(9401,5096)],79:[(9758,5441)],80:[(5075,3697)],81:[(2164,6739),(2154,6669)],82:[(4730,4194)],83:[pg(10,235,740)],84:[(3526,7082)],85:[(5595,7627)],86:[(4858,6186)],87:[pg(3,1080,850,2.0675)],88:[(7577,4037)],89:[(4065,8477)],90:[(5111,5100)],91:[(7719,5708)],92:[(10152,7274)],93:[(2441,6544)],94:[(5064,6383)],95:[(4633,6086)],96:[pg(5,445,650)],97:[(9579,5420)],98:[(7482,5642)],99:[(9665,4497)],100:[(9464,4618)]}
def split(M,S,line,nm,bars):
    M0=M;M=M.copy()
    for b in bars: cv2.polylines(M,[np.round(b).astype(np.int32)],False,0,2)
    n,l,s,c=cv2.connectedComponentsWithStats(M,connectivity=4); Hh=M.shape
    lab=np.zeros(M.shape,np.uint8); sd={}
    for k,pts in S.items():
        for x,y in pts:
            r=45;w=l[y-r:y+r,x-r:x+r];yy,xx=np.nonzero(w)
            if len(yy)==0: print(nm,k,'NO MASK near',x,y);continue
            d=np.hypot(yy-r,xx-r); big=s[w[yy,xx],4]>60
            if big.any(): d=np.where(big,d,1e9)
            j=d.argmin(); Y,X=y-r+yy[j],x-r+xx[j]; sd.setdefault(l[Y,X],[]).append((k,Y,X))
    sc=s;el=cv2.GaussianBlur(line.astype(np.float32),(0,0),.8)
    for i,v in sd.items():
        x,y,w,h=s[i,:4];m=l[y:y+h,x:x+w]==i; T=lab[y:y+h,x:x+w]
        if len({k for k,_,_ in v})==1: T[m]=v[0][0];continue
        mk=np.zeros(m.shape,np.int32)
        for k,Y,X in v: cv2.circle(mk,(int(X-x),int(Y-y)),2,k,-1)
        mk[~m]=0; e=(el[y:y+h,x:x+w]*20).astype(np.int32); r=watershed(e,mk,mask=m);T[m]=r[m]; print(nm,'split',sorted({k for k,_,_ in v}))
    un=[(int(s[i,4]*HA),int(c[i,0]),int(c[i,1])) for i in range(1,n) if i not in sd and s[i,4]*HA>3]; print(nm,'unseeded',un)
    # give barrier pixels to the neighbour
    for _ in range(4):
        d=cv2.dilate(lab,np.ones((3,3),np.uint8)); g=(lab==0)&(M0>0)&(M==0); lab[g]=d[g]
    return lab
def post(lab,other,ok):
    for k in np.unique(lab)[1:]:
        ys,xs=np.nonzero(lab==k);P=12;y0,y1,x0,x1=ys.min()-P,ys.max()+P,xs.min()-P,xs.max()+P
        y0=max(y0,0);x0=max(x0,0);w=lab[y0:y1,x0:x1];o=other[y0:y1,x0:x1];m=(w==k).astype(np.uint8)
        fr=((w==0)&(o==0)).astype(np.uint8)
        c=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(7))&fr&ok[y0:y1,x0:x1]; m2=cv2.morphologyEx(m|c,cv2.MORPH_CLOSE,E(1))&(fr|m)
        n_,l_,s_,_c=cv2.connectedComponentsWithStats(1-m2,connectivity=4)
        hh,ww=m2.shape;kk=np.array([0<s_[i,0] and 0<s_[i,1] and s_[i,0]+s_[i,2]<ww and s_[i,1]+s_[i,3]<hh and s_[i,4]<6000 for i in range(n_)]);kk[0]=False;m2=m2|(kk[l_].astype(np.uint8)&fr); m2=keep(m2,25); w[m2>0]=k
    return lab
if __name__=='__main__':
    import gc;del org,blu,core,Hh,near;gc.collect()
    LO=split(O,SO,cv2.dilate(red,np.ones((2,2),np.uint8)),'O',BAR);LB=split(B,SB,cv2.dilate(dbl,np.ones((2,2),np.uint8)),'B',BARB)
    for p in P1:
        t=np.zeros(LO.shape,np.uint8);cv2.fillPoly(t,[np.round(p).astype(np.int32)],1);LO[(t>0)&(LB==0)]=1
    for x0,x1,y0,y1 in ((2410,2600,5340,5425),(2410,2480,5590,5665)):
        w=LO[y0:y1,x0:x1];w[(w==0)&(O5[y0:y1,x0:x1]>0)]=5
    LO=post(LO,LB,_a['arr_1']);LB=post(LB,LO,_a['arr_2'])
    aO={1:291,3:1297,4:170,5:125,6:1255,7:165,8:176,9:1186,10:105,11:1785,12:680,13:838,14:272,15:190,16:2530,17:1850,18:840,19:330,20:205,21:430,22:223,23:585,25:825,26:3600,27:555,28:327,29:370,30:52,31:1450,32:3000,33:1903,34:267,35:1390,36:509,37:965,38:1048,39:733,40:1123,42:2160,43:26417,44:520,45:339,46:63}
    aB=dict(zip(range(1,101),[250,332,94,87,190,235,31,61,24,196,350,810,3344,2200,766,166,151,250,1200,56,125,144,1703,60,268,102,15,23,138,90,90,18,300,59,138,103,31,46,16,262,74,4,43,233,10,100,58,37,28,12,107,184,116,45,45,12,186,30,132,42,25,77,36,553,71,210,310,256,724,360,50,504,123,200,595,81,45,124,212,14,70,308,420,2216,242,104,600,21,19,65,220,243,316,220,310,2360,88,43,27,10]))
    for nm,L,t in (('O',LO,aO),('B',LB,aB)):
        q=np.bincount(L.ravel(),minlength=102)*HA; print(nm,' '.join(f"{k}:{q[k]:.0f}/{t[k]}{'' if .8<q[k]/t[k]<1.25 else '!!'}" for k in t))
    print('partial discs O',po,'B',pb)
    np.savez('lab.npz',LO=LO.astype(np.uint8),LB=LB.astype(np.uint8),Sp=Sp)
