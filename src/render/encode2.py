"""EXR → webp для новой сцены: python3 encode2.py bg main:<id>… ex:<id>…"""
import sys,json,os,numpy as np;sys.path.insert(0,'/home/claude/game/render')
from comp import passes,rgb,den;from PIL import Image
G='/home/claude/game/';O=G+'exr6/';AS=G+'assets6/';os.makedirs(AS,exist_ok=True)
SC=dict(lamp=1.,win=1.5,fire=4.);MP=G+'layout6.json'
M=json.load(open(MP)) if os.path.exists(MP) else dict(ex={})
M['reg']=[0,.27,1,.73];M['face']=[.32,.425,.36,.31]
def enc(x,s): return (np.sqrt(np.clip(x,0,s)/s)*255+.5).astype(np.uint8)
def chan(c,n): return next(c[k] for k in c if k.endswith(n))
def save(a,name,q,sc=1):
    im=Image.fromarray(a)
    if sc!=1: im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    im.save(AS+name+'.webp',quality=q,method=6)
def lights(c):
    A=rgb(c,'Denoising Albedo');N=rgb(c,'Denoising Normal');return {g:den(rgb(c,'Combined_'+g),A,N) for g in SC}
def alpha(c): return np.clip(next(v for k,v in c.items() if k.endswith('.Combined') and v.ndim==3 and v.shape[-1]==4)[...,3],0,1)
def patch(l,a,y0):
    """камень без чёрного пятна"""
    if not os.path.exists(G+'exr3/patch.exr'):return
    q=lights(passes(G+'exr3/patch.exr'));H,W=q['lamp'].shape[:2];x=round(.17*1080);y=round(.33*1620)-y0;yy,xx=np.mgrid[0:H,0:W];t=np.clip(np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))/18.,0,1);t=(t*t*(3-2*t))
    if a is not None:t=t*(1-a[y:y+H,x:x+W])
    for g in SC:l[g][y:y+H,x:x+W]=l[g][y:y+H,x:x+W]*(1-t[...,None])+q[g]*t[...,None]
import cv2
_B=None
def bgfill():
    """пол и полки без чёрных пятен от теневых заглушек"""
    global _B
    if _B is not None:return _B
    l=lights(passes(G+'exr2/bg.exr'));t=sum(l[g].max(-1) for g in SC);H,W=t.shape;k=np.zeros((H,W),np.uint8);y0,y1,x0=round(.505*H),round(.775*H),round(.365*W);k[y0:y1,x0:]=t[y0:y1,x0:]<.0075
    n,lab,st,_=cv2.connectedComponentsWithStats(k);k=np.isin(lab,[i for i in range(1,n) if st[i,4]>250 and st[i,3]>9]).astype(np.uint8);k=cv2.dilate(k,np.ones((9,13),np.uint8));k[:,:x0-6]=0
    f={g:l[g].copy() for g in SC}
    for y in np.where(k.any(1))[0]:
        z=np.flatnonzero(np.diff(np.concatenate([[0],k[y],[0]])))
        for a,b in zip(z[::2],z[1::2]):
            w=b-a;xs=np.arange(a,b);u=((xs-a+.5)/w)[:,None];L_=np.clip(2*a-1-xs,x0,W-1);R_=2*b-xs;ok=b+w<W
            for g in SC:
                A=l[g][y,L_];f[g][y,a:b]=(A*(1-u)+l[g][y,np.minimum(R_,W-1)]*u if ok else A)*.82
    _B=(l,f,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.6),k);return _B
def unhole(l,a,y0):
    b,f,sm,k=bgfill();H,W=l['lamp'].shape[:2];sl=slice(y0,y0+H);v=((k[sl]<1)&(a<.004)).astype(np.float32);v=cv2.erode(v,np.ones((5,5)));bl=lambda q:cv2.GaussianBlur(q.astype(np.float32),(0,0),22);t=(sm[sl]*(1-a))[...,None]
    for g in SC:
        q=np.clip(bl(l[g].mean(-1)*v)/(bl(b[g][sl].mean(-1)*v)+1e-4),0,1.6);q[bl(v)<.02]=.6;l[g][:]=l[g]*(1-t)+f[g][sl]*q[...,None]*t
