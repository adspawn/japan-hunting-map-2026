"""塗りの領域化→丸印の穴埋め→番号ごとに分離→面積照合。結果は lab.npz（LO=保護区, LB=特定猟具, LS=特別保護地区）。"""
import cv2,numpy as np,json,sys
from skimage.segmentation import watershed
from seg import E
HA=8.465**2/1e4
SO={1:[(6507,3061),(6314,3220),(6271,2954)],2:[(5129,4207)],3:[(6937,4369)],4:[(6531,4751)],5:[(6211,5517)],6:[(2163,763)],7:[(2619,823)],8:[(1925,930)],9:[(903,1087)],10:[(2145,1659),(1873,2055),(1958,1812),(1972,2477),(2016,2480),(2080,2465)],11:[(3033,2583)],12:[(3485,2329)],13:[(3967,3003)],14:[(5371,3289)],15:[(5129,3549)],16:[(2706,3574)],17:[(4239,3971)],18:[(3245,3975)],19:[(3103,3921)],20:[(3963,4853)],21:[(8737,3327)],22:[(8551,3681)],23:[(9007,4021),(9221,4210)],24:[(4660,5555),(4745,5490)],25:[(1273,4703)],26:[(2433,5967),(2150,5829)],27:[(4483,5560)],28:[(3437,7181)],29:[(4753,7641)],30:[(4487,8603)],31:[(5295,4529)],32:[(5971,4717)],33:[(5661,4931)],34:[(4041,7247)],35:[(3363,7751),(3297,7541)],36:[(7655,3119),(7759,3721),(7939,3915)],37:[(7415,4161),(7519,4368)],38:[(9171,2947)],39:[(2563,6501)],40:[(4629,6669)],41:[(5241,8867)]}
SB={1:[(6481,4597),(6733,4624)],2:[(7381,4379)],3:[(6973,4759)],4:[(6727,5335)],5:[(7477,5699)],6:[(6917,6715)],7:[(2025,1416),(1976,1497)],8:[(2395,1440),(2496,1532),(2393,1628)],9:[(2809,1483)],10:[(3439,1707)],11:[(2949,3125)],12:[(1939,3265),(2041,3359)],13:[(3725,3011)],14:[(3683,4133)],15:[(9251,3865)],16:[(9151,4403),(8930,4670)],17:[(4611,4785)],18:[(4800,5580),(4700,5535)],19:[(1863,4051)],20:[(1900,4341),(1862,4501)],21:[(1611,4655)],22:[(2391,4743)],23:[(2597,4889)],24:[(2311,5095)],25:[(2503,5309)],26:[(4297,5699)],27:[(3797,6199)],28:[(3879,6357)],29:[(4623,7293)],30:[(5835,4995)],31:[(5835,5479)],32:[(3443,7469)],33:[(3557,8191)],34:[(7583,4249)],35:[(7833,4400)],36:[(7720,4640)],37:[(8185,4489)],38:[(9305,3049)],39:[(8227,4089)],40:[(8497,3875)],41:[(8555,4249)],42:[(2383,2553)],43:[(2027,2735),(2038,2529),(2069,2653)],44:[(2291,6327)],45:[(5083,6263)],46:[(5899,6547)],47:[(2811,2377)]}
AO=dict(zip(range(1,42),[907,278,505,49,38,258,92,58,400,1202,532,62,24,121,325,1,465,24,10,75,1042,387,160,114,267,2202,143,674,210,2405,36,132,8,36,523,1082,512,288,165,942,164]))
AB=dict(zip(range(1,48),[800,193,55,5212,330,527,60,494,18,142,253,160,2657,335,4373,82,159,54,90,87,231,104,13,1347,47,415,434,308,856,250,230,137,133,221,238,239,244,187,38,23,160,38,96,120,242,545,7]))
# 隣り合う区域の境界（印刷の線を読み取ったもの）
CUTO=[[(4585,5567),(4592,5565),(4625,5560),(4662,5583),(4725,5606)]]
CUTB=[[(3698,6160),(3716,6144),(3735,6135),(3764,6124),(3788,6108),(3816,6112)],[(7728,4472),(7759,4463),(7792,4454)],[(7742,4464),(7742,4486)]]
# 赤い網掛け：番号→(x0,y0,x1,y1)。1〜5=県指定 特別保護地区, 11・12=国指定
RED={1:(6215,2930,6410,3110),2:(2420,5650,2580,5890),3:(7800,3740,7990,3930),4:(2180,5790,2330,5900),5:(4440,8860,4720,9060),11:(6330,6220,6700,6620),12:(4930,7050,5050,7330)}
def holes(m,mx):
    n,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4);k=s[:,4]<mx;k[0]=False;return m|k[l].astype(np.uint8)
