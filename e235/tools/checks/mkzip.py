import zipfile,os
R='/tmp/claude-0/s/278336192835/scratchpad/pack_v3'; O='/home/user/e235/完成品/E235系_山手線.zip'
with zipfile.ZipFile(O+'.new','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for d,_,F in sorted(os.walk(R+'/E235系_山手線')):
        for f in sorted(F): p=os.path.join(d,f); z.write(p,os.path.relpath(p,R),zipfile.ZIP_STORED if f.endswith(('.png','.jpg','.usdz','.blend')) else zipfile.ZIP_DEFLATED)
os.replace(O+'.new',O); z=zipfile.ZipFile(O); print(z.testzip(),len(z.namelist()),os.path.getsize(O)/1e6); print([n for n in z.namelist() if n.count('/')==1])
