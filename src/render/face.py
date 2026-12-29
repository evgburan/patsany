"""Гости лицом к камере: лицо, глаза, волосы, борода, очки, халат, шапка."""
import bpy, math, random, json, numpy as np, bmesh
from mathutils import Vector, Matrix, noise, Quaternion
from mathutils.bvhtree import BVHTree
import human, scene as sc
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);D=human.D
_mk={}
def raw(name):
    if name not in _mk:
        i=[];d=[]
        for l in open(D+'targets/'+name+'.target'):
            if l[0]=='#':continue
            p=l.split()
            if len(p)==4:i.append(int(p[0]));d.append([float(x) for x in p[1:]])
        _mk[name]=(np.array(i),np.array(d))
    return _mk[name]
def mask(names,n):
    m=np.zeros(n)
    for k in names:
        i,d=raw(k);q=np.linalg.norm(d,axis=1);m[i]=np.maximum(m[i],q/q.max())
    return m
def two(n,k): return [(n.replace('*',s),k) for s in('l','r')]
def ex(n,k): return [('expression/units/caucasian/'+n.replace('*',s),k) for s in(('left','right') if '*' in n else ('',))]
EXPR={
 'n':ex('mouth-corner-puller',.6)+ex('eye-*-slit',.10),
 'shut':ex('eye-*-closure',1.0)+ex('eyebrows-*-down',.65)+ex('mouth-corner-puller',.75)+ex('nose-compression',.5)+ex('mouth-compression',.25),
 'wow':ex('eye-*-opened-up',.9)+ex('eyebrows-*-up',1.0)+ex('mouth-open',.75)+ex('mouth-depression',.2),
 'blink':ex('eye-*-closure',1.0)+ex('mouth-corner-puller',.42),
 'talk':ex('mouth-open',.38)+ex('mouth-corner-puller',.35)+ex('eyebrows-*-up',.35),
 'laugh':ex('mouth-corner-puller',1.0)+ex('mouth-open',.35)+ex('eye-*-slit',.7),
}
CH={
 'buran':dict(m=.25,w=-.1,h=.35,tone=(.60,.35,.24),red=(.60,.215,.14),hair=(.27,.16,.065),brow=(.095,.052,.026),iris=(.20,.30,.36),beard=.0065,bcol=(.115,.062,.030),bn=5200,long=1,
   sh=[('head/head-rectangular',.45),('head/head-scale-vert-incr',.25),('chin/chin-width-incr',.25),('nose/nose-scale-vert-incr',.2)],hat=(.46,.42,.36),band=(.42,.05,.04),txt='БУРАН',hatk='kolpak',robe=(.50,.17,.10),seed=1),
 'kim':dict(m=.3,w=.2,h=0,tone=(.52,.295,.175),red=(.52,.20,.115),hair=(.020,.013,.009),brow=(.022,.014,.010),iris=(.075,.040,.020),beard=.0018,bcol=(.05,.03,.02),bn=4200,
   sh=[('head/head-oval',.4),('head/head-fat-incr',.25)]+two('cheek/*-cheek-bones-incr',.6)+two('eyes/*-eye-height2-decr',.55)+two('eyes/*-eye-epicanthus-in',.6)+two('eyes/*-eye-corner2-up',.35)+[('eyes/r-eye-height2-decr',.35)],hat=(.055,.085,.15),band=(.65,.60,.5),txt='КИМ',hatk='budenovka',robe=(.20,.33,.50),seed=2),
 'pasha':dict(m=.05,w=-1.1,h=.45,tone=(.62,.39,.28),red=(.63,.25,.175),hair=(.13,.075,.04),brow=(.09,.05,.028),iris=(.12,.26,.36),beard=.0026,bcol=(.20,.11,.055),bn=4600,
   sh=[('head/head-oval',.5),('head/head-fat-decr',.45),('nose/nose-scale-depth-incr',.35),('nose/nose-scale-vert-incr',.35),('chin/chin-prominent-incr',.3)]+two('ears/*-ear-wing-incr',.5),hat=(.50,.36,.08),band=(.05,.05,.05),txt='3000',hatk='kolpak',robe=(.62,.43,.12),glasses='round',robot=True,seed=3),
 'danila':dict(m=0,w=1.5,h=.3,tone=(.64,.39,.275),red=(.66,.245,.165),hair=(.075,.042,.022),brow=(.10,.055,.030),iris=(.20,.30,.30),beard=.0045,bcol=(.17,.09,.042),bn=5200,low=1,
   sh=[('head/head-round',.7),('head/head-fat-incr',.55),('nose/nose-point-width-incr',.4),('chin/chin-width-incr',.4)],hat=(.36,.05,.04),band=(.80,.74,.6),txt='ДАНИЛА',hatk='kolpak',robe=(.40,.60,.60),glasses='rect',seed=5),
 'kirill':dict(m=.8,w=.9,h=.4,tone=(.165,.080,.043),red=(.20,.075,.040),hair=(.014,.010,.008),brow=(.014,.010,.008),iris=(.060,.030,.014),beard=.0125,bcol=(.024,.015,.010),bn=11000,bigbrow=1,
   sh=[('head/head-square',.35),('head/head-rectangular',.2),('nose/nose-scale-vert-incr',.25),('nose/nose-point-width-incr',.3),('chin/chin-width-incr',.3)],hat=(.16,.15,.15),band=(.55,.08,.05),txt='КИРИЛЛ',hatk='ushanka',robe=(.78,.74,.66),seed=6),
 'tim':dict(m=.15,w=.05,h=.1,tone=(.62,.385,.27),red=(.63,.25,.17),hair=(.055,.032,.018),brow=(.045,.026,.015),iris=(.14,.075,.035),beard=.0013,bcol=(.12,.07,.04),bn=2600,
   sh=[('head/head-oval',.35),('head/head-triangular',.2),('nose/nose-point-width-incr',.45),('nose/nose-flaring-incr',.4)]+two('eyes/*-eye-scale-incr',.25),hat=(.07,.20,.10),band=(.75,.70,.58),txt='ТИМУР',hatk='panama',robe=(.20,.40,.25),seed=4),
}
def makebody(key,c,expr,pose,mat):
    V=human.body_verts(c['m'],c['w'],c['h'],c['sh']+expr);n=len(V)
    grp={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('g '):g=l.split()[1]
        elif l.startswith('f ') and 'eye' in (g or '') and g.endswith('eye'): grp.setdefault(g,set()).update(int(x.split('/')[0])-1 for x in l.split()[1:])
    _o=human.body_verts;human.body_verts=lambda *a,**k:V.copy()
    try: ob,jp,M,P,R,used=human.make(key,0,0,0,(),pose,mat)
    finally: human.body_verts=_o
    ey={}
    for k,s in grp.items():
        q=P[sorted(s)];ce=(q.max(0)+q.min(0))/2;ey[k[7]]=(Vector(ce),(q.max(0)-q.min(0)).max()/2)
    return ob,jp,M,P,R,used,ey
def skinface(c):
    m=sc.skin(c['tone'],c['red'],c['seed'],.35,.35);t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='fm';sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(at.outputs['Color'],sp.inputs[0])
    prev=p.inputs['Base Color'].links[0].from_socket
    def mx(f,col,prev,k):
        q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(f,q.inputs[0]);q.inputs[1].default_value=k
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(q.outputs[0],x.inputs[0]);t.links.new(prev,x.inputs[6]);x.inputs[7].default_value=(*col,1);return x.outputs[2]
    r=c['red'];prev=mx(sp.outputs[1],(r[0]*1.0,r[1]*.78,r[2]*.78),prev,.72)
    prev=mx(sp.outputs[0],(r[0]*.72,r[1]*.52,r[2]*.58),prev,.86)
    prev=mx(sp.outputs[2],tuple((a*.55+b*.45) if c['beard']<.004 else (a*.12+b*.88) for a,b in zip(c['tone'],c['bcol'])),prev,.50 if c['beard']<.004 else .82)
    t.links.new(prev,p.inputs['Base Color'])
    if sum(c['tone'])<.5:p.inputs['Subsurface Scale'].default_value=.0022
    return m
def eye(ce,r,hr,c,look=(0,0)):
    """глазное яблоко с радужкой и роговицей; hr — матрица головы 3x3 (Y вперёд)"""
    N=sc.NT('eye');tc=N.n('ShaderNodeTexCoord');sx=N.n('ShaderNodeSeparateXYZ');N.l(tc.outputs['Object'],sx.inputs[0])
    d=N.math('SQRT',N.math('ADD',N.math('POWER',sx.outputs[0],2),N.math('POWER',sx.outputs[2],2)))
    an=N.math('ARCTAN2',sx.outputs[2],sx.outputs[0]);cb=N.n('ShaderNodeCombineXYZ');N.l(N.math('MULTIPLY',an,9),cb.inputs[0]);N.l(N.math('MULTIPLY',d,3),cb.inputs[1]);fib=N.noise(cb.outputs[0],1.6,4,.6)
    ir=c['iris'];irc=N.mix(fib,tuple(x*.45 for x in ir),tuple(min(1,x*1.9+.02) for x in ir))
    irc=N.mix(N.ramp(d,[(.17,1.),(.30,0.)]),irc,tuple(min(1,x*1.3+.05) for x in ir));irc=N.mix(N.ramp(d,[(.36,0.),(.455,1.)]),irc,tuple(x*.18 for x in ir))
    wh=N.mix(N.ramp(N.noise(tc.outputs['Object'],3.5,6,.65,1.5),[(.50,0.),(.68,.5)]),(.66,.61,.56),(.62,.26,.20))
    col=N.mix(N.ramp(d,[(.445,1.),(.485,0.)]),wh,irc);col=N.mix(N.ramp(d,[(.165,1.),(.185,0.)]),col,(.002,.002,.002))
    p=N.n('ShaderNodeBsdfPrincipled');N.l(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.25;p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Subsurface Radius'].default_value=(.004,.002,.001);p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.02;N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);o=bpy.context.object
    for v in o.data.vertices:
        q=math.hypot(v.co.x,v.co.z)
        if v.co.y>0 and q<.5: v.co*=1+.07*(1-(q/.5)**2)
    for f in o.data.polygons:f.use_smooth=True
    o.data.materials.append(N.m);R=hr.to_4x4()@Matrix.Rotation(math.radians(look[0]),4,'Z')@Matrix.Rotation(math.radians(look[1]),4,'X')
    o.matrix_world=Matrix.Translation(ce)@R@Matrix.Scale(r*.985,4);return o
def sample(co,me,wt,n,seed):
    """точки на треугольниках с весом вершин"""
    rng=np.random.default_rng(seed);tri=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3)
    w=wt[tri].mean(1);ok=w>.02;tri=tri[ok];w=w[ok];a,b,c=co[tri[:,0]],co[tri[:,1]],co[tri[:,2]];nr=np.cross(b-a,c-a);ar=np.linalg.norm(nr,axis=1);pr=w*ar;pr/=pr.sum()
    i=rng.choice(len(tri),n,p=pr);u,v=rng.random(n),rng.random(n);f=u+v>1;u[f]=1-u[f];v[f]=1-v[f]
    return a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*v[:,None],nr[i]/ar[i][:,None]
def build(key,expr='n',pose=None,at=(0,-.22),seat=.4525,look=(0,0),lod=1.,yaw=0,tweak=None):
    import guest
    c=CH[key];e=list(EXPR[expr]) if isinstance(expr,str) else expr
    ob,jp,M,P,RV,used,ey=makebody(key,c,e,pose or sitpose(),skinface(c))
    n=len(P);lip=np.clip(mask(['mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'],n)*1.5-.18,0,1)
    nose=np.clip(mask(['nose/nose-point-width-incr','cheek/l-cheek-volume-incr','cheek/r-cheek-volume-incr'],n)*.9,0,1)
    # система координат головы
    R=M['head'].to_3x3();EL,ER=ey['l'][0],ey['r'][0];mid=(EL+ER)/2;inv=R.inverted()
    loc=(P-np.array(mid))@np.array(R)   # x вправо(мир), y вперёд, z вверх в осях головы
    hd=np.array(jp['head']);x,y,z=loc.T;near=np.linalg.norm(loc,axis=1)<.22
    mth=P[lip>.5].mean(0);mz=((mth-np.array(mid))@np.array(R))[2]
    ax=np.abs(x)
    def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
    # борода: челюсть, подбородок, усы, баки
    low=mz+ (-.004 if c.get('low') else .010)
    jaw=ss(low+.012+.35*0,low-.012,z-np.clip((ax-.030)*1.15,0,.055))*ss(-.13,-.075,z)*ss(-.105,-.075,y)
    mus=ss(.030,.020,ax)*ss(mz+.004,mz+.010,z)*ss(mz+.026,mz+.017,z)
    bw=np.clip(jaw+mus*(.95 if not c.get('low') else .55),0,1)*(1-np.clip(lip*1.6,0,1))*near
    neck=ss(-.112,-.092,z);bw*=neck
    # брови
    bz=.0215+.004*np.clip((ax-.012)/.03,0,1)-.10*np.clip(ax-.040,0,1)*1.6
    th=(.0062 if c.get('bigbrow') else .0044)*(1-.45*np.clip((ax-.02)/.04,0,1));br=np.exp(-((z-bz-.0035*(1 if expr=='wow' else 0))/th)**2*1.0)*ss(.0085,.014,ax)*ss(.058,.046,ax)*(y>-.02)*near
    me0=ob.data;fa=me0.attributes.new('fm','FLOAT_COLOR','POINT');bs=np.clip(bw*(1.0 if c['beard']<.004 else .8)+br*.5,0,1)
    fa.data.foreach_set('color',np.stack([lip[used],nose[used]*near[used],bs[used],np.ones(len(used))],-1).astype(np.float32).ravel())
    wa={}
    for nm,w in(('w_b',bw),('w_e',br)):
        a=me0.attributes.new(nm,'FLOAT','POINT');a.data.foreach_set('value',w[used].astype(np.float32))
    dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float)
    def vat(nm):
        q=np.empty(len(me.vertices),np.float32);me.attributes[nm].data.foreach_get('value',q);return q
    wb,we=vat('w_b'),vat('w_e')
    # посадка и поворот к камере: модель смотрит в +Y -> разворачиваем
    pel=np.array(jp['pelvis.L']);nr=(abs(co[:,0])<.2)&(co[:,1]<pel[1]+.10)&(co[:,1]>pel[1]-.2);zmin=co[nr,2].min()
    TW=Matrix.Translation((at[0],at[1],seat-zmin-.02))@Matrix.Rotation(math.pi+yaw,4,'Z')@Matrix.Translation((0,-pel[1],0))
    before=set(sc.S.objects)-{ob}
    HR=R
    ctx=dict(RV=RV,polys=[tuple(f.vertices) for f in me.polygons],c=c,ob=ob,co=co,me=me,jp=jp,M=M,P=P,used=used,mid=mid,R=R,ey=ey,mz=mz,lod=lod);ctx.update(restneck=M['neck01'].inverted()@jp['neck01'],resth={k:M[k].inverted()@v for k,v in jp.items()})
    for s in 'lr': eye(ey[s][0],ey[s][1],R,c,look)
    # щетина/борода
    rnd=random.Random(c['seed']);fw=R@Vector((0,1,0));up=R@Vector((0,0,1));sd=R@Vector((1,0,0))
    def grow(w,num,L,rad,col,fn,k=4,rg=.3,nm='h'):
        pts,nn=sample(co,me,w,int(num*lod),c['seed']+int(L*1e5));out=[]
        for p,q in zip(pts,nn):
            p=Vector(p);q=Vector(q);dr=fn(p,q);l=L*rnd.uniform(.55,1.15);s=[tuple(p)];a=p
            for i in range(1,k):
                f=i/(k-1);v=(q*(.75*(1-f)+.12)+dr*(.45+f*.75)+Vector((rnd.gauss(0,.16),rnd.gauss(0,.16),rnd.gauss(0,.16)))).normalized();a=a+v*l/(k-1);s.append(tuple(a))
            out.append(s)
        guest.strands(nm,out,rad/ max(.5,lod**.5),guest.hairmat(col,rg))
    def bd(p,q):
        l=R.transposed()@(p-mid);d=-up*1.0+sd*(l.x*4)+fw*.1
        if l.z>mz: d=-up*.55+sd*math.copysign(.9,l.x if abs(l.x)>.002 else rnd.uniform(-1,1))
        return (d-q*d.dot(q)).normalized()
    if bw.max()>0: grow(wb,c['bn']*(2.4 if c['beard']>.004 else 1),c['beard'],.000085,c['bcol'],bd,4,.35)
    def bf(p,q):
        l=R.transposed()@(p-mid);d=sd*math.copysign(1,l.x)+up*(.55-14*max(0,abs(l.x)-.02));return (d-q*d.dot(q)).normalized()
    grow(we,1900 if c.get('bigbrow') else 1100,.0085,.000085,c['brow'],bf,4,.4)
    # ресницы: по краю века
    global LAST;LAST=ctx
    lash(ctx,ey,expr);hats(ctx);hairs(ctx)
    if c.get('glasses'): glasses(ctx)
    return ctx,TW,before
