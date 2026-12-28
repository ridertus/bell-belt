import json,re,base64,numpy as np
D='/home/claude/mh/src/makehuman/data/'
V=[];F=[];G=[];g=None;names=[]
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]; names.append(g)
    elif p[0]=='f': F.append([int(x.split('/')[0])-1 for x in p[1:]]);G.append(g)
V=np.array(V)
def tgt(f,w):
    for l in open(D+'targets/macrodetails/'+f+'.target'):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
tgt('asian-male-young',.6);tgt('caucasian-male-young',.4)
tgt('universal-male-young-averagemuscle-averageweight',.35);tgt('universal-male-young-maxmuscle-averageweight',.65)
tgt('proportions/male-young-averagemuscle-averageweight-idealproportions',.35);tgt('proportions/male-young-maxmuscle-averageweight-idealproportions',.5)
sk=json.load(open(D+'rigs/default.mhskel'))
J={k:V[v].mean(0) for k,v in sk['joints'].items()}
B=sk['bones'];head=lambda b:J[B[b]['head']];tail=lambda b:J[B[b]['tail']]
W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
bones=['pelvis','abd','mid','chest','neck','head']+[b+s for s in 'LR' for b in ['clav','arm','fore','hand','fing','tips','thum','thigh','shin','foot','toe']]
def mp(b):
    s=b[-1] if b[-2:] in('.L','.R') else '';n=b[:-2] if s else b
    if n in('root','pelvis'): return 'pelvis'
    if n in('spine05','spine04'):return 'abd'
    if n=='spine03':return 'mid'
    if n in('spine02','spine01','breast'):return 'chest'
    if n.startswith('neck'):return 'neck'
    if n in('clavicle','shoulder01'):return 'clav'+s
    if n.startswith('upperarm'):return 'arm'+s
    if n.startswith('lowerarm'):return 'fore'+s
    if n=='wrist' or n.startswith('metacarpal') or n=='finger1-1':return 'hand'+s
    if re.match(r'finger[2-5]-1',n):return 'fing'+s
    if n.startswith('finger1'):return 'thum'+s
    if n.startswith('finger'):return 'tips'+s
    if n.startswith('upperleg'):return 'thigh'+s
    if n.startswith('lowerleg'):return 'shin'+s
    if n=='foot':return 'foot'+s
    if n.startswith('toe'):return 'toe'+s
    return 'head'
M=np.zeros((len(V),len(bones)))
for b,w in W.items():
    i=bones.index(mp(b))
    for v,x in w: M[v,i]+=x
gs=dict()
for f,g in zip(F,G): gs.setdefault(g,[]).append(f)
for g,fs in gs.items():
    if not g.startswith('joint'):
        vs=np.unique(np.concatenate([np.array(f) for f in fs])); print(g,len(fs),len(vs),V[vs].min(0).round(2),V[vs].max(0).round(2),'nw',(M[vs].sum(1)<.5).sum())
R={}
for s in 'LR':
    R.update({'clav'+s:head('clavicle.'+s),'arm'+s:head('upperarm01.'+s),'fore'+s:head('lowerarm01.'+s),'hand'+s:head('wrist.'+s),'fing'+s:(head('finger2-1.'+s)+head('finger3-1.'+s)+head('finger4-1.'+s)+head('finger5-1.'+s))/4,'tips'+s:(head('finger2-2.'+s)+head('finger3-2.'+s)+head('finger4-2.'+s)+head('finger5-2.'+s))/4,'end'+s:tail('finger3-3.'+s),'thum'+s:head('finger1-2.'+s),'thend'+s:tail('finger1-3.'+s),'kn2'+s:head('finger2-1.'+s),'kn5'+s:head('finger5-1.'+s),'thigh'+s:head('upperleg01.'+s),'shin'+s:head('lowerleg01.'+s),'foot'+s:head('foot.'+s),'toe'+s:head('toe2-1.'+s),'toend'+s:tail('toe2-3.'+s)})
R.update({'pelvis':head('root'),'abd':head('spine05'),'mid':head('spine03'),'chest':head('spine02'),'neck':head('neck01'),'head':head('head'),'top':tail('head')})
for k,v in R.items(): print(k,v.round(2))
np.savez('stage.npz',V=V,M=M); json.dump({'gs':gs,'R':{k:v.tolist() for k,v in R.items()},'bones':bones},open('stage.json','w'))
