"""Light-map filter: unbiased mean inside each chart, then an edge-aware a-trous wavelet. Empty texels never take part."""
import numpy as np; from scipy import ndimage
def _sh(a,d,ax): return np.roll(a,d,ax)
def mean(im,ids,ok,sg):
    r=int(np.ceil(sg*2.5)); k=np.exp(-np.arange(-r,r+1)**2/2/sg**2); o=im*ok[...,None]; w=ok.astype('f4')
    for ax in(0,1):
        n=np.zeros_like(o); nw=np.zeros_like(w)
        for i,d in enumerate(range(-r,r+1)): J=((_sh(ids,d,ax)==ids)*k[i]).astype('f4'); n+=_sh(o,d,ax)*J[...,None]; nw+=_sh(w,d,ax)*J
        o,w=n,nw
    return np.where(w[...,None]>1e-4,o/np.maximum(w,1e-4)[...,None],0)
def valid(d,l):
    """texels that saw any light, with pepper holes closed; hidden areas under furniture and outside a chart stay out"""
    m=(d.max(2)>0)|(l.max(2)>0); m&=ndimage.uniform_filter(m.astype('f4'),7)>.12; return ndimage.binary_closing(np.pad(m,8),np.ones((9,9)))[8:-8,8:-8]
def den(im,ids,ok,n=5):
    im=np.clip(im,0,8).astype('f4'); im=np.minimum(im,mean(im,ids,ok,2.)*3+.004); a=mean(im,ids,ok,1.2); b=mean(im,ids,ok,3.5); q=np.clip((.12-b.mean(2))/.09,0,1)[...,None]; L=np.log(a*(1-q)+b*q+.006)
    fill=mean(im,ids,ok,7.); u=~ok; L[u]=np.log(np.where(b[u].max(1,keepdims=True)>0,b[u],fill[u])+.006); v=ok|ndimage.binary_dilation(ok,iterations=2)
    for i in range(n):
        st=2**i; g=ndimage.gaussian_filter(L.mean(2),min(1.5+i*.5,3)); o=np.zeros_like(L); w=np.zeros(g.shape,'f4'); sg=.26/(1+.2*i)
        for dy in(-2,-1,0,1,2):
            for dx in(-2,-1,0,1,2):
                k0=(6,4,1)[abs(dx)]*(6,4,1)[abs(dy)]; sh=(dy*st,dx*st); R=lambda x:np.roll(x,sh,(0,1)); k=(k0*np.exp(-((R(g)-g)/sg)**2)*((R(ids)==ids)&((R(v))|((dx==0)&(dy==0))))).astype('f4'); o+=R(L)*k[...,None]; w+=k
        L=o/np.maximum(w,1e-6)[...,None]
    return np.exp(L)-.006
