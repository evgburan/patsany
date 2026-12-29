"""Маски тела: R=спина, G=вся кожа, B=робо-рука"""
import sys;sys.path.insert(0,'/home/claude/game/render')
import bpy,json,numpy as np,scene as sc,guest,human
key,out=sys.argv[1:3];sc.reset();sc.S=bpy.context.scene;S=sc.S;sc.setup(6,out,(0.16,0,0.9,0.72));sc.camera(1080,1620,50);sc.bucket(.47,-.20,.4525)
ob,jw=guest.build(key);S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.view_settings.view_transform='Raw';S.cycles.max_bounces=0;S.cycles.use_denoising=False
S.camera.data.dof.use_dof=False
blk=sc.emis('blk',(0,0,0),0)
W=json.load(open(human.D+'rigs/default_weights.mhw'))['weights'];n=len(human.base()['v']);b=np.zeros(n);r=np.zeros(n)
for k,p in W.items():
    if any(s in k for s in('spine','breast','clavicle','shoulder01','pelvis','root')):
        for i,a in p:b[i]+=a
    if k.endswith('.L') and any(s in k for s in('upperarm','lowerarm','wrist','finger','metacarpal')):
        for i,a in p:r[i]+=a
F=human.base()['f'];used=np.unique(np.concatenate([np.array(f) for f in F]))
at=ob.data.attributes.new('mk','FLOAT_COLOR','POINT');rob=1. if guest.CH[key].get('robot') else 0.
v=np.stack([b[used],np.ones(len(used)),r[used]*rob,np.ones(len(used))],-1).astype(np.float32);at.data.foreach_set('color',v.ravel())
N=sc.NT('mk');a=N.n('ShaderNodeAttribute',attribute_name='mk');e=N.n('ShaderNodeEmission');N.l(a.outputs['Color'],e.inputs[0]);N.l(e.outputs[0],N.out.inputs[0])
for o in S.objects:
    if o.type in('MESH','CURVE','CURVES'):
        if o.name.startswith('drops'): o.hide_render=True;continue
        for s in o.material_slots:s.material=(N.m if o is ob else blk)
for l in S.objects:
    if l.type=='LIGHT':l.hide_render=True
bpy.ops.render.render(write_still=True)
