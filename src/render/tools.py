"""Инструменты отдельными спрайтами с альфой"""
import sys;sys.path.insert(0,'/home/claude/game/render')
import bpy,math,random,scene as sc
from mathutils import Matrix,Vector,noise
which,res,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sc.reset();sc.S=bpy.context.scene;S=sc.S;sc.setup(spp,out);S.render.film_transparent=True;S.cycles.use_denoising=True
S.render.image_settings.media_type='IMAGE' if hasattr(S.render.image_settings,'media_type') else None
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='8';S.view_settings.view_transform='AgX';S.view_settings.look='None'
S.render.resolution_x=S.render.resolution_y=res;S.render.resolution_percentage=100
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.type='ORTHO'
o.location=(0,-2,0);o.rotation_euler=(math.pi/2,0,0)
sc.light('AREA','k',(.9,-1.4,1.3),(0,0,0),42,(1,.74,.48),'lamp',.5);sc.light('AREA','f',(-1.2,-.9,-.3),(0,0,0),16,(1,.45,.16),'lamp',.5);sc.light('AREA','t',(-.2,.7,1.4),(0,0,0),18,(.85,.92,1),'lamp',.6)
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.035,.025,1)
if which=='venik':
    c.ortho_scale=.74;sc.venik(Matrix.Translation((0,0,-.14)),3,1250)