def keep(m,mn):
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8);k=s[:,4]>=mn;k[0]=False;return k[l].astype(np.uint8)
RINGS=json.load(open('rings.json'));RINGS['P']=[r for r in RINGS['P'] if abs(r[0]-1859)+abs(r[1]-963)>9]  # 松島の地名を丸印と誤検出したもの
def discs(m,S):
    for k,v in {i:[(x,y)] for i,(x,y,_) in enumerate(RINGS['P' if S is SO else 'C'])}.items():
        for x,y in v:
            r=80;y0,x0=max(y-r,0),max(x-r,0);w=m[y0:y+r,x0:x+r];q=np.zeros_like(w);cv2.circle(q,(x-x0,y-y0),40,1,-1);o=np.zeros_like(w);cv2.circle(o,(x-x0,y-y0),46,1,-1);an=(o>0)&(q==0)
            f=(w&an).sum()/an.sum()
            if f>.9:w[q>0]=1
            elif f>.08:
                t=np.zeros_like(w);p=cv2.findNonZero((w&an).astype(np.uint8));cv2.fillPoly(t,[cv2.convexHull(p)],1);w[q>0]=t[q>0];pass
            else:w[q>0]=0
    return m
def digits(f,K):
    """塗りの上に印刷された太い黒文字（メッシュ番号）を埋める"""
    n,l,s,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(K,cv2.MORPH_OPEN,E(2)))
    for i in range(1,n):
        x,y,w,h,ar=s[i]
        if h>60 or w>60:continue
        y0,x0=max(y-9,0),max(x-9,0);q=(l[y0:y+h+9,x0:x+w+9]==i).astype(np.uint8);d=cv2.dilate(q,E(3));an=(cv2.dilate(q,E(7))>0)&(d==0);t=f[y0:y+h+9,x0:x+w+9]
        if an.sum() and t[an].mean()>.55:t[d>0]=1
    return f
def region(f,S,K,other,mx,thin,white,line=None,boxes=()):
    """塗り→領域。境界線（幅約5画素）の中心まで2画素広げる。"""
    f0=keep(cv2.morphologyEx(f,cv2.MORPH_OPEN,E(1)),40);f=digits(f0.copy(),K)
    m=cv2.morphologyEx(f,cv2.MORPH_CLOSE,E(5))&(1-other);m=discs(m,S);m=holes(m,900)
    h=holes(m|other,mx)&(1-other);m=cv2.morphologyEx(h,cv2.MORPH_OPEN,E(3))
    t=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(9))&(1-white)&(1-other)  # 縁にかかった文字による欠けを埋める
    m=holes(cv2.morphologyEx(cv2.morphologyEx(m|t,cv2.MORPH_CLOSE,E(2))&(1-other),cv2.MORPH_OPEN,E(3)),900)
    for x0,y0,x1,y1 in thin:m[y0:y1,x0:x1]|=cv2.morphologyEx(f0[y0:y1,x0:x1],cv2.MORPH_CLOSE,E(5))
    m=cv2.dilate(m,E(2))
    # 線を含めて塗り、線幅の半分だけ縮める（細い部分が欠けないように）。縁の線は小さな塊に限って採用
    q=cv2.erode(cv2.morphologyEx(cv2.morphologyEx(f0|line,cv2.MORPH_CLOSE,E(3)),cv2.MORPH_OPEN,E(3)),E(2))&(1-other)
    if boxes:
        b=np.zeros_like(q)
        for x0,y0,x1,y1 in boxes:b[y0:y1,x0:x1]=1
        q&=b
    n,l,s,_=cv2.connectedComponentsWithStats(q,connectivity=4);t=np.unique(l[m>0]);k=np.zeros(n,np.uint8);k[t]=1;k[0]=0;return holes(m|k[l]|other,mx)&(1-other)
