"""the poses of a shot exactly as in the film: python pilots/laid.py <out.jpg> <shot> <cell width> <x0,y0,x1,y1 of the 704x1280 drawing, or -> <pose> ..."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/pilots',ROOT+'/looks']; os.chdir(ROOT)
import cv2,numpy as np, film_seven as F
out,i,cw,box,*P=sys.argv[1:]; p=F.pic(i); A=F.Puppet(p,i,1.); o=[]
for n in P:
    n="/".join("+".join(x if x=="-" else f"{p}_{x}" for x in y.split("+")) for y in n.split("/")); v=A.view(n,[.5,.4])
    if box!='-': x0,y0,x1,y1=[float(q) for q in box.split(',')]; k=A.k; t=(1280*k-1920)/2; v=v[max(0,round(y0*k-t)):round(y1*k-t),round(x0*k):round(x1*k)]
    w=int(cw); v=cv2.resize(v,(w,round(v.shape[0]*w/v.shape[1])),interpolation=cv2.INTER_AREA); n=n.replace(p+'_',''); cv2.putText(v,n,(6,20),0,.6,(0,0,0),4); cv2.putText(v,n,(6,20),0,.6,(255,255,255),1); o.append(v)
c=max(1,min(len(o),1960//int(cw))); o+=[np.zeros_like(o[0])]*(-len(o)%c); v=np.vstack([np.hstack(o[q:q+c]) for q in range(0,len(o),c)]); cv2.imwrite(out,v,[1,92]); print(v.shape)
