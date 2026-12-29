import OpenEXR,numpy as np,pyoidn,sys
def load(p):
    f=OpenEXR.File(p);ch=f.parts[0].channels if len(f.parts)==1 else None
    out={}
    for part in f.parts:
        for k,c in part.channels.items(): out[k]=np.asarray(c.pixels,dtype=np.float32)
    return out
def den(rgb,alb,nrm):
    from pyoidn import capi
    d=pyoidn.Device();d.commit()
    f=pyoidn.Filter(d,'RT');h,w,_=rgb.shape;o=np.zeros_like(rgb,dtype=np.float32)
    return rgb
if __name__=='__main__':
    c=load(sys.argv[1])
    for k,v in c.items():print(k,v.shape,float(v.min()),float(v.max()))
