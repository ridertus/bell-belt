"""Make the copy that runs as an artifact inside Claude: same code, minus the app shell, with fonts and three.js from a CDN."""
import re,shutil,sys,pathlib
src=pathlib.Path(__file__).resolve().parent.parent;out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
h=(src/'index.html').read_text()
FONT='''<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bai+Jamjuree:wght@500;600;700&family=Saira+Extra+Condensed:wght@700&family=Noto+Sans+JP:wght@700&display=swap" rel="stylesheet">
'''
h=re.sub(r'<!--app-->\n.*?<!--/app-->\n',FONT,h,count=1,flags=re.S)
h=re.sub(r'<!--app-->.*?<!--/app-->\n?','',h,flags=re.S)
h=re.sub(r'<!--three-->.*?<!--/three-->','<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>',h,flags=re.S)
assert 'pwa.js' not in h and 'manifest' not in h
(out/'index.html').write_text(h)
for f in('app.js','coach.js','motion.js','coach-body.json','mali-voice.json'): shutil.copy(src/f,out/f)
