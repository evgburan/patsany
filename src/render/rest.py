"""«Теперь отдыхаем»: общий план за столом.  python3 rest.py test [pct spp] | all"""
import sys,math,random,os,time,json;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,stage as st,face,human,guest,rooms
from mathutils import Vector,Matrix
from rooms import simple,tube,decal,glow,tile
G='/home/claude/game/';pi=math.pi;U=face.U_;off=st.off
E=lambda n,v:face.ex(n,v)
face.EXPR['bliss']=E('eye-*-closure',1.)+E('mouth-corner-puller',1.55)+E('mouth-open',.16)+E('eyebrows-*-inner-up',.8)+E('eyebrows-*-up',.35)+E('mouth-upward-retraction',.5)+E('mouth-retraction',.3)
face.EXPR['open']=E('mouth-corner-puller',1.0)+E('mouth-open',.18)+E('eye-*-slit',.30)+E('mouth-upward-retraction',.35)
face.EXPR['ha']=E('mouth-corner-puller',1.1)+E('mouth-open',.62)+E('eye-*-slit',.85)+E('eyebrows-*-up',.6)
TZ=.80
# кто где: x, y, посадка, наклоны
P_=dict(danila=(-.41,.04,.49),buran=(0,.06,.50),kim=(.41,.04,.53),kirill=(-.43,.58,.96),pasha=(0,.62,.98),tim=(.43,.58,.97))
def glass(M,z=0,tea=1.):
    """стакан в подстаканнике, чай как дёготь"""
    N=sc.NT('gls');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.95,.97,.96,1);p.inputs['Roughness'].default_value=.03;p.inputs['Transmission Weight'].default_value=1.;p.inputs['IOR'].default_value=1.2;N.l(p.outputs[0],N.out.inputs[0])
    T=sc.NT('tea');p=T.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.20,.035,.005,1);p.inputs['Roughness'].default_value=.05;p.inputs['Coat Weight'].default_value=.6;p.inputs['Emission Color'].default_value=(.35,.05,.005,1);p.inputs['Emission Strength'].default_value=.12;T.l(p.outputs[0],T.out.inputs[0])
    AG=sc.metal('podst',(.72,.66,.54),.26,.12);a=[]
    a.append(sc.lathe('tea',[(0,.006),(.031,.006),(.0345,.088),(0,.088)],T.m,40));a.append(sc.lathe('gls',[(.0325,.0),(.0365,.118),(.0385,.118)],N.m,40))
    a.append(sc.lathe('pod',[(0,-.006),(.043,-.006),(.043,.002),(.0355,.008),(.0365,.030),(.0385,.034),(.0375,.040),(.0395,.066),(.0405,.070),(.0385,.071)],AG,48))
    cu=tube([(.038+.030*math.sin(pi*t/12),0,.012+.054*t/12) for t in range(13)],.0042,AG);a.append(cu)
    for o in a:o.matrix_world=M
def hug(s,dx=.30,z=.035,y=.05):
    sg=-1 if s=='L' else 1;return (off('C',sg*dx,y,z),(.55,-.75,.15),0,.18)
def pose(k):
    """все в обнимку: средний держит крайних, крайние держат среднего, задние кладут руку на плечо передним"""
    sp=face.sitpose;cup=lambda s:(off('C',(-1 if s=='L' else 1)*.20,.31,-.06),(.85,-.2,-.6),0,.80)
    h2=lambda s,dx,z=.045,y=.075:(off('C',(-1 if s=='L' else 1)*dx,y,z),(.35,-.9,.10),0,.22)
    dn=lambda s,dx=.10:(off('C',(-1 if s=='L' else 1)*dx,.40,-.26),(.9,-.1,-.4),20,.25)
    if k=='danila':return sp(lean=0,tilt=-6),{'R':cup('R'),'L':h2('L',.33)}
    if k=='kim':return sp(lean=0,tilt=6),{'L':cup('L'),'R':h2('R',.33)}
    if k=='buran':return sp(lean=0,tilt=0),{'L':h2('L',.42),'R':h2('R',.42)}
    if k=='pasha':return sp(lean=0,tilt=0),{'L':h2('L',.42),'R':h2('R',.42)}
    if k=='kirill':return sp(lean=2,tilt=-6),{'L':h2('L',.34),'R':dn('R',.12)}
    if k=='tim':return sp(lean=2,tilt=6),{'R':h2('R',.34),'L':dn('L',.12)}
