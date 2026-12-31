"""Shaded parts -> one compressed file for the viewer. usage: kit_pack.py gear|yard OUT.json NODE_MODULES"""
import sys,json,subprocess,tempfile,os; kit,out,nm=sys.argv[1],os.path.abspath(sys.argv[2]),sys.argv[3]; sys.argv=['x']
from truck_mesh import *
import shutil
if kit=='yard': import yard_mesh as YM; D_,AT,TI,NAMES=YM.OUTY,YM.AY,YM.TI,list(YM.Y.PARTS)
elif kit=='fleet': import fleet as FL; D_,AT,TI,NAMES=FL.OUTF if hasattr(FL,'OUTF') else FL.ROOT+'/out/fleet/',FL.AT,FL.TI,list(FL.PARTS)
else: D_,TI,NAMES=OUT,["cast","paint","rub","mach","mesh"],list(PARTS)      # tiled surfaces: the viewer lays them on by position, so corners can be shared
tmp=tempfile.mkdtemp(); meta=[]; blob=[]; off=0
for name in NAMES:
    z=np.load(D_+name+'.npz'); p,n=z['p'].reshape(-1,3),z['n'].reshape(-1,3); SC=3276 if name in UND else next(q for q in(8192,4096,2048) if abs(p).max()*q<32700); me=np.repeat(z['metal'].mean(1)>.5,3); r=np.clip(z['rough'].reshape(-1),.03,1); code=np.where(me,.5*np.maximum(r,.05)-.004,.504+.496*r); uv=z['uv'].reshape(-1,2).copy(); c=z['uv'].mean(1)
    for j,q in enumerate(TI): a=AT[q]; k=np.repeat((c[:,0]>=a[0])&(c[:,0]<=a[0]+a[2])&(c[:,1]>=a[1])&(c[:,1]<=a[1]+a[3]),3); uv[k]=(j/16,1.)
    b=np.zeros((len(p),20),np.uint8); q=np.zeros((len(p),4),'<i2'); q[:,0],q[:,1],q[:,2]=np.round(p[:,0]*SC),np.round(p[:,2]*SC),np.round(-p[:,1]*SC); b[:,:8]=q.view(np.uint8).reshape(-1,8)
    b[:,8:11]=np.round(np.stack([n[:,0],n[:,2],-n[:,1]],1)*127).astype(np.int8).view(np.uint8); b[:,11]=np.round(np.clip(z['ao'].reshape(-1),0,1)*255); b[:,12:16]=np.round(np.clip(uv,0,1)*65535).astype('<u2').view(np.uint8).reshape(-1,4); b[:,16:19]=np.minimum(np.round(np.sqrt(np.clip(z['col'].reshape(-1,3),0,1))*255/2)*2,254); b[:,19]=np.round(np.clip(code,0,1)*255/3)*3
    v=np.ascontiguousarray(b).view(np.dtype((np.void,20))).reshape(-1); _,ix,iv=np.unique(v,return_index=True,return_inverse=True); f=iv.reshape(-1,3); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; a=b[ix].tobytes(); a+=bytes(-len(a)&3); c=f.astype('<u4').tobytes(); meta.append(dict(sc=SC,name=name,n=len(ix),v=off,i=off+len(a),t=len(f),lo=p.min(0).tolist(),hi=p.max(0).tolist(),pre=[.46,.0011] if kit=='fleet' and len(f)>12000 else None,cw=float(os.environ.get('CW','.25')) if kit=='fleet' else None,thin=[[int(round(v**.5*255/2)*2) for v in q] for q in((.38,.385,.39),(.10,.10,.105))] if kit=='fleet' and name=='sc' else None)); blob+=[a,c]; off+=len(a)+len(c)
C=dict(YS=YS,WB=WB,RW=RW,PV=list(PV),AIRZ=AIRZ,AIRH=.134,ROD=list(ROD),RODH=.52,MOT=list(MOT),FAR=1.1) if kit=='gear' else dict(cell=FL.FA['cell'],STIP=FL.STIP,SEND=FL.SEND) if kit=='fleet' else dict(CL=YM.Y.CL,SW=YM.Y.SW,SL=YM.Y.SL)
open(tmp+'/a.bin','wb').write(b''.join(blob)); json.dump(dict(meta=meta,C=C,at=AT if kit=='yard' else None,dec=[v for v in AT.values() if len(v)==4],tile=[AT[q] for q in TI]),open(tmp+'/a.json','w')); shutil.copy(tmp+'/a.bin',D_+'pack.bin'); shutil.copy(tmp+'/a.json',D_+'pack.json'); subprocess.run(['node',os.path.dirname(os.path.abspath(__file__))+'/gear_pack.mjs',tmp,out,nm,D_],check=True)