def bg():
    c=passes(G+'exr2/bg.exr');l=dict(bgfill()[1]);l={g:l[g].copy() for g in SC};patch(l,None,0)
    for g,q,s in(('lamp',84,1),('win',76,.75),('fire',74,.6)): save(enc(l[g],SC[g]),'bg_'+g,q,s)
    z=chan(c,'ViewLayer.Depth.Z');d=np.clip(1-(z-1.2)/2.4,0,1);m=rgb(c,'Combined_mask')
    a=np.stack([m[...,0]*(m[...,2]>.2*m[...,0]+1e-4),m[...,1]*(m[...,2]<.3*m[...,1]+1e-4),d],-1);save((np.clip(a,0,1)*255).astype(np.uint8),'bg_aux',90)
HB=(.26,.27,.74,.73)
def hfeather(H,W,n=26.):
    yy,xx=np.mgrid[0:H,0:W];t=np.clip(np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))/n,0,1);return t*t*(3-2*t)
def hpaste(k,v,l,m):
    c=passes(O+f'H_{k}_{v}.exr');q=lights(c);H,W=q['lamp'].shape[:2];x=round(HB[0]*1080);y=round((1-HB[3]-.27)*1620);t=hfeather(H,W);S_=(slice(y,y+H),slice(x,x+W))
    for g in SC:l[g][S_]=l[g][S_]*(1-t[...,None])+q[g]*t[...,None]
    return m
def clean(l,a):
    """вычитаем старый фон: контур не тянет за собой доски и работает в любом интерьере"""
    a=a.astype(np.float32);bl=lambda q,s:cv2.GaussianBlur(q.astype(np.float32),(0,0),s);o=(a<.012).astype(np.float32);i=(a>.97).astype(np.float32);A=a[...,None]
    for g in SC:
        x=l[g].astype(np.float32);B=x.copy();w=np.zeros_like(a);acc=np.zeros_like(x)
        for s,k in((5,1.),(14,.05),(40,.002)):
            q=bl(o,s);acc+=bl(x*o[...,None],s)*k;w+=q*k
        B=acc/(w[...,None]+1e-7);ac=np.zeros_like(x);w=np.zeros_like(a)
        for s,k in((3,1.),(10,.03),(40,.0005)):
            ac+=bl(x*i[...,None],s)*k;w+=bl(i,s)*k
        F=ac/(w[...,None]+1e-7);fg=np.clip((x-(1-A)*B)/np.maximum(A,.05),0,F*2.2+.02);t=np.clip((A-.08)/.25,0,1);l[g][:]=np.where(A>.985,x,F*(1-t)+fg*t)
def room(k):
    new=k in('msk','gre','per');pan=k in('msk','gre');c=passes(G+f'exr5/{"c6" if new else "cl"}_{k}.exr');l=lights(c)
    # мягкая тень от людей отдельным слоем: включается, когда они сели
    kk='msk' if k=='toly' else k;b=lights(passes(G+f'exr5/bg_{kk}.exr'));q=l if kk==k and not new else lights(passes(G+f'exr5/cl_{kk}.exr'));sm=lambda v,n:cv2.GaussianBlur(sum(v[g].mean(-1) for g in SC).astype(np.float32),(0,0),n)
    sh=np.clip((sm(b,9)+.002)/(sm(q,9)+.002),.42,1);sh=cv2.GaussianBlur(sh,(0,0),7);yy=np.linspace(0,1,sh.shape[0])[:,None];xx=np.linspace(0,1,sh.shape[1])[None];sh=1-(1-sh)*np.clip((yy-.22)/.06,0,1)*np.clip((xx-.30)/.10,0,1)
    if k=='gre':l={g:l[g]*.70 for g in SC}
    for g,q,s in(('lamp',80,1),('win',72,.6),('fire',70,.5)): save(enc(l[g],SC[g]),f'bg_{k}_{g}',q,s)
    z=chan(c,'ViewLayer.Depth.Z');d=np.clip(1-(z-1.2)/2.4,0,1);m=rgb(c,'Combined_mask');a=np.stack([m[...,0]*(m[...,2]>.2*m[...,0]+1e-4),m[...,1]*(m[...,2]<.3*m[...,1]+1e-4),d],-1);a[...,0]=a[...,0] if pan else np.where(yy>.20,sh,a[...,0]);save((np.clip(a,0,1)*255).astype(np.uint8),f'bg_{k}_aux',84,.7)
