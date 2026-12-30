"""Новая сцена: гость лицом к камере, двое на верхнем полке."""
import sys,time,math,json,random;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,face,guest,human
from mathutils import Vector,Matrix
G='/home/claude/game/'
SLOT={'A':(-.065,1.02),'B':(.445,1.03),'W':(.20,.86)}
DZ=.30
def room():
    """та же баня, но печь приподнята на кирпич, рамы нет, окно между мужиками"""
    sc.WIN=(.235,2.04,.34,.36);sc.STX,sc.STY=-.475,.86;sc.BX0=-.20
    st=sc.stove
    def stove():
        b=set(sc.S.objects);st()
        for o in set(sc.S.objects)-b:o.location.z+=DZ
        BR=sc.NT('brick');tc=BR.n('ShaderNodeTexCoord');bt=BR.n('ShaderNodeTexBrick');bt.inputs['Scale'].default_value=1;bt.inputs['Brick Width'].default_value=.22;bt.inputs['Row Height'].default_value=.07;bt.inputs['Mortar Size'].default_value=.006
        bt.inputs['Color1'].default_value=(.30,.095,.05,1);bt.inputs['Color2'].default_value=(.42,.15,.08,1);bt.inputs['Mortar'].default_value=(.30,.27,.23,1)
        mp=BR.n('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.pi/2,0,0);BR.l(tc.outputs['Object'],mp.inputs['Vector']);BR.l(mp.outputs[0],bt.inputs['Vector'])
        p=BR.n('ShaderNodeBsdfPrincipled');BR.l(bt.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.9;BR.l(BR.bump(bt.outputs[1],-.6,.006),p.inputs['Normal']);BR.l(p.outputs[0],BR.out.inputs[0])
        sc.rbox('br',(sc.STX,sc.STY+.02,.15),(.60,.50,.30),BR.m,.008)
    sc.stove=stove;sc.frame=lambda:None;sc.room();sc.stove=st
def lights():
    # перенос ламп под новую камеру
    def ls():
        b=set(sc.S.objects);ols()
        for o in set(sc.S.objects)-b:o.location.x-=.05;o.location.z-=.02
    ols=sc.lampset;sc.lampset=ls;sc.lights();sc.lampset=ols
    for o in sc.S.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith('fire'):o.location.z+=DZ
        if o.name.startswith('coal'):o.location.z+=DZ
        if o.name.startswith('key'):
            o.location=(.80,-1.62,2.35);o.rotation_euler=(Vector((0,-.1,1.25))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=27;o.data.color=(1,.80,.60)
        if o.name.startswith('win'):o.rotation_euler=(Vector((-.05,-.2,1.2))-o.location).to_track_quat('-Z','Y').to_euler()
    # тёплый свет на мужиков сзади
    sc.light('AREA','up',(-.55,-.30,2.55),(.2,1.0,1.65),13,(1,.78,.56),'lamp',.30)
CAM=(0,-1.56,1.70)
def camera(rx=1080,ry=1620,pct=100):
    o=sc.camera(rx,ry,pct);c=o.data;o.location=CAM;o.rotation_euler=(math.radians(90-14.5),0,0);c.angle_y=math.radians(50);c.dof.focus_distance=1.25;c.dof.aperture_fstop=5.0;return o
def corners():
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update();S=sc.S;q=lambda p:[round(v,5) for v in (lambda c:(c.x,1-c.y,c.z))(wc(S,S.camera,Vector(p)))]
    a,b,ww,hh=sc.WIN;x,y=sc.STX,sc.STY;f=y-.22;WY=sc.WY
    return dict(win=[q((a+i*ww/2,WY,b+j*hh/2)) for i,j in((-1,1),(1,1),(1,-1),(-1,-1))],door=[q((x+i*.15,f+.07,z+DZ)) for i,z in((-1,.65),(1,.65),(1,.33),(-1,.33))],
      stones=q((x,y-.1,1.05+DZ)),coal=q((x,y-.15,.93+DZ)),lamp=q((-.25,1.43,2.18)),fire=q((x,y-.3,.49+DZ)))
def L(a,b,t): return a+(b-a)*t
def wave(i,n,ph=0): return .5-.5*math.cos(2*math.pi*(i/n+ph))
def V(*a): return Vector(a)
def thigh(s,t=.62,up=.115,out=.0):
    sg=-1 if s=='L' else 1
    return lambda A:A['hip'+s].lerp(A['knee'+s],t)+V(sg*out,0,up)
def off(k,x,y,z): return lambda A:A[k]+V(x,y,z)
def hd(x,y,z): return lambda A:A['head']+A['HR']@(V(x,y,z)*A['HS'])
def mx(a,b,t): return lambda A:a(A).lerp(b(A),t)
DOWN=(.8,-.35,-.55)
def rest(s,curl=.25,t=.62): return (thigh(s,t),DOWN,0,curl)
def act(key,i,n):
    """поза, выражение, взгляд для кадра i из n (цикл)"""
    u=i/(n-1);w=u;sp=face.sitpose  # кадры идут туда-обратно
    def mixe(a,b,t): return [(k,v*(1-t)) for k,v in face.EXPR[a]]+[(k,v*t) for k,v in face.EXPR[b]]
    if key=='buran': # пьёт чай
        return face.reach(key,sp(lean=L(6,1,u),nod=L(-2,10,u),turn=6),{'L':rest('L'),'R':(mx(off('C',.10,.30,-.12),hd(.035,.185,-.045),u),(.85,-.1,-.5),-10,.72)}),mixe('n','shut',max(0,u-.55)*1.4),(-4,L(-6,4,u))
    if key=='pasha': # хвастает рукой
        return face.reach(key,sp(lean=2,tilt=L(-2,-6,u),nod=L(-6,2,u),turn=L(12,5,u)),{'L':(mx(off('C',-.17,.36,-.05),off('C',-.215,.28,.15),u),(.8,-.1,-.6),L(-40,30,w),L(.15,1,u)),'R':rest('R')}),mixe('n','laugh',.2+u*.6),(L(12,4,u),L(-8,0,u))
    if key=='kirill': # бьёт себя веником по плечу
        return face.reach(key,sp(lean=L(8,3,u),tilt=L(6,-2,u),turn=L(9,2,u)),{'L':rest('L'),'R':(mx(off('C',.215,.24,.06),off('C',.30,.30,.10),u),(.85,-.1,-.5),L(20,-10,u),.95)}),mixe('shut','n',u),(3,0)
    if key=='kim': # рассказывает
        k=[0,.8,.25,1,.15,.9,.3,.75][i%8]
        return face.reach(key,sp(lean=L(4,8,w),tilt=L(4,-4,u),turn=L(6,20,w)),{'L':(mx(off('C',-.24,.36,-.16),off('C',-.34,.33,.05),u),(.8,-.2,-.6),L(60,100,w),.18),'R':(mx(off('C',.16,.36,-.20),off('C',.22,.38,-.08),w),(.8,-.2,-.6),70,.2)}),mixe('n','talk',k),(L(4,12,w),0)
    if key=='danila': # ржёт и хлопает по колену
        v=u;return face.reach(key,sp(lean=L(2,13,u),nod=L(8,-4,u),tilt=L(-4,5,w),turn=8),{'L':rest('L'),'R':(mx(off('C',.17,.33,-.26),off('C',.24,.36,.02),v),(.85,-.2,-.6),-5,.72)}),mixe('n','laugh',.55+.45*w),(6,0)
    if key=='tim': # рука к сердцу, лёгкий поклон: рахмат!
        return face.reach(key,sp(lean=L(1,8,u),nod=L(2,13,u),tilt=L(-3,4,u),turn=L(-10,8,w)),{'L':(mx(off('C',-.17,.30,-.24),off('C',-.045,.215,-.115),u),(.8,-.25,-.6),L(20,0,u),.12),'R':rest('R')}),mixe('n','wow',(1-u)*.4),(L(-10,6,w),L(4,0,u))
    if key=='ivan': # полотенце наготове: щас будет прикол
        return face.reach(key,sp(lean=L(3,-1,u),nod=L(4,-3,u),tilt=L(-4,5,u),turn=L(-6,6,w)),{'L':(off('C',-.20,.30,-.14),(.9,-.2,-.6),10,.95),'R':(mx(off('C',.275,.23,-.06),off('C',.250,.20,.115),u),(.55,-.05,-1.),60,1.)}),mixe('n','laugh',.35+.5*u),(L(-8,6,w),L(4,0,u))
    if key=='ivanp': # МОСКОВСКИЙ ПРИКОЛ: вертолёт полотенцем под потолком
        f=2*math.pi*i/n;return face.reach(key,sp(lean=-2+3*math.sin(f),nod=-6,tilt=5*math.cos(f),turn=8*math.sin(f)),{'R':(off('C',.25+.08*math.cos(f),.10+.08*math.sin(f),.47),(1.,.3,-.2),0,.95),'L':(off('C',-.33,.16,-.22),(1,-.2,-.2),30,.9)}),mixe('n','laugh',1.),(0,-6)
def prop(key,x):
    """предмет в правой руке (модельные координаты до переноса)"""
    M=x['M'];jp=x['jp']
    def hand(s):
        W=Vector(jp['wrist.'+s]);F=Vector(jp['finger3-1.'+s]);T=Vector(jp['finger1-2.'+s]);I=Vector(jp['finger2-1.'+s]);K=Vector(jp['finger5-1.'+s]);return W,F,T,I,K
    if key=='buran':
        W,F,T,I,K=hand('R');c=F+(F-W).normalized()*.03;N=sc.NT('mug');tc=N.n('ShaderNodeTexCoord');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.05,.035,1);p.inputs['Roughness'].default_value=.18;p.inputs['Coat Weight'].default_value=.6;N.l(p.outputs[0],N.out.inputs[0])
        TE=sc.NT('tea');q=TE.n('ShaderNodeBsdfPrincipled');q.inputs['Base Color'].default_value=(.12,.03,.006,1);q.inputs['Roughness'].default_value=.05;TE.l(q.outputs[0],TE.out.inputs[0])
        hd=Vector(x['mid']);d=(hd-c);up=(Vector((0,0,1))+Vector((0,-1,0))*max(0,.55-d.length*2.2)).normalized();ax=up.to_track_quat('Z','Y').to_matrix().to_4x4();c=c+Vector((0,.012,.0))
        o=sc.lathe('mug',[(0,-.045),(.036,-.045),(.040,-.040),(.042,.045),(.0385,.046),(.037,-.036),(0,-.038)],N.m,48);o.matrix_world=Matrix.Translation(c)@ax
        t=sc.lathe('tea',[(0,.028),(.038,.028)],TE.m,48);t.matrix_world=Matrix.Translation(c)@ax
        cu=bpy.data.curves.new('ear','CURVE');cu.dimensions='3D';cu.bevel_depth=.0055;s=cu.splines.new('POLY');s.points.add(14)
        for k in range(15):
            a=-math.pi/2+math.pi*k/14;s.points[k].co=(.040+.026*math.cos(a),0,.026*math.sin(a),1)
        cu.materials.append(N.m);e=bpy.data.objects.new('ear',cu);sc.S.collection.objects.link(e);e.matrix_world=Matrix.Translation(c)@ax
    if key in('ivan','ivanp'):
        T_=sc.NT('towel');uv=T_.n('ShaderNodeUVMap');u_=T_.n('ShaderNodeSeparateXYZ');T_.l(uv.outputs[0],u_.inputs[0]);p=T_.n('ShaderNodeBsdfPrincipled');b1=T_.math('MULTIPLY',T_.math('GREATER_THAN',u_.outputs[0],.80),T_.math('LESS_THAN',u_.outputs[0],.86));b2=T_.math('MULTIPLY',T_.math('GREATER_THAN',u_.outputs[0],.89),T_.math('LESS_THAN',u_.outputs[0],.95))
        T_.l(T_.mix(T_.math('ADD',b1,b2),(.86,.84,.79),(.62,.045,.035)),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95;p.inputs['Sheen Weight'].default_value=.4;p.inputs['Subsurface Weight'].default_value=.3;p.inputs['Subsurface Radius'].default_value=(.02,.02,.02);T_.l(T_.bump(T_.noise(uv.outputs[0],260,3,.6),.4,.002),p.inputs['Normal']);T_.l(p.outputs[0],T_.out.inputs[0])
        W,F,T,I,K=hand('L' if key=='ivan' else 'R');c=F+(F-W).normalized()*.02;V_=[];F_=[];UV=[];nu,nv=48,12
        for a in range(nu+1):
            t=a/nu
            for b in range(nv+1):
                q=b/nv-.5;wd=.05+.15*min(1,t*3.5)
                if key=='ivan':V_.append((c.x+q*wd+.02*math.sin(t*5),c.y+.018*math.sin(q*16+t*3)*min(1,t*4)+.03,c.z+.05-.44*t))
                else:
                    ph=2*math.pi*PH_[1]/8-t*1.25-.10;rad=.76*t+.02;z=c.z+.03+.085*math.sin(t*6.2+2*math.pi*PH_[1]/8*1)*t+.02*math.sin(t*17);tw=.75*math.sin(t*4.+1.)
                    V_.append((c.x+math.cos(ph)*(rad+q*wd*math.sin(tw)*.7),c.y+math.sin(ph)*(rad*.92+q*wd*math.sin(tw)*.7),z+q*wd*1.25*math.cos(tw)+.012*math.sin(q*18+t*9)))
                UV.append((t,b/nv))
        for a in range(nu):
            for b in range(nv):k=a*(nv+1)+b;F_.append((k,k+1,k+nv+2,k+nv+1))
        o=sc.obj('towel',V_,F_,T_.m,True,UV);q=o.modifiers.new('so','SOLIDIFY');q.thickness=.007;q=o.modifiers.new('s','SUBSURF');q.levels=1;q.render_levels=1
    if key=='danila': # тёмное с пенкой
        W,F,T,I,K=hand('R');c=F+(F-W).normalized()*.030+Vector((0,.010,.012));ax=(Vector((0,0,1))+Vector((.05,.10,0))).normalized().to_track_quat('Z','Y').to_matrix().to_4x4()
        def gm(col,r):
            N=sc.NT('pint');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=r;p.inputs['Coat Weight'].default_value=.8;p.inputs['Coat Roughness'].default_value=.03;N.l(p.outputs[0],N.out.inputs[0]);return N.m
        for nm,pr,m in(('stout',[(0,-.075),(.028,-.075),(.030,-.070),(.033,-.02),(.040,.030),(.0405,.043)],gm((.018,.006,.003),.12)),('cream',[(.0405,.043),(.0405,.066),(.037,.071),(0,.073)],gm((.80,.66,.45),.45))):
            o=sc.lathe(nm,pr,m,48);o.matrix_world=Matrix.Translation(c)@ax
    if key=='tim': # бандаж на колене: мотоциклы
        import numpy as np
        kn=np.array(jp['lowerleg01.R']);P=x['P'];d=np.linalg.norm(P-kn,axis=1);us=set(x['used'].tolist());fs=[f for f in human.base()['f'] if all(d[i]<.108 and i in us for i in f)];ix=sorted({i for f in fs for i in f});mp={i:j for j,i in enumerate(ix)}
        me=bpy.data.meshes.new('brace');me.from_pydata([tuple(P[i]) for i in ix],[],[[mp[i] for i in f] for f in fs]);me.update()
        nn=[v.normal.copy() for v in me.vertices]
        for v,q in zip(me.vertices,nn):v.co=v.co+q*.006
        N=sc.NT('neo');p=N.n('ShaderNodeBsdfPrincipled');ge=N.n('ShaderNodeNewGeometry');p.inputs['Base Color'].default_value=(.018,.019,.022,1);p.inputs['Roughness'].default_value=.75;p.inputs['Sheen Weight'].default_value=.3;N.l(p.outputs[0],N.out.inputs[0])
        o=bpy.data.objects.new('brace',me);sc.S.collection.objects.link(o);me.materials.append(N.m)
        for f in me.polygons:f.use_smooth=True
        q=o.modifiers.new('s','SUBSURF');q.levels=2;q.render_levels=2;q=o.modifiers.new('so','SOLIDIFY');q.thickness=.004;q.offset=1
        bv=__import__('mathutils.bvhtree',fromlist=['BVHTree']).BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);fr=(Vector((0,1,.18))).normalized();h=bv.ray_cast(Vector(kn)+fr*.3,-fr,.5)
        if h[0] is not None:
            bpy.ops.mesh.primitive_torus_add(location=h[0]+h[1]*.0125,major_radius=.027,minor_radius=.0045,major_segments=48,minor_segments=10);t=bpy.context.object;t.rotation_euler=h[1].to_track_quat('Z','Y').to_euler()
            R=sc.NT('ring');p=R.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.10,.03,1);p.inputs['Roughness'].default_value=.5;R.l(p.outputs[0],R.out.inputs[0]);t.data.materials.append(R.m)
    if key=='kirill':
        W,F,T,I,K=hand('R');gr=(F+(F-W).normalized()*.02);u=PH_[0];d=Vector((L(-.05,.42,u),L(-.62,.30,u),L(.62,.86,u))).normalized();MM=Matrix.Translation(gr+d*.075)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Scale(.68,4);b=set(sc.S.objects);sc.venik(MM,3,300)
def fist(p,s,k=1.):
    for f in range(2,6):
        for j,a in((1,52),(2,62),(3,40)):p[f'finger{f}-{j}.{s}']=[('CURL',a*k)]
def person(key,expr,pose,at,seat,look=(0,0),lod=1.,yaw=0,held=False,fz=1.,back=False,eye=None):
    x,TW,b=face.build(key,expr,pose,at,seat,look,lod,yaw);x['ob'].name='body_'+key;face.wear(x,key)
    if x['c'].get('robot'):
        n=set(sc.S.objects);guest.robot(x['ob'],x['P'],x['RV'],x['used'],x['jp'])
        for o in set(sc.S.objects)-n:
            if not back and o.data.materials and o.data.materials[0].name.startswith('led'):o.location.y+=.128
    if held:prop(key,x)
    x['TW']=TW
    if held:
        c_=face.CH[key]
        if '_h' not in c_:
            sk=face.skel(c_,None);c_['_h']=(sk['head'][1].z-sk['upperleg01.L'][1].z)/((c_['hs']-1)*.35+1)
        f=(c_['H']/176.)*.655/c_['_h'];Q=Matrix.Translation((at[0],at[1],seat))@Matrix.Scale(f,4)@Matrix.Translation((-at[0],-at[1],-seat));TW=Q@TW;x['TW']=TW;print('рост',key,round(f,3),flush=True)
    if eye is not None:
        m=TW@x['mid'];TW=Matrix.Translation(Vector(eye)-m)@TW;x['TW']=TW
    face.finish(x,TW,b);return x,TW
def proxies(which='AB'):
    for s in which:
        c=face.CH['tim'];b=set(sc.S.objects);ob,jp,M,P,RV,used=human.make('px'+s,.2,.3,.1,[],face.sitpose(),sc.linen((.5,.48,.44)));pel=np.array(jp['pelvis.L']);nr=(abs(P[:,0])<.2)&(P[:,1]<pel[1]+.1)&(P[:,1]>pel[1]-.2)&np.isin(np.arange(len(P)),used)
        ob.matrix_world=Matrix.Translation((*SLOT[s],.952-P[nr,2].min()-.02))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,-pel[1],0));ob.visible_camera=False
