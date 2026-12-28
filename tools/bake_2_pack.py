import json,base64,numpy as np
from collections import defaultdict
z=np.load('stage.npz');V=z['V'];M=z['M'];st=json.load(open('stage.json'));gs=st['gs'];R={k:np.array(v) for k,v in st['R'].items()};bones=st['bones']
# split upper arm / forearm for twist: arm2, fore2
W=json.load(open('/home/claude/mh/src/makehuman/data/rigs/default_weights.mhw'))['weights']
for s in 'LR':
    for b,src in(('arm2','upperarm02.'),('fore2','lowerarm02.')):
        bones.append(b+s);c=np.zeros((len(V),1))
        for v,x in W.get(src+s,[]): c[v]+=x
        M=np.hstack([M,c]);M[:,bones.index(b[:-1]+s)]-=c[:,0]
M=np.clip(M,0,None)
body=[f for f in gs['body']];ti=[f for f in gs['helper-tights']]
bi=np.unique(np.concatenate(body))
# weights for tights from nearest body verts
tv=np.unique(np.concatenate(ti))
for v in tv:
    d=((V[bi]-V[v])**2).sum(1);k=np.argsort(d)[:6];w=1/(d[k]+1e-4);M[v]=(M[bi[k]]*w[:,None]).sum(0)/w.sum()
hd=bones.index('head')
def keepb(f):
    c=V[f].mean(0)
    if c[1]<-6.95: return False
    if c[1]>6.35 and M[f][:,hd].mean()>.55: return False
    return True
F=[f for f in body if keepb(f)]
B=[f for f in ti if V[f].mean(0)[1]<-6.35 ]
nb=defaultdict(set)
for f in F+B:
    for i in range(len(f)): nb[f[i]].add(f[(i+1)%len(f)]);nb[f[(i+1)%len(f)]].add(f[i])
P=V.copy()
def smooth(sel,n,a=.5):
    global P
    for _ in range(n):
        Q=P.copy()
        for v in sel: Q[v]=P[v]*(1-a)+P[list(nb[v])].mean(0)*a
        P=Q
fv=np.unique(np.concatenate(F))
torso=[v for v in fv if abs(V[v][0])<1.9 and -0.6<V[v][1]<5.0]
smooth(torso,5,.5)
def normals(P,FF):
    N=np.zeros_like(P)
    for f in FF:
        a,b,c=P[f[0]],P[f[1]],P[f[2]]
        n=np.cross(b-a,c-a)
        if len(f)==4:n=n+np.cross(c-a,P[f[3]]-a)
        for v in f:N[v]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
# boots
bv=np.unique(np.concatenate(B));smooth(bv,3,.5)
N=normals(P,B)
for v in bv:
    y=V[v][1]; P[v]+=N[v]*(.17 if y<-7.2 else .13)
    if P[v][1]<-8.28: P[v][1]=-8.28
N2=normals(P,F)
# suit collar thickness
use=sorted(set(fv)|set(bv));ix={v:i for i,v in enumerate(use)}
T=[]
for f in F+B:
    T.append([ix[f[0]],ix[f[1]],ix[f[2]]])
    if len(f)==4:T.append([ix[f[0]],ix[f[2]],ix[f[3]]])
T=np.array(T)
N=normals(P,F+B);p=P[use];n=N[use];m=M[use];boot=np.array([1 if v in set(bv) else 0 for v in use])
m=m/np.maximum(m.sum(1,keepdims=True),1e-9)
o=np.argsort(-m,1)[:,:4];w=np.take_along_axis(m,o,1);w/=w.sum(1,keepdims=True)
wq=np.round(w*255).astype(int);wq[:,0]+=255-wq.sum(1)
# muscle masks
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
band=lambda x,a,b,s=.35:ss(a-s,a+s,x)*(1-ss(b-s,b+s,x))
bw=lambda *b:sum(m[:,bones.index(k+s)] for k in b for s in('LR' if k not in('abd','mid','chest','pelvis','neck','head') else ['']))
x,y,zc=np.abs(p[:,0]),p[:,1],p[:,2];nz=n[:,2]
fr=ss(-.15,.45,nz);bk=ss(-.15,.45,-nz)
armv=(R['foreL']-R['armL']);
def along(a,b):
    q=p.copy();q[:,0]=x;d=R[b]-R[a];return ((q-R[a])@d)/(d@d)
ta,tf,ts=along('armL','foreL'),along('foreL','handL'),along('shinL','footL')
A0=np.clip(bw('arm','arm2'),0,1);A=np.clip(bw('arm','arm2','fore','fore2','hand','fing','tips','thum'),0,1)
# elbow-side: biceps faces forward/up-front, triceps back
g={}
g['quad']=band(y,-3.0,.05)*fr*ss(.35,.6,x)*(1-A)*(1-(1-ss(.7,1.05,x))*ss(-1.7,-.9,y))
g['ham']=band(y,-3.0,-.6)*bk*(1-A)
g['glute']=band(y,-.35,1.5,.3)*bk*ss(.1,.35,x)*(1-A)
g['calf']=band(y,-5.9,-3.7)*bk
g['abs']=band(y,.75,3.1,.3)*fr*(1-ss(.75,1.15,x))*(1-A)
g['obl']=band(y,.9,3.0,.3)*ss(.75,1.1,x)*(1-A)*ss(-.6,.1,nz)
g['lowb']=band(y,1.2,2.9,.3)*bk*(1-ss(.7,1.1,x))*(1-A)
g['chest']=band(y,3.5,4.75,.3)*fr*ss(.08,.25,x)*(1-ss(1.7,2.1,x))*(1-A*.7)
g['back']=band(y,2.8,5.0,.35)*bk*(1-A*.8)*ss(.06,.2,x)
g['delt']=ss(.35,.75,bw('arm','arm2','clav'))*band(ta,-.35,.36,.1)*ss(1.6,1.95,x)
g['bi']=A0*band(ta,.36,.93,.07)*fr
g['tri']=A0*band(ta,.36,.95,.07)*bk
g['farm']=np.clip(bw('fore','fore2'),0,1)*band(tf,.08,.72,.08)
mk=list(g);G=np.stack([g[k] for k in mk],1);G=np.pad(G,((0,0),(0,16-len(mk))));G[boot>0]=0
# smooth masks a little
lo,hi=p.min(0),p.max(0)
q=np.round((p-lo)/(hi-lo)*65535).astype('<u2')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
out={'about':'Human base mesh and rig: MakeHuman, CC0. Reshaped, re-dressed and re-rigged for this app.','n':len(p),'t':len(T),'lo':lo.round(4).tolist(),'hi':hi.round(4).tolist(),'bones':bones,'joints':{k:v.round(4).tolist() for k,v in R.items()},'muscles':mk,'pos':b64(q),'skin':b64(o.astype('u1')),'wt':b64(wq.astype('u1')),'mus':b64(np.round(G*255).astype('u1')),'boot':b64(boot.astype('u1')),'tri':b64(T.astype('<u2'))}
json.dump(out,open('/home/claude/w/coach-body.json','w'),indent=0)
import os;print(len(p),len(T),os.path.getsize('/home/claude/w/coach-body.json'),lo,hi,len(bones))