def main(k):
    for v in('n','b'):
        if not os.path.exists(O+f'{k}_{v}_mask.png'):continue
        N=k+('f' if v=='n' else 'b');c=passes(O+f'{k}_{v}.exr');l=lights(c)
        m=hpaste(k,v,l,np.asarray(Image.open(O+f'{k}_{v}_mask.png')))
        clean(l,m[...,3]/255.)
        for g,q,s in(('lamp',86,1),('win',78,.7),('fire',74,.5)): save(enc(l[g],SC[g]),f'{N}_{g}',q,s)
        nx,nz=chan(c,'ViewLayer.Normal.X'),chan(c,'ViewLayer.Normal.Z');save((np.clip(np.stack([nx*.5+.5,nz*.5+.5,nx*0],-1),0,1)*255).astype(np.uint8),f'{N}_aux',72,.5)
        save(m[...,3],f'{N}_al',82);h,w=m.shape[:2]
        Image.fromarray(m[...,:3]).resize((400,round(400*h/w)),Image.LANCZOS).save(AS+f'{N}_mask.webp',quality=92,method=6)
    rows={g:[] for g in SC}
    for e in('shut','wow','talk'):
        q=lights(passes(O+f'{k}_{e}.exr'))
        for g in SC: rows[g].append(enc(q[g],SC[g]))
    save(np.concatenate([np.concatenate(rows[g],1) for g in('lamp','win','fire')],0),f'{k}f_fx',84)
R_EX={'P':(.10,.44,.94,1),'A':(.02,.44,.78,1),'B':(.50,.44,1,1),'W':(.02,.44,1,1)};SL=dict(buran='A',pasha='A',kirill='A',kim='B',danila='B',tim='B',ivan='B',ivanp='W')
def head(k,i,r,l,a):
    """чёткая голова поверх кадра"""
    hx,hy,_,_=json.load(open(O+f'ex_{k}_{i}_h.json'));c=passes(O+f'ex_{k}_{i}_h.exr');q=lights(c);ha=alpha(c);h,w=ha.shape;x0=hx-round(r[0]*864);y0=hy
    yy,xx=np.mgrid[0:h,0:w];d=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/14.;m=np.clip(d,0,1);m=m*m*(3-2*m)
    X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(a.shape[1],x0+w),min(a.shape[0],y0+h);A_=(slice(Y0,Y1),slice(X0,X1));B_=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0));t=m[B_]
    for g in SC: l[g][A_]=l[g][A_]*(1-t[...,None])+q[g][B_]*t[...,None]
    a[A_]=a[A_]*(1-t)+ha[B_]*t
