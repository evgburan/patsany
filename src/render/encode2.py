"""EXR → webp для новой сцены: python3 encode2.py bg main:<id>… ex:<id>…"""
import sys,json,os,numpy as np;sys.path.insert(0,'/home/claude/game/render')
from comp import passes,rgb,den;from PIL import Image
G='/home/claude/game/';O=G+'exr2/';AS=G+'assets2/';os.makedirs(AS,exist_ok=True)
SC=dict(lamp=1.,win=1.5,fire=4.);MP=G+'layout.json'
M=json.load(open(MP)) if os.path.exists(MP) else dict(ex={})
M['reg']=[0,.27,1,.73];M['face']=[.365,.45,.27,.22]
def enc(x,s): return (np.sqrt(np.clip(x,0,s)/s)*255+.5).astype(np.uint8)
def chan(c,n): return next(c[k] for k in c if k.endswith(n))
def save(a,name,q,sc=1):
    im=Image.fromarray(a)
    if sc!=1: im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    im.save(AS+name+'.webp',quality=q,method=6)
def lights(c):
    A=rgb(c,'Denoising Albedo');N=rgb(c,'Denoising Normal');return {g:den(rgb(c,'Combined_'+g),A,N) for g in SC}
def alpha(c): return np.clip(next(v for k,v in c.items() if k.endswith('.Combined') and v.ndim==3 and v.shape[-1]==4)[...,3],0,1)
def bg():
    c=passes(O+'bg.exr');l=lights(c)
    for g,q,s in(('lamp',84,1),('win',76,.75),('fire',74,.6)): save(enc(l[g],SC[g]),'bg_'+g,q,s)
    z=chan(c,'ViewLayer.Depth.Z');d=np.clip(1-(z-1.2)/2.4,0,1);m=rgb(c,'Combined_mask')
    a=np.stack([m[...,0]*(m[...,2]>.2*m[...,0]+1e-4),m[...,1]*(m[...,2]<.3*m[...,1]+1e-4),d],-1);save((np.clip(a,0,1)*255).astype(np.uint8),'bg_aux',90)
def main(k):
    c=passes(O+f'{k}_n.exr');l=lights(c)
    for g,q,s in(('lamp',86,1),('win',78,.7),('fire',74,.5)): save(enc(l[g],SC[g]),f'{k}_{g}',q,s)
    nx,nz=chan(c,'ViewLayer.Normal.X'),chan(c,'ViewLayer.Normal.Z');save((np.clip(np.stack([nx*.5+.5,nz*.5+.5,nx*0],-1),0,1)*255).astype(np.uint8),f'{k}_aux',72,.5)
    m=np.asarray(Image.open(O+f'{k}_mask.png'));save(m[...,3],f'{k}_al',82);h,w=m.shape[:2]
    Image.fromarray(m[...,:3]).resize((400,round(400*h/w)),Image.LANCZOS).save(AS+f'{k}_mask.webp',quality=92,method=6)
    rows={g:[] for g in SC}
    for e in('shut','wow','talk'):
        q=lights(passes(O+f'{k}_{e}.exr'))
        for g in SC: rows[g].append(enc(q[g],SC[g]))
    save(np.concatenate([np.concatenate(rows[g],1) for g in('lamp','win','fire')],0),f'{k}_fx',84)
R_EX={'A':(.02,.44,.78,1),'B':(.50,.44,1,1)};SL=dict(buran='A',pasha='A',kirill='A',kim='B',danila='B',tim='B')
def ex(k):
    r=R_EX[SL[k]];fr=[passes(O+f'ex_{k}_{i}.exr') for i in range(8)];lg=passes(O+f'ex_{k}_leg.exr');al=[alpha(c) for c in fr];la=alpha(lg)
    u=np.max(al,0);H,W=u.shape;cx=np.where(np.maximum(u.max(0),la.max(0))>.02)[0];cy=np.where(u.max(1)>.02)[0];x0,x1,y0=max(cx[0]-3,0),min(cx[-1]+4,W),max(cy[0]-3,0);ly=np.where(la.max(1)>.02)[0];lh=ly[-1]+3
    w,h=x1-x0,H-y0;lh=min(lh,h);at={g:np.zeros((h*3,w*3,3),np.uint8) for g in SC};aa=np.zeros((h*3,w*3),np.uint8)
    for i in range(9):
        c=fr[i] if i<8 else lg;a=al[i] if i<8 else la;sl=(slice(y0,H),slice(x0,x1)) if i<8 else (slice(0,lh),slice(x0,x1));l=lights(c);Y,X=i//3*h,i%3*w
        for g in SC:
            q=enc(l[g][sl]*(a[sl][...,None]>.002),SC[g]);at[g][Y:Y+q.shape[0],X:X+w]=q
        q=(a[sl]*255+.5).astype(np.uint8);aa[Y:Y+q.shape[0],X:X+w]=q
    for g,q,s in(('lamp',82,1),('win',72,.5),('fire',70,.5)): save(at[g],f'ex_{k}_{g}',q,s)
    save(aa,f'ex_{k}_al',78);px=1/(1080*.8);py=1/(1620*.8)
    M['ex'][k]=dict(r=[r[0]+x0*px,y0*py,w*px,h*py],leg=float(lh/h));print(k,w,h,lh,M['ex'][k])
for a in sys.argv[1:]:
    if a=='bg': bg()
    else: globals()[a.split(':')[0]](a.split(':')[1])
    json.dump(M,open(MP,'w'));print('ok',a,flush=True)
