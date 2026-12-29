import sys,numpy as np,pyoidn;from dn import load;from PIL import Image
def passes(p):
    c=load(p);names=sorted(c);return c
def get(c,suffix):
    ks=[k for k in c if k.endswith(suffix) or suffix in k];return ks
def rgb(c,tag):
    # OpenEXR объединяет RGB(A) в один канал
    for k in c:
        if tag in k and c[k].ndim==3: return c[k][...,:3].copy()
    r=[k for k in c if tag in k]
    def ch(l):
        return next(c[k] for k in r if k.endswith('.'+l))
    return np.stack([ch(l) for l in('R','G','B')],-1) if any(k.endswith('.R') for k in r) else np.stack([ch(l) for l in('X','Y','Z')],-1)
def den(x,a,n): return np.asarray(pyoidn.denoise(np.ascontiguousarray(x),np.ascontiguousarray(a),np.ascontiguousarray(n),hdr=True))
def tm(x,e=1.0):
    x=np.maximum(x*e,0);y=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);return np.clip(y,0,1)**(1/2.2)
if __name__=='__main__':
    c=passes(sys.argv[1])
    if len(sys.argv)>3: print({k:v.shape for k,v in c.items()})
    A=rgb(c,'Denoising Albedo');N=rgb(c,'Denoising Normal')
    L={g:den(rgb(c,'Combined_'+g),A,N) for g in('lamp','win','fire')}
    m=rgb(c,'Combined_mask')
    day=L['lamp']*1+L['win']*np.array([.9,1,1.15])*1.6+L['fire']
    day+=m[...,:1]*np.array([.8,.95,1.1])*1.2+m[...,1:2]*np.array([3,1.1,.2])
    Image.fromarray((tm(day)*255).astype(np.uint8)).save(sys.argv[2])
