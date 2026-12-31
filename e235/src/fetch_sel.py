"""download the hand-picked E235-0 photos (1280 px), slowly, with author/licence credits"""
import sys; sys.path.insert(0,'src')
from fetch_photos import *
import csv
SEL={'side_tou01':["JR east KuhaE234-1","JR East mohaE234-3 20150419","JR East mohaE235-3 20150419","JR East SahaE235-1 20150419","JR East mohaE235-2 20150419","JR East SahaE234-1 20150419","JR East mohaE235-1 20150419","JR East SahaE235-4620 20150419","JR east KuhaE235-1","JR East mohaE234-1 20150419","JR East mohaE234-2 20150419"],
 'bogie':["JReast-E235-DT80"],
 'exterior':["JR East E235-0 on 8 June 2024-1","JR East E235-0 on 8 June 2024-2","JR East E235-0 on 8 June 2024-3","Series-E235-0 9","E235 01 Hamamatsucho 20161120","JRE-SeriesE235-0","E235 02 at Shinagawa (20230802205557)","E235 19 approaching Takadanobaba (20230806170110)","JR East E235-0 at Harajuku Station 2018-04-04","Series E235 Tou 01 in Shinjuku Station 01","JRE Series-E235 Kuha-E234-34","20230911 JR East E235-0 05 entering Shinagawa Station","E235-0 Series EMU","Yamanote-Line-E235"],
 'roof':["Yamanote Line train passing under Ikebukuro Ohashi 2026-08-09","Daini Nakazato railroad crossing and Yamanote Line E235 series 2025-05-29","Tokyo Station overhead 2020-10-25","JRE Series-E235 Moha-E235-101","JRE Series-E235 Saha-E235-4637"],
 'interior':["JRE Saha-E235-4627 Inside","JRE Kuha-E235-19 7-Long-seat","JRE Moha-E234-82 Inside","JRE-Series-E235 Inside Digital-Signage","JR East E235 series interior 20170817"]}
L=json.load(open('yamanote_photos/list.json')); by={t.split(':',1)[1].rsplit('.',1)[0]:p for t,p in L.items()}
need=[t for ns in SEL.values() for n in ns for t in [next(k for k in L if k.split(':',1)[1].rsplit('.',1)[0]==n)]]
q={"action":"query","format":"json","titles":"|".join(need),"prop":"imageinfo","iiprop":"url|mime|extmetadata","iiurlwidth":1280,"iiextmetadatafilter":"Artist|LicenseShortName|LicenseUrl","iilimit":1}
d=json.loads(get(Y.API+"?"+urllib.parse.urlencode(q))); by={p['title'].split(':',1)[1].rsplit('.',1)[0]:p for p in d['query']['pages'].values()}
rows=[]
for th,names in SEL.items():
    os.makedirs(f'yamanote_photos/{th}',exist_ok=True)
    for n in names:
        p=by[n]; i=p['imageinfo'][0]; f=f'yamanote_photos/{th}/'+re.sub(r'[^\w.-]+','_',n)[:80]+'.jpg'; m=i.get('extmetadata',{}); g=lambda k:Y.clean(m.get(k,{}).get('value'))
        if not os.path.exists(f):
            try: b=get(i.get('thumburl') or i['url']); open(f,'wb').write(b); print('ok',f,len(b)//1024,flush=True)
            except OSError as e: print('FAIL',n,e,flush=True); continue
            time.sleep(3)
        rows.append([f.split('/',1)[1],g('Artist'),g('LicenseShortName'),m.get('LicenseUrl',{}).get('value',''),i.get('descriptionurl','')])
with open('yamanote_photos/credits.csv','w',newline='',encoding='utf-8-sig') as h: w=csv.writer(h); w.writerow(['file','author','license','license_url','source']); w.writerows(rows)
print('DONE',len(rows))
