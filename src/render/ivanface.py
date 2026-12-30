"""голова Ивана для окна и аватарки"""
import sys,math;sys.path.insert(0,'/home/claude/game/render')
import bpy,scene as sc,face,stage as st
from mathutils import Vector
sc.reset();sc.S=bpy.context.scene;sc.setup(40,'/tmp/x.exr');x,TW,b=face.build('ivan','grin',face.sitpose(tilt=6,turn=-8),(0,0),.45,(0,0),1.);face.wear(x,'ivan');face.finish(x,TW,b)
m=TW@x['mid']
for loc,e,c,z in(((-1.2,-1.6,2.6),45,(1,.92,.82),.8),((1.4,-1.2,1.3),18,(1,.75,.5),1.),((.8,1.2,2.4),40,(.7,.8,1),.6)):sc.light('AREA','l',loc,m,e,c,'lamp',z)
ca=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',ca);sc.S.collection.objects.link(o);sc.S.camera=o;t=m+Vector((0,0,-.045));o.location=t+Vector((0,-2.2,.05));o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler();ca.angle=2*math.atan(.265/2.2)
st.png('/home/claude/game/bear/ivan.png',.3);S=sc.S;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.render.resolution_x=S.render.resolution_y=360;S.render.resolution_percentage=100;S.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
