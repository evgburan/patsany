"""Анатомическая модель (MakeHuman, CC0) -> поза сидя, спиной к камере."""
import bpy, json, numpy as np, math
from mathutils import Matrix, Vector
D='/home/claude/third/mh/makehuman/data/'
_c={}
def base():
    if 'v' in _c: return _c
    v=[];uv=[];f=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(x) for x in p[1:4]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f' and g=='body': f.append([int(x.split('/')[0])-1 for x in p[1:]])
    _c['v']=np.array(v);_c['f']=f
    return _c
def tgt(name,k,V):
    if abs(k)<1e-4: return
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#': continue
        p=l.split()
        if len(p)==4: V[int(p[0])]+=k*np.array([float(x) for x in p[1:]])
def body_verts(muscle,weight,height=0.0,extra=()):
    """muscle, weight in -1..1"""
    V=base()['v'].copy()
    tgt('macrodetails/caucasian-male-young',1,V)
    mm={'min':max(0,-muscle),'average':1-abs(muscle),'max':max(0,muscle)}
    ww={'min':max(0,-weight),'average':1-abs(weight),'max':max(0,weight)}
    for m,a in mm.items():
        for w,b in ww.items():
            if a*b>0:
                n=f'{m}muscle-{w}weight'
                tgt('macrodetails/universal-male-young-'+n,a*b,V)
                tgt('macrodetails/proportions/male-young-'+n+'-idealproportions',min(1,a*b)*0.5,V)
                if height: tgt('macrodetails/height/male-young-'+n+('-maxheight' if height>0 else '-minheight'),a*b*abs(height),V)
    hs=1.
    for n,k in extra:
        if n=='HEAD':hs=k
        else:tgt(n,k,V)
    if hs!=1.: # крупная голова: масштаб вокруг основания шеи
        J=json.load(open(D+'rigs/default.mhskel'));B=J['bones'];jt=J['joints'];o=V[jt[B['neck01']['head']]].mean(0);t=np.clip((V[:,1]-o[1]-.02)/.70,0,1);t=t*t*(3-2*t);f=(1+(hs-1)*t)*(np.abs(V[:,0]-0)<1.5)+(np.abs(V[:,0])>=1.5)
        sw=np.zeros(len(V))
        for k,pr in json.load(open(D+'rigs/default_weights.mhw'))['weights'].items():
            if any(q in k for q in('clavicle','shoulder','upperarm','spine','breast')) :
                for i,w in pr: sw[i]+=w
        f=1+(f-1)*np.clip(1-sw*1.25,0,1)
        V=o+(V-o)*f[:,None]
    return V
def make(name,muscle,weight,height,extra,pose,mat):
    V=body_verts(muscle,weight,height,extra)
    sk=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    J={k:V[i].mean(0) for k,i in sk['joints'].items()}
    B=sk['bones']
    # MH: y up, z forward, decimeters -> Blender: z up, facing +Y, meters
    def conv(p): p=np.asarray(p);return np.stack([-p[...,0],p[...,2],p[...,1]],-1)*0.1
    V=conv(V);head={k:conv(J[b['head']]) for k,b in B.items()};tail={k:conv(J[b['tail']]) for k,b in B.items()}
    order=[]
    def walk(p):
        for k,b in B.items():
            if b['parent']==p: order.append(k);walk(k)
    walk(None)
    M={}
    for k in order:
        p=B[k]['parent'];h=Vector(head[k])
        R=Matrix.Identity(4)
        for ax,deg in pose.get(k,()): R=Matrix.Rotation(math.radians(deg),4,ax)@R
        L=Matrix.Translation(h)@R@Matrix.Translation(-h)
        M[k]=(M[p]@L) if p else L
    out=np.zeros_like(V);ws=np.zeros(len(V))
    # dual quaternion skinning
    qr=np.zeros((len(V),4));qd=np.zeros((len(V),4));ref=np.zeros((len(V),4));has=np.zeros(len(V),bool)
    for k,pairs in W.items():
        if k not in M: continue
        q=M[k].to_quaternion();t=M[k].to_translation()
        qa=np.array([q.w,q.x,q.y,q.z])
        tq=np.array([0,t.x,t.y,t.z])
        a=tq;b=qa
        d=0.5*np.array([a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3],a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1],a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]])
        idx=np.array([p[0] for p in pairs]);w=np.array([p[1] for p in pairs])
        new=~has[idx];ref[idx[new]]=qa;has[idx]=True
        s=np.sign((ref[idx]*qa).sum(1));s[s==0]=1
        qr[idx]+=(w*s)[:,None]*qa;qd[idx]+=(w*s)[:,None]*d
    n=np.linalg.norm(qr,axis=1);n[n==0]=1;qr/=n[:,None];qd/=n[:,None]
    w0,v0=qr[:,0:1],qr[:,1:];wd,vd=qd[:,0:1],qd[:,1:]
    P=V+2*np.cross(v0,np.cross(v0,V)+w0*V)+2*(w0*vd-wd*v0+np.cross(v0,vd))
    P[~has]=V[~has]
    F=base()['f'];used=np.unique(np.concatenate([np.array(f) for f in F]));mp=-np.ones(len(V),int);mp[used]=np.arange(len(used))
    me=bpy.data.meshes.new(name);me.from_pydata(P[used].tolist(),[],[[int(mp[i]) for i in f] for f in F]);me.update()
    at=me.attributes.new('rest','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',V[used].astype(np.float32).ravel())
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:p.use_smooth=True
    sd=ob.modifiers.new('s','SUBSURF');sd.levels=2;sd.render_levels=2
    if mat: me.materials.append(mat)
    jp={k:M[k]@Vector(head[k]) for k in order}
    return ob,jp,M,P,V,used