def begin(spp,out,pct=100,reg=None):
    sc.reset();sc.S=bpy.context.scene;sc.setup(spp,out,reg);room();lights();camera(pct=pct);sc.bucket(.50,-.22,.4525)
OUT=(1,-.25,.05)
def hip(s): return lambda A:A['hip'+s]+V((-1 if s=='L' else 1)*.115,-.005,.135)
TH=95
def front(key):
    key=key.replace('_c','')
    """у каждого своя поза лицом"""
    sp=face.sitpose;R_={'L':rest('L'),'R':rest('R')}
    if key=='kim': return sp(lean=3,nod=10,tilt=5,turn=4),{'L':rest('L'),'R':(hip('R'),OUT,20,.3)}
    if key=='kirill': return sp(lean=4,nod=11),{'L':(hip('L'),OUT,20,.3),'R':(hip('R'),OUT,20,.3)}
    if key=='danila': return sp(lean=0,nod=11,tilt=-4),{'L':rest('L'),'R':(off('C',.225,.30,-.10),(.9,-.2,-.6),TH,.97)}
    if key=='pasha': return sp(lean=0,nod=11,tilt=4),{'L':(off('C',-.27,.24,-.02),(.9,-.1,-.6),0,.9),'R':rest('R')}
    if key=='tim': return sp(lean=-2,nod=12,tilt=-5),{'L':(hip('L'),OUT,20,.3),'R':rest('R')}
    return sp(lean=0,nod=11),R_
