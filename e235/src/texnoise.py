import numpy as np
def noise(h,w,cells,oct=4,seed=0,gain=.5):
    """periodic value noise; cells: (rows, columns) of the coarsest octave"""
    r=np.random.default_rng(seed); out=np.zeros((h,w)); a=1.; t=0
    for o in range(oct):
        cy,cx=max(1,int(cells[0]*2**o)),max(1,int(cells[1]*2**o))
        if cy>h or cx>w: break
        g=r.random((cy,cx)); y=np.arange(h)/h*cy; x=np.arange(w)/w*cx; iy=y.astype(int); ix=x.astype(int); fy=(y-iy)[:,None]; fx=(x-ix)[None]; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx); iy1=(iy+1)%cy; ix1=(ix+1)%cx
        out+=a*((g[iy][:,ix]*(1-fx)+g[iy][:,ix1]*fx)*(1-fy)+(g[iy1][:,ix]*(1-fx)+g[iy1][:,ix1]*fx)*fy); t+=a; a*=gain
    return out/t
