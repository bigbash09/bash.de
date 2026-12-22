"""Close hairline cracks: where a corner of one surface touches the middle of another's edge, give that edge a matching corner.
Works on a finished .edhroom file, so light maps stay valid.   stitch(in, out)"""
import json, struct, numpy as np
from scipy.spatial import cKDTree
def fix(V,subs,tol=5e-4,least=.12):
    V=V.copy(); V[:,:3]=V[:,:3].astype(np.float64).round(5); P=np.unique(V[:,:3],axis=0); tree=cKDTree(P); new=[]; out=[]; n=len(V); cache={}
    def on(a,b):
        A,B=V[a,:3].astype(float),V[b,:3].astype(float); l=np.linalg.norm(B-A)
        if l<least: return []
        k=np.array(tree.query_ball_point((A+B)/2,l/2),int)
        if not len(k): return []
        w=P[k]-A; t=w@((B-A)/l); r=np.linalg.norm(w-t[:,None]*((B-A)/l),axis=1); ok=(r<tol)&(t>.002)&(t<l-.002); o=np.argsort(t[ok]); return [(float(x)/l,P[k][ok][j]) for j,x in zip(o,t[ok][o])]
    def vert(a,b,t,p):
        nonlocal n
        key=(a,b,round(t,6)) if a<b else (b,a,round(1-t,6))
        if key not in cache: r=V[a]*(1-t)+V[b]*t; r[:3]=p; r[3:6]/=max(np.linalg.norm(r[3:6]),1e-6); new.append(r); cache[key]=n; n+=1
        return cache[key]
    for tris in subs:
        T=[]
        for t in tris.tolist():
            pts=[[(k,vert(t[i],t[(i+1)%3],k,p)) for k,p in on(t[i],t[(i+1)%3])] for i in range(3)]; Q=[(t,[[v for _,v in e] for e in pts])]
            while Q:
                (a,b,c),(ab,bc,ca)=Q.pop()
                if ab: k=len(ab)//2; m=ab[k]; Q+=[((a,m,c),(ab[:k],[],ca)),((m,b,c),(ab[k+1:],bc,[]))]
                elif bc: Q.append(((b,c,a),(bc,ca,ab)))
                elif ca: Q.append(((c,a,b),(ca,ab,bc)))
                else: T.append((a,b,c))
        out.append(np.array(T,np.uint32))
    return (np.vstack([V,np.array(new,V.dtype)]) if new else V),out,len(new)
def stitch(src,dst):
    b=open(src,'rb').read(); n=struct.unpack('<i',b[8:12])[0]; d=json.loads(b[12:12+n]); st=12+n; buf=[]; off=0
    def put(a):
        nonlocal off
        x=a.tobytes(); buf.append(x); o=off; off+=len(x); return o
    for m in d['meshes']:
        V=np.frombuffer(b,np.float32,m['verts']*11,st+m['vo']).reshape(-1,11); T=[np.frombuffer(b,np.uint32,s['count'],st+s['io']).reshape(-1,3) for s in m['subs']]
        if m['lightmap'] and len(V)<60000: V,T,k=fix(V,T); print(m['name'],'corners added',k)
        m['verts']=len(V); m['vo']=put(V.astype(np.float32))
        for s,t in zip(m['subs'],T): s['count']=int(t.size); s['io']=put(t)
    j=json.dumps(d).encode(); j+=b' '*(-len(j)%4); open(dst,'wb').write(b'EDHR'+struct.pack('<ii',1,len(j))+j+b''.join(buf))
if __name__=='__main__': import sys; stitch(*sys.argv[1:3])
