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
 'sm':ex('mouth-corner-puller',1.25)+ex('eye-*-slit',.06)+ex('mouth-upward-retraction',.05),
 'grin':ex('mouth-corner-puller',1.15)+ex('mouth-open',.22)+ex('eye-*-slit',.08)+ex('mouth-upward-retraction',.55)+ex('mouth-retraction',.35),
 'n':ex('mouth-corner-puller',.6)+ex('eye-*-slit',.10),
 'shut':ex('eye-*-closure',1.0)+ex('eyebrows-*-down',.65)+ex('mouth-corner-puller',.75)+ex('nose-compression',.5)+ex('mouth-compression',.25),
 'wow':ex('eye-*-opened-up',.9)+ex('eyebrows-*-up',1.0)+ex('mouth-open',.75)+ex('mouth-depression',.2),
 'blink':ex('eye-*-closure',1.0)+ex('mouth-corner-puller',.42),
 'talk':ex('mouth-open',.38)+ex('mouth-corner-puller',.35)+ex('eyebrows-*-up',.35),
 'laugh':ex('mouth-corner-puller',1.0)+ex('mouth-open',.35)+ex('eye-*-slit',.7),
}
CH={
 'buran':dict(m=.55,w=-.2,h=.35,tone=(.60,.36,.25),red=(.60,.225,.15),hair=(.265,.175,.092),cheek=.50,brow=(.17,.10,.05),iris=(.19,.28,.30),beard=.0075,bcol=(.185,.105,.052),bn=8500,style='tousle',smile=.45,
   sh=[('head/head-rectangular',.6),('head/head-scale-vert-incr',.3),('chin/chin-width-incr',.4),('nose/nose-scale-vert-incr',.25),('eyebrows/eyebrows-trans-down',.35)],hatk=None,asym=[('expression/units/caucasian/eye-left-opened-up',0.4),('expression/units/caucasian/eye-right-opened-up',0.4)],txt='БУРАН',num='1',robe=(.52,.10,.06),trim=(.82,.76,.66),shorts=(.07,.07,.09),seed=1),
 'kim':dict(m=.35,w=.65,h=0,tone=(.62,.375,.255),red=(.63,.25,.165),hair=(.085,.050,.028),brow=(.085,.050,.028),iris=(.15,.25,.34),beard=.0085,bcol=(.17,.075,.030),bn=7500,style='buzz',cheek=.22,smile=.7,moles=[(-.044,-.012),(-.036,-.030)],
   sh=[('head/head-round',.35),('head/head-fat-incr',.45),('nose/nose-point-width-incr',.3)]+two('cheek/*-cheek-bones-incr',.35)+two('eyes/*-eye-height2-decr',.30)+two('eyes/*-eye-corner2-up',.2),
   asym=[('expression/units/caucasian/eye-right-slit',.30),('expression/units/caucasian/eye-left-slit',.40),('expression/units/caucasian/eye-left-closure',.17),('expression/units/caucasian/eyebrows-left-down',.5),('expression/units/caucasian/eyebrows-right-extern-up',.6)],
   hat=(.055,.085,.15),band=(.65,.60,.5),txt='КИМ',num='7',hatk=None,robe=(.16,.30,.52),trim=(.80,.78,.70),shorts=(.42,.07,.05),seed=2),
 'pasha':dict(m=.1,w=-1.1,h=.45,tone=(.64,.41,.30),red=(.64,.27,.19),hair=(.11,.065,.035),brow=(.10,.056,.032),iris=(.17,.27,.30),beard=.0026,bcol=(.20,.11,.055),bn=5200,style='short',smile=.75,cheek=.35,
   sh=[('head/head-oval',.6),('head/head-fat-decr',.6),('nose/nose-scale-depth-incr',.35),('nose/nose-scale-vert-incr',.35),('chin/chin-prominent-incr',.3),('mouth/mouth-laugh-lines-in',.8),('mouth/mouth-scale-horiz-incr',.35)]+two('ears/*-ear-wing-incr',.5),hat=(.030,.040,.085),band=(.70,.16,.05),asym=[('expression/units/caucasian/eye-left-opened-up',0.3),('expression/units/caucasian/eye-right-opened-up',0.3)],txt='3000',num='3000',hatk='cap',robe=(.62,.43,.10),trim=(.05,.05,.06),shorts=(.08,.12,.22),glasses='round',robot=True,seed=3),
 'danila':dict(m=0,w=2.2,h=.3,tone=(.66,.41,.30),red=(.70,.235,.170),hair=(.060,.034,.018),brow=(.12,.068,.036),iris=(.17,.25,.28),beard=.0036,bcol=(.16,.085,.040),bn=5600,low=1,style='spiky',smile=.45,cheek=.25,
   sh=[('head/head-round',1.),('head/head-fat-incr',1.),('neck/neck-double-incr',.8),('nose/nose-point-width-incr',.4),('chin/chin-width-incr',.5)]+two('cheek/*-cheek-volume-incr',.8),hatk=None,asym=[('expression/units/caucasian/eye-left-opened-up',0.3),('expression/units/caucasian/eye-right-opened-up',0.3)],txt='ДАНИЛА',num='100',robe=(.38,.60,.62),trim=(.85,.82,.74),shorts=(.10,.20,.24),glasses='rect',seed=5),
 'kirill':dict(m=.9,w=1.0,h=.4,tone=(.455,.262,.158),red=(.47,.185,.110),hair=(.024,.015,.010),brow=(.018,.011,.008),iris=(.15,.14,.085),beard=.0105,bcol=(.032,.018,.011),bn=12000,style='fade',bigbrow=1,smile=.62,cheek=.62,
   sh=[('head/head-square',.4),('head/head-rectangular',.25),('nose/nose-scale-vert-incr',.25),('nose/nose-point-width-incr',.35),('chin/chin-width-incr',.35),('eyebrows/eyebrows-trans-down',.5)],hatk=None,txt='КИРИЛЛ',num='10',robe=(.76,.72,.63),trim=(.55,.08,.05),shorts=(.055,.055,.06),seed=6),
 'tim':dict(m=.25,w=.1,h=.1,tone=(.64,.40,.285),red=(.65,.26,.18),hair=(.060,.035,.020),brow=(.040,.024,.014),iris=(.14,.075,.035),beard=.0013,bcol=(.12,.07,.04),bn=2600,style='messy',smile=0,
   sh=[('head/head-oval',.35),('head/head-triangular',.25),('nose/nose-point-width-incr',.5),('nose/nose-flaring-incr',.45),('forehead/forehead-scale-vert-incr',.3)]+two('eyes/*-eye-scale-incr',.4)+[],asym=[('expression/units/caucasian/eye-left-opened-up',0.95),('expression/units/caucasian/eye-right-opened-up',0.95),('expression/units/caucasian/eyebrows-left-inner-up',1.),('expression/units/caucasian/eyebrows-right-inner-up',1.),('expression/units/caucasian/eyebrows-left-up',.5),('expression/units/caucasian/eyebrows-right-up',.5),('expression/units/caucasian/mouth-open',.16)],hatk=None,txt='ТИМУР',num='5',robe=(.14,.38,.20),trim=(.80,.76,.62),shorts=(.42,.38,.30),seed=4),
}
def makebody(key,c,expr,pose,mat):
    cl=max([k for q,k in expr if 'closure' in q]+[0]);sm=c.get('smile',.6)/.6
    expr=[(q,k*sm if 'corner-puller' in q and cl<.5 else k) for q,k in expr]+[(q,k*(1-min(1,cl*1.3))) for q,k in c.get('asym',[])]
    V=human.body_verts(c['m'],c['w'],c['h'],c['sh']+expr);n=len(V)
    grp={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('g '):g=l.split()[1]
        elif l.startswith('f ') and 'eye' in (g or '') and g.endswith('eye'): grp.setdefault(g,set()).update(int(x.split('/')[0])-1 for x in l.split()[1:])
    V=V.copy() # увеличиваем глаза вместе с веками
    kk=1+(c.get('big',1.42)-1)*(1-.45*min(1,max(0,cl)));hs_=c.get('hs',1.);E_=[V[sorted(q)] for q in grp.values()];ces=[(q.max(0)+q.min(0))/2 for q in E_];V1=V.copy()
    for ce in ces:
        d_=np.linalg.norm(V-ce,axis=1)/hs_;t_=np.clip((d_-.13)/(.66-.13),0,1);f_=(1-t_*t_*(3-2*t_))**1.3;V1+=(V-ce)*((kk-1)*f_)[:,None];t2=np.clip((d_-.10)/.75,0,1);V1[:,2]-=(kk-1)*.135*hs_*(1-t2*t2*(3-2*t2))
    V=V1
    _o=human.body_verts;human.body_verts=lambda *a,**k:V.copy()
    try: ob,jp,M,P,R,used=human.make(key,0,0,0,(),pose,mat)
    finally: human.body_verts=_o
    ey={}
    for k,s in grp.items():
        q=P[sorted(s)];ce=(q.max(0)+q.min(0))/2;ey[k[7]]=(Vector(ce),(q.max(0)-q.min(0)).max()/2)
    return ob,jp,M,P,R,used,ey
def skinface(c):
    m=sc.skin(c['tone'],c['red'],c['seed'],c.get('sweat',.35),0.);t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='fm';sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(at.outputs['Color'],sp.inputs[0])
    prev=p.inputs['Base Color'].links[0].from_socket
    def mx(f,col,prev,k):
        q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(f,q.inputs[0]);q.inputs[1].default_value=k
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(q.outputs[0],x.inputs[0]);t.links.new(prev,x.inputs[6]);x.inputs[7].default_value=(*col,1);return x.outputs[2]
    r=c['red'];prev=mx(sp.outputs[1],(r[0]*1.0,r[1]*.78,r[2]*.78),prev,.72)
    prev=mx(sp.outputs[0],(r[0]*.72,r[1]*.52,r[2]*.58),prev,.86)
    prev=mx(sp.outputs[2],tuple((a*.55+b*.45) if c['beard']<.004 else (a*.12+b*.88) for a,b in zip(c['tone'],c['bcol'])),prev,.50 if c['beard']<.004 else .82)
    prev=mx(at.outputs['Alpha'],tuple(v*1.1 for v in c['hair']),prev,.93)
    t.links.new(prev,p.inputs['Base Color'])
    if sum(c['tone'])<.5:p.inputs['Subsurface Scale'].default_value=.0022
    return m
def eye0(ce,r,hr,c,look=(0,0)):
    """глазное яблоко с радужкой и роговицей; hr — матрица головы 3x3 (Y вперёд)"""
    N=sc.NT('eye');tc=N.n('ShaderNodeTexCoord');sx=N.n('ShaderNodeSeparateXYZ');N.l(tc.outputs['Object'],sx.inputs[0])
    d=N.math('SQRT',N.math('ADD',N.math('POWER',sx.outputs[0],2),N.math('POWER',sx.outputs[2],2)))
    an=N.math('ARCTAN2',sx.outputs[2],sx.outputs[0]);cb=N.n('ShaderNodeCombineXYZ');N.l(N.math('MULTIPLY',an,9),cb.inputs[0]);N.l(N.math('MULTIPLY',d,3),cb.inputs[1]);fib=N.noise(cb.outputs[0],1.6,4,.6)
    ir=c['iris'];irc=N.mix(fib,tuple(x*.22 for x in ir),tuple(min(1,x*.95+.01) for x in ir))
    irc=N.mix(N.ramp(d,[(.17,1.),(.30,0.)]),irc,tuple(min(1,x*.55+.02) for x in ir));irc=N.mix(N.ramp(d,[(.36,0.),(.455,1.)]),irc,tuple(x*.18 for x in ir))
    wh=N.mix(N.ramp(N.noise(tc.outputs['Object'],3.5,6,.65,1.5),[(.50,0.),(.68,.5)]),(.56,.51,.47),(.52,.24,.19))
    col=N.mix(N.ramp(d,[(.445,1.),(.485,0.)]),wh,irc);col=N.mix(N.ramp(d,[(.165,1.),(.185,0.)]),col,(.002,.002,.002))
    p=N.n('ShaderNodeBsdfPrincipled');N.l(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.25;p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Subsurface Radius'].default_value=(.004,.002,.001);p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.02;N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);o=bpy.context.object
    for v in o.data.vertices:
        q=math.hypot(v.co.x,v.co.z)
        if v.co.y>0 and q<.5: v.co*=1+.07*(1-(q/.5)**2)
    for f in o.data.polygons:f.use_smooth=True
    o.data.materials.append(N.m);R=hr.to_4x4()@Matrix.Rotation(math.radians(look[0]),4,'Z')@Matrix.Rotation(math.radians(look[1]),4,'X')
    o.matrix_world=Matrix.Translation(ce)@R@Matrix.Scale(r*.985,4);return o
def eye(ce,r,hr,c,look=(0,0)):
    """мультяшный глаз: белый белок, крупная чистая радужка, блик"""
    N=sc.NT('eye');tc=N.n('ShaderNodeTexCoord');sx=N.n('ShaderNodeSeparateXYZ');N.l(tc.outputs['Object'],sx.inputs[0]);k=c.get('irs',1.)
    d=N.math('DIVIDE',N.math('SQRT',N.math('ADD',N.math('POWER',sx.outputs[0],2),N.math('POWER',sx.outputs[2],2))),k)
    ir=c['iris'];lo=tuple(x*.55 for x in ir);hi=tuple(min(1,x*2.3+.03) for x in ir)
    irc=N.mix(N.ramp(sx.outputs[2],[(-.0,0.),(.0001,0.)]),hi,lo);g=N.math('MULTIPLY_ADD',sx.outputs[2],-1.3,.45);irc=N.mix(g,lo,hi);irc=N.mix(N.ramp(d,[(.44,0.),(.52,1.)]),irc,tuple(x*.12 for x in ir))
    col=N.mix(N.ramp(d,[(.545,1.),(.565,0.)]),(.86,.85,.83),irc);col=N.mix(N.ramp(d,[(.245,1.),(.262,0.)]),col,(.002,.002,.002))
    p=N.n('ShaderNodeBsdfPrincipled');N.l(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.18;p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.02
    N.l(col,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.05;N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);o=bpy.context.object
    for f in o.data.polygons:f.use_smooth=True
    o.data.materials.append(N.m);R=hr.to_4x4()@Matrix.Rotation(math.radians(look[0]),4,'Z')@Matrix.Rotation(math.radians(look[1]),4,'X')
    o.matrix_world=Matrix.Translation(ce)@R@Matrix.Scale(r*.985,4)
    B=sc.emis('glint',(1,.97,.92),2.6)
    for a,b,q in((.20,.24,.105),(-.17,-.17,.050)):
        v=Vector((a,math.sqrt(1-a*a-b*b),b))*1.0;bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1);g_=bpy.context.object;g_.name='glint';g_.data.materials.append(B);g_.lightgroup='lamp';g_.matrix_world=Matrix.Translation(ce)@R@Matrix.Scale(r*.985,4)@Matrix.Translation(v)@v.to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((q,.02,q*1.15,1))
    return o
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
    HS=c.get('hs',1.);loc=(P-np.array(mid))@np.array(R)/HS   # x вправо(мир), y вперёд, z вверх в осях головы
    hd=np.array(jp['head']);x,y,z=loc.T;near=np.linalg.norm(loc,axis=1)<.22
    mth=P[lip>.5].mean(0);mz=((mth-np.array(mid))@np.array(R))[2]/HS
    ax=np.abs(x)
    def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
    # борода: челюсть, подбородок, усы, баки
    low=mz+ (-.004 if c.get('low') else .010);CL=c.get('cl',0.)
    jaw=ss(low+.012+.35*0,low-.012,z-np.clip((ax-.030)*1.15,0,.055))*ss(-.13-CL,-.075-CL*.7,z)*ss(-.105,-.075,y)
    mus=ss(.030,.020,ax)*ss(mz+.004,mz+.010,z)*ss(mz+.026,mz+.017,z)
    bw=np.clip(jaw+mus*(.95 if not c.get('low') else .55),0,1)*(1-np.clip(lip*1.6,0,1))*near
    CL=c.get('cl',0.);neck=ss(-.112-CL,-.092-CL,z);bw*=neck;ck=c.get('cheek',1.);bw*=1-(1-ck)*ss(.026,.042,ax)*ss(mz-.050,mz-.026,z)
    # брови
    bz=.0215+.004*np.clip((ax-.012)/.03,0,1)-.10*np.clip(ax-.040,0,1)*1.6
    th=c.get('bt',1.)*(.0050 if c.get('bigbrow') else .0036)*(1-.45*np.clip((ax-.02)/.04,0,1));br=np.exp(-((z-bz-.0035*(1 if expr=='wow' else 0))/th)**2*1.0)*ss(.0085,.014,ax)*ss(.058,.046,ax)*(y>-.02)*near
    aw=np.zeros(n)
    for k_,pr_ in json.load(open(D+'rigs/default_weights.mhw'))['weights'].items():
        if any(q_ in k_ for q_ in('upperarm','lowerarm','wrist','finger','metacarpal','shoulder','clavicle')):
            for i_,w_ in pr_: aw[i_]+=w_
    na=(aw<.04);bw=bw*na;br=br*na;nose=nose*na
    me0=ob.data;fa=me0.attributes.new('fm','FLOAT_COLOR','POINT');sw=scalp(c,loc)*na
    if c['style']=='fade': sw=sw*(.30+.70*ss(.018,.056,z))
    bs=np.clip(bw*(1.0 if c['beard']<.004 else .8)+br*.5,0,1)
    fa.data.foreach_set('color',np.stack([lip[used],nose[used]*near[used],bs[used],sw[used]],-1).astype(np.float32).ravel())
    wa={}
    for nm,w in(('w_b',bw),('w_e',br),('w_s',sw)):
        a=me0.attributes.new(nm,'FLOAT','POINT');a.data.foreach_set('value',w[used].astype(np.float32))
    dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float)
    def vat(nm):
        q=np.empty(len(me.vertices),np.float32);me.attributes[nm].data.foreach_get('value',q);return q
    wb,we,wsc=vat('w_b'),vat('w_e'),vat('w_s')
    # посадка и поворот к камере: модель смотрит в +Y -> разворачиваем
    pel=np.array(jp['pelvis.L']);nr=(abs(co[:,0])<.2)&(co[:,1]<pel[1]+.10)&(co[:,1]>pel[1]-.2);zmin=co[nr,2].min()
    TW=Matrix.Translation((at[0],at[1],seat-zmin-.02))@Matrix.Rotation(math.pi+yaw,4,'Z')@Matrix.Translation((0,-pel[1],0))
    before=set(sc.S.objects)-{ob}
    HR=R
    ctx=dict(RV=RV,polys=[tuple(f.vertices) for f in me.polygons],c=c,ob=ob,co=co,me=me,jp=jp,M=M,P=P,used=used,mid=mid,R=R,ey=ey,mz=mz,lod=lod,wsc=wsc);ctx.update(restneck=M['neck01'].inverted()@jp['neck01'],resth={k:M[k].inverted()@v for k,v in jp.items()})
    for s in 'lr': eye(ey[s][0],ey[s][1],R,c,look)
    # щетина/борода
    rnd=random.Random(c['seed']);fw=R@Vector((0,1,0));up=R@Vector((0,0,1));sd=R@Vector((1,0,0))
    def grow(w,num,L,rad,col,fn,k=4,rg=.3,nm='h'):
        pts,nn=sample(co,me,w,int(num*lod),c['seed']+int(L*1e5));out=[]
        for p,q in zip(pts,nn):
            p=Vector(p);q=Vector(q);dr=fn(p,q);l=L*HS*rnd.uniform(.55,1.15);s=[tuple(p)];a=p
            for i in range(1,k):
                f=i/(k-1);v=(q*(.75*(1-f)+.12)+dr*(.45+f*.75)+Vector((rnd.gauss(0,.16),rnd.gauss(0,.16),rnd.gauss(0,.16)))).normalized();a=a+v*l/(k-1);s.append(tuple(a))
            out.append(s)
        guest.strands(nm,out,rad/ max(.5,lod**.5),guest.hairmat(col,rg))
    def bd(p,q):
        l=R.transposed()@(p-mid)/HS;d=-up*1.0+sd*(l.x*4)+fw*.1
        if l.z>mz: d=-up*.55+sd*math.copysign(.9,l.x if abs(l.x)>.002 else rnd.uniform(-1,1))
        return (d-q*d.dot(q)).normalized()
    vn=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('normal',vn);ctx['vn']=vn.reshape(-1,3).astype(float)
    global LAST;LAST=ctx
    if bw.max()>0 and c['beard']>.004: beardshell(ctx,wb)
    browmesh(ctx,e);lidline(ctx,ey,e);toonhair(ctx);moles(ctx)
    if c.get('teeth') and expr!='sm': teeth(ctx,lip)
    if c['hatk']: hats(ctx)
    if c.get('glasses'): glasses(ctx)
    return ctx,TW,before
def finish(ctx,TW,before,extra=()):
    for o in list(sc.S.objects):
        if o not in before and o.type!='CAMERA' and o.type!='LIGHT' and o.parent is None and o not in extra: o.matrix_world=TW@o.matrix_world
def lash(x,ey,expr):
    import guest
    rnd=random.Random(3);HS=x['c'].get('hs',1.);bvh=BVHTree.FromPolygons([Vector(v) for v in x['co']],[tuple(p.vertices) for p in x['me'].polygons]);R=x['R'];out=[]
    for s in 'lr':
        ce,r=ey[s]
        for i in range(70):
            u=rnd.uniform(-1,1);sx=u*r*1.02
            for up,L in((1,.0075),(-1,.0040)):
                if up<0 and rnd.random()<.45:continue
                # ищем край века сверху вниз
                hit=None
                for k in range(40):
                    zz=up*(.0115-k*.0005)*HS*x['c'].get('ew',1.);o=ce+R@Vector((sx,.06*HS,zz));h=bvh.ray_cast(o,R@Vector((0,-1,0)))
                    if h[0] is None: continue
                    depth=(R.transposed()@(h[0]-ce)).y
                    es=r*r-sx*sx-zz*zz
                    if es>0 and depth<math.sqrt(es)-.0004: break
                    hit=h[0]
                if hit is None: continue
                d=(R@Vector((u*.45,.9,up*.55))).normalized();e=(R@Vector((u*.5,.45,up*1.0))).normalized();l=L*HS*rnd.uniform(.7,1.1)*(1-.3*abs(u));out.append([tuple(hit),tuple(hit+d*l*.45),tuple(hit+d*l*.65+e*l*.4)])
    if out: guest.strands('lash',out,.000055,guest.hairmat((.012,.008,.006),.4))
def hats(x):
    import guest
    # guest.hat ожидает вид со спины: текст кладём на лоб
    c=x['c'];o=x['ob'];guest.CAMLOCAL=Vector(x['mid'])+x['R']@Vector((0,2,.12));HS=c.get('hs',1.);bef=set(sc.S.objects)
    R=x['R'];l=(x['co']-np.array(x['mid']))@np.array(R)/HS;q=np.abs(l[:,2]-.055)<.006;q&=(np.linalg.norm(l,axis=1)<.25)&(np.abs(l[:,0])<.092)&(l[:,1]<.040)&(l[:,1]>-.21);sl=l[q];yc=(sl[:,1].max()+sl[:,1].min())/2;sx=np.abs(sl[:,0]).max()+.003;sy=(sl[:,1].max()-sl[:,1].min())/2+.003
    lo={'kolpak':.035,'budenovka':.045,'panama':.052,'ushanka':.062,'cap':.040}[c['hatk']]
    T=R@Matrix.Rotation(math.radians(9),3,'X');up=T@Vector((0,0,1));fw=T@Vector((0,1,0));sd=T@Vector((1,0,0));ctr=x['mid']+R@Vector((0,yc,.030+lo-.004))
    guest.HATSET=(ctr,sd,fw,up,sx,sy);guest.hat(dict(c,txt=c.get('htxt',c['txt'])),o,x['co'],Vector((0,0,0)),x['jp'],x['M'],None)
    if c['hatk']=='cap': visor(x,ctr,sd,fw,up,sx,sy)
    if HS!=1:
        m_=Vector(x['mid']);Q=Matrix.Translation(m_)@Matrix.Scale(HS,4)@Matrix.Translation(-m_)
        for q_ in set(sc.S.objects)-bef:q_.matrix_world=Q@q_.matrix_world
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
    c=x['c'];R=x['R'];EL,ER=x['ey']['l'][0],x['ey']['r'][0];mid=x['mid'];HS=c.get('hs',1.);sep=(EL-ER).length/2/HS;yo=.030+c.get('yo',0.)
    N=sc.NT('gl');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.008,.008,.009,1);p.inputs['Roughness'].default_value=.18;N.l(p.outputs[0],N.out.inputs[0])
    G=sc.NT('lens');gb=G.n('ShaderNodeBsdfTransparent');gg=G.n('ShaderNodeBsdfGlossy');gg.inputs['Roughness'].default_value=.02;fr=G.n('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;ms=G.n('ShaderNodeMixShader');G.l(fr.outputs[0],ms.inputs[0]);G.l(gb.outputs[0],ms.inputs[1]);G.l(gg.outputs[0],ms.inputs[2]);G.l(ms.outputs[0],G.out.inputs[0])
    def tube(pts,r,cyc=False,nm='t'):
        cu=bpy.data.curves.new(nm,'CURVE');cu.dimensions='3D';cu.bevel_depth=r*HS;cu.bevel_resolution=4;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
        for i,q in enumerate(pts): s.points[i].co=(*q,1)
        s.use_cyclic_u=cyc;cu.materials.append(N.m);o=bpy.data.objects.new(nm,cu);sc.S.collection.objects.link(o)
    W=lambda a,b,z:mid+R@(Vector((a,b,z))*HS)
    rx,rz=(.0262,.0236) if c['glasses']=='round' else (.0288,.0194);rx*=c.get('gs',1.);rz*=c.get('gs',1.);e=2.1 if c['glasses']=='round' else 4.2
    for s in(-1,1):
        cx=s*max(sep*1.05,rx+.0030);ring=[]
        for i in range(56):
            a=i/56*2*math.pi;ca,sa=math.cos(a),math.sin(a);q=(abs(ca)**e+abs(sa)**e)**(-1/e);ring.append(W(cx+ca*q*rx,yo-.0035*((ca*q*rx+s*.010)/.03)**2*1.2,-.002+sa*q*rz-(.0012 if sa<0 else 0)))
        tube(ring,.0018 if c['glasses']=='round' else .0028,True)
        me=bpy.data.meshes.new('lens');me.from_pydata([tuple(q) for q in ring],[],[tuple(range(56))]);o=bpy.data.objects.new('lens',me);sc.S.collection.objects.link(o);me.materials.append(G.m);o.visible_shadow=False
        tube([W(cx+s*rx*.97,yo-.004,.006),W(cx+s*(rx+.006),yo-.008,.007),W(s*(sep+rx+.013),yo-.05,.007),W(s*(sep+rx+.014),yo-.115,.002)],.0017)
    b=max(sep*1.05,rx+.0030)-rx;tube([W(-b*1.02,yo+.000,.003),W(-b*.4,yo+.0035,.0065),W(b*.4,yo+.0035,.0065),W(b*1.02,yo+.000,.003)],.0017)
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
    A=dict(HS=c.get('hs',1.),C=(jp('upperarm01.L')+jp('upperarm01.R'))/2,head=jp('head'),HR=M['head'].to_3x3(),kneeL=jp('lowerleg01.L'),kneeR=jp('lowerleg01.R'),hipL=jp('upperleg01.L'),hipR=jp('upperleg01.R'),shL=jp('upperarm01.L'),shR=jp('upperarm01.R'))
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
        if curl>.3 and curl!=.97:
            q=sk['finger1-1.'+s];fd=(sk['finger1-3.'+s][2]-q[1]).normalized();ca_=fd.cross(pal).normalized()
            for j,an in((2,30),(3,30)): pose[f'finger1-{j}.{s}']=[(tuple(ca_),an*curl)]
    return pose

# ---------- причёски
def _ss(a,b,t): t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def scalp(c,l):
    """вес волосистой части; l — координаты от середины глаз: x вбок, y вперёд, z вверх"""
    X_,Y_,Z_=l.T;az=np.arctan2(np.abs(X_),Y_+.085);rec={'fade':.012,'messy':.010,'tousle':.008,'short':.012}.get(c['style'],0)
    zl=np.interp(az,[0,.45,.75,1.0,1.18,1.35,1.6,2.0,2.5,3.15],[.064+rec*.4,.066+rec*1.6,.058+rec,.030,-.012,.004,.030,-.030,-.075,-.088])
    w=_ss(-.004,.005,Z_-zl);w[(np.abs(X_)>.080)&(Z_<.034)&(Y_>-.13)]=0;w[np.linalg.norm(l-np.array([0,-.08,.02]),axis=1)>.19]=0;return w
def hairdo(x):
    import guest
    c=x['c'];st=c['style'];co=x['co'];me=x['me'];R=x['R'];mid=np.array(x['mid']);HS=c.get('hs',1.);l=(co-mid)@np.array(R)/HS;w=x['wsc'].astype(float).copy();rnd=random.Random(c['seed']*7)
    if c['hatk']: w*=1-_ss(.045,.060,l[:,2])
    if w.sum()<=0:return
    N={'fade':46000,'tousle':38000,'long':21000,'spiky':42000,'messy':40000,'buzz':30000,'short':36000}[st];pts,nn=sample(co,me,w,int(N*x['lod']),5);up=R@Vector((0,0,1));sd=R@Vector((1,0,0));fw=R@Vector((0,1,0));out=[]
    k={'long':11,'buzz':3}.get(st,6);bv=BVHTree.FromPolygons([Vector(v) for v in co],x['polys']) if st=='long' else None;S0=c['seed']*4.1
    for p,q in zip(pts,nn):
        p=Vector(p);q=Vector(q).normalized();L_=R.transposed()@(p-Vector(mid))/HS;lx,ly,lz=L_;t=float(_ss(.040,.078,lz));cl=Vector([noise.noise(Vector((lx*70+j*9,ly*70,lz*70+S0))) for j in range(3)]);a=p;s=[tuple(p)];g=Vector([rnd.gauss(0,.10) for _ in range(3)])
        if st=='long':
            sg=1 if lx>.012 else -1;ln=.175*rnd.uniform(.80,1.08);off=rnd.uniform(.002,.013);front=float(_ss(-.10,.0,ly))
            for i in range(1,k):
                f=i/(k-1);loc=R.transposed()@(a-Vector(mid));dn=float(_ss(.055,.0,loc.z));v=(-fw*(1.0-.80*dn)*(1 if loc.y>-.11 else .15)+sd*sg*(.55*(1-dn))-up*(.20+1.25*dn)+q*(.55*(1-f)**3)*(1+front)+cl*.16+g*.45).normalized();a=a+v*ln/(k-1)
                h=bv.find_nearest(a)
                if h[0] is not None:
                    d=(a-h[0]);need=off+.007*math.sin(math.pi*min(1,f*1.3))
                    if d.dot(h[1])<need: a=h[0]+h[1]*need
                s.append(tuple(a))
        else:
            if st=='spiky': ln=.007+(.023-.007)*t*(1-.35*float(_ss(-.10,-.17,ly)));d0=q*.55+(up*.95+fw*.22+cl*.75)*max(.15,t)-up*.55*(1-t)
            elif st=='messy': ln=.011+(.040-.011)*t;d0=q*.55+(up*.45-fw*.45+sd*.55+cl*.95)*max(.12,t)-up*.5*(1-t)
            elif st=='tousle': ln=.018+(.040-.018)*t;d0=q*.40+(fw*.42+sd*.66+up*.12+cl*.62)*max(.2,t)-up*.75*(1-t)-fw*.25*(1-t)
            elif st=='fade': ln=.0035+.0135*t;d0=q*.55+fw*.65*t-up*.35*(1-t)+cl*.25
            elif st=='buzz': ln=.0060+.003*t;d0=q*.6+fw*.3-up*.25
            else: ln=.010+.014*t;d0=q*.45+fw*.5*t-up*.6*(1-t)-fw*.2*(1-t)+cl*.3
            ln*=HS*c.get('hl',1.)*rnd.uniform(.65,1.1)
            for i in range(1,k):
                f=i/(k-1);v=(d0*(.5+.5*f)+q*(.6*(1-f))+g*.8+(-up*.35*f*t if st in('messy','tousle') else Vector((0,0,0)))).normalized();a=a+v*ln/(k-1);s.append(tuple(a))
        out.append(s)
    guest.strands('hair',out,.000105/max(.5,x['lod']**.5),guest.hairmat(c['hair'],.28))
def moles(x):
    c=x['c'];R=x['R'];bv=BVHTree.FromPolygons([Vector(v) for v in x['co']],x['polys'])
    for a,b in c.get('moles',()):
        h=bv.ray_cast(x['mid']+R@Vector((a*1.35,.20,b))*c.get('hs',1.),(R@Vector((-a*.35,-.20,0))).normalized())
        if h[0] is None:continue
        N=sc.NT('mole');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.075,.030,.018,1);p.inputs['Roughness'].default_value=.5;N.l(p.outputs[0],N.out.inputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=h[0]);o=bpy.context.object;o.name='mole';o.rotation_euler=h[1].to_track_quat('Z','Y').to_euler();o.scale=(.0014*c.get('hs',1.),.0013*c.get('hs',1.),.0006*c.get('hs',1.));o.data.materials.append(N.m)
