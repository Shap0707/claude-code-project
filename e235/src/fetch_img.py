import sys; sys.path.insert(0,'src')
import hashlib,json,os,re,time,urllib.parse
from fetch_photos import get
src=open('src/fetch_sel.py').read(); exec(src[src.index('SEL='):src.index("L=json")])
L=json.load(open('yamanote_photos/list.json')); full={k.split(':',1)[1].rsplit('.',1)[0]:k.split(':',1)[1] for k in L}
for th,ns in SEL.items():
    os.makedirs(f'yamanote_photos/{th}',exist_ok=True)
    for n in ns:
        f=f'yamanote_photos/{th}/'+re.sub(r'[^\w.-]+','_',n)[:80]+'.jpg'
        if os.path.exists(f): continue
        t=full[n].replace(' ','_'); h=hashlib.md5(t.encode()).hexdigest(); q=urllib.parse.quote(t)
        try: b=get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/1280px-{q}'); open(f,'wb').write(b); print('ok',f,len(b)//1024,flush=True)
        except Exception as e: print('FAIL',n,e,flush=True)
        time.sleep(4)
print('DONE')
