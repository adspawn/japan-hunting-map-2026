import cv2,numpy as np
M=cv2.imread('mos.png');H,W=M.shape[:2];a=[np.zeros((H,W),np.uint8) for _ in range(3)]
for y in range(0,H,1000):
    b,g,r=[M[y:y+1000,:,i].astype(np.int16) for i in range(3)]
    a[0][y:y+1000]=(b-r>45)&(b-g>33)&(g-r<58)&(g<172)&(b>150)
    a[1][y:y+1000]=(r-b>30)|(np.maximum(np.maximum(b,g),r)<120)
    a[2][y:y+1000]=r<175
np.savez('aux0.npz',*a)