CUP=dict(danila='R',kim='L')
def man(k,expr,lod=1.):
    x0,y0,seat=P_[k];p,h=pose(k);c=face.CH[k];x,TW,b=face.build(k,expr,face.reach(k,p,h),(x0,y0),seat,(0,0),lod,0);x['ob'].name='body_'+k;face.wear(x,k)
    if c.get('robot'):
        n=set(sc.S.objects);guest.robot(x['ob'],x['P'],x['RV'],x['used'],x['jp'])
        for o in set(sc.S.objects)-n:
            if o.data.materials and o.data.materials[0].name.startswith('led'):o.location.y+=.128
    if k in CUP:
        s=CUP[k];jp=x['jp'];W=Vector(jp['wrist.'+s]);F=Vector(jp['finger3-1.'+s]);q=F+(F-W).normalized()*.022+Vector((0,.012,-.045));glass(Matrix.Translation(q)@Matrix.Rotation(-pi/2 if s=='L' else pi/2,4,'Z'))
    sk=face.skel(c,None);h_=(sk['head'][1].z-sk['upperleg01.L'][1].z)/((c['hs']-1)*.35+1);f=(c['H']/176.)*.655/h_
    Q=Matrix.Translation((x0,y0,seat))@Matrix.Scale(f,4)@Matrix.Translation((-x0,-y0,-seat));TW=Q@TW;x['TW']=TW;face.finish(x,TW,b);return x,TW
