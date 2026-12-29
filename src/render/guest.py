import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import human, scene as sc
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
CH={
 'buran': dict(m=.25,w=-.15,h=.35,tone=(.60,.36,.245),red=(.60,.235,.15),hair=(.30,.18,.075),hl=.052,hat=(.46,.42,.36),band=(.42,.05,.04),txt='БУРАН',sheet=(.80,.77,.70),stripe=(.45,.06,.05),lean=20,twist=4,tilt=5,ex=[('torso/torso-vshape-incr',.3)],hatk='kolpak',seed=1),
 'kim':   dict(m=.35,w=.12,h=0,tone=(.52,.295,.175),red=(.50,.20,.115),hair=(.018,.012,.009),hl=.02,hat=(.055,.085,.15),band=(.65,.60,.5),txt='КИМ',sheet=(.70,.74,.78),stripe=(.05,.12,.30),lean=24,twist=-5,tilt=-4,ex=[],hatk='budenovka',seed=2),
 'pasha': dict(m=.05,w=-1.3,h=.5,tone=(.62,.39,.28),red=(.62,.26,.18),hair=(.13,.075,.04),hl=.018,hat=(.50,.36,.08),band=(.05,.05,.05),txt='3000',sheet=(.80,.76,.62),stripe=(.55,.38,.03),lean=26,twist=6,tilt=3,ex=[],hatk='kolpak',seed=3,robot=True),
 'tim':   dict(m=.15,w=0,h=.1,tone=(.63,.40,.285),red=(.62,.26,.18),hair=(.15,.085,.04),hl=.035,hat=(.07,.20,.10),band=(.75,.70,.58),txt='ТИМ',sheet=(.80,.77,.70),stripe=(.05,.25,.10),lean=18,twist=-6,tilt=6,ex=[],hatk='panama',seed=4),
 'danila':dict(m=0,w=1.9,h=.3,tone=(.63,.385,.27),red=(.64,.25,.165),hair=(.045,.027,.016),hl=.018,hat=(.36,.05,.04),band=(.80,.74,.6),txt='ДАНИЛА',sheet=(.80,.77,.70),stripe=(.12,.12,.12),lean=17,twist=3,tilt=-3,ex=[('neck/neck-scale-horiz-incr',.6),('torso/torso-scale-horiz-incr',.35)],hatk='kolpak',seed=5),
 'danila2':dict(m=-.2,w=1.35,h=.25,tone=(.64,.395,.28),red=(.66,.26,.18),hair=(.10,.058,.030),hl=.022,hat=(.62,.58,.50),band=(.05,.13,.32),txt='ДАНИЛА II',sheet=(.82,.80,.75),stripe=(.05,.13,.32),lean=19,twist=5,tilt=-5,ex=[],hatk='budenovka',seed=7),
 'kirill':dict(m=.8,w=1.1,h=.4,tone=(.50,.285,.17),red=(.48,.19,.11),hair=(.014,.010,.008),hl=.010,hat=(.16,.15,.15),band=(.55,.08,.05),txt='КИРИЛЛ',sheet=(.62,.58,.50),stripe=(.16,.09,.04),lean=22,twist=-3,tilt=2,ex=[('torso/torso-muscle-dorsi-incr',.4)],hatk='ushanka',seed=6),
}
def pose(c):
    L=c['lean'];t=c['twist'];k=c['tilt']
    p={'root':[(X,-4)],
       'spine05':[(X,-L*.25)],'spine04':[(X,-L*.3)],'spine03':[(X,-L*.25),(Z,t*.4)],'spine02':[(X,-L*.15),(Z,t*.4)],'spine01':[(X,-L*.12),(Z,t*.4)],
       'neck01':[(X,-6)],'neck02':[(X,-2),(Y,k*.5)],'neck03':[(X,4),(Y,k*.5)],'head':[(X,10)]}
    for s,sg in(('L',-1),('R',1)):
        p['upperleg01.'+s]=[(X,92),(Z,-sg*9)];p['lowerleg01.'+s]=[(X,-88)]
        # рука: опустить (вращение вокруг Y), вынести вперёд (вокруг X)
        p['clavicle.'+s]=[(X,3)]
        p['shoulder01.'+s]=[(Y,sg*6)]
        p['upperarm01.'+s]=[(Y,sg*17),(X,34+L*.7)]
        p['lowerarm01.'+s]=[(X,14),(Z,sg*30)]
    return p
