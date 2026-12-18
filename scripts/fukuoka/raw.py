import cv2,numpy as np,sys
m=cv2.imread('mos.png');T=[]
for a in sys.argv[2:]:
    x,y,w,h=map(int,a.split(','));c=m[y:y+h,x:x+w];k=1000/w;d=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for i in range(0,10):
        X=i*100;cv2.line(d,(X,0),(X,8),(0,0,0),2);cv2.putText(d,str(X),(X+3,18),0,.45,(0,0,0),1)
    for Y in range(0,d.shape[0],100): cv2.line(d,(0,Y),(8,Y),(0,0,0),2);cv2.putText(d,str(Y),(10,Y+5),0,.45,(0,0,0),1)
    T.append(d);print(a,d.shape,'k',k)
for i,d in enumerate(T): cv2.imwrite(sys.argv[1]+f'{i}.png',d)
