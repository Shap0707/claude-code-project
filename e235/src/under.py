"""Equipment below the floor: the cases of gear.underfloor, with the surfaces of the running gear; lettering stays a part of its own."""
from truck import *
import gear as G0
UM=dict(under='ubox',pipe='upipe',steeld='zinc',galv='ugalv',alu='ualu',monit='umonit',black='ublack',castr='cast',cast='cast',white='white',rubber='hose',glassk='dish',redlens='ured',mesh='umesh',rubb='rubp')
GM.update(ubox=('paint',(.115,.118,.122),.54,0,.84),upipe=('paint',(.21,.21,.205),.50,0,.72),ugalv=('paint',(.40,.40,.39),.42,1,.50),ualu=('mach',(.50,.50,.49),.42,0,.36),umonit=('paint',(.43,.44,.44),.46,0,.50),ublack=('paint',(.013,.013,.013),.75,0,.30),ured=('paint',(.55,.03,.02),.30,0,.15),umesh=('mesh',(.80,.80,.79),.50,0,.40))
KINDS={'M':'u_M',"M'":'u_M2','Tc':'u_Tc','Tm':'u_Tm','T7':'u_T7','T':'u_T'}
def parts(kind):
    """(cases, lettering)"""
    s=G0.underfloor(kind); a,b=MB(),MB()
    for i,q in enumerate(s.F):
        n=s.mats[s.M[i]]; t=b if n=='decal' else a; k=[]
        for j,v in enumerate(q):
            if (id(t),v) not in s.k: s.k[(id(t),v)]=len(t.V); t.V.append(s.V[v])
            k.append(s.k[(id(t),v)])
        t.F.append(k); t.UV.append(s.UV[i]); t.N.append(s.N[i]); m='decal' if n=='decal' else UM.get(n,n); assert m=='decal' or m in GM,n
        if m not in t.mats: t.mats.append(m)
        t.M.append(t.mats.index(m))
    return a,b