def visor(x,ctr,sd,fw,up,sx,sy):
    V=[];F=[];n=36;m=8;c=x['c']
    for i in range(n+1):
        a=math.radians(-66+132*i/n);e=math.cos(a*90/66*.96)**.75 if abs(a)<math.radians(66) else 0;e=max(0,e)
        for j in range(m+1):
            t=j/m;rr=1.035;P_=ctr+sd*(math.sin(a)*(sx+.006)*rr)+fw*(math.cos(a)*(sy+.006)*rr+t*.080*e)+up*(-.004-.050*t*t*e-.020*(math.sin(a)**2)*t+.010);V.append(tuple(P_))
    for i in range(n):
        for j in range(m): F.append((i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j))
    o=sc.obj('visor',V,F,sc.felt(tuple(v*.85 for v in c['hat'])),True);q=o.modifiers.new('so','SOLIDIFY');q.thickness=.0035;q.offset=0;q=o.modifiers.new('s','SUBSURF');q.levels=1;q.render_levels=1
# ---------- майка и шорты
def label(key,back):
    from PIL import Image,ImageDraw,ImageFont
    c=CH[key];fn='/home/claude/game/tex/%s_%d.png'%(key,back);S=1400;im=Image.new('L',(S,S),0);d=ImageDraw.Draw(im)
    def put(t,cy,w,hm):
        f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',400);f.set_variation_by_axes([850]);b=d.textbbox((0,0),t,font=f);k=min(w*S/(b[2]-b[0]),hm*S/(b[3]-b[1]))
        f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',int(400*k));f.set_variation_by_axes([850]);b=d.textbbox((0,0),t,font=f);d.text((S/2-(b[0]+b[2])/2,cy*S-(b[1]+b[3])/2),t,font=f,fill=255)
    nm='ПАША' if key.startswith('pasha') else c['txt']
    if back: put(nm,.30,.56,.11);put(c['num'],.60,.66,.36)
    else: put(nm,.50,.56,.12)
    im.save(fn);return fn
