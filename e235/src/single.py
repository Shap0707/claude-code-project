"""one self-contained HTML of the viewer (no network, no server). usage: single.py ESBUILD OUT.html"""
import shutil,sys,os,json,subprocess,base64,re,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=R+'/web'; esb,out=sys.argv[1:3]
b64=lambda f:base64.b64encode(open(f'{W}/{f}','rb').read()).decode()
s=open(W+'/viewer.js').read()
def sub(a,b):
    global s
    assert a in s,a[:80]; s=s.replace(a,b)
a=s.index("  const r = await fetch('model.json');"); e=s.index("  $('msg').textContent = '仕上げています';"); s=s[:a]+"  await new Promise(r => setTimeout(r, 60)); document.querySelector('#bar i').style.width = '100%'; $('pct').textContent = '';\n"+s[e:]
sub("atob(JSON.parse(await new Blob(parts).text()).glb)","atob($('model').textContent)"); s=re.sub(r"const SIZE = [\d.]+e6;","",s,count=1)
sub("const file = n => n, json = async n => { const r = await fetch(n); if (!r.ok) throw Error(n + ' ' + r.status); return r.json(); };","const file = n => $('f:' + n).textContent, json = async n => JSON.parse(file(n));")
d=tempfile.mkdtemp(); open(d+'/v.js','w').write(s); [shutil.copy(f'{W}/{f}',d) for f in os.listdir(W) if f.endswith('.js') and f!='viewer.js']
subprocess.run([esb,d+'/v.js','--bundle','--minify','--format=iife','--target=es2020','--charset=utf8',f'--alias:three={W}/three/build/three.module.js',f'--alias:three/addons={W}/three/jsm','--outfile='+d+'/b.js','--log-level=warning'],check=True)
js=open(d+'/b.js').read().replace('</script','<\\/script')
h=open(W+'/index.html').read(); h=re.sub(r'<script type="importmap">.*?</script>\n?','',h,flags=re.S)
mime={'jpg':'data:image/jpeg;base64,','png':'data:image/png;base64,'}
rt=sorted(f for f in os.listdir(W) if f.endswith('.jpg') or f.endswith('.json') and f!='model.json')+['route/'+f for f in sorted(os.listdir(W+'/route'))]
data=''.join(f'<script type="text/plain" id="{i}">{t}</script>\n' for i,t in [('model',json.load(open(W+'/model.json'))['glb'])]+[('f:'+f,open(f'{W}/{f}').read().replace('</','<\\/') if f.endswith('.json') else mime[f[-3:]]+b64(f)) for f in rt])
t='<script type="module" src="viewer.js"></script>'; assert t in h; h=h.replace(t,data+'<script>/* three.js r180, MIT License, (c) three.js authors */\n'+js+'</script>'); open(out,'w').write(h); print(out,round(len(h.encode())/1e6,1),'MB')