CAMLOCAL=None;HATSET=None
SEAT=.4525
def build(key):
    c=CH[key];mat=sc.skin(c['tone'],c['red'],c['seed']);ob,jp,M,P,V,used=human.make(key,c['m'],c['w'],c['h'],c['ex'],pose(c),mat)
    dg=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dg);me=ev.to_mesh();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    # посадить на полок
    pel=np.array(jp['pelvis.L']);near=(abs(co[:,0]-0)<.2)&(co[:,1]<pel[1]+.10)&(co[:,1]>pel[1]-.2)
    zmin=co[near,2].min();hipy=co[near&(co[:,2]<pel[2]+.15),1].min()
    off=Vector((.09,-.33-hipy,SEAT-zmin-.012));ob.location=off
    bvh=BVHTree.FromPolygons([Vector(v)+off for v in co],[tuple(p.vertices) for p in me.polygons])
    jw={k:v+off for k,v in jp.items()}
    W=__import__('json').load(open(human.D+'rigs/default_weights.mhw'))['weights'];aw=np.zeros(len(V))
    for k,p in W.items():
        if any(s in k for s in('upperarm','lowerarm','wrist','finger','metacarpal','shoulder')):
            for i,a in p: aw[i]+=a
    from scipy.spatial import cKDTree
    near=cKDTree(P[used]).query(co)[1];arm=aw[used][near]>.3
    bvhb=BVHTree.FromPolygons([Vector(v)+off for v in co],[tuple(p.vertices) for p in me.polygons if not arm[p.vertices[0]]])
    hat(c,ob,co,off,jw,M,bvh);hair(c,co,me,off,jw,M);sheet(c,bvhb,jw,off);drops(c,bvh,jw,me,co,off)
    if c.get('robot'): robot(ob,P,V,used,jw)
    return ob,jw
def ring_out(bvh,cx,cy,z,n=160,rmax=.7):
    o=[]
    for j in range(n):
        a=j/n*2*math.pi;d=Vector((math.cos(a),math.sin(a),0));h=bvh.ray_cast(Vector((cx,cy,z))+d*rmax,-d,rmax)
        o.append((rmax-h[3]) if h[0] is not None else None)
    v=[x for x in o if x is not None] or [.15]
    o=[x if x is not None else min(v) for x in o];return np.array(o)
def smooth(a,k):
    for _ in range(k): a=(np.roll(a,1)+2*a+np.roll(a,-1))/4
    return a
def sheet(c,bvh,jw,off):
    rnd=random.Random(c['seed']);n=240;cx,cy=jw['pelvis.L'].x*.5+jw['pelvis.R'].x*.5,jw['pelvis.L'].y
    top=SEAT+.265;rows=[];nr=46
    for i in range(nr):
        t=i/(nr-1);z=top-(top-SEAT-.006)*min(1,t*1.12);r=np.maximum(ring_out(bvh,cx,cy,max(z,SEAT+.02),n),.05);r=smooth(np.maximum.reduce([np.roll(r,k) for k in range(-4,5)]),10)
        rows.append((t,z,r))
    V=[];F=[];U=[]
    prev=None
    for i,(t,z,r) in enumerate(rows):
        if prev is not None: r=np.maximum(r,prev*.985)
        prev=r
        for j in range(n):
            a=j/n*2*math.pi
            f=noise.noise(Vector((math.cos(a)*3.4+c['seed']*5,math.sin(a)*3.4,t*.8)))*.6+noise.noise(Vector((math.cos(a)*8+c['seed'],math.sin(a)*8,t*1.6+3)))*.45
            pull=math.sin(a*2+t*5+c['seed'])*.25
            fold=(f+pull*.4)*(.006+.026*t)
            roll=.012*math.exp(-((t-.05)/.05)**2)
            out=.010+roll+fold+max(0,t-.86)*.32*(1+.7*noise.noise(Vector((math.cos(a)*2.3,math.sin(a)*2.3,9+c['seed']))))
            rr=max(r[j]+.004,r[j]+out);zz=z+.012*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,c['seed']*3)))*(1-t)
            if t>.86: zz=SEAT+.004+.014*abs(noise.noise(Vector((a*3,t*14,c['seed']))))+.03*max(0,(.93-t))
            V.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr,zz));U.append((j/n,1-t))
    for i in range(nr-1):
        for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    N=sc.linen(c['sheet'],c['stripe']);o=sc.obj('sheet',V,F,N,True,U);s=o.modifiers.new('so','SOLIDIFY');s.thickness=.004;s.offset=1;d=o.modifiers.new('s','SUBSURF');d.levels=1;d.render_levels=1
