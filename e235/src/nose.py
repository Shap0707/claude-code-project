"""Nose of the N700S as a smooth surface: half sections read from six photographs whose cameras were solved together
(known sizes: window spacing 1.015 m, door 0.72 m, width 3.36 m). d = metres behind the tip, y = half width, z = height above the rail."""
import numpy as np,math
TIP=14.85                                                          # x of the tip in the axes of the car
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def curve(X,Y):
    """smooth curve through the points that never overshoots them"""
    X,Y=np.array(X,float),np.array(Y,float); h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def f(x):
        x=np.clip(np.asarray(x,float),X[0],X[-1]); i=np.clip(np.searchsorted(X,x,side='right')-1,0,len(h)-1); t=(x-X[i])/h[i]; return Y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
    return f
# section of the straight body; the roof of the leading car sinks by 0.1 m towards its nose
SP=[(0,.20),(.70,.20),(1.30,.20),(1.50,.27),(1.60,.50),(1.645,.80),(1.672,1.2),(1.680,1.7),(1.672,2.2),(1.645,2.7),(1.588,3.05),(1.49,3.29),(1.32,3.45),(1.07,3.535),(.75,3.575),(.40,3.595),(0,3.60)]
def sink(z): return .10*ss(2.60,3.45,z)
SPL=[(y,z-float(sink(z))) for y,z in SP]
# half sections from the middle of the top to the widest place, ten corresponding points each
SEC={.58:[(0,1.70),(.16,1.68),(.33,1.63),(.50,1.565),(.68,1.51),(.86,1.45),(1.02,1.38),(1.17,1.255),(1.25,1.10),(1.285,.97)],
 1.34:[(0,1.91),(.17,1.89),(.35,1.82),(.55,1.72),(.76,1.645),(.96,1.605),(1.15,1.58),(1.33,1.465),(1.44,1.26),(1.48,1.04)],
 2.02:[(0,2.05),(.185,2.025),(.375,1.94),(.58,1.83),(.80,1.755),(1.00,1.73),(1.19,1.69),(1.38,1.55),(1.50,1.32),(1.55,1.065)],
 2.80:[(0,2.215),(.20,2.19),(.40,2.10),(.62,1.975),(.85,1.90),(1.05,1.875),(1.24,1.825),(1.43,1.67),(1.555,1.41),(1.60,1.09)],
 4.06:[(0,2.475),(.26,2.465),(.50,2.375),(.72,2.19),(.90,2.045),(1.08,1.955),(1.28,1.89),(1.475,1.735),(1.60,1.45),(1.65,1.11)],
 4.91:[(0,2.94),(.28,2.92),(.51,2.81),(.68,2.575),(.84,2.31),(1.04,2.065),(1.27,1.93),(1.48,1.755),(1.615,1.46),(1.665,1.12)],
 5.65:[(0,3.21),(.30,3.18),(.54,3.045),(.70,2.825),(.84,2.55),(1.02,2.25),(1.26,2.015),(1.485,1.795),(1.625,1.48),(1.675,1.13)],
 6.20:[(0,3.32),(.32,3.29),(.58,3.155),(.76,2.92),(.92,2.63),(1.11,2.32),(1.33,2.055),(1.515,1.81),(1.635,1.48),(1.679,1.135)],
 6.80:[(0,3.38),(.36,3.355),(.66,3.225),(.88,2.98),(1.07,2.67),(1.26,2.37),(1.43,2.085),(1.565,1.81),(1.645,1.48),(1.68,1.14)],
 7.55:[(0,3.44),(.44,3.425),(.84,3.33),(1.13,3.11),(1.32,2.81),(1.45,2.50),(1.55,2.17),(1.62,1.85),(1.66,1.50),(1.68,1.14)],
 8.50:[(0,3.485),(.46,3.475),(.92,3.425),(1.27,3.29),(1.46,3.05),(1.57,2.75),(1.63,2.39),(1.665,1.97),(1.678,1.56),(1.68,1.15)]}