def split(m,S,ink,cut,nm):
    m0=m;m=m.copy()
    for p in cut:cv2.polylines(m,[np.array(p,np.int32)],False,0,3)
    n,l,s,c=cv2.connectedComponentsWithStats(m,connectivity=4);lab=np.zeros(m.shape,np.uint8);sd={}
    for k,v in S.items():
        for x,y in v:
            r=160;y0,x0=max(y-r,0),max(x-r,0);w=l[y0:y+r,x0:x+r];yy,xx=np.nonzero(w)
            if not len(yy):print(nm,k,'領域なし',x,y);continue
            big=s[w[yy,xx],4]>90;d=np.hypot(yy+y0-y,xx+x0-x)+np.where(big,0,1e6);j=d.argmin();sd.setdefault(int(w[yy[j],xx[j]]),[]).append((k,yy[j]+y0,xx[j]+x0))
    for i,v in sd.items():
        x,y,w,h=s[i,:4];q=l[y:y+h,x:x+w]==i;T=lab[y:y+h,x:x+w];ks=sorted({k for k,_,_ in v})
        if len(ks)==1:T[q]=ks[0];continue
        mk=np.zeros(q.shape,np.int32)
        for k,Y,X in v:cv2.circle(mk,(int(X-x),int(Y-y)),3,k,-1)
        mk[~q]=0;e=cv2.GaussianBlur(ink[y:y+h,x:x+w].astype(np.float32),(0,0),1.2);W=watershed((e*50).astype(np.int32),mk,mask=q);T[q]=W[q];print(nm,'分離',ks)
    print(nm,'番号なし',[(round(s[i,4]*HA,1),int(c[i,0]),int(c[i,1])) for i in s[1:,4].argsort()[::-1]+1 if i not in sd and s[i,4]*HA>2.5])
    for _ in range(3):
        d=cv2.dilate(lab,np.ones((3,3),np.uint8));g=(lab==0)&(m0>0)&(m==0);lab[g]=d[g]
    return lab
def report(L,A,nm):
    q=np.bincount(L.ravel(),minlength=60)*HA;print(nm,' '.join(f"{k}:{q[k]:.0f}/{t}{'' if .88<q[k]/t<1.12 else '!!'}" for k,t in A.items()))
if __name__=='__main__':
    z=np.load('cls.npz');P,C,PL,CL,R,BL,K=[z[k] for k in('P','C','PL','CL','R','BL','K')]
    for x,y,_ in RINGS['P']:cv2.circle(PL,(x,y),42,0,-1)
    for x,y,_ in RINGS['C']:cv2.circle(CL,(x,y),42,0,-1)
    LS=np.zeros(P.shape,np.uint8)
    R[6295:6372,6444:6522]=0  # 国指定1の番号枠
    for k,(x0,y0,x1,y1) in RED.items():
        q=cv2.copyMakeBorder(R[y0:y1,x0:x1],20,20,20,20,cv2.BORDER_CONSTANT);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,E(8));q=cv2.erode(cv2.morphologyEx(holes(q,3000),cv2.MORPH_OPEN,E(4)),E(1))[20:-20,20:-20]
        n,l,s,_=cv2.connectedComponentsWithStats(q);LS[y0:y1,x0:x1][l==1+s[1:,4].argmax()]=k
    cv2.fillPoly(LS,[np.array([(6436,6325),(6484,6374),(6470,6400),(6430,6380)],np.int32)],11)  # 番号枠の下の欠けを埋める
    red=((LS>0)&(LS<10)).astype(np.uint8);P=P|red
    W=(cv2.imread('mos.png').min(2)>232).astype(np.uint8)
    N=np.zeros_like(P);N[5470:5600,4640:4765]=cv2.morphologyEx(C[5470:5600,4640:4765],cv2.MORPH_OPEN,E(2))  # 保護区24に囲まれた猟具18
    MP=region(P,SO,K,N,20000,[(9170,4110,9240,4240),(7400,4290,7510,4340),(1860,2380,2120,2520)],W,PL)
    MP[796:822,2528:2559]=1  # 小川島：島名の文字で欠けた所（島全域が区域）
    x0,y0,x1,y1=2685,3550,2730,3600;MP[y0:y1,x0:x1]|=holes(PL[y0:y1,x0:x1]|P[y0:y1,x0:x1],400)
    LO=split(MP,SO,PL,CUTO,'保護区')
    MC=region(C,SB,K,(LO>0).astype(np.uint8),6000,[(3500,8000,3660,8400),(9080,4290,9190,4450),(8800,4580,8990,4830),(2020,2500,2100,2760)],W,CL,[(2420,5160,2620,5400),(2330,2540,2480,2640),(2780,2325,2850,2385),(1820,4330,1960,4540)]);MC&=(LO==0)
    cv2.fillPoly(MC,[np.array([(9196,4290),(9190,4310),(9171,4380),(9144,4423),(9113,4442),(9070,4447),(9070,4480),(9260,4480),(9260,4290)],np.int32)],0)  # 福岡県側の河川
    LB=split(MC,SB,CL,CUTB,'猟具')
    x0,y0,x1,y1=5220,6700,5560,7060;q=holes(cv2.dilate(BL[y0:y1,x0:x1],E(1)),60000);q=cv2.morphologyEx(q,cv2.MORPH_OPEN,E(8));n,l,s,_=cv2.connectedComponentsWithStats(q);LS[y0:y1,x0:x1][l==1+s[1:,4].argmax()]=21
    report(LO,AO,'保護区');report(LB,AB,'猟具');report(LS,{1:70,2:56,3:75,4:17,5:123,11:218,12:57,21:248},'特別・鉛');np.savez('lab.npz',LO=LO,LB=LB,LS=LS)