def table():
    W=sc.wood('tbl',(.16,.07,.028),(.38,.20,.095),(.55,.34,.18),0,.38,wet=.35,crack=.35)
    for i in range(5):sc.rbox('tp',(0,-.36-i*.135,TZ-.02),(2.0,.130,.04),W,.006)
    sc.rbox('tf',(0,-.96,TZ-.09),(1.9,.03,.10),W);rn=random.Random(4)
    for s in(-1,1):sc.rbox('tl',(s*.88,-.90,.38),(.09,.09,.76),W)
    z=TZ;BR=sc.metal('sam',(.86,.52,.16),.16,.04);BK=simple('bk_',(.02,.02,.02),.4)
    # самовар
    X,Y=.53,-.66;sam=[(0,.0),(.085,.0),(.088,.018),(.055,.03),(.045,.06),(.07,.085),(.105,.12),(.128,.18),(.133,.25),(.128,.31),(.135,.318),(.135,.330),(.108,.345),(.070,.365),(.050,.38),(.050,.40),(.062,.41),(.062,.418),(.03,.422),(0,.422)]
    q=sc.lathe('sam',sam,BR,72);q.location=(X,Y,z);q.scale=(.72,.72,.72)
    k=.72
    for s in(-1,1):tube([(X+s*k*(.125+.055*math.sin(pi*t/10)),Y,z+k*(.31-.10*t/10)) for t in range(11)],.008,BR);tube([(X+s*k*.176,Y,z+k*(.285)),(X+s*k*.176,Y,z+k*.235)],.013,BK)
    tube([(X,Y-.08,z+.08),(X,Y-.14,z+.08),(X,Y-.15,z+.062)],.010,BR);tube([(X,Y-.12,z+.08),(X,Y-.12,z+.115)],.004,BR);tube([(X-.018,Y-.12,z+.117),(X+.018,Y-.12,z+.117)],.006,BR)
    CH=simple('china',(.80,.78,.74),.15,coat=.7);RD=simple('chred',(.52,.03,.03),.2)
    t=sc.lathe('zav',[(0,0),(.04,0),(.062,.03),(.066,.055),(.05,.085),(.028,.095),(.030,.098),(.012,.106),(.010,.115),(.013,.122),(0,.128)],CH,48);t.location=(X,Y,z+k*.42);t=sc.lathe('zavr',[(.0665,.046),(.0675,.055),(.064,.064)],RD,48);t.location=(X,Y,z+k*.42)
    tube([(X+.06,Y-.01,z+k*.42+.04),(X+.09,Y-.015,z+k*.42+.06),(X+.10,Y-.02,z+k*.42+.085)],.008,CH)
    # стаканы на столе
    for x,y,r in((-.20,-.50,2.4),(.20,-.50,.6),(-.24,-.86,2.0),(.27,-.80,1.0)):glass(Matrix.Translation((x,y,z+.006))@Matrix.Rotation(r,4,'Z'))
    # сушки
    SU=simple('sush',(.60,.33,.11),.35,coat=.5,bumpk=.15,scale=20)
    b=sc.lathe('bowl',[(0,.004),(.05,.004),(.10,.045),(.105,.048),(.103,.043),(.053,-.0),(0,.0)],CH,48);b.location=(-.42,-.62,z+.002);b=sc.lathe('bowlr',[(.099,.041),(.1065,.047),(.106,.050)],RD,48);b.location=(-.42,-.62,z+.002)
    for i in range(26):
        a=rn.uniform(0,6.28);r=.066*rn.random()**.5;bpy.ops.mesh.primitive_torus_add(major_radius=.021,minor_radius=.0085,major_segments=32,minor_segments=14,location=(-.42+r*math.cos(a),-.62+r*math.sin(a),z+.030+.045*(1-r/.075)*rn.random()+.014),rotation=(rn.uniform(-.8,.8),rn.uniform(-.8,.8),0));o=bpy.context.object;o.data.materials.append(SU)
        for f in o.data.polygons:f.use_smooth=True
    for x,y in((-.25,-.72),(-.30,-.77)):
        bpy.ops.mesh.primitive_torus_add(major_radius=.021,minor_radius=.0085,major_segments=32,minor_segments=14,location=(x,y,z+.009));o=bpy.context.object;o.data.materials.append(SU);[setattr(f,'use_smooth',True) for f in o.data.polygons]
    # лимон и варенье
    pl=sc.lathe('plt',[(0,.004),(.06,.004),(.088,.014),(.09,.012),(.06,-.0),(0,.0)],CH,48);pl.location=(.08,-.66,z+.002);LE=simple('lem',(.85,.62,.04),.3,coat=.5,sss=.4);LI=simple('lemi',(.90,.78,.32),.25,coat=.6,sss=.5)
    for i in range(6):
        a=i/6*6.28;M=Matrix.Translation((.08+.035*math.cos(a),-.66+.035*math.sin(a),z+.014+.003*i))@Matrix.Rotation(.22,4,Vector((math.sin(a),-math.cos(a),0)))
        for r0,m,h in((.027,LE,.005),(.0235,LI,.0056)):o=sc.lathe('l_',[(0,-h/2),(r0,-h/2),(r0,h/2),(0,h/2)],m,32);o.matrix_world=M
    J=simple('jam',(.42,.012,.02),.08,coat=1.);q=sc.lathe('jar',[(0,.006),(.040,.006),(.044,.02),(.044,.075),(0,.075)],J,40);q.location=(-.08,-.60,z);N=simple('jl',(.70,.60,.40),.8);q=sc.lathe('jl',[(.0445,.025),(.0452,.026),(.0452,.056),(.0445,.057)],N,40);q.location=(-.08,-.60,z)