def knit(key,c,nk,col,trim,prn=True):
    N=sc.NT('knit');at=N.n('ShaderNodeAttribute',attribute_name='rest');cu=N.n('ShaderNodeAttribute',attribute_name='cut');p=N.n('ShaderNodeBsdfPrincipled');sx=N.n('ShaderNodeSeparateXYZ');N.l(at.outputs['Vector'],sx.inputs[0]);cf=cu.outputs['Fac']
    x_,y_,z_=sx.outputs;ang=N.math('SINE',N.math('MULTIPLY',x_,2*math.pi/.0068));nz=N.noise(at.outputs['Vector'],55,5,.6)
    cl=N.mix(N.math('MULTIPLY',nz,.35),col,tuple(v*.72 for v in col))
    if c.get('stripe'):
        zb=N.math('ABSOLUTE',N.math('SUBTRACT',z_,nk[2]-.205));st=N.math('GREATER_THAN',N.math('SINE',N.math('MULTIPLY',z_,2*math.pi/.030)),.15);cl=N.mix(N.math('MULTIPLY',st,N.math('GREATER_THAN',zb,.042)),cl,c['stripe'])
    if prn:
        fr=N.math('GREATER_THAN',y_,-.015);k=1/.36
        for back in(0,1):
            im=N.n('ShaderNodeTexImage');im.image=bpy.data.images.load(label(key,back),check_existing=True);im.image.colorspace_settings.name='Non-Color';im.extension='CLIP';cb=N.n('ShaderNodeCombineXYZ')
            N.l(N.math('ADD',N.math('MULTIPLY',x_,k if back else -k),.5),cb.inputs[0]);N.l(N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',z_,nk[2]-(.235 if back else .205)),k),.5),cb.inputs[1]);N.l(cb.outputs[0],im.inputs['Vector'])
            f=N.math('MULTIPLY',im.outputs[0],N.math('SUBTRACT',1,fr) if back else fr);cl=N.mix(N.math('MULTIPLY',f,N.math('ADD',.80,N.math('MULTIPLY',nz,.25))),cl,trim)
    cl=N.mix(N.math('LESS_THAN',cf,.0095),cl,trim)
    N.l(cl,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.9;p.inputs['Sheen Weight'].default_value=.25;p.inputs['Subsurface Weight'].default_value=.1;p.inputs['Subsurface Radius'].default_value=(.004,.003,.003)
    N.l(N.bump(N.math('ADD',ang if prn else N.math('MULTIPLY',ang,.2),nz),.35,.0011),p.inputs['Normal'])
    tr=N.n('ShaderNodeBsdfTransparent');ms=N.n('ShaderNodeMixShader');N.l(N.math('GREATER_THAN',cf,0.),ms.inputs[0]);N.l(tr.outputs[0],ms.inputs[1]);N.l(p.outputs[0],ms.inputs[2]);N.l(ms.outputs[0],N.out.inputs[0]);return N.m
def wear(x,key):
    c=x['c'];P=x['P'];jp=x['jp'];n=len(P);W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];RV=x['RV'];rh=x['resth'];nk=np.array(x['restneck']);F=human.base()['f'];ux=set(x['used'].tolist())
    g={k:np.zeros(n) for k in 'tahls'}
    for k,pr in W.items():
        t='s' if k.startswith('lowerleg') or 'foot' in k or 'toe' in k else 'l' if k.startswith('upperleg') else 'a' if any(q in k for q in('upperarm','lowerarm','wrist','finger','metacarpal')) else 'h' if any(q in k for q in('neck0','head','jaw','eye','oris','tongue','levator','special','temporal','risorius','orbic')) and 'neck01' not in k else 't'
        for i,w in pr:g[t][i]+=w
    S_=np.array(rh['upperarm01.R']);xs=abs(S_[0]);zs=S_[2];zA=zs-.105;pz=np.array(rh['pelvis.R'])[2];hipz=np.array(rh['upperleg01.R'])
    kn={s:np.array(rh['lowerleg01.'+s]) for s in 'LR'};hp={s:np.array(rh['upperleg01.'+s]) for s in 'LR'}
    def cutV(r):
        X_,Y_,Z_=np.abs(r[:,0]),r[:,1],r[:,2];xa=.63*xs+.17*(1-_ss(zA-.015,zA+.075,Z_));fa=xa-X_
        fr=_ss(-.01,.03,Y_);dep=.085+.070*fr;rx=.40*xs;zc=nk[2]+.02;q=np.sqrt((X_/rx)**2+(np.minimum(Z_-zc,0)/dep)**2);fs=(q-1)*rx*np.where(Z_>nk[2]-.06,1,1.3)
        return np.minimum(fa,fs)
    def cutS(r):
        t=np.zeros(len(r))
        for s in 'LR':
            m=(r[:,0]<0)==(s=='L');d=kn[s]-hp[s];t[m]=((r[m]-hp[s])@d)/(d@d)
        return np.minimum((.56-t)*.43,(pz+.105-r[:,2]))
    def shell(nm,sel,cutf,off,it,fold,mat,hem=0):
        fs=[f for f in F if all(sel[i] and i in ux for i in f)];us=np.unique(np.concatenate([np.array(f) for f in fs]));mp=-np.ones(n,int);mp[us]=np.arange(len(us))
        me=bpy.data.meshes.new(nm);me.from_pydata(P[us].tolist(),[],[[int(mp[i]) for i in f] for f in fs]);me.update();ra=me.attributes.new('rest','FLOAT_VECTOR','POINT');ra.data.foreach_set('vector',RV[us].astype(np.float32).ravel());o=bpy.data.objects.new(nm,me);sc.S.collection.objects.link(o)
        ed=np.array([e.vertices[:] for e in me.edges]);dgr=np.bincount(ed.ravel(),minlength=len(us)).astype(float);q0=P[us].copy();q=q0.copy()
        from collections import Counter
        bd=np.zeros(len(us),bool)
        for (a,b),k in Counter(tuple(sorted(k)) for f in me.polygons for k in f.edge_keys).items():
            if k==1: bd[a]=bd[b]=True
        for _ in range(it):
            ac=np.zeros_like(q);np.add.at(ac,ed[:,0],q[ed[:,1]]);np.add.at(ac,ed[:,1],q[ed[:,0]]);nq=q*.4+.6*ac/dgr[:,None];nq[bd]=q[bd];q=nq
        for v,k in zip(me.vertices,q):v.co=k
        me.update();no=np.array([v.normal[:] for v in me.vertices]);dp=((q0-q)*no).sum(1);q=q+no*np.maximum(dp,0)[:,None]
        ho=np.zeros(len(us))
        if hem: ho=hem*np.clip(1-cutf(RV[us])/.16,0,1)*(RV[us][:,2]<hipz[2])
        q=q+no*(off+ho)[:,None]
        for v,k in zip(me.vertices,q):v.co=k
        m=o.modifiers.new('s','SUBSURF');m.levels=3;m.render_levels=3;m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m2
        k=len(m2.vertices);rr=np.empty(k*3,np.float32);m2.attributes['rest'].data.foreach_get('vector',rr);rr=rr.reshape(-1,3).astype(float);ca=m2.attributes.new('cut','FLOAT','POINT');cv=cutf(rr);ca.data.foreach_set('value',cv.astype(np.float32));sd0=c['seed']*5.3
        nn=[v.normal.copy() for v in m2.vertices]
        for v,no_,rq,cq in zip(m2.vertices,nn,rr,cv):
            rq=Vector(rq.tolist());low=max(0,min(1,(nk[2]-.22-rq.z)/.25));h=noise.noise(Vector((rq.x*9+rq.z*7*(1 if rq.x>0 else -1),rq.y*7,rq.z*(6+16*low)+sd0)));v.co=v.co+no_*((.40-abs(h))*2*fold*(.45+.9*low)*min(1,max(0,cq)/.03))
        m2.update();m2.materials.append(mat)
        for f in m2.polygons:f.use_smooth=True
        so=o.modifiers.new('so','SOLIDIFY');so.thickness=.0022;so.offset=1;return o
    tors=(g['h']<.5)&(g['s']<.5)&(g['a']<.62)&(g['l']<.75)&(RV[:,2]>pz-.03)&(cutV(RV)>-.05)
    shell('robe',tors,cutV,.0045,3,.0042,knit(key,c,nk,c['robe'],c['trim']))
    leg=(g['s']<.6)&(g['a']<.1)&(RV[:,2]<pz+.14)&(cutS(RV)>-.06)&((g['l']>.05)|(RV[:,2]>hipz[2]-.12))
    shell('robe2',leg,cutS,.0095,7,.0050,knit(key,c,nk,c['shorts'],c['trim'],False),.012)

def teeth(x,lip):
    """верхний и нижний ряд зубов за губами"""
    c=x['c'];HS=c.get('hs',1.);R=x['R'];P=x['P'];mid=x['mid'];m=np.array(P[lip>.5]);l=(m-np.array(mid))@np.array(R)/HS;yf=np.percentile(l[:,1],70);n_=len(P);lu=mask(['mouth/mouth-upperlip-volume-incr'],n_)>.45;ld=mask(['mouth/mouth-lowerlip-volume-incr'],n_)>.45;lf=lambda q:(P[q]-np.array(mid))@np.array(R)/HS;a_=lf(lu);b_=lf(ld);uz=np.percentile(a_[np.abs(a_[:,0])<.010][:,2],12);lz=np.percentile(b_[np.abs(b_[:,0])<.010][:,2],88);yu=np.median(a_[np.abs(a_[:,0])<.012][:,1]);yl=np.percentile(b_[np.abs(b_[:,0])<.012][:,1],25);w=(l[:,0].max()-l[:,0].min())/2
    N=sc.NT('tooth');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.78,.72,.60,1);p.inputs['Roughness'].default_value=.18;p.inputs['Subsurface Weight'].default_value=.3;p.inputs['Subsurface Radius'].default_value=(.003,.002,.0015);N.l(p.outputs[0],N.out.inputs[0])
    W_=[.0043,.0034,.0038,.0035,.0034,.0036]
    for up in(1,-1):
        for s in(-1,1):
            t=c.get('gap',0)*(up>0)
            for i,wd in enumerate(W_[:3] if c['beard']>.004 else W_):
                wd=wd*(1 if up>0 else .72);xc=t+wd;t+=2*wd+.0002;yy=(yu-.0062+c.get('tf',0.) if up>0 else yl-.0085)-(xc/.026)**2*.014;H=(.0050 if i<1 else .0045)*(1 if up>0 else .8);zc=(uz-.0012-c.get('td',0.) if up>0 else lz-.0034)-(0 if up>0 else 0)+(xc/.026)**2*.0045*(1 if 'corner' else 0)
                bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;o.name='tooth';o.matrix_world=Matrix.Translation(mid+R@(Vector((s*xc,yy,zc))*HS))@R.to_4x4()@Matrix.Rotation(-s*math.atan(xc*.024/.026**2),4,'Z')@Matrix.Diagonal((wd*HS,.0030*HS,H*HS,1))
                b=o.modifiers.new('b','BEVEL');b.width=.0011*HS;b.segments=3;o.data.materials.append(N.m)
                for f in o.data.polygons:f.use_smooth=True

