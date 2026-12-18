"""確認用：モザイク座標(x y 半径)を並べて表示。--labで抽出結果の輪郭を重ねる。"""
import cv2,numpy as np,sys
a=[x for x in sys.argv[1:] if x!='--lab'];M=cv2.imread('mos.png')
L=np.load('lab.npz') if '--lab' in sys.argv else None;V=[]
for i in range(0,len(a),3):
    x,y,r=map(int,a[i:i+3]);x0,y0=max(x-r,0),max(y-r,0);c=M[y0:y+r,x0:x+r];k=700/c.shape[1];c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    if L is not None:
        for n,col in (('LO',(0,0,0)),('LB',(0,120,0)),('LS',(255,0,0))):
            w=L[n][y0:y+r,x0:x+r]
            for v in np.unique(w)[1:]:
                m=cv2.resize((w==v).astype(np.uint8),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_NEAREST)
                cv2.drawContours(c,cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0],-1,col,2)
                ys,xs=np.nonzero(m)
                if len(ys):cv2.putText(c,f'{n[1]}{v}',(int(xs.mean())-20,int(ys.mean())+30),0,.9,col,2)
    c=cv2.copyMakeBorder(c,0,max(0,700-c.shape[0]),0,0,cv2.BORDER_CONSTANT)[:700];cv2.putText(c,f'{x},{y},{r}',(5,20),0,.6,(0,0,255),2);V.append(c)
while len(V)%3:V.append(np.zeros((700,700,3),np.uint8))
cv2.imwrite('v.jpg',np.vstack([np.hstack(V[i:i+3]) for i in range(0,len(V),3)]),[1,88])