def room():
    A=sc.wood('pl',(.16,.072,.030),(.37,.20,.098),(.52,.33,.18),0,.6,crack=.4);LG=sc.wood('lg',(.15,.068,.028),(.36,.195,.092),(.52,.325,.175),0,.6);BG=simple('gap',(.03,.018,.01),1.)
    Y=1.35;sc.WY=Y;cx,cz,w,h=.62,2.12,.52,.52
    sc.obj('W',[(-2.6,Y+.06,0),(2.6,Y+.06,0),(2.6,Y+.06,3.4),(-2.6,Y+.06,3.4)],[(0,1,2,3)],BG,False)
    for i in range(18):
        z=.05+i*.196
        if abs(z-cz)<h/2+.02:sc.log('lg',((-2.6+cx-w/2)/2,Y+.06,z),.105,cx-w/2+2.6,LG,seed=i);sc.log('lg',((2.6+cx+w/2)/2,Y+.06,z),.105,2.6-cx-w/2,LG,seed=i+40)
        else:sc.log('lg',(0,Y+.06,z),.105,5.2,LG,seed=i)
    # окно с закатом
    from PIL import Image,ImageDraw
    H=400;im=Image.new('RGB',(400,H));d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H;c=[int(a+(b-a)*min(1,t*1.5)) for a,b in zip((58,92,150),(255,170,84))];d.line((0,y,400,y),fill=tuple(c))
    d.polygon([(0,262),(70,236),(150,250),(240,222),(330,246),(400,230),(400,400),(0,400)],fill=(58,62,86));d.rectangle((0,300,400,400),fill=(150,120,110))
    rn=random.Random(3)
    for x in(30,70,345,378):
        hh=rn.randint(110,170);d.polygon([(x,340-hh),(x-26,340),(x+26,340)],fill=(26,34,38))
    d.rectangle((150,262,250,330),fill=(120,26,22));d.polygon([(140,266),(200,226),(260,266)],fill=(46,30,30));d.rectangle((170,284,192,308),fill=(255,214,120));d.rectangle((212,284,234,308),fill=(255,214,120))
    im.save(G+'tex/sunset.png');N=sc.NT('sun');tc=N.n('ShaderNodeTexCoord');I=N.n('ShaderNodeTexImage');I.image=bpy.data.images.load(G+'tex/sunset.png');N.l(tc.outputs['UV'],I.inputs[0]);e=N.n('ShaderNodeEmission');e.inputs[1].default_value=1.3;N.l(I.outputs[0],e.inputs[0]);N.l(e.outputs[0],N.out.inputs[0])
    sc.obj('pane',[(cx-w/2,Y+.03,cz-h/2),(cx+w/2,Y+.03,cz-h/2),(cx+w/2,Y+.03,cz+h/2),(cx-w/2,Y+.03,cz+h/2)],[(0,1,2,3)],N.m,False,[(0,0),(1,0),(1,1),(0,1)])
    F=sc.wood('fr',(.26,.145,.068),(.50,.325,.18),(.66,.48,.30),0,.5,crack=.3)
    for s in(-1,1):sc.rbox('w',(cx+s*(w/2+.035),Y-.06,cz),(.07,.10,h+.16),F);sc.rbox('w',(cx,Y-.06,cz+s*(h/2+.035)),(w+.20,.10,.07),F)
    sc.rbox('w',(cx,Y-.03,cz),(.026,.03,h),F,.003);sc.rbox('w',(cx,Y-.03,cz),(w,.03,.026),F,.003)
    # вешалка: полотенца, веник, шапка
    sc.rbox('hk',(-.72,Y-.06,2.50),(.95,.03,.08),F);IR=simple('ir',(.03,.03,.03),.4,.8)
    for i,(x,col) in enumerate(((-1.04,(.72,.70,.64)),(-.72,None),(-.42,(.12,.22,.36)))):
        tube([(x,Y-.08,2.50),(x,Y-.13,2.485),(x,Y-.135,2.51)],.006,IR)
        if col is None:sc.venik(Matrix.Translation((x,Y-.15,2.38))@Matrix.Rotation(pi+.06,4,'Y')@Matrix.Scale(.95,4),5,420);continue
        V=[];FF=[];nx,nz=36,30
        for j in range(nz+1):
            for k in range(nx+1):
                a=k/nx-.5;b=j/nz;wd=.05+.20*min(1,b*2.2)**.6;V.append((x+a*wd,Y-.12-.022*math.sin(a*22+b)*(.3+.7*b),2.49-.62*b))
        FF=[(j*(nx+1)+k,j*(nx+1)+k+1,(j+1)*(nx+1)+k+1,(j+1)*(nx+1)+k) for j in range(nz) for k in range(nx)];o=sc.obj('tw',V,FF,simple('tw%d'%i,col,.98,bumpk=.7,scale=40));q=o.modifiers.new('so','SOLIDIFY');q.thickness=.008
    # лавка за спинами и абажур
    sc.rbox('bn',(0,.62,.88),(2.3,.4,.05),F);sc.rbox('bn',(0,.05,.44),(2.2,.42,.05),F);sc.rbox('fl',(0,-.5,-.02),(6,6,.04),sc.wood('fl',(.13,.055,.02),(.30,.16,.07),(.44,.26,.12),0,.5,wet=.5))
    AB=sc.NT('abaj');p=AB.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.72,.16,.03,1);p.inputs['Roughness'].default_value=.9;t=AB.n('ShaderNodeBsdfTranslucent');t.inputs[0].default_value=(1,.30,.05,1);m=AB.n('ShaderNodeMixShader');m.inputs[0].default_value=.22;AB.l(p.outputs[0],m.inputs[1]);AB.l(t.outputs[0],m.inputs[2]);AB.l(m.outputs[0],AB.out.inputs[0])
    LX,LY,LZ=-.02,-.18,2.40
    q=sc.lathe('ab',[(.30,-.13),(.285,-.05),(.22,.05),(.12,.11),(.06,.13)],AB.m,72,lambda P,a,t:(P[0]*(1+.02*math.cos(a*12)),P[1]*(1+.02*math.cos(a*12)),P[2]));q.location=(LX,LY,LZ);FR=simple('fring',(.75,.42,.10),.9)
    for i in range(90):
        a=i/90*2*pi;r=.30*(1+.02*math.cos(a*12));tube([(LX+r*math.cos(a),LY+r*math.sin(a),LZ-.13),(LX+r*1.01*math.cos(a),LY+r*1.01*math.sin(a),LZ-.18)],.0032,FR)
    tube([(LX,LY,LZ+.13),(LX,LY,3.4)],.006,IR);bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.05,location=(LX,LY,LZ-.03));bpy.context.object.data.materials.append(sc.emis('bulb',(1,.72,.40),10))