def behind(key):
    """и своя поза спиной"""
    sp=face.sitpose;t={'buran':30,'kim':-34,'pasha':32,'danila':-30,'kirill':24,'tim':-36}[key];h={'L':rest('L',.25,.8),'R':rest('R',.25,.8)}
    if key=='kirill': h={'L':(hip('L'),OUT,20,.3),'R':(hip('R'),OUT,20,.3)}
    if key=='tim': h['L']=(hip('L'),OUT,20,.3)
    if key=='danila': h['L']=(off('C',-.36,.22,.02),(.9,-.2,-.5),TH,.97)
    if key=='pasha': h['L']=(off('C',-.34,.16,.14),(1,0,-.4),0,.95)
    return sp(lean=7,nod=6,turn=t),h
def main(key,expr='n',**k):
    p,h=front(key);expr=face.CH[key].get('base','n') if expr=='n' else expr;return person(key,expr,face.reach(key,p,h),(0,-.20),.4525,(0,10 if key=='tim' else 3),eye=(0,-.13,1.294),**k)
def rear(key,**k):
    p,h=behind(key);return person(key,'n',face.reach(key,p,h),(0,-.12),.4525,(0,0),yaw=math.pi,back=True,eye=(0,-.01,1.260),**k)
PH_=[0,0]
def extra(key,i,n,slot,**k):
    p,e,l=act(key,i,n);PH_[1]=i;yaw={'A':.10,'B':-.22,'W':-.05}[slot];return person(key,e,p,SLOT[slot],.952-(.28 if slot=='W' else 0),l,yaw=yaw,held=True,**k)
