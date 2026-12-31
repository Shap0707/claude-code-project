"""Facades of the second part of the line, round Shimbashi: white lattice of the block on the square, brick tile of the station building, two-storey arcade under the expressway. Adds to web/route and kinds.json."""
import os,re
src=open(os.path.dirname(os.path.abspath(__file__))+'/route_tex.py').read(); exec(src[:src.index("f=Fac('glass'")]); K0=json.load(open(O+'kinds.json')); rng=np.random.default_rng(5)
f=Fac('ami',12,12.9,(52,56,60),.5)                      # white lattice in front of dark glass, three storeys to a tile
for i in range(3):
    z=i*4.3
    for j in range(8): f.win(j*1.5+.02,z+.5,j*1.5+1.48,z+4.0,(60,70,78),20,.6,.3)
    for j in range(16):                                    # rounded-corner frames in two rows a storey
        for k in range(2):
            x0,z0=j*.75,z+k*2.15; q=f.px((x0+.10,z0+.14,x0+.65,z0+2.01)); 
            f.dc.rounded_rectangle([q[0]-9,q[1]-12,q[2]+9,q[3]+12],20,outline=(238,238,234),width=13); f.dr.rounded_rectangle([q[0]-9,q[1]-12,q[2]+9,q[3]+12],20,outline=150,width=13)
    f.box(0,z-.10,12,z+.12,(232,232,228),.6)
f.save(.05)
f=Fac('sbr',12,12,(128,62,48),.8)                       # red-brown brick tile, ribbon windows, white louvres
for z in np.arange(0,12,.075*2): f.box(0,z,12,z+.018,(104,48,38))
for i,z in enumerate((0,4,8)):
    for j in range(8): f.win(j*1.5+.04,z+1.2,j*1.5+1.46,z+2.9,(46,56,62),18,.7,.35,(196,198,196))
    f.box(0,z+2.9,12,z+3.02,(206,204,198)); f.box(0,z+1.08,12,z+1.2,(206,204,198))
f.save(.10)
f=Fac('kka',12,10.6,(186,184,176),.8)                   # arcade under the old expressway: shops, a band, offices above
f.box(0,0,12,3.4,(52,50,48))
cs=((206,70,52),(52,84,120),(222,196,120),(58,110,82)); 
for j in range(4):
    f.win(j*3+.12,.15,j*3+2.88,2.55,(74,74,70),24,.95,0,(60,58,56)); c=cs[j]; f.box(j*3+.1,2.62,j*3+2.9,3.25,c,.5); q=f.px((j*3+.1,2.62,j*3+2.9,3.25)); f.de.rectangle(q,fill=tuple(int(.75*u) for u in c)); f.box(j*3-.1,0,j*3+.1,3.4,(150,148,142))
f.box(0,3.4,12,4.6,(204,202,194)); f.box(0,3.36,12,3.44,(120,118,112))
for j in range(8): f.win(j*1.5+.05,4.7,j*1.5+1.45,6.6,(56,66,74),24,.6,.4,(180,180,176))
f.box(0,6.7,12,6.78,(140,138,132)); f.box(0,8.6,12,8.68,(140,138,132))
for x in np.arange(0,12,3): f.box(x-.02,6.7,x+.02,10.6,(150,148,142))
f.save(.12)
K0.update(KIND); json.dump(K0,open(O+'kinds.json','w')); print(K0)
