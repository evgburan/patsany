"""Медведь, который заглядывает в окно (свой, придуманный)"""
import bpy,math,random,numpy as np,sys
from mathutils import Vector,noise
sys.path.insert(0,'/home/claude/game/render');import scene as sc
sc.reset();sc.S=S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
rnd=random.Random(4)
def mat(c,r=.5,coat=0):
    N=sc.NT('m');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Coat Weight'].default_value=coat;N.l(p.outputs[0],N.out.inputs[0]);return N.m
def ball(c,s,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=c,rotation=rot);o=bpy.context.object;o.scale=s;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
B=mat((.10,.050,.022),.8);L=mat((.30,.18,.09),.8);K=mat((.01,.008,.008),.25,.6)
import guest
def fur(o,n,Ln,col,dirz=-.35):
    bpy.context.view_layer.update();M=o.matrix_world;out=[]
    for _ in range(n):
        z=rnd.uniform(-1,1);a=rnd.uniform(0,2*math.pi);r=math.sqrt(1-z*z);p=Vector((r*math.cos(a),r*math.sin(a),z));q=M@p;nn=(M.to_3x3().inverted().transposed()@p).normalized()
        if nn.y>.35:continue
        cl=Vector([noise.noise(q*9+Vector((k*7,0,0))) for k in range(3)]);l=Ln*rnd.uniform(.6,1.2);d=(nn*.7+Vector((0,-.1,dirz))+cl*.8+Vector([rnd.gauss(0,.12) for _ in range(3)])).normalized();s=[tuple(q)];p2=q
        for i in range(4): d=(d+Vector((0,0,-.18))).normalized();p2=p2+d*l/4;s.append(tuple(p2))
        out.append(s)
    N=sc.NT('f');i=N.n('ShaderNodeHairInfo');p=N.n('ShaderNodeBsdfPrincipled');c=N.n('ShaderNodeVectorMath');c.operation='SCALE';c.inputs[0].default_value=col;N.l(N.math('ADD',.55,i.outputs['Random']),c.inputs['Scale']);N.l(c.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55;N.l(p.outputs[0],N.out.inputs[0]);guest.strands('fur',out,.0035,N.m)
h=ball((0,0,0),(1.0,.9,.92),B);fur(h,60000,.20,(.13,.062,.026))
s=ball((0,-.80,-.28),(.42,.42,.32),L);fur(s,14000,.09,(.36,.22,.11))
for x in(-1,1):
    e=ball((x*.72,-.05,.74),(.30,.16,.30),B);fur(e,9000,.13,(.12,.056,.024));i=ball((x*.71,-.17,.74),(.17,.09,.17),L);fur(i,2500,.07,(.34,.2,.1))
    ball((x*.36,-1.0,.13),(.115,.09,.125),K);ball((x*.36+.035,-1.085,.17),(.026,.018,.026),mat((1,1,1),.2))
    q=ball((x*.82,-.75,-1.02),(.36,.34,.27),B);fur(q,14000,.12,(.12,.056,.024))
    for k in(-1,0,1):ball((x*.82+k*.17,-1.08,-1.12),(.035,.10,.035),K,(.5,0,0))
ball((0,-1.20,-.10),(.17,.11,.12),K);ball((0,-1.24,-.46),(.17,.06,.040),mat((.25,.03,.03),.4))
ca=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',ca);S.collection.objects.link(o);o.location=(0,-6,-.05);o.rotation_euler=(math.pi/2,0,0);ca.angle=.47;S.camera=o
for loc,e,c in(((-2.5,-4,3),260,(1,.92,.8)),((3,-3,0),120,(1,.7,.4))):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=c;l.size=2;q=bpy.data.objects.new('l',l);S.collection.objects.link(q);q.location=loc;q.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=320;S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/home/claude/game/bear/bear.png';bpy.ops.render.render(write_still=True)