def finish(ctx,TW,before,extra=()):
    for o in list(sc.S.objects):
        if o not in before and o.type!='CAMERA' and o.type!='LIGHT' and o.parent is None and o not in extra: o.matrix_world=TW@o.matrix_world
def lash(x,ey,expr):
    import guest
    rnd=random.Random(3);bvh=BVHTree.FromPolygons([Vector(v) for v in x['co']],[tuple(p.vertices) for p in x['me'].polygons]);R=x['R'];out=[]
    for s in 'lr':
        ce,r=ey[s]
        for i in range(70):
            u=rnd.uniform(-1,1);sx=u*r*1.02
            for up,L in((1,.0075),(-1,.0040)):
                if up<0 and rnd.random()<.45:continue
                # ищем край века сверху вниз
                hit=None
                for k in range(40):
                    zz=up*(.0115-k*.0005);o=ce+R@Vector((sx,.06,zz));h=bvh.ray_cast(o,R@Vector((0,-1,0)))
                    if h[0] is None: continue
                    depth=(R.transposed()@(h[0]-ce)).y
                    es=r*r-sx*sx-zz*zz
                    if es>0 and depth<math.sqrt(es)-.0004: break
                    hit=h[0]
                if hit is None: continue
                d=(R@Vector((u*.45,.9,up*.55))).normalized();e=(R@Vector((u*.5,.45,up*1.0))).normalized();l=L*rnd.uniform(.7,1.1)*(1-.3*abs(u));out.append([tuple(hit),tuple(hit+d*l*.45),tuple(hit+d*l*.65+e*l*.4)])
    if out: guest.strands('lash',out,.000055,guest.hairmat((.012,.008,.006),.4))
