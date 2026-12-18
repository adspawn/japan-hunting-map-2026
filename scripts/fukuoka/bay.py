import cv2,json,numpy as np,sys
sys.path.insert(0,'s');import tkyg
from shapely.geometry import shape
from pyproj import Transformer
fw=Transformer.from_crs(6668,6670,always_xy=True);M=cv2.imread('mos.png')
def P(r):
    r=np.array(r);lo,la=tkyg.inv(r[:,0],r[:,1]);x,y=fw.transform(lo,la);return np.c_[(np.array(x)+95500)/9.525,(128500-np.array(y))/9.525]
F=json.load(open('f.json'))
def view(out,x0,x1,y0,y1,k):
    c=cv2.resize(M[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);o=c.copy()
    for st,n,g in F:
        for p in g['coordinates']:
            Q=[((P(r)-[x0,y0]+.5)*k).round().astype(np.int32) for r in p];cv2.fillPoly(o,Q,{'ho':(0,255,255),'ju':(0,255,0)}.get(st,(255,0,255)))
    c=cv2.addWeighted(c,.6,o,.4,0)
    for st,n,g in F:
        for p in g['coordinates']:
            for r in p: cv2.polylines(c,[((P(r)-[x0,y0]+.5)*k).round().astype(np.int32)],True,(0,0,0) if st=='ho' else (200,0,200),1,cv2.LINE_AA)
    cv2.imwrite(out,c)
if __name__=='__main__':
    view('bay.png',1900,5300,4700,8000,.42)
    for st,n,g in F:
        if '保護区43' in n:
            print([len(p) for p in g['coordinates']],[[round(shape({'type':'Polygon','coordinates':[r]}).area*1.03e6) for r in p] for p in g['coordinates']])
