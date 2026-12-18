"""色分類。塗りは半透明なので、明るさではなくRGB比で見る（道路や等高線の上でも判定できる）。番号の丸印も検出。"""
import cv2,numpy as np,json
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def classes(M):
    b,g,r=[M[...,i].astype(np.float32)+1 for i in range(3)]
    U=lambda m:m.astype(np.uint8);cy=r/g;bg=b/g
    C=U((cy>.72)&(cy<.86)&(abs(bg-1)<.035)&(g>85))|U((r/b>.62)&(r/b<.74)&(g/b>.81)&(g/b<.9)&(b>100))
    P=U((g/r>.72)&(g/r<.88)&(b/r>.84)&(b/r<.96)&(r>85))|U((g/b>.69)&(g/b<.83)&(r/b>.89)&(r/b<1.0)&(b>85))|U((g/b>.86)&(g/b<.925)&(abs(r/b-1)<.03)&(b>120))  # 最後は保護区内の水面
    CL=U((r<150)&(g>215)&(b>215));PL=U((g<150)&(r>215)&(b>190))
    R=U((r>190)&(g<130)&(b<130));BL=U((b>170)&(r<110)&(g<190)&(b-g>35))
    K=U(np.maximum(np.maximum(r,g),b)<70)
    return C,P,CL,PL,R,BL,K
def rings(L):  # 丸印は半径約35画素。半分の解像度で探す
    f=cv2.resize(L.astype(np.float32),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);S=48;yy,xx=np.mgrid[:S,:S]-S/2+.5;R=np.hypot(yy,xx);best=None
    for q in (15,16,17,18,19):
        t=(abs(R-q)<1.).astype(np.float32);t/=t.sum();i=((R<q-2.5)&(R>q-4.5)).astype(np.float32);i/=i.sum()
        s=cv2.filter2D(f,-1,t)-.7*cv2.filter2D(f,-1,i);best=s if best is None else np.maximum(best,s)
    pk=(best>.42)&(best==cv2.dilate(best,np.ones((21,21))))
    return [(int(x)*2+1,int(y)*2+1,round(float(best[y,x]),2)) for y,x in zip(*np.nonzero(pk))]
if __name__=='__main__':
    M=cv2.imread('mos.png');c=classes(M);np.savez('cls.npz',**dict(zip(('C','P','CL','PL','R','BL','K'),c)))
    d={'P':rings(c[3]),'C':rings(c[2])};json.dump(d,open('rings.json','w'))
    for k in d:print(k,len(d[k]),' '.join(f'{x},{y}' for x,y,_ in d[k]))