# ---------- мультяшная лепка: волосы, борода и брови цельной формой
def clay(col,scale=(60,60,14),k=.5,rough=.5):
    N=sc.NT('clay');at=N.n('ShaderNodeAttribute',attribute_name='hl');v=N.mapping(at.outputs['Vector'],scale);p=N.n('ShaderNodeBsdfPrincipled');n1=N.noise(v,1.,5,.6)
    N.l(N.mix(n1,tuple(x*.62 for x in col),tuple(min(1,x*1.45+.006) for x in col)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=.08;p.inputs['Coat Roughness'].default_value=.35;p.inputs['Subsurface Weight'].default_value=.12;p.inputs['Subsurface Radius'].default_value=(.006,.004,.003)
    N.l(N.bump(n1,k,.0035),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def hl(o,x):
    """локальные координаты головы для текстуры волос"""
    me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=(v.reshape(-1,3)-np.array(x['mid']))@np.array(x['R'])/x['c'].get('hs',1.);a=me.attributes.new('hl','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype(np.float32).ravel())
def shellmesh(x,w,th,nm,mat,lift=None,smooth=2):
    co=x['co'];vn=x['vn'];HS=x['c'].get('hs',1.);F=[f for f in x['polys'] if max(w[i] for i in f)>.03];us=np.unique(np.concatenate([np.array(f) for f in F]));mp=-np.ones(len(co),int);mp[us]=np.arange(len(us))
    a=_ss(.18,.75,w[us]);d=(th[us]*a-.0016*(1-_ss(.05,.20,w[us])))*HS;q=co[us]+vn[us]*d[:,None]
    if lift is not None:q=q+lift[us]*a[:,None]*HS
    me=bpy.data.meshes.new(nm);me.from_pydata(q.tolist(),[],[[int(mp[i]) for i in f] for f in F]);me.update();o=bpy.data.objects.new(nm,me);sc.S.collection.objects.link(o)
    for f in me.polygons:f.use_smooth=True
    if mat:me.materials.append(mat);hl(o,x)
    return o
def loc_(x):return (x['co']-np.array(x['mid']))@np.array(x['R'])/x['c'].get('hs',1.)
def beardshell(x,wb):
    c=x['c'];l=loc_(x);X_,Y_,Z_=l.T;rg=np.array([noise.noise(Vector((a*95,b*60,z*24+c['seed']))) for a,b,z in l]) if len(l)<2 else None
    k=wb>.02;rg=np.zeros(len(l));rg[k]=[noise.noise(Vector((a*85,b*50,z*20+c['seed'])))+.5*noise.noise(Vector((a*190,b*110,z*42+c['seed']))) for a,b,z in l[k]]
    chin=_ss(.050,.0,np.abs(X_))*_ss(x['mz']-.012,x['mz']-.050,Z_);mus=_ss(x['mz']-.002,x['mz']+.010,Z_)
    th=c['beard']*(.62+.55*chin-.18*mus)*(1+.55*rg);up=np.array(x['R']@Vector((0,0,1)));lift=-up[None]*(c['beard']*.45*chin)[:,None]
    if c.get('goatee'):wb=wb*_ss(.046,.033,np.abs(X_))
    shellmesh(x,wb*1.15,th,'beard',clay(c['bcol'],(120,90,30),.6,.55),lift)
def tubes(paths,rad,seg=8,flat=1.):
    V=[];F=[]
    for P_,r0,nr in paths:
        b=len(V);k=len(P_)
        for i,p in enumerate(P_):
            t=(P_[min(k-1,i+1)]-P_[max(0,i-1)]).normalized();u=(nr-t*nr.dot(t)).normalized();v=t.cross(u);q=rad(i/(k-1))*r0
            for j in range(seg):
                a=j/seg*2*math.pi;V.append(tuple(p+u*math.cos(a)*q*flat+v*math.sin(a)*q))
        for i in range(k-1):
            for j in range(seg):F.append((b+i*seg+j,b+i*seg+(j+1)%seg,b+(i+1)*seg+(j+1)%seg,b+(i+1)*seg+j))
        F.append(tuple(b+j for j in range(seg))[::-1]);F.append(tuple(b+(k-1)*seg+j for j in range(seg)))
    return V,F
def toonhair(x):
    c=x['c'];st=c['style'];HS=c.get('hs',1.);l=loc_(x);w=x['wsc'].astype(float).copy();R=x['R'];mid=Vector(x['mid']);X_,Y_,Z_=l.T
    if c['hatk']:w*=1-_ss(.045,.060,Z_)
    if w.sum()<=0:return
    t=_ss(.030,.078,Z_);base={'buzz':.0045+0*t,'fade':.0010+.0085*_ss(.045,.085,Z_),'short':.0035+.0075*t,'tousle':.0055+.010*t,'spiky':.0035+.010*t,'messy':.0045+.012*t}[st]*c.get('hl',1.)**.5
    k=w>.02;rg=np.zeros(len(l));rg[k]=[noise.noise(Vector((a*70,b*26,z*40+c['seed']))) for a,b,z in l[k]]
    mat=clay(c['hair'],{'buzz':(260,200,260),'fade':(190,70,150)}.get(st,(120,45,70)),{'buzz':.35,'fade':.5}.get(st,.6),.5)
    if st=='fade':w*=.12+.88*_ss(.018,.046,Z_)
    if st=='buzz':shellmesh(x,w*1.2,base*(1+.35*rg*(st!='buzz')),'hair',mat);return
    o=shellmesh(x,w*1.2,base*(1+.3*rg),'hair',None);so=o.modifiers.new('so','SOLIDIFY');so.thickness=.004*HS;so.offset=-1
    rnd=random.Random(c['seed']*7+1);up=R@Vector((0,0,1));sd=R@Vector((1,0,0));fw=R@Vector((0,1,0));N_={'tousle':150,'spiky':150,'messy':120,'fade':230,'short':230}[st];wt=w*(.10+_ss(.018,.066,Z_))*(_ss(.75,.99,w) if st in('fade','short') else 1);pts,nn=sample(x['co'],x['me'],wt,N_*3,c['seed']+3);keep=[]
    for p,q in zip(pts,nn):
        if len(keep)>=N_:break
        if all((Vector(p)-a).length>{'tousle':.0108,'spiky':.0100,'messy':.0118,'fade':.0080,'short':.0080}[st]*HS for a,_ in keep):keep.append((Vector(p),Vector(q).normalized()))
    paths=[]
    for p,q in keep:
        L_=R.transposed()@(p-mid)/HS;lx,ly,lz=L_;t_=float(_ss(.030,.076,lz));cl=Vector([noise.noise(Vector((lx*26+j*9,ly*26,lz*26+c['seed']*3.1))) for j in range(3)]);g=Vector([rnd.gauss(0,.13) for _ in range(3)])
        if st=='spiky':ln=.010+.024*t_;d0=q*.45+(up*1.0+fw*.40+cl*.35)*max(.2,t_)-up*.5*(1-t_);r0=.0098;bend=up*.25+fw*.1
        elif st in('fade','short'):ln=.007+.013*t_;d0=q*.16+(fw*.75+sd*(.25 if lx>0 else -.15)+up*.10+cl*.40)*max(.25,t_)-up*.7*(1-t_)-fw*.2*(1-t_);r0=.0066*(.5+.5*t_);bend=fw*.2-up*.2
        elif st=='messy':ln=.012+.027*t_;d0=q*.35+(up*.80+fw*.30+sd*.30+cl*.75)*max(.18,t_)-up*.4*(1-t_);r0=.0120;bend=cl*.6+sd*.25-up*.15
        else:ln=.010+.026*t_;d0=q*.22+(fw*.10+sd*.50+up*.62+cl*.45)*max(.22,t_)-up*.7*(1-t_)-fw*.3*(1-t_);r0=.0092*(.55+.45*t_);bend=sd*.45-up*.20*t_-fw*.15
        ln*=HS*c.get('hl',1.)*rnd.uniform(.75,1.12);a=p-q*.004*HS;P_=[a.copy()];n=8
        for i in range(1,n):f=i/(n-1);a=a+(d0.normalized()+bend*f+g*.8).normalized()*ln/(n-1);P_.append(a.copy())
        paths.append((P_,r0*HS*rnd.uniform(.8,1.2)*(.65+.35*t_),q))
    V,F=tubes(paths,lambda f:(1.0+.25*math.sin(math.pi*min(1,f*1.4)))*(1-f**2.2)**.7+.05,9,.62)
    o2=sc.obj('locks',V,F,mat,True);bpy.context.view_layer.update()
    # сплавляем пряди и основу
    dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new()
    for o_ in(o,o2):bm.from_mesh(o_.evaluated_get(dg).to_mesh())
    m=bpy.data.meshes.new('hair');bm.to_mesh(m);bm.free();bpy.data.objects.remove(o,do_unlink=True);bpy.data.objects.remove(o2,do_unlink=True);h=bpy.data.objects.new('hair',m);sc.S.collection.objects.link(h)
    q=h.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.0017*HS;q=h.modifiers.new('s','SMOOTH');q.factor=.5;q.iterations=3;m2=bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get()));h.modifiers.clear();h.data=m2;m2.materials.clear();m2.materials.append(mat);hl(h,x)
    for f in m2.polygons:f.use_smooth=True
def browmesh(x,e):
    c=x['c'];HS=c.get('hs',1.);R=x['R'];mid=Vector(x['mid']);bv=BVHTree.FromPolygons([Vector(v) for v in x['co']],x['polys']);paths=[];rnd=random.Random(2)
    for sd_,nm in((-1,'left'),(1,'right')):
        g=lambda k:sum(v for n,v in e+c.get('asym',[]) if n.endswith('eyebrows-%s-%s'%(nm,k)))
        up,dn,iu,ex_=g('up'),g('down'),g('inner-up'),g('extern-up');P_=[];n=15
        for i in range(n):
            f=i/(n-1);ax=(.0145+.046*f)*c.get('bw',1.);z=.0290+c.get('bz',0.)+.0085*math.sin(math.pi*min(1,f*.74+.02))*c.get('barc',1.)-.0045*f**3+.0070*up-.0052*dn+.0080*iu*(1-f)**1.5+.0065*ex_*f
            h=bv.ray_cast(mid+R@Vector((sd_*ax,.12,z))*HS,(R@Vector((-sd_*.10,-1,0))).normalized())
            if h[0] is not None:P_.append((h[0]+h[1]*.0012*HS,h[1]))
        if len(P_)<5:continue
        paths.append(([a for a,_ in P_],.0044*c.get('bt',1.)*HS,(R@Vector((0,1,0)))))
    V,F=tubes(paths,lambda f:(min(1,.62+f*2.6))*(1-max(0,(f-.45)/.55)**1.7)**.8+.06,12,.55);o=sc.obj('brow',V,F,clay(c['brow'],(60,60,240),.5,.6),True);hl(o,x)
def lidline(x,ey,e):
    """тёмный контур верхнего века"""
    c=x['c'];HS=c.get('hs',1.);R=x['R'];bv=BVHTree.FromPolygons([Vector(v) for v in x['co']],x['polys']);paths=[]
    for s in 'lr':
        ce,r=ey[s];pt=[]
        for i in range(25):
            u=-1+2*i/24;sx=u*r*1.10;hit=None
            for k in range(70):
                zz=(.024-k*.0006)*HS;h=bv.ray_cast(ce+R@Vector((sx,.07*HS,zz)),R@Vector((0,-1,0)))
                if h[0] is None:break
                es=r*r-sx*sx-zz*zz;dp=(R.transposed()@(h[0]-ce)).y
                if es>0 and dp<math.sqrt(es)-.0006:break
                hit=h[0]
                if zz<-.016*HS:hit=None;break
            if hit is not None and k<69:pt.append(hit+R@Vector((0,.0008,0))*HS)
        if len(pt)>7:
            for _ in range(3):pt=[pt[0]]+[(pt[i-1]+pt[i]*2+pt[i+1])/4 for i in range(1,len(pt)-1)]+[pt[-1]]
            paths.append((pt,.00135*HS*c.get('ll',1.),(R@Vector((0,1,0)))))
    for s in 'lr': # сомкнутые веки
        q=sum(v for n,v in e+c.get('asym',[]) if n.endswith('eye-%s-closure'%{'l':'left','r':'right'}[s]))
        if q>.85:
            ce,r=ey[s];pt=[]
            for i in range(25):
                u=-1+2*i/24;h=bv.ray_cast(ce+R@Vector((u*r*1.02,.07*HS,(-.0050-.0050*(1-u*u))*HS)),R@Vector((0,-1,0)))
                if h[0] is not None:pt.append(h[0]+R@Vector((0,.0006,0))*HS)
            if len(pt)>7:paths.append((pt,.0017*HS,(R@Vector((0,1,0)))))
    if paths:
        V,F=tubes(paths,lambda f:.35+1.0*math.sin(math.pi*min(1,max(0,f)))**.6,8);N=sc.NT('lid');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.020,.011,.008,1);p.inputs['Roughness'].default_value=.5;N.l(p.outputs[0],N.out.inputs[0]);sc.obj('lid',V,F,N.m,True)
def toon(key,sh,hs=1.55,**k):
    a=CH[key];a.pop('asym',None);a['sh']=sh+[('HEAD',hs)];a['hs']=hs;a.update(k)
U_='expression/units/caucasian/'
def E2(n,v): return [(U_+n.replace('*','left'),v),(U_+n.replace('*','right'),v)]
toon('buran',[('head/head-rectangular',1.3),('head/head-scale-vert-incr',1.1),('head/head-scale-horiz-incr',.25),('chin/chin-width-incr',1.5),('chin/chin-height-incr',.9),('chin/chin-prominent-incr',.8),('chin/chin-cleft-incr',.9),('nose/nose-scale-vert-incr',.9),('nose/nose-volume-incr',.6),('nose/nose-point-width-incr',.6),('forehead/forehead-scale-vert-incr',.8),('mouth/mouth-scale-horiz-incr',1.1),('mouth/mouth-laugh-lines-in',1.6),('mouth/mouth-dimples-in',1.2),('eyebrows/eyebrows-trans-down',.7)]+two('eyes/*-eye-scale-incr',.9)+two('eyes/*-eye-bag-incr',.9)+two('cheek/*-cheek-bones-incr',.8),
  hair=(.245,.155,.078),hl=1.05,big=1.40,tz=.0016,m=.35,w=0.,bn=14000,beard=.0085,cheek=.6,cl=.034,teeth=1,gap=.0005,smile=1.1,base='grin',asym=E2('eye-*-opened-up',.2),H=173)
toon('kim',[('head/head-round',1.4),('head/head-fat-incr',1.3),('forehead/forehead-scale-vert-incr',.45),('head/head-scale-horiz-incr',.5),('head/head-scale-vert-decr',.35),('nose/nose-scale-vert-decr',.4),('nose/nose-point-width-incr',1.3),('nose/nose-point-up',.6),('mouth/mouth-dimples-in',1.),('mouth/mouth-scale-horiz-incr',.4),('neck/neck-double-incr',.7)]+two('cheek/*-cheek-volume-incr',1.4)+two('eyes/*-eye-scale-incr',.8),
  goatee=1,big=1.34,bcol=(.15,.070,.030),beard=.0072,cheek=.0,cl=.004,teeth=1,smile=1.2,bt=1.25,w=.9,asym=[(U_+'eye-right-opened-up',.35),(U_+'eye-left-slit',.55),(U_+'eye-left-closure',.16),(U_+'eyebrows-left-down',.8),(U_+'eyebrows-right-extern-up',1.3),(U_+'eyebrows-right-up',.7)],H=168)
toon('danila',[('head/head-round',2.),('head/head-fat-incr',1.9),('head/head-scale-horiz-incr',.6),('neck/neck-double-incr',1.8),('nose/nose-point-width-incr',1.2),('nose/nose-scale-vert-decr',.45),('nose/nose-point-up',.6),('mouth/mouth-dimples-in',1.1),('chin/chin-height-decr',.5)]+two('cheek/*-cheek-volume-incr',2.1)+two('eyes/*-eye-scale-incr',.8),
  red=(.76,.20,.14),bn=7000,w=2.7,teeth=1,smile=1.15,base='grin',gs=1.36,yo=.0185,cl=.010,H=175)
toon('pasha',[('head/head-oval',1.2),('head/head-fat-decr',1.4),('head/head-invertedtriangular',.5),('head/head-scale-vert-incr',.7),('nose/nose-scale-vert-incr',1.),('nose/nose-scale-depth-incr',1.2),('nose/nose-hump-incr',.7),('nose/nose-point-down',.4),('chin/chin-prominent-incr',.9),('chin/chin-width-decr',.4),('mouth/mouth-laugh-lines-in',1.6),('mouth/mouth-scale-horiz-incr',.9),('neck/neck-scale-vert-incr',1.2),('neck/neck-scale-horiz-decr',.6)]+two('ears/*-ear-wing-incr',1.7)+two('ears/*-ear-scale-incr',1.5)+two('cheek/*-cheek-bones-incr',1.1)+two('cheek/*-cheek-inner-decr',.7)+two('eyes/*-eye-scale-incr',.9),
  bn=8000,cheek=.4,cl=.02,teeth=1,smile=1.05,base='grin',gs=1.36,yo=.0165,w=-1.35,m=0.,asym=E2('eye-*-opened-up',.45),H=176)
toon('kirill',[('head/head-oval',.7),('head/head-rectangular',.55),('head/head-scale-vert-incr',.45),('head/head-fat-decr',.35),('chin/chin-height-incr',.5),('nose/nose-scale-vert-incr',1.1),('nose/nose-volume-incr',.7),('nose/nose-scale-depth-incr',.8),('nose/nose-point-width-incr',.5),('forehead/forehead-scale-vert-incr',.35),('mouth/mouth-scale-horiz-incr',.6),('mouth/mouth-laugh-lines-in',.9)]+two('cheek/*-cheek-bones-incr',.9)+two('eyes/*-eye-scale-incr',2.0),
  tone=(.425,.232,.132),red=(.45,.165,.098),beard=.0088,cheek=.75,cl=.045,bigbrow=1,bt=1.55,m=.25,w=.05,teeth=1,smile=1.15,base='grin',asym=E2('eye-*-opened-up',.55),H=176)
toon('tim',[('head/head-oval',.6),('head/head-triangular',.6),('nose/nose-point-width-incr',1.1),('nose/nose-flaring-incr',1.),('nose/nose-scale-vert-incr',.4),('forehead/forehead-scale-vert-incr',.7),('neck/neck-scale-vert-incr',.25),('neck/neck-scale-horiz-decr',.35),('mouth/mouth-lowerlip-volume-incr',.8)]+two('eyes/*-eye-scale-incr',3.1)+two('eyes/*-eye-bag-incr',.5)+two('ears/*-ear-scale-incr',.6),
  hl=1.15,big=1.55,teeth=1,m=0.,w=-.25,bt=1.1,ew=2.1,asym=E2('eye-*-opened-up',1.2)+E2('eyebrows-*-inner-up',1.6)+E2('eyebrows-*-up',1.1)+[(U_+'mouth-open',.30),(U_+'mouth-depression',.35)],H=174)

# Иван с Кольского: выбрит, короткая стрижка, широкая улыбка, тёмный флис с зелёным кантом
CH['ivan']=dict(CH['danila'],tone=(.62,.375,.265),red=(.68,.235,.165),hair=(.050,.031,.019),brow=(.075,.045,.026),iris=(.17,.24,.27),bcol=(.10,.06,.035),low=0,style='short',txt='ИВАН',num='69',robe=(.026,.032,.045),trim=(.42,.60,.12),shorts=(.05,.06,.085),hatk=None,seed=9)
CH['ivan'].pop('glasses',None);CH['ivan'].pop('cheek',None)
toon('ivan',[('head/head-oval',.7),('head/head-square',.45),('head/head-fat-incr',.55),('head/head-scale-vert-incr',.35),('chin/chin-width-incr',1.),('chin/chin-height-incr',.35),('nose/nose-volume-incr',.8),('nose/nose-point-width-incr',1.),('nose/nose-scale-vert-incr',.2),('forehead/forehead-scale-vert-incr',.5),('mouth/mouth-scale-horiz-incr',1.35),('mouth/mouth-laugh-lines-in',1.6),('mouth/mouth-dimples-in',1.2),('neck/neck-scale-horiz-incr',.35)]+two('cheek/*-cheek-volume-incr',.6)+two('cheek/*-cheek-bones-incr',.7)+two('eyes/*-eye-scale-incr',.6)+two('ears/*-ear-scale-incr',.35),
  hl=.9,bn=3200,beard=.0016,cl=.02,bt=1.25,m=.7,w=1.0,teeth=1,tz=.0010,smile=1.35,base='grin',cheek=.2,asym=E2('eye-*-opened-up',.15)+[(U_+'eyebrows-right-up',.5)],H=184)
CH['ivanp']=CH['ivan']
CH['kirill'].update(base='sm',td=.0010,tf=.0);CH['buran'].update(base='sm',td=.0010,tf=.0)
