import re,glob,json,base64,io
from fontTools import subset
from fontTools.ttLib import TTFont
L='/home/claude/w/lib/';o=[]
def add(fam,w,data,ur): o.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2');unicode-range:{ur}}}")
for fam,pk,subs,ws in(('Bai Jamjuree','bai-jamjuree',{'thai':'U+0E00-0E7F,U+200C-200D,U+25CC','latin':'U+0000-00FF,U+2013-2026,U+2212'},(500,600,700)),('Saira Extra Condensed','saira-extra-condensed',{'latin':'U+0000-00FF,U+2013-2026,U+2212'},(700,))):
    for w in ws:
        for s,ur in subs.items(): add(fam,w,open(glob.glob(f'{L}*{pk}*/package/files/{pk}-{s}-{w}-normal.woff2')[0],'rb').read(),ur)
txt=json.dumps(json.load(open('mali-voice.json')),ensure_ascii=False)[:0]+''.join(v['ja'] for v in json.load(open('mali-voice.json')).values())+open('app.js').read()
need={ord(c) for c in txt if 0x3000<=ord(c)<=0x30ff or 0x4e00<=ord(c)<=0x9fff or 0xff00<=ord(c)<=0xffef}
P=glob.glob(L+'*noto-sans-jp*/package')[0];css=open(P+'/700.css').read();left=set(need)
for m in re.finditer(r"url\(\./files/([^)]+\.woff2)\)[^;]*;\s*unicode-range:\s*([^;]+);",css):
    cs=set()
    for r in m[2].split(','):
        a=r.strip()[2:].split('-');cs|=set(range(int(a[0],16),int(a[-1],16)+1))
    hit=left&cs
    if not hit: continue
    f=TTFont(P+'/files/'+m[1]);hit&=set(f.getBestCmap())
    if not hit: continue
    left-=hit;op=subset.Options();op.flavor='woff2';op.layout_features=[];s=subset.Subsetter(op);s.populate(unicodes=hit);s.subset(f);b=io.BytesIO();f.flavor='woff2';f.save(b);add('Noto Sans JP',700,b.getvalue(),','.join(f'U+{x:X}' for x in sorted(hit)))
open('fonts/fonts.css','w').write('\n'.join(o));print(len(need),'missing',left,len(o),len('\n'.join(o)))