def hatprof(kind):
    if kind=='cap': return [(1.02,-.024),(1.035,-.024),(1.045,-.012),(1.05,.005),(1.05,.035),(1.02,.070),(.93,.100),(.74,.124),(.50,.138),(.24,.145),(.001,.147)]
    if kind=='kolpak': return [(1.03,-.03),(1.07,-.035),(1.08,-.015),(1.06,.005),(1.055,.03),(1.03,.06),(.97,.09),(.86,.118),(.68,.144),(.46,.165),(.22,.180),(0.001,.184)]
    if kind=='budenovka': return [(1.03,-.04),(1.07,-.045),(1.08,-.02),(1.06,.01),(1.04,.045),(.98,.08),(.84,.112),(.60,.138),(.34,.162),(.16,.192),(.09,.215),(.001,.222)]
    if kind=='panama': return [(1.42,-.052),(1.44,-.046),(1.36,-.034),(1.16,-.016),(1.045,-.006),(1.03,.02),(1.0,.065),(.94,.098),(.80,.122),(.5,.134),(.2,.138),(.001,.138)]
    return [(1.05,-.06),(1.16,-.062),(1.22,-.045),(1.23,-.01),(1.20,.022),(1.10,.034),(1.03,.036),(1.03,.07),(.96,.105),(.78,.132),(.47,.147),(.18,.151),(.001,.151)]
