import cv2,numpy as np,json,pickle
G=json.load(open('geo.json')); RES=9.525
XMIN,YMAX=-95500,128500; W,H=12400,14200   # EPSG:6670 mosaic
EX={3:[(100,95,505,550),(535,135,960,545),(115,2610,475,2875)],4:[(380,60,985,475)],5:[(680,90,1090,545)],
6:[(70,1060,480,1515),(150,145,580,520)],7:[(245,90,665,540),(1120,90,1480,505)],9:[(0,0,2339,138)],10:[(0,0,2339,138)],
11:[(1760,208,2170,660)],12:[(75,1062,476,1516)],14:[(1832,1314,2238,1764)],16:[(1825,2748,2238,3195)],17:[(95,98,500,550),(100,2765,685,3100)]}
def classes(im):
    b,g,r=[im[...,i].astype(np.int16) for i in range(3)]
    org=((r-b>50)&(r-g>38)&(r>150)&(g>85)&(b<165)).astype(np.uint8)
    blu=((b-r>40)&(b-g>30)&(g-r<34)&(g<185)&(b>125)&(r>60)).astype(np.uint8)
    red=((r-g>90)&(r-b>75)&(g<125)).astype(np.uint8)           # red lines
    pur=((r-g>45)&(b-g>25)&(r-b>-25)&(r-b<75)&(g<190)).astype(np.uint8)
    dbl=((b-r>50)&(r<90)).astype(np.uint8)
    drk=((np.maximum(np.maximum(r,g),b)<110)).astype(np.uint8)
    return org,blu,red,pur,dbl,drk
def A(p):
    g=G[str(p)];M=np.array(g['M']);X0=g['X0']
    # page px = [X-X0x,Y-X0y,1]@M ; mosaic px u=(X-XMIN)/RES, v=(YMAX-Y)/RES
    a=np.zeros((2,3))
    for k in (0,1):
        a[k]=[M[0,k]*RES,-M[1,k]*RES,M[2,k]+M[0,k]*(XMIN-X0[0])+M[1,k]*(YMAX-X0[1])]
    return a
def load(p):
    im=cv2.imread(f"full/{G[str(p)]['file']}.jpg"); im[:60]=255; im[3236:]=255
    for x0,y0,x1,y1 in EX.get(p,[]): im[y0:y1,x0:x1]=255
    return im
if __name__=='__main__':
    mos=np.full((H,W,3),255,np.uint8); cls=[np.zeros((H,W),np.uint8) for _ in range(6)]
    for p in range(3,18):
        im=load(p); a=A(p)
        w=cv2.warpAffine(im,a,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
        m=(w.min(2)<250); mos[m]=w[m]
        for k,c in enumerate(classes(im)):
            cls[k]|=cv2.warpAffine(c,a,(W,H),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
    cv2.imwrite('mos.png',mos,[cv2.IMWRITE_PNG_COMPRESSION,1])
    np.savez('cls.npz',*cls)
    cv2.imwrite('mos_s.jpg',cv2.resize(mos,(W//8,H//8),interpolation=cv2.INTER_AREA))
