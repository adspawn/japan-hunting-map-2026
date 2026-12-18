"""3ページをEPSG:6670・8.465m/画素のモザイクにする（p3を優先し、重なりはp2/p4で補う）。"""
import cv2,numpy as np,json
RES=8.465;XMIN,YMAX=-123500,73500;W,H=10400,9400
G=json.load(open('geo.json'))
EX={2:[(0,0,2480,1820),(1330,1820,2480,2306),(1566,2306,2480,2885),(0,3446,2480,3508)],
    3:[(66,400,295,650),(0,2425,804,3508),(0,0,2480,62),(0,3446,2480,3508)],
    4:[(1708,2255,2480,3360),(640,2790,1205,2955)]}
def maps(p):
    g=G[str(p)];C=np.array(g['C']);x=(XMIN+np.arange(W)*RES-g['X0'][0])/1e4;y=((YMAX-np.arange(H)*RES-g['X0'][1])/1e4)[:,None]
    return [(C[0,k]+C[1,k]*x+C[2,k]*y+C[3,k]*x*x+C[4,k]*x*y+C[5,k]*y*y).astype(np.float32) for k in (0,1)]
def frame(p):  # 図郭の内側（p4は上辺が段違い）
    m=np.zeros((3508,2480),np.uint8)
    if p==2:m[1820:3444,62:2418]=1
    if p==3:m[62:3444,62:2418]=1
    if p==4:m[0:3508,62:2420]=1
    for x0,y0,x1,y1 in EX[p]:m[y0:y1,x0:x1]=0
    return m
if __name__=='__main__':
    mos=np.full((H,W,3),255,np.uint8);src=np.zeros((H,W),np.uint8)
    for p in (4,2,3):
        im=cv2.imread(f'{p:02d}.jpeg');mx,my=maps(p)
        w=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderValue=(255,)*3);m=cv2.remap(frame(p),mx,my,cv2.INTER_NEAREST,borderValue=0)>0
        mos[m]=w[m];src[m]=p
    cv2.imwrite('mos.png',mos,[cv2.IMWRITE_PNG_COMPRESSION,1]);cv2.imwrite('src.png',src)
    s=cv2.resize(mos,None,fx=.2,fy=.2,interpolation=cv2.INTER_AREA);cv2.imwrite('mos_s.jpg',s)
