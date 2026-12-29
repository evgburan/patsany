import sys,time;sys.path.insert(0,'/home/claude/game/render')
import bpy,scene as sc,guest
key,pct,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
reg=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None
t=time.time();sc.reset();sc.S=bpy.context.scene;sc.setup(spp,out,reg);sc.room();sc.lights();sc.camera(1080,1620,pct)
sc.bucket(.47,-.20,.4525)
import json;json.dump(sc.corners(),open('/home/claude/game/meta.json','w'))
if key!='none': guest.build(key)
print('BUILD',time.time()-t,flush=True);t=time.time()
bpy.ops.render.render(write_still=True);print('RENDER',time.time()-t)