class Surf:
    """radius of the section about a point inside, on a fine grid; smooth lookup in between"""
    D=10.0; nd=358; nt=316
    TOP=staticmethod(curve([0,.03,.08,.19,.34,.58],[.93,1.09,1.25,1.43,1.59,1.70])); W=staticmethod(curve([0,.17,.28,.48,.70,.90,1.157,1.42,1.673,2.0,2.45,3.2],[0,.50,.76,1.05,1.225,1.36,1.475,1.55,1.60,1.65,1.678,1.68])); BOT=staticmethod(curve([0,.04,.10,.21,.38,.65,1.05,1.6,10],[.80,.68,.58,.47,.37,.29,.23,.20,.20]))
    def __init__(s,sec=SEC,smooth=(1.6,1.6)):
        s.K=sorted(sec); P=np.array([sec[k] for k in s.K]); s.D_=np.linspace(0,1,s.nd)**1.35*s.D; s.T_=np.linspace(-math.pi/2,math.pi/2,s.nt); k0=s.K[0]
        Y=[curve(s.K,P[:,i,0]) for i in range(10)]; Z=[curve(s.K,P[:,i,1]) for i in range(10)]; R=np.zeros((s.nd,s.nt)); up=s.T_>=0
        for i,d in enumerate(s.D_):
            z0=s.z0(d); w=max(1e-3,float(s.W(math.sqrt(d)))); hu=max(1e-3,z0-float(s.BOT(d))); n=2.4+1.9*ss(.3,3.3,d); c,q=np.maximum(1e-9,np.cos(s.T_)),np.sin(s.T_); lo=((c/w)**n+(np.abs(q)/hu)**n)**(-1/n)
            dk=max(d,k0); y=np.array([f(dk) for f in Y]); z=np.array([f(dk) for f in Z])
            if d<k0: h=max(1e-3,float(s.TOP(d))-z0); z=z0+(z-z[-1])*h/(z[0]-z[-1])        # the section shrinks towards the tip
            y=y*(w/y[-1]); z=np.append(z[:-1],z0); th=np.arctan2(z-z0,y); rr=np.hypot(y,z-z0); r=np.where(up,s.arc(th[::-1],rr[::-1])(s.T_),lo); t=ss(7.2,s.D,d)
            if t>0: r=r*(1-t)+np.array([s.full(a,z0) for a in s.T_])*t
            R[i]=r
        s.R=s.blur(R,smooth); s.R[0]=1e-4
    @staticmethod
    def arc(t,r):
        """cubic spline, level at both ends"""
        t,r=np.array(t),np.array(r); h=np.diff(t); n=len(t); A=np.zeros((n,n)); b=np.zeros(n); A[0,0],A[0,1]=2*h[0],h[0]; b[0]=6*(r[1]-r[0])/h[0]; A[-1,-1],A[-1,-2]=2*h[-1],h[-1]; b[-1]=-6*(r[-1]-r[-2])/h[-1]
        for i in range(1,n-1): A[i,i-1],A[i,i],A[i,i+1]=h[i-1],2*(h[i-1]+h[i]),h[i]; b[i]=6*((r[i+1]-r[i])/h[i]-(r[i]-r[i-1])/h[i-1])
        M=np.linalg.solve(A,b)
        def f(x): x=np.clip(x,t[0],t[-1]); i=np.clip(np.searchsorted(t,x,side='right')-1,0,n-2); a=(t[i+1]-x)/h[i]; c=(x-t[i])/h[i]; return a*r[i]+c*r[i+1]+((a**3-a)*M[i]+(c**3-c)*M[i+1])*h[i]**2/6
        return f
    def blur(s,R,sg):
        o=R.copy()
        for ax,g in enumerate(sg): k=np.exp(-.5*(np.arange(-6,7)/g)**2); k/=k.sum(); q=np.pad(o,[(6,6) if a==ax else (0,0) for a in(0,1)],mode='reflect'); o=sum(k[j]*np.take(q,np.arange(j,j+R.shape[ax]),axis=ax) for j in range(13))
        w=ss(.12,.7,s.D_)[:,None]*(1-ss(s.D-.5,s.D-.05,s.D_))[:,None]; return R*(1-w)+o*w
    @staticmethod
    def z0(d): return .93+.17*ss(0,1.5,d)
    def full(s,th,z0):
        c,q=math.cos(th),math.sin(th); y,z=np.array([p[0] for p in s.BODY]),np.array([p[1] for p in s.BODY]); a=y*q-(z-z0)*c; best=0
        for k in range(len(a)-1):
            if a[k]*a[k+1]<=0 and a[k]!=a[k+1]: t=a[k]/(a[k]-a[k+1]); best=max(best,(y[k]+(y[k+1]-y[k])*t)*c+(z[k]+(z[k+1]-z[k])*t-z0)*q)
        return best
    BODY=SPL                                                        # replaced by the finely divided outline when the car is built
    def r(s,d,th):
        d=np.clip(np.asarray(d,float),0,s.D); a=(d/s.D)**(1/1.35)*(s.nd-1); b=(np.asarray(th,float)+math.pi/2)/math.pi*(s.nt-1); i=np.clip(np.floor(a).astype(int),0,s.nd-2); j=np.clip(np.floor(b).astype(int),0,s.nt-2); u,v=a-i,b-j
        W=lambda t:(-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3); wu,wv=W(u),W(v); o=0
        for k in range(4):
            for l in range(4): o=o+wu[k]*wv[l]*s.R[np.clip(i+k-1,0,s.nd-1),np.clip(np.abs(j+l-1),0,s.nt-1)]
        return np.maximum(o,1e-4)
    def P(s,d,th,sd=1): r=s.r(d,th); d,th=np.broadcast_arrays(np.asarray(d,float),np.asarray(th,float)); return np.stack([TIP-d,sd*r*np.cos(th),s.z0(d)+r*np.sin(th)],-1)
