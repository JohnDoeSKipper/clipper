"""python pilots/changed.py <channel> <folder> [max shots]: films every shot that is complete and has changed since it was last filmed into this folder"""
import sys,os,json,glob,hashlib; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/pilots',ROOT+'/looks']; os.chdir(ROOT)
import film_seven as F, moves, eyes, inspect, tricks
ch,out=sys.argv[1:3]; top=int(sys.argv[3]) if len(sys.argv)>3 else 99; os.makedirs(out,exist_ok=True); S=f'{out}/sig.json'; sig=json.load(open(S)) if os.path.exists(S) else {}; K=eyes.known(); E=json.load(open('looks/eyes.json')); by={}
for c in F.cuts(ch): by.setdefault(c[0],[]).append(c)
todo=[]; wait=[]
for i,C in by.items():
    p=F.pic(i); o=F.CUT.get(i,{}); spec=F.poses(i); files=[f'{F.IN}/pic_{p}.jpg']; used={}; plans=[]
    for c in C:
        key=c[5]; plan=(o.get('again',{}).get(key) or moves.AGAIN[key]) if key else o.get('plan') or {**moves.RING,**moves.BEETHOVEN}[i][1]; plans.append((plan,c[1:5],F.AT.get(key)))
        for t in plan.split():
            for y in t.rsplit(':',1)[0].split('/'):
                for x in y.split('+'):
                    if x=='-': continue
                    e=spec.get(x)
                    if isinstance(e,dict): used[x]=repr(e); files+= [f"{F.IN}/pic_{e[q]}.jpg" for q in ('empty','plate') if e.get(q)]; files+= ['EYES'] if 'do' not in e and p not in K else []
                    else: files.append(f'{F.IN}/pic_{p}_{x}.jpg')
    miss=[f for f in files if not os.path.exists(f)]
    if miss: wait.append(i+':'+','.join(sorted({os.path.basename(m)[4:-4] or m for m in miss}))); continue
    h=hashlib.md5(); [h.update(open(f,'rb').read()) for f in sorted(set(files))]; h.update(repr((plans,sorted(used.items()),o,E.get(p),json.load(open('looks/boxes.json')).get(i))).encode()); h=h.hexdigest()
    if sig.get(i)!=h: todo.append((i,h))
todo=todo[:top]; print(len(by),'shots,',len(todo),'to film:',*[i for i,_ in todo]); print('waiting:',*wait,flush=True)
for i,h in todo:
    try: F.frames(ch,out,i)
    except Exception as x: print('!! '+i,repr(x)[:300],flush=True); continue
    sig=json.load(open(S)) if os.path.exists(S) else {}; sig[i]=h; json.dump(sig,open(S,'w'))
print('DONE',flush=True)