def wipe(keep):
    for o in list(sc.S.objects):
        if o not in keep: bpy.data.objects.remove(o,do_unlink=True)
    for col in(bpy.data.meshes,bpy.data.curves,bpy.data.hair_curves,bpy.data.materials):
        for d in list(col):
            if d.users==0: col.remove(d)
def png(out,exp=.4):
    S=sc.S;S.render.filepath=out;S.cycles.use_denoising=True;S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX';S.view_settings.exposure=exp
if __name__=='__main__' and sys.argv[1]=='test':
    k,a,b=sys.argv[2:5];pct,spp=int(sys.argv[5]),int(sys.argv[6]);i=int(sys.argv[7]) if len(sys.argv)>7 else 0
    begin(spp,'/tmp/st.png',pct);png('/tmp/st.png');main(k,lod=.5);extra(a,i,8,'A',lod=.35);extra(b,i,8,'B',lod=.35);bpy.ops.render.render(write_still=True)
if __name__=='__main__' and sys.argv[1]=='sheet':
    from PIL import Image
    begin(8,'/tmp/x.png',32,(.18,.42,1,1));keep=set(sc.S.objects);ims=[]
    for a,b in(('pasha','danila'),('kirill','tim')):
        for i in(0,2,4,6):
            png(f'/tmp/sh_{a}{i}.png');sc.S.render.use_crop_to_border=True;t=time.time();extra(a,i,8,'A',lod=.2,fz=.3);extra(b,i,8,'B',lod=.2,fz=.3);bpy.ops.render.render(write_still=True);ims.append(Image.open(f'/tmp/sh_{a}{i}.png').convert('RGB'));wipe(keep);print(a,i,time.time()-t,flush=True)
    w,h=ims[0].size;im=Image.new('RGB',(w*4,h*2))
    for q,x in enumerate(ims):im.paste(x,(q%4*w,q//4*h))
    im.save(G+'cmp.png')
if __name__=='__main__' and sys.argv[1]=='look':
    from PIL import Image
    a=sys.argv[2:];pct,spp=int(a[0]),int(a[1]);begin(spp,'/tmp/x.png',pct,(.0,0,1,.80));keep=set(sc.S.objects);ims=[]
    for q in a[2:]:
        k,e=q.split(':');png('/tmp/hd.png',.2);sc.S.render.use_crop_to_border=True;t=time.time();x,TW=rear(k,lod=.6) if e=='back' else main(k,e,lod=.6);b=time.time()-t;bpy.ops.render.render(write_still=True);print(q,round(b),round(time.time()-t),flush=True);ims.append(Image.open('/tmp/hd.png').convert('RGB'));wipe(keep)
    w,h=ims[0].size;m=min(len(ims),6);im=Image.new('RGB',(w*m,h*((len(ims)+m-1)//m)))
    for q,x in enumerate(ims):im.paste(x,(q%m*w,q//m*h))
    im.save(G+'cmp.png')
if __name__=='__main__' and sys.argv[1]=='heads':
    from PIL import Image
    a=sys.argv[2:];begin(int(a[1]),'/tmp/x.png',int(a[0]),(.29,.32,.71,.70));keep=set(sc.S.objects);ims=[]
    for k in a[2:]:
        png('/tmp/hd.png',.1);sc.S.render.use_crop_to_border=True;t=time.time();main(k,'n',lod=.8);bpy.ops.render.render(write_still=True);print(k,round(time.time()-t),flush=True);ims.append(Image.open('/tmp/hd.png').convert('RGB'));wipe(keep)
    w,h=ims[0].size;im=Image.new('RGB',(w*3,h*((len(ims)+2)//3)))
    for q,x in enumerate(ims):im.paste(x,(q%3*w,q//3*h))
    im.save(G+'cmp.png')
if __name__=='__main__' and sys.argv[1]=='toon':
    from PIL import Image
    a=sys.argv[2:];begin(int(a[1]),'/tmp/x.png',int(a[0]),(.20,.20,.80,.76));keep=set(sc.S.objects);ims=[]
    for q in a[2:]:
        k,e=q.split(':');png('/tmp/hd.png',.1);sc.S.render.use_crop_to_border=True;t=time.time();main(k,e,lod=.9);bpy.ops.render.render(write_still=True);print(k,round(time.time()-t),flush=True);ims.append(Image.open('/tmp/hd.png').convert('RGB'));wipe(keep)
    w,h=ims[0].size;im=Image.new('RGB',(w*len(ims),h))
    for q,x in enumerate(ims):im.paste(x,(q*w,0))
    im.save(G+'cmp.png')

if __name__=='__main__' and sys.argv[1]=='duo':
    from PIL import Image
    a=sys.argv[2:];begin(int(a[1]),'/tmp/x.png',int(a[0]),(.48,.40,1,1));keep=set(sc.S.objects);ims=[]
    for q in a[2:]:
        k,i=q.split(':');png('/tmp/hd.png',.2);sc.S.render.use_crop_to_border=True;x,TW=extra(k,int(i),8,'B',lod=.5);bpy.ops.render.render(write_still=True);ims.append(Image.open('/tmp/hd.png').convert('RGB'));wipe(keep)
    w,h=ims[0].size;im=Image.new('RGB',(w*len(ims),h))
    for q,x in enumerate(ims):im.paste(x,(q*w,0))
    im.save(G+'cmp2.png')