def ex(k):
    r=R_EX['P' if k=='pasha' else SL[k]];fr=[passes(O+f'ex_{k}_{i}.exr') for i in range(8)];lg=passes(O+f'ex_{k}_leg.exr');al=[alpha(c) for c in fr];la=alpha(lg)
    u=np.max(al,0);H,W=u.shape;cx=np.where(np.maximum(u.max(0),la.max(0))>.02)[0];cy=np.where(u.max(1)>.02)[0];x0,x1,y0=max(cx[0]-3,0),min(cx[-1]+4,W),max(cy[0]-3,0);ly=np.where(la.max(1)>.02)[0];lh=ly[-1]+3
    w,h=x1-x0,H-y0;lh=min(lh,h);at={g:np.zeros((h*3,w*3,3),np.uint8) for g in SC};aa=np.zeros((h*3,w*3),np.uint8)
    for i in range(9):
        c=fr[i] if i<8 else lg;a=al[i] if i<8 else la;sl=(slice(y0,H),slice(x0,x1)) if i<8 else (slice(0,lh),slice(x0,x1));l=lights(c);a=a.copy()
        if i<8 and os.path.exists(O+f'ex_{k}_{i}_h.json'): head(k,i,r,l,a)
        if k=='tim' and os.path.exists(O+'knee_tim.json'):
            kx,ky=json.load(open(O+'knee_tim.json'));kc=passes(O+'knee_tim.exr');kq=lights(kc);ka=alpha(kc);kh,kw=ka.shape;t=hfeather(kh,kw,10.);X0=kx-round(r[0]*864);Y0=ky-(0 if i<8 else 726)
            y0_,y1_=max(0,Y0),min(a.shape[0],Y0+kh);x1_=min(a.shape[1],X0+kw)
            if y1_>y0_:
                S1=(slice(y0_,y1_),slice(X0,x1_));S2=(slice(y0_-Y0,y1_-Y0),slice(0,x1_-X0));tt=t[S2]
                for g in SC:l[g][S1]=l[g][S1]*(1-tt[...,None])+kq[g][S2]*tt[...,None]
                a[S1]=a[S1]*(1-tt)+ka[S2]*tt
        if SL[k]=='A': # щели от прутьев каменки: в других банях её нет
            X1=round(340-r[0]*864);K_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17));ac=cv2.morphologyEx(cv2.copyMakeBorder(a.astype(np.float32),20,20,20,20,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,K_)[20:-20,20:-20];ac=np.where(ac-a>.05,np.clip(ac*1.5,0,1),ac);ac[:,X1:]=a[:,X1:];gp=np.clip(ac-a,0,1)[...,None]
            w_=cv2.GaussianBlur(np.where(a>.9,a,0).astype(np.float32),(0,0),5)[...,None]+1e-4
            for g in SC:
                fl=cv2.GaussianBlur((l[g]*(a[...,None]>.9)).astype(np.float32),(0,0),5)/w_;l[g]=l[g]+fl*gp
            a=ac
        if i==0:LG=lights(lg)
        if i<8: # шов между телом и голенями: подводим низ тела к цвету ног
            n=120;ab=a[-10:].mean(0);al_=la[:10].mean(0);ok=((ab>.9)&(al_>.9)).astype(np.float32);bl=lambda v:cv2.GaussianBlur(v.astype(np.float32)[None],(0,0),5)[0];fd=(np.linspace(0,1,n)**1.5)[:,None,None]
            for g in SC:
                num=np.stack([bl(LG[g][2:10].mean(0)[:,q]*ok) for q in range(3)],-1)+2e-4*bl(ok)[:,None];de=np.stack([bl(l[g][-10:-2].mean(0)[:,q]*ok) for q in range(3)],-1)+2e-4*bl(ok)[:,None];R_=np.where(bl(ok)[:,None]>.02,np.clip(num/(de+1e-9),.4,2.6),1.);l[g][-n:]=l[g][-n:]*(1+(R_[None]-1)*fd)
        Y,X=i//3*h,i%3*w
        for g in SC:
            q=enc(l[g][sl]*(a[sl][...,None]>.002),SC[g]);at[g][Y:Y+q.shape[0],X:X+w]=q
        q=(a[sl]*255+.5).astype(np.uint8);aa[Y:Y+q.shape[0],X:X+w]=q
    for g,q,s in(('lamp',82,1),('win',72,.5),('fire',70,.5)): save(at[g],f'ex_{k}_{g}',q,s)
    save(aa,f'ex_{k}_al',78);px=1/(1080*.8);py=1/(1620*.8)
    M['ex'][k]=dict(r=[r[0]+x0*px-(.02 if k=='buran' else 0),y0*py,w*px,h*py],leg=float(lh/h),sh=dict(danila=.05,tim=.055,kim=.035,ivan=.05).get(k,0));print(k,w,h,lh,M['ex'][k])
for a in sys.argv[1:]:
    if a=='bg': bg()
    else: globals()[a.split(':')[0]](a.split(':')[1])
    json.dump(M,open(MP,'w'));print('ok',a,flush=True)