def hats(x):
    import guest
    # guest.hat ожидает вид со спины: текст кладём на лоб
    c=x['c'];o=x['ob'];guest.CAMLOCAL=Vector(x['mid'])+x['R']@Vector((0,2,.12))
    R=x['R'];l=(x['co']-np.array(x['mid']))@np.array(R);q=np.abs(l[:,2]-.055)<.006;q&=(np.linalg.norm(l,axis=1)<.25)&(np.abs(l[:,0])<.092)&(l[:,1]<.040)&(l[:,1]>-.21);sl=l[q];yc=(sl[:,1].max()+sl[:,1].min())/2;sx=np.abs(sl[:,0]).max()+.003;sy=(sl[:,1].max()-sl[:,1].min())/2+.003
    lo={'kolpak':.035,'budenovka':.045,'panama':.052,'ushanka':.062}[c['hatk']]
    T=R@Matrix.Rotation(math.radians(9),3,'X');up=T@Vector((0,0,1));fw=T@Vector((0,1,0));sd=T@Vector((1,0,0));ctr=x['mid']+R@Vector((0,yc,.030+lo-.004))
    guest.HATSET=(ctr,sd,fw,up,sx,sy);guest.hat(c,o,x['co'],Vector((0,0,0)),x['jp'],x['M'],None)
