import sys,json,numpy as np;sys.path.insert(0,'/home/claude/game/render')
from comp import passes,rgb,den;from PIL import Image
G='/home/claude/game/';X0,Y0,X1,Y1=173,454,972,1620
json.dump([X0/1080,Y0/1620,(X1-X0)/1080,(Y1-Y0)/1620],open(G+'reg.json','w'))
SC=dict(lamp=1.,win=1.5,fire=4.)
def enc(x,s): return (np.sqrt(np.clip(x,0,s)/s)*255+.5).astype(np.uint8)
def chan(c,n): return next(c[k] for k in c if k.endswith(n))
def save(a,name,q,sc=1):
    im=Image.fromarray(a)
    if sc!=1: im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    im.save(G+f'assets/{name}.webp',quality=q,method=6)
def go(k):
    c=passes(G+f'exr/{k}.exr');s=(slice(Y0,Y1),slice(X0,X1)) if k!='none' else (slice(None),slice(None))
    A=rgb(c,'Denoising Albedo')[s];N=rgb(c,'Denoising Normal')[s];nm='bg' if k=='none' else k
    for g,q,sc in(('lamp',86,1),('win',78,.75),('fire',74,.6)):
        x=den(rgb(c,'Combined_'+g)[s],A,N);print(k,g,x.max(),np.percentile(x,99.5));save(enc(x,SC[g]),f'{nm}_{g}',q,sc)
    nx,nz=chan(c,'ViewLayer.Normal.X')[s],chan(c,'ViewLayer.Normal.Z')[s];z=chan(c,'ViewLayer.Depth.Z')[s];d=np.clip(1-(z-1.4)/2.2,0,1)
    if k=='none':
        m=rgb(c,'Combined_mask');a=np.stack([m[...,0]*(m[...,2]>.2*m[...,0]+1e-4),m[...,1]*(m[...,2]<.3*m[...,1]+1e-4),d],-1)
        save((np.clip(a,0,1)*255).astype(np.uint8),'bg_aux',90)
    else: save((np.clip(np.stack([nx*.5+.5,nz*.5+.5,d],-1),0,1)*255).astype(np.uint8),f'{k}_aux',80,.75)
for k in sys.argv[1:]:
    go(k)
    if k=='none': continue
    m=np.asarray(Image.open(f'/tmp/m_{k}.png').convert('RGB')).copy();m[int(810*.742):]=0
    Image.fromarray(m[Y0//2:Y1//2,X0//2:X1//2]).resize((300,438),Image.LANCZOS).save(G+f'assets/{k}_mask.webp',quality=92,method=6)