def lights():
    L=lambda *a,**k:sc.light(*a,**k)
    L('POINT','lm',(-.02,-.18,2.20),None,11,(1,.70,.42),'lamp',.10);L('AREA','key',(-1.25,-2.4,2.5),(0,0,1.35),66,(1,.74,.50),'lamp',1.0);L('AREA','fil',(1.8,-2.2,1.5),(0,.1,1.3),14,(1,.66,.45),'lamp',1.2)
    L('AREA','win',(.62,1.22,2.12),(-.2,-.6,1.3),30,(1,.60,.34),'win',.5,.5);L('AREA','rim',(-1.9,.9,2.6),(0,.3,1.6),30,(1,.62,.36),'lamp',.6)
def cam(pct):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.S.collection.objects.link(o);sc.S.camera=o;o.location=(0,-3.25,1.72);o.rotation_euler=(Vector((0,.15,1.46))-o.location).to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.angle_y=math.radians(45.5);R=sc.S.render;R.resolution_x=1080;R.resolution_y=1620;R.resolution_percentage=pct;c.dof.use_dof=True;c.dof.focus_distance=3.3;c.dof.aperture_fstop=4.
_sk=sc.skin
sc.skin=lambda t,r,s,sweat=.6,moles=1.:_sk(tuple(a*.80+b*.20 for a,b in zip(t,r)),r,s,1.6,moles)
def begin(pct,spp):
    sc.reset();sc.S=bpy.context.scene;sc.setup(spp,'/tmp/x.exr');room();table();lights();cam(pct);sc.S.view_settings.look='None';st.png('/tmp/rest.png',.30);sc.S.view_settings.look='AgX - Medium High Contrast';C=sc.S.cycles;C.adaptive_threshold=.03;C.max_bounces=5;C.transmission_bounces=5;C.sample_clamp_indirect=2
def shoot(fn,reg=None,spp=None):
    R=sc.S.render;R.filepath=fn;t=time.time()
    if spp:sc.S.cycles.samples=spp
    R.use_border=bool(reg);R.use_crop_to_border=bool(reg)
    if reg:R.border_min_x,R.border_min_y,R.border_max_x,R.border_max_y=reg
    bpy.ops.render.render(write_still=True);print('REST',fn,round(time.time()-t),time.strftime('%H:%M:%S'),flush=True)
def heads(xs):
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update();r={}
    for k,(x,TW) in xs.items():c=wc(sc.S,sc.S.camera,TW@x['mid']);r[k]=[round(c.x,4),round(1-c.y,4)]
    return r
if __name__=='__main__':
    K=['kirill','pasha','tim','danila','buran','kim'];m=sys.argv[1]
    if m=='test':
        begin(int(sys.argv[2]),int(sys.argv[3]));xs={k:man(k,sys.argv[4] if len(sys.argv)>4 else 'bliss',.35) for k in K};print(heads(xs));shoot('/tmp/rest.png')
    else:
        os.makedirs(G+'rest6',exist_ok=True)
        for e in('bliss','open','ha'):
            f=G+f'rest6/{e}.png'
            if os.path.exists(f):continue
            begin(90,20 if e=='bliss' else 16);xs={k:man(k,e,.35) for k in K};json.dump(heads(xs),open(G+'rest6/heads.json','w'));shoot(f,None if e=='bliss' else (.0,.38,1,.86))