def hairs(x):
    import guest
    c=x['c'];co=x['co'];me=x['me'];R=x['R'];mid=np.array(x['mid']);l=(co-mid)@np.array(R);X_,Y_,Z_=l.T;d=np.linalg.norm(l-np.array([0,-.075,.02]),axis=1);rnd=random.Random(2)
    # виски и затылок до шапки
    side=(np.abs(X_)>.048)&(Z_<.075)&(Z_>(-.035 if not c.get('long') else -.02))&(Y_<-.035-.25*np.clip(.05-Z_,0,.1))&(d<.17);back=(Y_<-.10)&(Z_<.07)&(Z_>-.10)&(d<.19)
    ear=np.zeros(len(co),bool)
    w=((side|back)).astype(float)*np.clip((Z_+.11)/.05,.1,1)
    # уши исключить по расстоянию от черепа
    w[(np.abs(X_)>.082)&(Z_<.03)]=0
    if w.sum()==0:return
    n=int((7000 if not c.get('long') else 9000)*x['lod']);L=.085 if c.get('long') else (.010 if c['txt']=='КИРИЛЛ' else .016)
    pts,nn=sample(co,me,w,n,5);out=[];up=R@Vector((0,0,1));sd=R@Vector((1,0,0));fw=R@Vector((0,1,0))
    for p,q in zip(pts,nn):
        p=Vector(p);q=Vector(q);lx=(R.transposed()@(p-Vector(mid))).x;l_=L*rnd.uniform(.6,1.15);s=[tuple(p)];a=p;k=7 if c.get('long') else 4
        for i in range(1,k):
            f=i/(k-1);v=(q*(.6*(1-f)+(.02 if c.get('long') else .25))-up*(.8+f*.5)-fw*(.25 if not c.get('long') else .10)+sd*math.copysign(.10*math.sin(f*3),lx)+Vector((rnd.gauss(0,.09),rnd.gauss(0,.09),0))).normalized();a=a+v*l_/(k-1);s.append(tuple(a))
        out.append(s)
    guest.strands('hair',out,.00007 if not c.get('long') else .000075,guest.hairmat(c['hair'],.3))
