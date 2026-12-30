import bpy, math, random, sys, json, numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0,'/home/claude/game/render')
import human
S=bpy.context.scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S;S=bpy.context.scene
# ---------- node helpers
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name)
        try: s.m.use_nodes=True
        except Exception: pass
        s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,ty,**k):
        x=s.t.nodes.new(ty)
        for a,b in k.items():
            if a.startswith('i_'):
                key=a[2:]; key=int(key) if key.isdigit() else key.replace('_',' ')
                x.inputs[key].default_value=b
            else: setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
        for v,i in ((f,0),(a,6),(b,7)):
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            elif i==0: x.inputs[0].default_value=v
            else: x.inputs[i].default_value=(*v,1) if len(v)==3 else v
        return x.outputs[2]
    def ramp(s,f,stops):
        r=s.n('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p;q.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        s.l(f,r.inputs[0]);return r.outputs[0]
    def math(s,op,a,b=None,c=None):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    def noise(s,vec,scale,detail=6,rough=.55,dist=0,out=0):
        x=s.n('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;x.inputs['Roughness'].default_value=rough;x.inputs['Distortion'].default_value=dist
        s.l(vec,x.inputs['Vector']);return x.outputs[out]
    def mapping(s,vec,scale=(1,1,1),loc=None):
        x=s.n('ShaderNodeMapping');x.inputs['Scale'].default_value=scale;s.l(vec,x.inputs['Vector'])
        if loc is not None:
            s.l(loc,x.inputs['Location'])
        return x.outputs[0]
    def bump(s,h,strength,dist,nrm=None):
        x=s.n('ShaderNodeBump');x.inputs['Strength'].default_value=strength;x.inputs['Distance'].default_value=dist;s.l(h,x.inputs['Height'])
        if nrm: s.l(nrm,x.inputs['Normal'])
        return x.outputs[0]
def wood(name,dark,mid,light,axis=0,rough=.55,wet=0,grain=1.0,crack=.6):
    N=NT(name);tc=N.n('ShaderNodeTexCoord');oi=N.n('ShaderNodeObjectInfo')
    off=N.n('ShaderNodeCombineXYZ')
    for i,k in enumerate((37.,91.,53.)): N.l(N.math('MULTIPLY',oi.outputs['Random'],k),off.inputs[i])
    sc=[9*grain]*3;sc[axis]=.55*grain
    v=N.mapping(tc.outputs['Object'],sc,off.outputs[0])
    # искажение вокруг сучков
    kn=N.n('ShaderNodeTexVoronoi',feature='F1');kn.inputs['Scale'].default_value=1.0
    ks=[2.2*grain]*3;ks[axis]=.9*grain
    kv=N.mapping(tc.outputs['Object'],ks,off.outputs[0]);N.l(kv,kn.inputs['Vector'])
    kd=kn.outputs['Distance']
    knot=N.ramp(kd,[(.0,1.),(.085,.95),(.13,.0)])
    halo=N.ramp(kd,[(.05,1.),(.42,.0)])
    warp=N.n('ShaderNodeVectorMath',operation='ADD');N.l(v,warp.inputs[0])
    h3=N.n('ShaderNodeCombineXYZ')
    for i in range(3): N.l(N.math('MULTIPLY',halo,1.5),h3.inputs[i])
    N.l(h3.outputs[0],warp.inputs[1])
    big=N.noise(warp.outputs[0],1.0,3,.5,.6)
    rings=N.math('SINE',N.math('MULTIPLY',big,58))
    rings=N.math('MULTIPLY_ADD',rings,.32,.5)
    fs=[150*grain]*3;fs[axis]=3.2*grain
    fine=N.noise(N.mapping(tc.outputs['Object'],fs,off.outputs[0]),1,5,.65)
    g=N.math('ADD',N.math('MULTIPLY',rings,.42),N.math('MULTIPLY',fine,.62))
    col=N.ramp(g,[(.18,dark),(.52,mid),(.88,light)])
    col=N.mix(knot,col,tuple(x*.32 for x in dark))
    blot=N.noise(N.mapping(tc.outputs['Object'],(2,2,2),off.outputs[0]),1.4,5,.6)
    col=N.mix(N.ramp(blot,[(.35,.0),(.75,.55)]),col,tuple(x*.55 for x in mid),'MIX')
    hv=N.n('ShaderNodeHueSaturation');N.l(col,hv.inputs['Color']);N.l(N.math('MULTIPLY_ADD',oi.outputs['Random'],.5,.72),hv.inputs['Value']);col=hv.outputs[0]
    # трещины
    cs=[16*grain]*3;cs[axis]=.45*grain
    cr=N.noise(N.mapping(tc.outputs['Object'],cs,off.outputs[0]),1,3,.5,.3)
    crk=N.ramp(N.math('ABSOLUTE',N.math('SUBTRACT',cr,.5)),[(.0,1.),(.007,.8),(.016,0.)])
    crk=N.math('MULTIPLY',crk,crack)
    col=N.mix(crk,col,(.012,.006,.003))
    p=N.n('ShaderNodeBsdfPrincipled');N.l(col,p.inputs['Base Color'])
    r=N.math('ADD',N.math('MULTIPLY',fine,.28),rough-.14)
    if wet:
        w=N.ramp(N.noise(tc.outputs['Object'],5,5,.6),[(.42,0.),(.62,1.)])
        r=N.math('MULTIPLY',r,N.math('SUBTRACT',1,N.math('MULTIPLY',w,wet)))
        p.inputs['Coat Weight'].default_value=0
        N.l(N.math('MULTIPLY',w,wet),p.inputs['Coat Weight']);p.inputs['Coat Roughness'].default_value=.12
    N.l(r,p.inputs['Roughness'])
    hgt=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',rings,.18),N.math('MULTIPLY',fine,.5)),N.math('MULTIPLY',crk,1.6))
    N.l(N.bump(hgt,.55,.0035),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def metal(name,col,rough,rust=0):
    N=NT(name);tc=N.n('ShaderNodeTexCoord');p=N.n('ShaderNodeBsdfPrincipled');a=N.noise(tc.outputs['Object'],14,7,.65)
    p.inputs['Metallic'].default_value=1
    c=N.mix(N.ramp(a,[(.42,0.),(.7,rust)]),col,(.18,.06,.02));N.l(c,p.inputs['Base Color'])
    N.l(N.math('MULTIPLY_ADD',a,.35,rough-.15),p.inputs['Roughness']);N.l(N.bump(N.noise(tc.outputs['Object'],160,4),.18,.002),p.inputs['Normal'])
    if rust: N.l(N.math('SUBTRACT',1,N.ramp(a,[(.45,0.),(.7,rust)])),p.inputs['Metallic'])
    N.l(p.outputs[0],N.out.inputs[0]);return N.m
def emis(name,col,s):
    N=NT(name);e=N.n('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;N.l(e.outputs[0],N.out.inputs[0]);return N.m
def stone():
    N=NT('stone');tc=N.n('ShaderNodeTexCoord');oi=N.n('ShaderNodeObjectInfo');p=N.n('ShaderNodeBsdfPrincipled')
    v=tc.outputs['Object'];a=N.noise(v,9,9,.62);b=N.noise(v,60,6,.6)
    c=N.ramp(a,[(.3,(.035,.034,.036)),(.55,(.115,.108,.102)),(.78,(.26,.235,.21))])
    c=N.mix(N.math('MULTIPLY',oi.outputs['Random'],.5),c,(.16,.09,.06),'MIX')
    N.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.78
    N.l(N.bump(N.math('ADD',a,N.math('MULTIPLY',b,.25)),.7,.012),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def linen(col=(.78,.75,.69),stripe=None):
    N=NT('linen');tc=N.n('ShaderNodeTexCoord');p=N.n('ShaderNodeBsdfPrincipled');v=tc.outputs['UV']
    w1=N.n('ShaderNodeTexWave',bands_direction='X');w1.inputs['Scale'].default_value=130;w1.inputs['Distortion'].default_value=1.2;N.l(v,w1.inputs['Vector'])
    w2=N.n('ShaderNodeTexWave',bands_direction='Y');w2.inputs['Scale'].default_value=60;w2.inputs['Distortion'].default_value=1.2;N.l(v,w2.inputs['Vector'])
    weave=N.math('ADD',w1.outputs[1],w2.outputs[1]);c=(*col,1)
    c2=N.mix(N.math('MULTIPLY',weave,.12),col,tuple(x*.55 for x in col))
    if stripe:
        sx=N.n('ShaderNodeSeparateXYZ');N.l(v,sx.inputs[0]);f=sx.outputs[1]
        st=N.ramp(f,[(0,0.),(.10,0.),(.105,1.),(.15,1.),(.155,0.),(.18,0.),(.185,1.),(.2,1.),(.205,0.)][:9]);c2=N.mix(st,c2,stripe)
    N.l(c2,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.9;p.inputs['Subsurface Weight'].default_value=.25;p.inputs['Subsurface Radius'].default_value=(.01,.008,.006);p.inputs['Sheen Weight'].default_value=.25
    N.l(N.bump(weave,.25,.0008),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def felt(col):
    N=NT('felt');tc=N.n('ShaderNodeTexCoord');p=N.n('ShaderNodeBsdfPrincipled');v=tc.outputs['Object']
    a=N.noise(v,45,8,.7);b=N.noise(v,420,4,.6)
    N.l(N.mix(N.ramp(a,[(.35,0.),(.7,.5)]),col,tuple(x*.55 for x in col)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=1;p.inputs['Sheen Weight'].default_value=.6;p.inputs['Sheen Roughness'].default_value=.6
    N.l(N.bump(N.math('ADD',a,b),.6,.003),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def skin(tone,red,seed,sweat=.6,moles=1.0):
    """чистая мультяшная кожа"""
    N=NT('skin');at=N.n('ShaderNodeAttribute',attribute_name='rest');v=at.outputs['Vector'];p=N.n('ShaderNodeBsdfPrincipled');o=N.n('ShaderNodeCombineXYZ');o.inputs[0].default_value=seed*3.7;v=N.mapping(v,(1,1,1),o.outputs[0])
    big=N.noise(v,5,3,.5);c=N.mix(N.ramp(big,[(.38,0.),(.72,.30)]),tone,red);N.l(c,p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=1;p.inputs['Subsurface Radius'].default_value=(1,.34,.18);p.inputs['Subsurface Scale'].default_value=.0040;p.inputs['Roughness'].default_value=.50;p.inputs['Specular IOR Level'].default_value=.42
    dv=N.n('ShaderNodeTexVoronoi',feature='F1');dv.inputs['Scale'].default_value=95;N.l(v,dv.inputs['Vector']);sep=N.n('ShaderNodeSeparateColor');N.l(dv.outputs['Color'],sep.inputs[0]);dome=N.math('MULTIPLY',N.ramp(dv.outputs[0],[(0,1.),(.20,.8),(.30,0.)]),N.ramp(sep.outputs[1],[(.80,0.),(.81,1.)]))
    p.inputs['Coat Weight'].default_value=.40*sweat;p.inputs['Coat Roughness'].default_value=.28;N.l(N.bump(dome,.6*min(1,sweat),.0022),p.inputs['Coat Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def skin0(tone,red,seed,sweat=.6,moles=1.0):
    N=NT('skin');at=N.n('ShaderNodeAttribute',attribute_name='rest');v=at.outputs['Vector'];p=N.n('ShaderNodeBsdfPrincipled')
    o=N.n('ShaderNodeCombineXYZ');o.inputs[0].default_value=seed*3.7;o.inputs[1].default_value=seed*1.3
    v=N.mapping(v,(1,1,1),o.outputs[0])
    big=N.noise(v,5,5,.6);mid=N.noise(v,28,6,.62);fine=N.noise(v,190,4,.6)
    c=N.mix(N.ramp(big,[(.36,0.),(.7,.55)]),tone,red)
    c=N.mix(N.ramp(mid,[(.44,0.),(.74,.62)]),c,red)
    c=N.mix(N.ramp(mid,[(.22,.3),(.45,0.)]),c,tuple(min(1,x*1.18) for x in tone))
    c=N.mix(N.math('MULTIPLY',fine,.22),c,tuple(x*.62 for x in tone))
    # родинки и веснушки
    for sc,th,k in ((13,.030,.34),(46,.085,.22)):
        vo=N.n('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=sc;N.l(v,vo.inputs['Vector'])
        sep=N.n('ShaderNodeSeparateColor');N.l(vo.outputs['Color'],sep.inputs[0])
        pick=N.ramp(sep.outputs[0],[(1-k*moles*.45,0.),(1-k*moles*.45+.01,1.)])
        d=N.ramp(vo.outputs['Distance'],[(0,1.),(th*.7,.9),(th,0.)])
        c=N.mix(N.math('MULTIPLY',N.math('MULTIPLY',pick,d),.7 if sc<20 else .22),c,(.10,.035,.018))
    N.l(c,p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=1;p.inputs['Subsurface Radius'].default_value=(1,.32,.16);p.inputs['Subsurface Scale'].default_value=.0055
    N.l(N.math('MULTIPLY_ADD',mid,.2,.36),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.45
    pores=N.n('ShaderNodeTexVoronoi',feature='F1');pores.inputs['Scale'].default_value=620;N.l(v,pores.inputs['Vector'])
    h=N.math('ADD',N.math('MULTIPLY',pores.outputs[0],.5),N.math('MULTIPLY',mid,1.2));nb=N.bump(N.math('ADD',h,N.math('MULTIPLY',fine,.9)),.55,.0016);N.l(nb,p.inputs['Normal'])
    # пот: капли в лаковом слое
    dv=N.n('ShaderNodeTexVoronoi',feature='F1');dv.inputs['Scale'].default_value=150;N.l(v,dv.inputs['Vector'])
    sep=N.n('ShaderNodeSeparateColor');N.l(dv.outputs['Color'],sep.inputs[0])
    dome=N.math('MULTIPLY',N.ramp(dv.outputs[0],[(0,1.),(.22,.8),(.34,0.)]),N.ramp(sep.outputs[1],[(.55,0.),(.56,1.)]))
    film=N.ramp(N.noise(v,9,5,.6),[(.42,.05),(.70,.75)])
    N.l(N.math('MULTIPLY',film,sweat),p.inputs['Coat Weight']);p.inputs['Coat Roughness'].default_value=.22
    N.l(N.bump(dome,.8,.0022,nb),p.inputs['Coat Normal'])
    N.l(p.outputs[0],N.out.inputs[0]);return N.m
# ---------- geometry
def obj(name,v,f,mat,smooth=True,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.update();o=bpy.data.objects.new(name,me);S.collection.objects.link(o)
    if mat: me.materials.append(mat)
    for p in me.polygons:p.use_smooth=smooth
    if uv is not None:
        u=me.uv_layers.new()
        for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
    return o
def rbox(name,c,s,mat,bev=.006,rot=(0,0,0)):
    x,y,z=[a/2 for a in s];V=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    o=obj(name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,False);o.location=c;o.rotation_euler=rot
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    for p in o.data.polygons:p.use_smooth=True
    return o
def log(name,c,r,L,mat,axis='X',seed=0):
    seg,rings=40,60;V=[];F=[]
    for i in range(rings+1):
        t=i/rings-.5
        for j in range(seg):
            a=j/seg*2*math.pi;rr=r*(1+.035*noise.noise(Vector((t*L*1.7,math.cos(a)*1.1+seed*7,math.sin(a)*1.1)))+.012*noise.noise(Vector((t*L*7,math.cos(a)*4+seed*3,math.sin(a)*4))))
            V.append((t*L,math.cos(a)*rr,math.sin(a)*rr))
    for i in range(rings):
        for j in range(seg): F.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    o=obj(name,V,F,mat);o.location=c
    if axis=='Y': o.rotation_euler=(0,0,math.pi/2)
    return o
def lathe(name,prof,mat,seg=64,fn=None,uv=True):
    V=[];F=[];U=[]
    for i,(r,z) in enumerate(prof):
        for j in range(seg):
            a=j/seg*2*math.pi;p=(math.cos(a)*r,math.sin(a)*r,z);V.append(fn(p,a,i/(len(prof)-1)) if fn else p);U.append((j/seg,i/(len(prof)-1)))
    for i in range(len(prof)-1):
        for j in range(seg): F.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return obj(name,V,F,mat,True,U)
def rock(name,c,r,mat,seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1);o=bpy.context.object;rnd=random.Random(seed)
    sq=(rnd.uniform(.85,1.25),rnd.uniform(.8,1.1),rnd.uniform(.6,.85));off=Vector((rnd.random()*50,rnd.random()*50,0))
    pl=[(Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized(),rnd.uniform(.72,.95)) for _ in range(9)]
    for v in o.data.vertices:
        p=v.co.copy()
        for n,d in pl:
            e=p.dot(n)-d
            if e>0:p-=n*e*.85
        p*=1+.10*noise.noise(p*1.6+off)+.03*noise.noise(p*6+off);v.co=Vector((p.x*sq[0],p.y*sq[1],p.z*sq[2]))*r
    for p in o.data.polygons:p.use_smooth=True
    o.location=c;o.rotation_euler=[rnd.uniform(0,6) for _ in range(3)];o.data.materials.clear();o.data.materials.append(mat);o.name=name;return o
def light(kind,name,loc,to,power,col,lg,size=.3,sy=None,spread=None):
    d=bpy.data.lights.new(name,kind);d.energy=power;d.color=col
    if kind=='AREA':
        d.size=size
        if sy: d.shape='RECTANGLE';d.size_y=sy
        if spread:d.spread=spread
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc;o.lightgroup=lg
    if to is not None:o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False
    return o
WIN=(.44,1.912,.36,.372) # cx,cz,w,h
WY=1.56
STX,STY=-.49,.80
BX0=-.215
def room():
    rnd=random.Random(4)
    LOG=wood('log',(.15,.068,.028),(.36,.195,.092),(.52,.325,.175),0,.6)
    LOGY=wood('logy',(.14,.064,.026),(.33,.18,.085),(.48,.30,.16),0,.6)
    BEN=wood('ben',(.26,.145,.068),(.50,.325,.18),(.66,.48,.30),0,.5,wet=.75,crack=.35)
    BENY=wood('beny',(.24,.115,.045),(.48,.28,.13),(.66,.44,.24),0,.5,wet=.55,crack=.35)
    FL=wood('fl',(.13,.055,.02),(.30,.16,.07),(.44,.26,.12),0,.45,wet=.9)
    moss=NT('moss');tc=moss.n('ShaderNodeTexCoord');p=moss.n('ShaderNodeBsdfPrincipled');a=moss.noise(tc.outputs['Object'],70,8,.75);moss.l(moss.ramp(a,[(.35,(.018,.012,.006)),(.6,(.10,.075,.03)),(.8,(.22,.17,.08))]),p.inputs['Base Color']);p.inputs['Roughness'].default_value=1;moss.l(moss.bump(a,1,.01),p.inputs['Normal']);moss.l(p.outputs[0],moss.out.inputs[0])
    R=.105;st=.196;cx,cz,w,h=WIN
    for i in range(14):
        z=.05+i*st
        a,b=z-R,z+R
        hit=abs(z-cz)<.19
        if hit:
            L1=cx-w/2-.05+2.2;log('lg',(-2.2+L1/2,WY+R*.6,z),R*rnd.uniform(.97,1.03),L1,LOG,seed=i);L2=1.9-(cx+w/2+.05);log('lg',(cx+w/2+.05+L2/2,WY+R*.6,z),R,L2,LOG,seed=i+30)
        else: log('lg',(0,WY+R*.6,z),R*rnd.uniform(.97,1.03),4.4,LOG,seed=i)
        for sx in(-1.32,1.32): log('ls',(sx+math.copysign(R*.6,sx),-.4,z+.098),R*rnd.uniform(.97,1.03),4.4,LOGY,'Y',seed=i+60)
    # пакля между брёвнами
    hh=2.9
    for x0,x1 in((-2.2,cx-w/2-.05),(cx+w/2+.05,2.2)): obj('mo',[(x0,WY+.03,0),(x1,WY+.03,0),(x1,WY+.03,hh),(x0,WY+.03,hh)],[(0,1,2,3)],moss.m)
    obj('mo',[(-2,WY+.03,0),(2,WY+.03,0),(2,WY+.03,cz-h/2-.05),(-2,WY+.03,cz-h/2-.05)],[(0,1,2,3)],moss.m)
    obj('mo',[(-2,WY+.03,cz+h/2+.05),(2,WY+.03,cz+h/2+.05),(2,WY+.03,hh),(-2,WY+.03,hh)],[(0,1,2,3)],moss.m)
    for sx in(-1.34,1.34): obj('mo',[(sx,-2.6,0),(sx,1.7,0),(sx,1.7,hh),(sx,-2.6,hh)],[(0,1,2,3)],moss.m)
    # окно
    fr=BEN;ty=WY-.05
    rbox('wt',(cx,ty,cz+h/2+.03),(w+.20,.10,.085),fr);rbox('wb',(cx,ty-.03,cz-h/2-.025),(w+.24,.17,.045),fr);rbox('wb2',(cx,ty+.01,cz-h/2-.075),(w+.18,.05,.06),fr)
    for s in(-1,1):
        o=rbox('ws',(cx+s*(w/2+.035),ty,cz),(h+.0,.10,.07),fr);o.rotation_euler=(0,math.pi/2,0)
    rbox('wm',(cx,ty+.03,cz),(w,.03,.024),fr,.003);o=rbox('wm2',(cx,ty+.03,cz),(h,.032,.024),fr,.003);o.rotation_euler=(0,math.pi/2,0)
    pn=obj('pane',[(cx-w/2,WY+.0,cz-h/2),(cx+w/2,WY+.0,cz-h/2),(cx+w/2,WY+.0,cz+h/2),(cx-w/2,WY+.0,cz+h/2)],[(0,1,2,3)],emis('pane',(1,1,1),1));pn.lightgroup='mask'
    pn.visible_diffuse=False;pn.visible_glossy=False;pn.visible_transmission=False;pn.visible_shadow=False
    # верхний полок
    x0=BX0
    for i in range(6): rbox('ub',((x0+1.3)/2,.56+i*.165+.08,.93+rnd.uniform(-.002,.002)),(1.3-x0,.150,.042),BEN,.007)
    rbox('ub2',((x0+1.3)/2,.55,.875),(1.3-x0,.045,.07),BEN)
    for i in range(4): rbox('uf',((x0+1.3)/2,.60,.80-i*.115),(1.3-x0,.022,.103),BENY,.004)
    rbox('up',(x0+.03,.57,.43),(.06,.06,.86),BENY).rotation_euler=(0,0,0)
    # нижний полок (на нём сидит гость)
    for i in range(5): rbox('lb',(.1,-.42+i*.165,.43+rnd.uniform(-.002,.002)),(2.5 if i<3 else 1.6,.150,.045),BEN,.007) if i<3 else rbox('lb',((x0+1.3)/2,-.42+i*.165,.43),(1.3-x0,.150,.045),BEN,.007)
    rbox('lf',(.1,-.49,.37),(2.5,.03,.09),BENY)
    for i in range(16): rbox('fl',(-1.3+i*.17,-.4,-.02),(4.4,.162,.04),FL,.004,(0,0,math.pi/2))
    rbox('ce',(0,-.4,2.86),(3,5,.05),LOG)
    rbox('bk',(0,-2.75,1.4),(3,.05,3),LOGY)
    stove();frame()
PF=(.03,1.80,.33,.385)
def frame():
    W=wood('fr',(.10,.045,.018),(.24,.12,.05),(.36,.21,.10),0,.42,crack=.2);cx,cz,w,h=PF;y=WY-.082;b=.036
    for s in(-1,1):
        rbox('f1',(cx,y,cz+s*(h/2+b/2)),(w+2*b,.03,b),W,.006)
        o=rbox('f2',(cx+s*(w/2+b/2),y,cz),(h+2*b-.002,.031,b),W,.006);o.rotation_euler=(0,math.pi/2,0)
    N=NT('paper');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.8,.8,.8,1);p.inputs['Roughness'].default_value=.28;N.l(p.outputs[0],N.out.inputs[0])
    obj('photo',[(cx-w/2-.004,y+.008,cz-h/2-.004),(cx+w/2+.004,y+.008,cz-h/2-.004),(cx+w/2+.004,y+.008,cz+h/2+.004),(cx-w/2-.004,y+.008,cz+h/2+.004)],[(0,1,2,3)],N.m)
def corners():
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update();q=lambda p:[round(v,5) for v in (lambda c:(c.x,1-c.y,c.z))(wc(S,S.camera,Vector(p)))]
    cx,cz,w,h=PF;y=WY-.074;a,b,ww,hh=WIN;f=STY-.22
    return dict(photo=[q((cx+i*w/2,y,cz+j*h/2)) for i,j in((-1,1),(1,1),(1,-1),(-1,-1))],win=[q((a+i*ww/2,WY,b+j*hh/2)) for i,j in((-1,1),(1,1),(1,-1),(-1,-1))],
      door=[q((STX+i*.15,f+.07,z)) for i,z in((-1,.65),(1,.65),(1,.33),(-1,.33))],stones=q((STX,STY-.1,1.05)),lamp=q((-.20,1.43,2.20)),bucket=q((.42,-.22,.6)))
def stove():
    IR=metal('iron',(.055,.052,.05),.42,.35);DK=metal('dk',(.03,.03,.03),.5,.5);ST=stone();x,y=STX,STY
    w,d=.52,.44
    f=y-d/2
    # корпус с проёмом дверцы
    dz0,dz1,dw=.36,.62,.30
    rbox('s1',(x,y+.02,.16),(w,d,.32),IR,.012);rbox('s2',(x,y+.02,.72),(w,d,.16),IR,.012)
    for s in(-1,1): rbox('s3',(x+s*(w/2-(w-dw)/4),y+.02,.49),((w-dw)/2,d,.34),IR,.008)
    rbox('sb',(x,y+.2,.49),(w,.04,.4),DK,.004)
    # дверца-решётка
    for s in(-1,1): rbox('df',(x+s*(dw/2+.012),f-.012,.49),(.035,.03,.34),DK,.006)
    for z in(dz0-.03,dz1+.03): rbox('df',(x,f-.012,z),(dw+.09,.03,.035),DK,.006)
    for i in range(6): rbox('dg',(x-dw/2+.03+i*(dw-.06)/5,f-.006,.49),(.013,.013,.28),DK,.004)
    rbox('dh',(x+dw/2+.04,f-.05,.5),(.02,.03,.11),IR,.006)
    fl=obj('flame',[(x-dw/2,f+.07,dz0-.03),(x+dw/2,f+.07,dz0-.03),(x+dw/2,f+.07,dz1+.03),(x-dw/2,f+.07,dz1+.03)],[(0,1,2,3)],emis('flame',(0,1,0),1));fl.lightgroup='mask'
    fl.visible_diffuse=False;fl.visible_glossy=False;fl.visible_shadow=False;fl.visible_transmission=False
    # каменка
    rnd=random.Random(11);k=0
    for lv in range(4):
        n=[11,11,9,6][lv];R0=[.19,.19,.15,.09][lv]
        for i in range(n):
            a=i/n*6.283+lv*.7;rr=R0*(1 if i%3 else .45)
            rock('rk',(x+math.cos(a)*rr*1.15,y+math.sin(a)*rr,.85+lv*.075+rnd.uniform(-.01,.015)),rnd.uniform(.052,.078),ST,k);k+=1
    for z in(.83,.93,1.02):
        for yy in(y-.225,y+.225): rbox('cg',(x,yy,z),(w,.014,.014),IR,.004)
        for xx in(x-w/2,x+w/2): rbox('cg',(xx,y,z),(.014,.45,.014),IR,.004)
    for xx in(-1,1):
        for yy in(-1,1): rbox('cp',(x+xx*w/2,y+yy*.225,.92),(.022,.022,.24),IR,.004)
    for i in range(1,8): rbox('cv',(x-w/2+i*w/8,y-.225,.92),(.009,.009,.22),IR,.003)
    p=lathe('pipe',[(.062,.95),(.062,2.9)],metal('pipe',(.16,.15,.145),.38,.2),48);p.location=(x-.02,y+.16,0)
    for z in(1.5,2.2):
        q=lathe('pj',[(.062,z-.02),(.068,z-.015),(.068,z+.015),(.062,z+.02)],IR,48);q.location=(x-.02,y+.16,0)
def bucket(x,y,z,r=.13,h=.17):
    W=wood('bk',(.2,.09,.03),(.46,.25,.105),(.62,.38,.18),0,.5,wet=.5);HO=metal('hoop',(.42,.24,.10),.32,.1);rnd=random.Random(5);n=17
    for i in range(n):
        a=i/n*2*math.pi;t=.12
        o=rbox('stv',(x+math.cos(a)*r,y+math.sin(a)*r,z+h/2),(h,2*math.pi*r/n*.985,.016),W,.004);o.rotation_euler=Matrix.Rotation(a,3,'Z').to_4x4().to_euler();o.matrix_world=Matrix.Translation((x+math.cos(a)*r,y+math.sin(a)*r,z+h/2))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-math.pi/2+.10,4,'Y')
    for zz in(.035,.13):
        rr=r+.012+(zz-h/2)*.10;q=lathe('hp',[(rr,zz-.011),(rr+.004,zz-.011),(rr+.004,zz+.011),(rr,zz+.011)],HO,64);q.location=(x,y,z)
    N=NT('water');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.02,.03,.03,1);p.inputs['Roughness'].default_value=.02;tc=N.n('ShaderNodeTexCoord');N.l(N.bump(N.noise(tc.outputs['Object'],14,3),.25,.01),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_circle_add(vertices=48,radius=r,fill_type='NGON',location=(x,y,z+h*.78));bpy.context.object.data.materials.append(N.m)
def leafmat():
    N=NT('leaf');oi=N.n('ShaderNodeObjectInfo');at=N.n('ShaderNodeAttribute',attribute_name='rnd');tc=N.n('ShaderNodeTexCoord')
    c=N.ramp(at.outputs['Fac'],[(0,(.030,.075,.010)),(.5,(.060,.125,.018)),(1,(.13,.17,.035))])
    uv=N.n('ShaderNodeSeparateXYZ');N.l(tc.outputs['UV'],uv.inputs[0]);ax=N.math('ABSOLUTE',N.math('SUBTRACT',uv.outputs[0],.5))
    vein=N.math('PINGPONG',N.math('ADD',N.math('MULTIPLY',uv.outputs[1],7),N.math('MULTIPLY',ax,-6)),.5)
    vm=N.math('MAXIMUM',N.ramp(ax,[(0,1.),(.02,.8),(.035,0.)]),N.ramp(vein,[(0,.6),(.06,0.)]))
    c=N.mix(N.math('MULTIPLY',vm,.45),c,(.22,.26,.08));p=N.n('ShaderNodeBsdfPrincipled');N.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.38;p.inputs['Coat Weight'].default_value=.4;p.inputs['Coat Roughness'].default_value=.15
    N.l(N.bump(vm,.5,.002),p.inputs['Normal']);tr=N.n('ShaderNodeBsdfTranslucent');N.l(c,tr.inputs[0]);mx=N.n('ShaderNodeMixShader');mx.inputs[0].default_value=.3;N.l(p.outputs[0],mx.inputs[1]);N.l(tr.outputs[0],mx.inputs[2]);N.l(mx.outputs[0],N.out.inputs[0]);return N.m
def venik(M,seed=3,n=520):
    """берёзовый веник вдоль +Z: ручка внизу"""
    rnd=random.Random(seed);TW=wood('tw',(.05,.022,.01),(.13,.065,.03),(.30,.19,.10),2,.7);LF=leafmat();V=[];F=[];U=[];C=[]
    # прутья
    for i in range(34):
        a=rnd.uniform(0,6.28);r=.018*math.sqrt(rnd.random());sp=rnd.uniform(.05,.30);pts=[]
        for k in range(9):
            t=k/8;zz=-.20+t*rnd.uniform(.60,.64);q=max(0,(t-.32)/.68);pts.append(Vector((math.cos(a)*(r+sp*.62*q**1.3),math.sin(a)*(r+sp*.30*q**1.3),zz)))
        cu=bpy.data.curves.new('tw','CURVE');cu.dimensions='3D';cu.bevel_depth=.0028*(1.15-.2*rnd.random());s=cu.splines.new('POLY');s.points.add(len(pts)-1)
        for j,p in enumerate(pts): s.points[j].co=(*p,1);s.points[j].radius=1.25-.95*j/8
        cu.materials.append(TW);o=bpy.data.objects.new('tw',cu);S.collection.objects.link(o);o.matrix_world=M
    q=lathe('tie',[(.024,-.075),(.027,-.07),(.028,-.055),(.026,-.045),(.028,-.035),(.026,-.022),(.022,-.02)],linen((.55,.46,.30)),32);q.matrix_world=M
    prof=[(0,0),(.36,.10),(.50,.26),(.46,.44),(.32,.66),(.14,.86),(0,1)]
    for i in range(n):
        t=rnd.random()**.75;a=rnd.uniform(0,6.28);q=t;rr=math.sqrt(rnd.random())*(.045+.155*math.sin(min(1,q*1.12)*2.3)**.9)
        c=Vector((math.cos(a)*rr*1.25,math.sin(a)*rr*.62,.02+.42*t));L=rnd.uniform(.045,.072)
        d=(Vector((math.cos(a)*.9*rnd.uniform(.2,1.2),math.sin(a)*.6,rnd.uniform(.25,1.1)))+Vector([rnd.gauss(0,.35) for _ in range(3)])).normalized()
        n_=d.cross(Vector([rnd.gauss(0,1) for _ in range(3)])).normalized();s_=d.cross(n_);b=len(V);cv=rnd.uniform(-.25,.35);fold=rnd.uniform(.05,.35);rn=rnd.random()
        for(w,h) in prof:
            for sx in(-1,0,1):
                V.append(c+d*h*L+s_*(sx*w*L*.86)+n_*((h*h)*cv*L+abs(sx)*w*L*fold));U.append((.5+sx*w,h));C.append(rn)
        for k in range(len(prof)-1):
            for m in range(2): F.append((b+k*3+m,b+k*3+m+1,b+k*3+m+4,b+k*3+m+3))
    o=obj('leaves',V,F,LF,True,U);at=o.data.attributes.new('rnd','FLOAT','POINT');at.data.foreach_set('value',C);o.matrix_world=M;sd=o.modifiers.new('s','SUBSURF');sd.levels=1;sd.render_levels=1
def lampset():
    cx,cy,cz=-.20,1.38,2.20
    # светильник в деревянном абажуре на стене
    W=wood('cage',(.2,.09,.03),(.48,.27,.12),(.62,.40,.2),0,.5)
    for i in range(7):
        a=math.pi+math.pi*i/6;rbox('ca',(cx+math.cos(a)*.115,cy+.08+math.sin(a)*.115,cz),(.21,.021,.010),W,.003).rotation_euler=(0,math.pi/2,0)
    for z in(cz-.11,cz+.11): rbox('ct',(cx,cy+.03,z),(.25,.13,.014),W,.004)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.042,location=(cx,cy+.05,cz));b=bpy.context.object;b.scale=(1,1,1.25);b.data.materials.append(emis('bulb',(1,.66,.34),50));b.lightgroup='lamp'
    for p in b.data.polygons:p.use_smooth=True
def lights():
    lampset()
    # общий тёплый свет позади камеры (лампа над входом)
    light('AREA','key',(.95,-1.55,2.45),(.05,0,.95),34,(1,.70,.42),'lamp',.42)
    light('AREA','fil',(-1.0,-1.9,1.5),(.1,0,1.0),4.5,(1,.66,.40),'lamp',.8)
    cx,cz,w,h=WIN
    light('AREA','win',(cx,WY-.012,cz),(cx-.32,0,.95),26,(1,1,1),'win',w,h)
    # огонь
    light('AREA','fire',(STX,STY-.27,.49),(STX+.35,-.7,.45),20,(1,.36,.08),'fire',.28,.24)
    light('POINT','coal',(STX,STY,.83),None,5,(1,.30,.05),'fire',.06)
    light('POINT','coal2',(STX+.05,STY-.05,1.22),None,1.6,(1,.34,.08),'fire',.12)
def camera(rx,ry,pct):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o
    o.location=(0,-2.05,1.50);o.rotation_euler=(Vector((-.0,.4,1.10))-o.location).to_track_quat('-Z','Y').to_euler()
    c.sensor_fit='VERTICAL';c.sensor_height=36;c.angle_y=math.radians(45.5);S.render.resolution_x=rx;S.render.resolution_y=ry;S.render.resolution_percentage=pct
    c.dof.use_dof=True;c.dof.focus_distance=2.1;c.dof.aperture_fstop=5.6;return o
def setup(spp,path,region=None):
    S.render.engine='CYCLES';C=S.cycles;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.02;C.use_denoising=False;C.max_bounces=7;C.diffuse_bounces=4;C.glossy_bounces=3;C.transmission_bounces=4;C.caustics_reflective=False;C.caustics_refractive=False;C.sample_clamp_indirect=3;C.device='CPU'
    w=bpy.data.worlds.new('w');S.world=w;
    try:w.use_nodes=True
    except Exception:pass
    w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    vl=S.view_layers[0]
    for g in('lamp','win','fire','mask'):
        vl.lightgroups.add(name=g)
    vl.use_pass_normal=True;vl.cycles.denoising_store_passes=True;vl.use_pass_z=True;vl.use_pass_object_index=True;vl.use_pass_diffuse_color=True
    im=S.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';S.render.filepath=path;S.render.film_transparent=False
    if region:
        S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=region
    S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_persistent_data=True
