"""Every pose of these shots, close to the eyes, exactly as it comes into the film (patched lids and ghost rings cannot be seen on small sheets):
python looks/faces.py <out.jpg> <channel> <shots,with,commas>"""
import os, sys; R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [f"{R_}/pilots", f"{R_}/looks"]
import cv2,numpy as np, film_seven as F, moves, eyes
out,ch,shots=sys.argv[1:4]; rows=[]
F.cuts(ch)
for i in shots.split(','):
    p=F.pic(i); C=F.CUT.get(i,{}); plans=[C.get('plan') or {**moves.RING,**moves.BEETHOVEN}[i][1]]+[C.get('again',{}).get(c[5]) or moves.AGAIN[c[5]] for c in F.cuts(ch) if c[0]==i and c[5]]
    names=[]; [names.append(n) for pl in plans for n in (x.rsplit(':',1)[0] for x in pl.split()) if n not in names]
    if '-' not in names: names=['-']+names
    P=F.Puppet(p,i); K=eyes.known().get(p); full=lambda n:'/'.join('+'.join(x if x=='-' or '_' in x else f'{p}_{x}' for x in y.split('+')) for y in n.split('/')); spec=F.poses(i)
    def home(n): return all(x=='-' or (K is not None if isinstance(spec.get(x[len(p)+1:]),dict) and x.startswith(p+'_') else os.path.exists(f'{F.IN}/pic_{x}.jpg')) for y in n.split('/') for x in y.split('+'))
    if K:
        k=P.k; off=(round(P.small.shape[0]*k)-F.H)//2; x0=min(e[0]-1.6*e[2] for e in K)*k; x1=max(e[0]+1.6*e[2] for e in K)*k; y0=min(e[1]-2*e[3] for e in K)*k-off; y1=max(e[1]+2*e[3] for e in K)*k-off
        c=(x0+x1)/2; w=max(x1-x0,(y1-y0)*1.0,300); x0,x1=max(0,int(c-w/2)),min(F.W,int(c+w/2)); y0,y1=max(0,int(y0)),min(F.H,int(y1))
    else: x0,x1,y0,y1=0,F.W,0,F.H
    row=[]
    for n in names:
        if not home(full(n)): continue
        v=P.pose(full(n))[y0:y1,x0:x1]; v=cv2.resize(v,(round(v.shape[1]*330/v.shape[0]),330),interpolation=cv2.INTER_AREA if v.shape[0]>330 else cv2.INTER_CUBIC).copy(); cv2.putText(v,f'{i} {n}',(5,20),0,.6,(0,0,0),4); cv2.putText(v,f'{i} {n}',(5,20),0,.6,(255,255,255),1); row.append(v)
    line=[]; wsum=0
    for v in row:
        if wsum+v.shape[1]>2000 and line: rows.append(np.hstack(line)); line=[]; wsum=0
        line.append(v); wsum+=v.shape[1]
    rows.append(np.hstack(line))
m=max(r.shape[1] for r in rows); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(r,0,4,0,m-r.shape[1],cv2.BORDER_CONSTANT,value=(40,40,40)) for r in rows]),[1,92]); print(len(rows),m)
