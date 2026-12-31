"""python pilots/mids.py <out> <channel> <film.mp4> <cell w> <cols> [from] [to]: the middle of every cut of the finished film, with captions"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/pilots',ROOT+'/looks']; os.chdir(ROOT)
import cv2,numpy as np, film_seven as F
out,ch,f,w,c=sys.argv[1:6]; w=int(w); c=int(c); R=F.fps(ch); a0=float(sys.argv[6]) if len(sys.argv)>6 else 0; a1=float(sys.argv[7]) if len(sys.argv)>7 else 1e9
V=cv2.VideoCapture(f); T=[((a+b)/2,i+('*' if k else '')) for i,u,z,a,b,k in F.cuts(ch) if a0<=a<a1]; tot=F.words(ch)["total"]
if a1>1e8: T.append((tot-.9,'end'))
I=[]; want={round(t*R):n for t,n in T}; n=-1; last=max(want)
while n<last:
    ok=V.grab(); n+=1
    if not ok: break
    if n in want:
        _,v=V.retrieve(); v=cv2.resize(v,(w,round(w*16/9)),interpolation=cv2.INTER_AREA); s=f'{want[n]} {n/R:.1f}'; cv2.putText(v,s,(3,14),0,.42,(0,0,0),3); cv2.putText(v,s,(3,14),0,.42,(255,255,255),1); I.append(v)
I+=[np.zeros_like(I[0])]*(-len(I)%c); cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,90]); print(len(I))
