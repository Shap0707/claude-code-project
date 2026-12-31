"""Runs the user's yamanote_photos.py with patience for Commons' "too busy" / 429 answers,
and lists the E235-0 (Yamanote) categories when full-text search is unavailable."""
import sys, json, time, urllib.parse, urllib.error, re, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import yamanote_photos as Y
raw=Y.urllib.request.urlopen
def get(url):
    for k in range(9):
        try:
            with raw(Y.urllib.request.Request(url,headers={"User-Agent":Y.UA}),timeout=60) as r: b=r.read()
            if b[:9]==b'{"error":': raise OSError(json.loads(b)["error"]["code"])
            return b
        except urllib.error.HTTPError as e:
            if e.code not in(429,500,502,503,504): raise
            ra=e.headers.get("Retry-After",""); w=int(ra) if ra.isdigit() else 0; print('   ',e.code,'retry-after',ra,flush=True)
        except OSError as e: w=0; print('   ',str(e)[:80],flush=True)
        time.sleep(min(120,max(w,8*(k+1))))
    raise OSError('gave up')
def cat(name,limit):
    p={"action":"query","format":"json","generator":"categorymembers","gcmtitle":"Category:"+name,"gcmtype":"file","gcmlimit":min(limit,200),"prop":"imageinfo","iiprop":"url|mime|extmetadata","iiurlwidth":1280,"iiextmetadatafilter":"Artist|LicenseShortName|LicenseUrl"}
    d=json.loads(get(Y.API+"?"+urllib.parse.urlencode(p))); return sorted(d.get("query",{}).get("pages",{}).values(),key=lambda q:q["title"])
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); lst={}
    for n in("JR East E235-0","Train interiors of JR East E235-0"):
        for p in cat(n,200): lst[p["title"]]=p
        time.sleep(4)
    json.dump(lst,open('yamanote_photos/list.json','w'),ensure_ascii=False); print(len(lst),'files listed'); print('\n'.join(lst))
