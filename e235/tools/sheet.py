import sys,glob,os
from PIL import Image,ImageDraw,ImageFont,ImageOps
out,cols,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); fs=sys.argv[5:]
o=Image.new('RGB',(cols*(w+4),-(-len(fs)//cols)*(h+4)),(30,30,30)); d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    m=Image.open(f); m.draft('RGB',(w*2,h*2)); m=ImageOps.exif_transpose(m).convert('RGB'); s=m.size; m.thumbnail((w,h)); x,y=i%cols*(w+4),i//cols*(h+4); o.paste(m,(x,y)); d.text((x+3,y+2),'/'.join(f.split('/')[-3:])+f' {s[0]}',fill=(255,60,60),stroke_width=2,stroke_fill=(255,255,255),font_size=15)
o.save(out,quality=88)