def hat(c,ob,co,off,jw,M,bvh):
    # ось головы
    R=M['head'].to_3x3();up=(R@Vector((0,0,1))).normalized();fw=(R@Vector((0,1,0)));hd=jw['head']
    w=np.array([[*(Vector(p)+off)] for p in co]);rel=(w-np.array(hd));h=rel@np.array(up);top=h[(np.linalg.norm(rel,axis=1)<.32)].max()
    cz=top-.112;near=(abs(h-cz)<.008)&(np.linalg.norm(rel,axis=1)<.32);sl=w[near] if near.any() else w[:4];ctr=Vector(sl.mean(0));
    side=fw.cross(up).normalized();fw=up.cross(side)
    sx=np.abs((sl-np.array(ctr))@np.array(side)).max();sy=np.abs((sl-np.array(ctr))@np.array(fw)).max()
    if HATSET is not None: ctr,side,fw,up,sx,sy=HATSET
    pr=hatprof(c['hatk']);sd=c['seed']
    # сгладить профиль
    pts=[]
    for i in range(len(pr)-1):
        for k in range(5): 
            t=k/5;p0=pr[max(0,i-1)];p1=pr[i];p2=pr[i+1];p3=pr[min(len(pr)-1,i+2)]
            pts.append(tuple(.5*((2*p1[q])+(-p0[q]+p2[q])*t+(2*p0[q]-5*p1[q]+4*p2[q]-p3[q])*t*t+(-p0[q]+3*p1[q]-3*p2[q]+p3[q])*t**3) for q in(0,1)))
    pts.append(pr[-1])
    if HATSET is not None: pts=[(q[0],q[1]*((.62 if c['hatk']=='cap' else .80) if q[1]>.03 else 1)+(.006 if q[1]>.03 else 0)) for q in pts]
    MT=Matrix((( *side,),( *fw,),( *up,))).transposed().to_4x4();MT.translation=ctr+up*.010
    def fn(p,a,t):
        r=max(0.001,math.hypot(p[0],p[1]));n1=noise.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,p[2]*14+sd*3)));n2=noise.noise(Vector((math.cos(a)*5,math.sin(a)*5,p[2]*40+sd)))
        k=r*(1+.035*n1+.010*n2);x=math.cos(a)*k*(sx+.006);y=math.sin(a)*k*(sy+.006);z=p[2]+.008*n1*min(1,max(0,p[2]*20))
        if c['hatk']=='kolpak': y-=max(0,p[2]-.10)*.25;x+=max(0,p[2]-.09)*.25*math.sin(sd)
        if c['hatk']=='panama' and r>1.1: z-=.022*math.cos(2*a+sd)*(r-1.1)/.3+.01
        return (x,y,z)
    FE=sc.felt(c['hat']);h=sc.lathe('hat',pts,FE,128,fn);h.matrix_world=MT;s=h.modifiers.new('so','SOLIDIFY');s.thickness=.004;d=h.modifiers.new('s','SUBSURF');d.levels=1;d.render_levels=1
    bpy.context.view_layer.update()
    # кант
    if c['hatk']!='ushanka':
        e=[(pts[k][0]*1.012,pts[k][1]) for k in range(2,9)] if c['hatk']!='panama' else [(1.052,.0),(1.05,.012),(1.04,.026)]
        b=sc.lathe('band',e,sc.felt(c['band']),128,fn);b.matrix_world=MT;s=b.modifiers.new('so','SOLIDIFY');s.thickness=.0035;s.offset=1
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=h.evaluated_get(dg)
    # вышивка имени на затылке
    cu=bpy.data.curves.new('tx','FONT');cu.body=c['txt'];cu.size=.044 if len(c['txt'])<5 else (.031 if len(c['txt'])<8 else .025);cu.align_x='CENTER';cu.align_y='CENTER';cu.space_character=1.08;cu.offset=.0009;cu.resolution_u=6
    to=bpy.data.objects.new('tx',cu);sc.S.collection.objects.link(to);bpy.context.view_layer.update();tm=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(to)
    import bmesh
    bm=bmesh.new();bm.from_mesh(tm);bmesh.ops.triangulate(bm,faces=bm.faces);
    for _ in range(3):
        es=[e for e in bm.edges if e.calc_length()>.004]
        if es: bmesh.ops.subdivide_edges(bm,edges=es,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    xs=[v.co.x for v in bm.verts];ww=max(xs)-min(xs);mx=(max(xs)+min(xs))/2;lim=sx*1.28;k0=min(1,lim/ww)
    for v in bm.verts: v.co.x=(v.co.x-mx)*k0;v.co.y*=max(k0,.8)
    z0={'cap':.050,'kolpak':.055,'budenovka':.045,'panama':.058,'ushanka':-.014}[c['hatk']];inv=MT.inverted();ok=True
    hb=BVHTree.FromObject(h,dg);cl=inv@(CAMLOCAL if CAMLOCAL is not None else Vector((0,-2.05,1.5)));a0=math.atan2(cl.y,cl.x)
    for v in bm.verts:
        a=a0+v.co.x/(sx*1.02);o=Vector((math.cos(a)*.5,math.sin(a)*.5,z0+v.co.y));d=Vector((-math.cos(a),-math.sin(a),0));hit=hb.ray_cast(o,d)
        v.co=(hit[0]-d*.0022) if hit[0] else o*.2
    m2=bpy.data.meshes.new('txm');bm.to_mesh(m2);t=bpy.data.objects.new('txm',m2);sc.S.collection.objects.link(t);t.matrix_world=MT
    N=sc.NT('thread');p=N.n('ShaderNodeBsdfPrincipled');col=(tuple(x*.55 for x in c['band']) if sum(c['hat'])>.8 else (.86,.80,.66))
    if c['hatk']=='ushanka': col=(.80,.74,.60)
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.55;p.inputs['Sheen Weight'].default_value=.4
    tc=N.n('ShaderNodeTexCoord');wv=N.n('ShaderNodeTexWave');wv.bands_direction='DIAGONAL';wv.inputs['Scale'].default_value=190;N.l(tc.outputs['Object'],wv.inputs['Vector']);N.l(N.bump(wv.outputs[1],.7,.0012),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);m2.materials.append(N.m)
    for pp in m2.polygons:pp.use_smooth=True
    # ворс
    if c['hatk']!='cap': fuzz(h,ev,MT,c['hat'],9000 if c['hatk']!='ushanka' else 26000,.0045 if c['hatk']!='ushanka' else .013,c)
def hairmat(col,rough=.35):
    N=sc.NT('hair');inf=N.n('ShaderNodeHairInfo');p=N.n('ShaderNodeBsdfPrincipled');v=N.math('ADD',.62,N.math('MULTIPLY',inf.outputs['Random'],.62));c=N.n('ShaderNodeVectorMath');c.operation='SCALE';c.inputs[0].default_value=col;N.l(v,c.inputs['Scale'])
    N.l(c.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42;p.inputs['Specular IOR Level'].default_value=.28;N.l(p.outputs[0],N.out.inputs[0]);return N.m
def strands(name,lst,rad,mat):
    k=len(lst[0]);hc=bpy.data.hair_curves.new(name);hc.add_curves([k]*len(lst));a=np.array(lst,dtype=np.float32).reshape(-1);hc.attributes['position'].data.foreach_set('vector',a)
    r=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',np.tile(np.linspace(rad,rad*.35,k),len(lst)).astype(np.float32))
    hc.materials.append(mat);o=bpy.data.objects.new(name,hc);sc.S.collection.objects.link(o);return o
def fuzz(h,ev,MT,col,n,L,c):
    me=ev.to_mesh();me.calc_loop_triangles();rnd=random.Random(1);tri=me.loop_triangles;ar=np.array([t.area for t in tri]);ar/=ar.sum();ch=np.random.default_rng(1).choice(len(tri),n,p=ar);out=[]
    R=MT.to_3x3();cen=Vector((0,0,.03))
    for i in ch:
        t=tri[int(i)];a,b,cc=[me.vertices[k].co for k in t.vertices];u,v=rnd.random(),rnd.random()
        if u+v>1:u,v=1-u,1-v
        p=a+(b-a)*u+(cc-a)*v;nn=t.normal
        if nn.dot(p-cen)<0: continue
        if c['hatk']=='ushanka' and p.z>.034: LL=.004
        else: LL=L
        d=(nn+Vector((rnd.gauss(0,.6),rnd.gauss(0,.6),rnd.gauss(0,.6)))).normalized();e=(d+Vector((rnd.gauss(0,.7),rnd.gauss(0,.7),rnd.gauss(0,.7)-.3))).normalized();l=LL*rnd.uniform(.5,1.3)
        out.append([MT@p,MT@(p+d*l*.5),MT@(p+d*l*.5+e*l*.5)])
    strands('fuzz',[[tuple(q) for q in s] for s in out],.00011,hairmat(tuple(min(.95,x*1.5+.02) for x in col),.6))
def hair(c,co,me,off,jw,M):
    R=M['head'].to_3x3();up=(R@Vector((0,0,1))).normalized();fw=(R@Vector((0,1,0))).normalized();hd=jw['head'];side=fw.cross(up)
    w=co+np.array(off);rel=w-np.array(hd);hh=rel@np.array(up);ff=rel@np.array(fw);ss=rel@np.array(side);d=np.linalg.norm(rel,axis=1);top=hh[d<.32].max()
    me.calc_loop_triangles();rnd=random.Random(2);tr=[];wt=[]
    for t in me.loop_triangles:
        i=t.vertices[0]
        if d[i]>.3: continue
        z=hh[i]-(top-.095);y=ff[i]
        # затылок и виски: ниже шапки, позади ушей
        lim=-.105+.02*abs(ss[i])/.07
        if z<.03 and z>lim and y<-.005 : tr.append(t);wt.append(t.area*min(1,(z-lim)/.03+.15))
    if not tr: return
    wt=np.array(wt);wt/=wt.sum();out=[];L=c['hl'];n=16000
    for i in np.random.default_rng(3).choice(len(tr),n,p=wt):
        t=tr[int(i)];a,b,cc=[Vector(co[k])+off for k in t.vertices];u,v=rnd.random(),rnd.random()
        if u+v>1:u,v=1-u,1-v
        p=a+(b-a)*u+(cc-a)*v;nn=t.normal.copy();dn=(-up-nn*(-up).dot(nn)).normalized();l=L*rnd.uniform(.6,1.15);s=[p];q=p
        for k in range(1,6):
            f=k/5;dr=(nn*(.30*(1-f)+.05)+dn*(1.0+f)+side*(rnd.gauss(0,.10)+.10*math.sin(p.x*60+k))+Vector((0,0,-.4*f))).normalized();q=q+dr*l/5;s.append(q)
        out.append([tuple(z) for z in s])
    strands('hair',out,.00009 if L<.03 else .00012,hairmat(c['hair'],.28))
def drops(c,bvh,jw,me,co,off):
    """настоящие капли пота на спине"""
    N=sc.NT('drop');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.33;p.inputs['Roughness'].default_value=0.02;N.l(p.outputs[0],N.out.inputs[0])
    rnd=random.Random(c['seed']);b=jw['spine03'];V=[];F=[];seg,rg=10,5
    for i in range(420):
        x=b.x+rnd.gauss(0,.14);z=b.z+rnd.uniform(-.24,.30);h=bvh.ray_cast(Vector((x,-1.6,z)),Vector((0,1,0)))
        if h[0] is None: continue
        n=h[1];n=n if n.y<0 else -n;r=rnd.uniform(.0009,.0026)*(1.4 if rnd.random()<.1 else 1);u=n.orthogonal().normalized();v=n.cross(u);k=len(V);st=1+rnd.random()*.5
        dn=(Vector((0,0,-1))-n*(-n.z)).normalized();u=dn;v=n.cross(u)
        V.append(h[0]+n*r*.55)
        for q in range(1,rg+1):
            th=q/rg*math.pi/2
            for j in range(seg):
                a=j/seg*2*math.pi;V.append(h[0]+(u*math.cos(a)*st+v*math.sin(a))*r*math.sin(th)+n*r*.55*math.cos(th))
        for j in range(seg): F.append((k,k+1+j,k+1+(j+1)%seg))
        for q in range(rg-1):
            for j in range(seg): F.append((k+1+q*seg+j,k+1+(q+1)*seg+j,k+1+(q+1)*seg+(j+1)%seg,k+1+q*seg+(j+1)%seg))
    o=sc.obj('drops',V,F,N.m);o.visible_shadow=False;o.visible_diffuse=False
def robot(ob,P,V,used,jw):
    """левая рука Паши - механическая"""
    MT=sc.metal('chrome',(.62,.63,.66),.22);DK=sc.metal('rub',(.05,.05,.055),.45);LED=sc.emis('led',(1,.05,.02),6)
    ob.data.materials.append(MT);W=__import__('json').load(open(human.D+'rigs/default_weights.mhw'))['weights'];w=np.zeros(len(V))
    for k,p in W.items():
        if k.endswith('.L') and any(s in k for s in('upperarm','lowerarm','wrist','finger','metacarpal')):
            for i,a in p: w[i]+=a
    wu=w[used]
    for p in ob.data.polygons:
        if np.mean([wu[i] for i in p.vertices])>.55:p.material_index=1
    s,e,h=jw['upperarm01.L'],jw['lowerarm01.L'],jw['wrist.L']
    def ringat(a,b,t,r,hh,mat):
        q=sc.lathe('rr',[(r-.004,-hh),(r+.003,-hh*.9),(r+.004,0),(r+.003,hh*.9),(r-.004,hh)],mat,64);d=(b-a).normalized();q.matrix_world=Matrix.Translation(a+(b-a)*t)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
    for t in(.22,.40,.58,.76): ringat(s,e,t,.056-.008*t,.0075,DK)
    for t in(.05,.95): ringat(e,h,t,.045,.012,DK)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.066,location=s+Vector((-.004,0,.0)));o=bpy.context.object;o.data.materials.append(MT)
    for p in o.data.polygons:p.use_smooth=True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.008,location=s+Vector((-.018,-.064,.012)));o=bpy.context.object;o.data.materials.append(LED);o.lightgroup='lamp'