def glasses(x):
    c=x['c'];R=x['R'];EL,ER=x['ey']['l'][0],x['ey']['r'][0];mid=x['mid'];sep=(EL-ER).length/2;yo=.030
    N=sc.NT('gl');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.008,.008,.009,1);p.inputs['Roughness'].default_value=.18;N.l(p.outputs[0],N.out.inputs[0])
    G=sc.NT('lens');gb=G.n('ShaderNodeBsdfTransparent');gg=G.n('ShaderNodeBsdfGlossy');gg.inputs['Roughness'].default_value=.02;fr=G.n('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;ms=G.n('ShaderNodeMixShader');G.l(fr.outputs[0],ms.inputs[0]);G.l(gb.outputs[0],ms.inputs[1]);G.l(gg.outputs[0],ms.inputs[2]);G.l(ms.outputs[0],G.out.inputs[0])
    def tube(pts,r,cyc=False,nm='t'):
        cu=bpy.data.curves.new(nm,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
        for i,q in enumerate(pts): s.points[i].co=(*q,1)
        s.use_cyclic_u=cyc;cu.materials.append(N.m);o=bpy.data.objects.new(nm,cu);sc.S.collection.objects.link(o)
    W=lambda a,b,z:mid+R@Vector((a,b,z))
    rx,rz=(.0235,.0215) if c['glasses']=='round' else (.0275,.0190);e=2.1 if c['glasses']=='round' else 4.2
    for s in(-1,1):
        cx=s*(sep*.98);ring=[]
        for i in range(56):
            a=i/56*2*math.pi;ca,sa=math.cos(a),math.sin(a);q=(abs(ca)**e+abs(sa)**e)**(-1/e);ring.append(W(cx+ca*q*rx,yo-.0035*((ca*q*rx+s*.010)/.03)**2*1.2,-.002+sa*q*rz-(.0012 if sa<0 else 0)))
        tube(ring,.0015 if c['glasses']=='round' else .0021,True)
        me=bpy.data.meshes.new('lens');me.from_pydata([tuple(q) for q in ring],[],[tuple(range(56))]);o=bpy.data.objects.new('lens',me);sc.S.collection.objects.link(o);me.materials.append(G.m);o.visible_shadow=False
        tube([W(cx+s*rx*.97,yo-.004,.006),W(cx+s*(rx+.006),yo-.008,.007),W(s*(sep+rx+.013),yo-.05,.007),W(s*(sep+rx+.014),yo-.115,.002)],.0017)
    b=sep*.98-rx;tube([W(-b*1.02,yo+.000,.003),W(-b*.4,yo+.0035,.0065),W(b*.4,yo+.0035,.0065),W(b*1.02,yo+.000,.003)],.0017)
def sitpose(lean=4,armL=(20,30),armR=(20,30),fore=(52,52),inn=(26,26),tilt=0,turn=0,nod=0,sp=8,extra=None):
    p={'root':[(X,3)],'spine05':[(X,-lean*.3)],'spine04':[(X,-lean*.3)],'spine03':[(X,-lean*.25),(Z,turn*.2)],'spine02':[(X,-lean*.15),(Z,turn*.1)],'spine01':[(X,0),(Z,turn*.1)],
       'neck01':[(X,-2)],'neck02':[(Y,tilt*.4),(Z,turn*.2)],'neck03':[(Y,tilt*.3),(Z,turn*.2)],'head':[(X,-3+nod),(Y,tilt*.3),(Z,turn*.3)]}
    for s,sg,ar,f,i in(('L',-1,armL,fore[0],inn[0]),('R',1,armR,fore[1],inn[1])):
        p['upperleg01.'+s]=[(X,88),(Z,-sg*sp)];p['lowerleg01.'+s]=[(X,-84)]
        p['shoulder01.'+s]=[(Y,sg*6)];p['upperarm01.'+s]=[(Y,sg*ar[0]),(X,ar[1])];p['lowerarm01.'+s]=[(X,f),(Z,sg*i)]
    if extra: p.update(extra)
    return p

def terry(col):
    N=sc.NT('terry');tc=N.n('ShaderNodeTexCoord');p=N.n('ShaderNodeBsdfPrincipled');v=tc.outputs['Object']
    vo=N.n('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=420;N.l(v,vo.inputs['Vector']);b=N.noise(v,60,5,.6)
    N.l(N.mix(N.math('MULTIPLY',vo.outputs[0],.75),col,tuple(x*.45 for x in col)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=1;p.inputs['Sheen Weight'].default_value=.5;p.inputs['Sheen Roughness'].default_value=.5
    N.l(N.bump(N.math('ADD',N.math('MULTIPLY',vo.outputs[0],-1),N.math('MULTIPLY',b,.6)),.8,.0022),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def robe(x,sim=0,fz=1.,sleeve=.62):
    """махровый халат: оболочка по телу + симуляция ткани + шалевый воротник"""
    import guest
    c=x['c'];P=x['P'];jp=x['jp'];n=len(P);W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];rob=c.get('robot')
    g={k:np.zeros(n) for k in('t','a','f','h','l','s')}
    for k,pr in W.items():
        t='s' if k.startswith('lowerleg') or 'foot' in k or 'toe' in k else 'l' if k.startswith('upperleg') else 'f' if 'lowerarm' in k else 'h' if any(q in k for q in('wrist','finger','metacarpal')) else 'a' if 'upperarm' in k or 'shoulder' in k or 'clavicle' in k else 'h' if any(q in k for q in('neck0','head','jaw','eye','oris','tongue','levator','special','temporal','risorius','orbic')) and 'neck01' not in k else 't'
        for i,w in pr:g[t][i]+=w
    RV=x['RV'];rh=x['resth'];nk=np.array(x['restneck']);F=human.base()['f'];vz0=nk[2]-.27
    def ok(i):
        if g['h'][i]>.5 or g['s'][i]>.5: return False
        p=RV[i]
        if g['f'][i]>.4:
            q='L' if p[0]<0 else 'R';a,b=np.array(rh['lowerarm01.'+q]),np.array(rh['wrist.'+q]);t=np.dot(p-a,b-a)/np.dot(b-a,b-a)
            if t>sleeve or (rob and q=='L'): return False
        if rob and p[0]<0 and g['a'][i]>.5 and np.linalg.norm(p-np.array(rh['upperarm01.L']))>.13: return False
        if p[1]>nk[1]-.02 and p[2]>vz0 and abs(p[0])<(p[2]-vz0)*.34: return False
        return p[2]<=nk[2]-.004
    K=np.array([ok(i) for i in range(n)]);fs=[f for f in F if all(K[i] for i in f)]
    us=np.unique(np.concatenate([np.array(f) for f in fs]));mp=-np.ones(n,int);mp[us]=np.arange(len(us))
    me=bpy.data.meshes.new('robe');me.from_pydata(P[us].tolist(),[],[[int(mp[i]) for i in f] for f in fs]);me.update();ra=me.attributes.new('rest','FLOAT_VECTOR','POINT');ra.data.foreach_set('vector',RV[us].astype(np.float32).ravel());o=bpy.data.objects.new('robe',me);sc.S.collection.objects.link(o)
    # драпировка: сгладить рельеф тела, отступить наружу, складки
    ed=np.array([e.vertices[:] for e in me.edges]);dg_=np.bincount(ed.ravel(),minlength=len(us)).astype(float);q0=P[us].copy();q=q0.copy();cntf=np.zeros(len(us));ek=np.zeros(len(ed))
    from collections import Counter
    ce=Counter(tuple(sorted(k)) for f in me.polygons for k in f.edge_keys);bd=np.zeros(len(us),bool)
    for (a,b),k in ce.items():
        if k==1: bd[a]=bd[b]=True
    for _ in range(22):
        ac=np.zeros_like(q);np.add.at(ac,ed[:,0],q[ed[:,1]]);np.add.at(ac,ed[:,1],q[ed[:,0]]);nq=q*.4+.6*ac/dg_[:,None];nq[bd]=q[bd];q=nq
    be=np.array([k for k,n_ in ce.items() if n_==1]);bdg=np.bincount(be.ravel(),minlength=len(us)).astype(float);bdg[bdg==0]=1
    for _ in range(14):
        ac=np.zeros_like(q);np.add.at(ac,be[:,0],q[be[:,1]]);np.add.at(ac,be[:,1],q[be[:,0]]);q[bd]=(q*.5+.5*ac/bdg[:,None])[bd]
    for v,k in zip(me.vertices,q):v.co=k
    me.update();no=np.array([v.normal[:] for v in me.vertices]);dp=((q0-q)*no).sum(1);q=q+no*np.maximum(dp,0)[:,None]*.9
    arm=np.clip(g['f'][us]+g['a'][us],0,1);q=q+no*(.017+.013*arm)[:,None]
    for i,v in enumerate(me.vertices): v.co=q[i]
    s=o.modifiers.new('s','SUBSURF');s.levels=3;s.render_levels=3
    m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m2
    el={k:Vector(jp['lowerarm01.'+k]) for k in 'LR'};wr={k:Vector(jp['wrist.'+k]) for k in 'LR'};shd={k:Vector(jp['upperarm01.'+k]) for k in 'LR'};sd0=c['seed']*5.3
    nn=[v.normal.copy() for v in m2.vertices];rr_=np.empty(len(m2.vertices)*3,np.float32);m2.attributes['rest'].data.foreach_get('vector',rr_);rr_=rr_.reshape(-1,3)
    for v,no_,rq in zip(m2.vertices,nn,rr_):
        p=v.co.copy();rq=Vector(rq.tolist());k='L' if p.x<0 else 'R';a,b,e=shd[k],el[k],wr[k];best=None
        for u,w in((a,b),(b,e)):
            d=w-u;t=max(0,min(1,(p-u).dot(d)/d.length_squared));dist=(p-u-d*t).length
            if best is None or dist<best[0]:best=(dist,t,u,d,w is e)
        if best[0]<.085 and abs(p.x)>.12: # рукав: складки поперёк руки
            al=(best[1]+(1 if best[4] else 0))*best[3].length;ang=math.atan2((p-best[2]).dot(Vector((0,0,1))),(p-best[2]).dot(Vector((0,1,0))))
            h=noise.noise(Vector((al*26+math.sin(ang*1.0+sd0)*1.3,math.cos(ang)*.9,sd0)));near_e=math.exp(-((p-el[k]).length/.09)**2);r_=(.45-abs(h))*2*(.0045+.010*near_e)
        else:
            h=noise.noise(Vector((rq.x*15+rq.z*4*(1 if rq.x>0 else -1),rq.y*8,rq.z*3.2+sd0)));r_=(.42-abs(h))*2*(.0075)
        r_+=noise.noise(rq*9+Vector((sd0,0,0)))*.006;v.co=p+no_*r_
    m2.update()
    T=terry(c['robe']);o.data.materials.clear();o.data.materials.append(T)
    for f in o.data.polygons:f.use_smooth=True
    so=o.modifiers.new('so','SOLIDIFY');so.thickness=.007;so.offset=1
    bpy.context.view_layer.update();mm=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();co=np.empty(len(mm.vertices)*3,np.float32);mm.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float)
    bv=BVHTree.FromPolygons([Vector(v) for v in co],[tuple(f.vertices) for f in mm.polygons]);bb=BVHTree.FromPolygons([Vector(v) for v in x['co']],x['polys'])
    NB=Vector(jp['neck01']);zb=NB.z;V=[];Fc=[];nt=80;nw=9
    for sd in(-1,1):
        A=np.zeros((nt+1,nw,3))
        for i in range(nt+1):
            t=i/nt
            for j in range(nw):
                w=j/(nw-1)*.066
                if t<.38:
                    th=math.pi*(1-.5*t/.38);d=Vector((sd*math.sin(th),math.cos(th),0));T0=Vector((NB.x,NB.y-.005,zb+.050-.012*(t/.38)-w*.85))
                else:
                    u=(t-.38)/.62;kk=min(1,u*3.2);kk=kk*kk*(3-2*kk);d=Vector((sd*(1-kk),kk+1e-3,0)).normalized();ux=u**.8
                    T0=Vector((NB.x+sd*((.078*(1-ux)-.014*ux)+w*(.25+.75*kk)),NB.y-.01,zb+.038-.40*u-w*.85*(1-kk)-w*.18*kk))
                o2=T0+d*.6;hs=[h for h in(bv.ray_cast(o2,-d,.72),bb.ray_cast(o2,-d,.72)) if h[0] is not None]
                A[i,j]=(min(hs,key=lambda h:h[3])[0]+d*(.005+(.005 if sd>0 else 0)+.010*math.sin(math.pi*min(1,(j+.5)/nw)))) if hs else T0+d*.08
        for _ in range(9): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
        for _ in range(2): A[:,1:-1]=(A[:,:-2]+2*A[:,1:-1]+A[:,2:])/4
        b=len(V);V+=[tuple(p) for r in A for p in r]
        for i in range(nt):
            for j in range(nw-1):
                q=(b+i*nw+j,b+i*nw+j+1,b+(i+1)*nw+j+1,b+(i+1)*nw+j);Fc.append(q if sd<0 else q[::-1])
    ax0=Vector(jp['spine04']);zt=zb-.385;V2=[];F2=[];nb=96;hb=5;fr=[]
    tb=(Vector(jp['spine03'])-Vector(jp['spine05'])).normalized();base=ax0+tb*((zt-ax0.z)/tb.z);bx=Vector((1,0,0));by=tb.cross(bx).normalized();RD=np.zeros((nb,hb))
    for i in range(nb):
        a=2*math.pi*i/nb;d=bx*math.cos(a)+by*math.sin(a)
        for j in range(hb):
            h=bv.ray_cast(base+tb*((j-2)*.0125),d,.42);RD[i,j]=(h[3] if h[0] is not None else np.nan)
    RD[np.isnan(RD)]=np.nanmedian(RD);RD=np.minimum(RD,np.median(RD)*1.5)
    for _ in range(4): RD=(np.roll(RD,1,0)+2*RD+np.roll(RD,-1,0))/4
    RD=RD.mean(1,keepdims=True)*.6+RD*.4
    for i in range(nb):
        a=2*math.pi*i/nb;d=bx*math.cos(a)+by*math.sin(a)
        for j in range(hb): V2.append(tuple(base+tb*((j-2)*.0125)+d*(RD[i,j]+.013-.0012*(j-2)**2)))
    for i in range(nb):
        for j in range(hb-1):
            q=(i*hb+j,((i+1)%nb)*hb+j,((i+1)%nb)*hb+j+1,i*hb+j+1);F2.append(q)
    T2=terry(tuple(v*.80 for v in c['robe']));be_=sc.obj('belt',V2,F2,T2,True);so=be_.modifiers.new('so','SOLIDIFY');so.thickness=.010;so.offset=0;sb=be_.modifiers.new('sb','SUBSURF');sb.levels=1;sb.render_levels=1
    fi=int(np.argmax([by.y*math.sin(2*math.pi*i/nb) for i in range(nb)]));fp=Vector(V2[fi*hb+2]);out_=by*(1 if by.y>0 else -1)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=fp+out_*.012);kn=bpy.context.object;kn.scale=(.030,.018,.024);kn.data.materials.append(T2)
    for f in kn.data.polygons:f.use_smooth=True
    for sg in(-1,1):
        pts=[]
        for k in range(9):
            t=k/8;o3=fp+Vector((sg*(.012+.040*t),0,-.19*t));h=bv.ray_cast(o3+Vector((0,.35,0)),Vector((0,-1,0)),.5);y=h[0].y if h[0] is not None else fp.y;pts.append(Vector((o3.x,max(y,fp.y-.02)+.012,o3.z)))
        V3=[];F3=[]
        for p3 in pts: V3+=[tuple(p3-Vector((.017,0,0))),tuple(p3+Vector((0,.004,0))),tuple(p3+Vector((.017,0,0)))]
        for k in range(8):
            for m in(0,1):F3.append((k*3+m,k*3+m+1,k*3+m+4,k*3+m+3))
        t3=sc.obj('tail',V3,F3,T2,True);so=t3.modifiers.new('so','SOLIDIFY');so.thickness=.008;so.offset=0;sb=t3.modifiers.new('sb','SUBSURF');sb.levels=2;sb.render_levels=2
    cr=sc.obj('collar',V,Fc,T,True);so=cr.modifiers.new('so','SOLIDIFY');so.thickness=.013;so.offset=0;sb=cr.modifiers.new('sb','SUBSURF');sb.levels=2;sb.render_levels=2
    bpy.context.view_layer.update();rnd=random.Random(9);hm=guest.hairmat(tuple(min(.92,v*1.15+.01) for v in c['robe']),.7);dg=bpy.context.evaluated_depsgraph_get()
    for ob_,num in((o,42000),(cr,20000)):
        q=ob_.evaluated_get(dg).to_mesh();q.calc_loop_triangles();cc=np.empty(len(q.vertices)*3,np.float32);q.vertices.foreach_get('co',cc);cc=cc.reshape(-1,3).astype(float);w=np.ones(len(cc));w[cc[:,1]<jp['spine02'].y-.05]=.12
        pt,nn=sample(cc,q,w,int(num*fz*x['lod']),7);out=[]
        for a,b in zip(pt,nn):
            a=Vector(a);b=Vector(b);d=(b+Vector([rnd.gauss(0,.55) for _ in range(3)])).normalized();l=rnd.uniform(.0018,.0042);out.append([tuple(a),tuple(a+d*l*.6),tuple(a+d*l+Vector([rnd.gauss(0,.0008) for _ in range(3)]))])
        guest.strands('fz',out,.00011,hm)
    return o

# ---------- кинематика рук
_sk=None
def skel(c,e):
    B=json.load(open(D+'rigs/default.mhskel'));V=human.body_verts(c['m'],c['w'],c['h'],c['sh']);J={k:V[i].mean(0) for k,i in B['joints'].items()}
    f=lambda q:Vector((-q[0]*.1,q[2]*.1,q[1]*.1));return {k:(b['parent'],f(J[b['head']]),f(J[b['tail']])) for k,b in B['bones'].items()}
def fk(sk,pose):
    M={}
    def go(k):
        if k in M:return M[k]
        p,h,_=sk[k];R=Matrix.Identity(4)
        for ax,dg in pose.get(k,()): R=Matrix.Rotation(math.radians(dg),4,ax)@R
        T=Matrix.Translation(h)@R@Matrix.Translation(-h);M[k]=(go(p)@T) if p else T;return M[k]
    for k in sk:go(k)
    return M
def frame3(d,n):
    d=d.normalized();n=(n-d*n.dot(d)).normalized();return Matrix((d,n,d.cross(n))).transposed()
def aa(R):
    q=R.to_quaternion();ax,an=q.to_axis_angle();return [(tuple(ax),math.degrees(an))]
def reach(key,pose,hands):
    """hands: {'L'|'R':(цель(ankers)->Vector, локоть, поворот кисти, сжатие)}; модель смотрит в +Y, L слева (x<0)"""
    c=CH[key];sk=skel(c,None);pose=dict(pose)
    for s,sg in(('L',-1),('R',1)):
        for k in('upperarm01.','lowerarm01.','upperarm02.','lowerarm02.','wrist.'):pose.pop(k+s,None)
    M=fk(sk,pose);jp=lambda k:M[k]@sk[k][1]
    A=dict(C=(jp('upperarm01.L')+jp('upperarm01.R'))/2,head=jp('head'),HR=M['head'].to_3x3(),kneeL=jp('lowerleg01.L'),kneeR=jp('lowerleg01.R'),hipL=jp('upperleg01.L'),hipR=jp('upperleg01.R'),shL=jp('upperarm01.L'),shR=jp('upperarm01.R'))
    for s,(tg,pole,roll,curl) in hands.items():
        sg=-1 if s=='L' else 1;W=tg(A);S0,E0,W0=sk['upperarm01.'+s][1],sk['lowerarm01.'+s][1],sk['wrist.'+s][1]
        S=jp('upperarm01.'+s);a,b=(E0-S0).length,(W0-E0).length;d=W-S;L=min(d.length,(a+b)*.985);dn=d.normalized();W=S+dn*L
        pv=Vector((pole[0]*sg,pole[1],pole[2]));pv=(pv-dn*pv.dot(dn)).normalized();ca=(a*a+L*L-b*b)/(2*a*L);E=S+dn*a*ca+pv*a*math.sqrt(max(0,1-ca*ca))
        n0=(E0-S0).cross(W0-E0);n=(E-S).cross(W-E)
        RU=frame3(E-S,n)@frame3(E0-S0,n0).transposed();RF=frame3(W-E,n)@frame3(W0-E0,n0).transposed()
        PU=M[sk['upperarm01.'+s][0]].to_3x3();pose['upperarm01.'+s]=aa(PU.inverted()@RU);pose['lowerarm01.'+s]=aa(RU.inverted()@RF)
        ax=(W0-E0).normalized();r=roll*sg;pose['lowerarm02.'+s]=[(tuple(ax),r*.55)];pose['wrist.'+s]=[(tuple(ax),r*.45)]
        F0,I0,K0=[sk[f'finger{i}-1.{s}'][1] for i in(3,2,5)];pal=(F0-W0).cross(K0-I0).normalized()
        if pal.z>0:pal=-pal
        for f in range(2,6):
            q=sk[f'finger{f}-1.{s}'];fd=(sk[f'finger{f}-3.{s}'][2]-q[1]).normalized();ca_=fd.cross(pal).normalized()
            for j,an in((1,58),(2,72),(3,48)): pose[f'finger{f}-{j}.{s}']=[(tuple(ca_),an*curl)]
        if curl>.3:
            q=sk['finger1-1.'+s];fd=(sk['finger1-3.'+s][2]-q[1]).normalized();ca_=fd.cross(pal).normalized()
            for j,an in((2,30),(3,30)): pose[f'finger1-{j}.{s}']=[(tuple(ca_),an*curl)]
    return pose