elif which=='leaf':
    c.ortho_scale=1.0;LF=sc.leafmat();rnd=random.Random(4);prof=[(0,0),(.30,.08),(.44,.2),(.47,.32),(.42,.47),(.30,.66),(.14,.86),(0,1)]
    for i in range(4):
        V=[];F=[];U=[];C=[];L=.40;cx,cz=((i%2)-.5)*.5,(.5-(i//2))*.5;cv=rnd.uniform(-.12,.2);fo=rnd.uniform(.08,.3);n=22
        for k in range(n+1):
            t=k/n;j=min(len(prof)-2,max(q for q in range(len(prof)) if prof[q][1]<=t+1e-6));a,b2=prof[j],prof[j+1];f=(t-a[1])/(b2[1]-a[1]);f=f*f*(3-2*f);w=(a[0]+(b2[0]-a[0])*f)*(1+.10*((k*5)%2)) 
            for sx in(-1,-.5,0,.5,1): V.append((cx+sx*w*L*.86+.02*math.sin(t*3+i),-.02-abs(sx)*w*L*fo-cv*L*(t-.5)**2*1.5+.006*math.sin(t*19+sx*4),cz-.5*L+.03+t*L*.92));U.append((.5+sx*w,t));C.append(rnd.random()*.1+.25*i)
        for k in range(n):
            for m in range(4): F.append((k*5+m,k*5+m+1,k*5+m+6,k*5+m+5))
        o=sc.obj('lf',V,F,LF,True,U);at=o.data.attributes.new('rnd','FLOAT','POINT');at.data.foreach_set('value',C)
        st=sc.lathe('st',[(.004,0),(.003,.05)],LF,8);st.location=(cx+.02*math.sin(i),-.02,cz-.5*L-.01)
elif which=='kovsh':
    c.ortho_scale=.52;CU=sc.metal('cu',(.80,.36,.17),.24,.05);W=sc.wood('h',(.2,.09,.03),(.44,.24,.1),(.6,.38,.2),0,.4)
    b=sc.lathe('bowl',[(.001,-.062),(.05,-.061),(.082,-.052),(.098,-.03),(.104,0),(.106,.028),(.110,.031),(.112,.028),(.109,0),(.102,-.033),(.085,-.057),(.05,-.067),(.001,-.068)],CU,96);T=Matrix.Translation((-.10,0,-.03))@Matrix.Rotation(math.radians(38),4,'X');b.matrix_world=T
    N=sc.NT('w');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.10,.16,.17,1);p.inputs['Roughness'].default_value=.03;tc=N.n('ShaderNodeTexCoord');N.l(N.bump(N.noise(tc.outputs['Object'],20,3),.35,.01),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_circle_add(vertices=64,radius=.103,fill_type='NGON');q=bpy.context.object;q.data.materials.append(N.m);q.matrix_world=T@Matrix.Translation((0,0,.012))
    h=sc.lathe('hd',[(.001,0),(.009,.0),(.011,.02),(.010,.08),(.013,.17),(.015,.23),(.012,.25),(.001,.253)],W,32);h.matrix_world=T@Matrix.Translation((.10,0,.02))@Matrix.Rotation(math.radians(78),4,'Y')
elif which=='mochalka':
    c.ortho_scale=.34;rnd=random.Random(2);N=sc.NT('lyko');p=N.n('ShaderNodeBsdfPrincipled');oi=N.n('ShaderNodeObjectInfo');N.l(N.ramp(oi.outputs['Random'],[(0,(.42,.27,.12)),(.5,(.62,.45,.24)),(1,(.78,.62,.38))]),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55;p.inputs['Subsurface Weight'].default_value=.3;p.inputs['Subsurface Radius'].default_value=(.01,.006,.003);N.l(p.outputs[0],N.out.inputs[0])
    for i in range(420):
        cu=bpy.data.curves.new('l','CURVE');cu.dimensions='3D';cu.bevel_depth=0;cu.extrude=rnd.uniform(.0012,.0026);cu.bevel_depth=.00035;s=cu.splines.new('NURBS');n=14;s.points.add(n-1);a=rnd.uniform(0,6.28);b=rnd.uniform(0,6.28);r=rnd.uniform(.045,.082);w=rnd.uniform(.5,1.4);ph=rnd.uniform(0,6);tl=Matrix.Rotation(rnd.gauss(0,.9),3,'X')@Matrix.Rotation(rnd.gauss(0,.9),3,'Z')
        for k in range(n):
            t=k/(n-1)*w*6.28+ph;q=tl@Vector((math.cos(t)*r*1.25,math.sin(t)*r*.6,math.sin(t*1.7+a)*r*.75));q+=Vector((noise.noise(q*30+Vector((i,0,0))),noise.noise(q*30+Vector((0,i,0))),noise.noise(q*30+Vector((0,0,i)))))*.022;s.points[k].co=(*q,1);s.points[k].tilt=t
        s.use_endpoint_u=True;cu.materials.append(N.m);ob=bpy.data.objects.new('l',cu);S.collection.objects.link(ob)
    sc.lathe('kn',[(.018,-.012),(.024,-.006),(.025,.004),(.02,.012)],sc.linen((.5,.4,.25)),32).location=(0,-.03,0)
elif which=='foam':
    # куча пузырей, вид сверху; тайлится
    c.ortho_scale=1.0;S.render.film_transparent=False;rnd=random.Random(8);N=sc.NT('b');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.93,.93,.93,1);p.inputs['Roughness'].default_value=.08;p.inputs['Subsurface Weight'].default_value=.6;p.inputs['Subsurface Radius'].default_value=(.05,.05,.05);p.inputs['Coat Weight'].default_value=1;N.l(p.outputs[0],N.out.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=1);m=bpy.context.object.data;bpy.data.objects.remove(bpy.context.object);m.materials.append(N.m)
    for q in m.polygons:q.use_smooth=True
    pl=[]
    for i in range(5200):
        r=.0045+.040*rnd.random()**5.5;x,z=rnd.uniform(-.5,.5),rnd.uniform(-.5,.5);y=rnd.uniform(0,.04)
        for dx in(-1,0,1):
            for dz in(-1,0,1):
                if abs(x+dx)<.56 and abs(z+dz)<.56:
                    ob=bpy.data.objects.new('b',m);ob.location=(x+dx,y,z+dz);ob.scale=(r,r,r);S.collection.objects.link(ob)
S.render.filepath=out;bpy.ops.render.render(write_still=True)
