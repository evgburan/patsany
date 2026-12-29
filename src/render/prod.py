"""Финальный рендер: python3 prod.py main|ex <гости…>|bg"""
import sys,time,json,os;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,face,guest,human,stage as st
G='/home/claude/game/';O=G+'exr2/'
R_MAIN=(0,0,1,.73);R_FACE=(.365,.33,.635,.55)
R_EX={'A':(.02,.44,.78,1),'B':(.50,.44,1,1)};R_LEG={'A':(.02,.06,.78,.44),'B':(.50,.06,1,.44)}
SL=dict(buran='A',pasha='A',kirill='A',kim='B',danila='B',tim='B')
def shoot(path,reg,spp,pct=100):
    S=sc.S;S.render.filepath=path;S.cycles.samples=spp;S.render.resolution_percentage=pct;S.render.use_border=True;S.render.use_crop_to_border=True
    S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=reg
    t=time.time();bpy.ops.render.render(write_still=True);print('DONE',os.path.basename(path),round(time.time()-t),time.strftime('%H:%M:%S'),flush=True)
def mask(k,x,room):
    S=sc.S;im=S.render.image_settings;S.render.film_transparent=True
    for o in room:o.is_holdout=True
    lit=[o for o in S.objects if o.type=='LIGHT'];
    for o in lit:o.hide_render=True
    ob=x['ob'];used=x['used'];W=json.load(open(human.D+'rigs/default_weights.mhw'))['weights'];r=np.zeros(len(x['P']))
    for b,p in W.items():
        if b.endswith('.L') and any(q in b for q in('upperarm','lowerarm','wrist','finger','metacarpal')):
            for i,a in p:r[i]+=a
    at=ob.data.attributes.new('mk','FLOAT_COLOR','POINT');rob=1. if x['c'].get('robot') else 0.;u=len(used);at.data.foreach_set('color',np.stack([np.ones(u),np.ones(u),r[used]*rob,np.ones(u)],-1).astype(np.float32).ravel())
    N=sc.NT('mk');a=N.n('ShaderNodeAttribute',attribute_name='mk');e=N.n('ShaderNodeEmission');N.l(a.outputs['Color'],e.inputs[0]);N.l(e.outputs[0],N.out.inputs[0])
    sk=sc.emis('mskin',(1,1,0),1);rb=sc.emis('mrobe',(.63,1,0),1);bk=sc.emis('mblk',(0,0,0),0)
    for o in S.objects:
        if o in room or o.type not in('MESH','CURVE','CURVES'):continue
        n=o.name.split('.')[0];m=N.m if o is ob else rb if n.startswith(('robe','collar','belt','tail','fz')) or n=='Sphere' and False else sk if n in('h','lash') else bk
        for s in o.material_slots:s.material=m
    im.media_type='IMAGE';im.file_format='PNG';im.color_mode='RGBA';im.color_depth='8';S.view_settings.view_transform='Raw';S.cycles.max_bounces=0;S.camera.data.dof.use_dof=True
    shoot(O+f'{k}_mask.png',R_MAIN,24)
    im.color_mode='RGB';im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';S.cycles.max_bounces=5;S.render.film_transparent=False
    for o in room:o.is_holdout=False
    for o in lit:o.hide_render=False
def go(cmd,keys):
    st.begin(24,O+'x.exr');S=sc.S;C=S.cycles;C.adaptive_threshold=.04;C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=2;C.sample_clamp_indirect=2
    if cmd in('bg','main'):
        st.proxies();room=set(S.objects)
        if cmd=='bg': json.dump(st.corners(),open(G+'meta2.json','w'));shoot(O+'bg.exr',(0,0,1,1),40)
        for k in keys:
            for e in('n','shut','wow','talk'):
                if e=='n' and os.path.exists(O+f'{k}_n.exr') and os.path.exists(O+f'{k}_mask.png'):continue
                if e!='n' and os.path.exists(O+f'{k}_{e}.exr'):continue
                x,TW=st.main(k,e);shoot(O+f'{k}_{e}.exr',R_MAIN if e=='n' else R_FACE,18)
                if e=='n':mask(k,x,room)
                st.wipe(room)
    if cmd=='ex':
        room=set(S.objects);S.render.film_transparent=True
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
        for k in keys:
            s=SL[k]
            for i in range(8):
                f=O+f'ex_{k}_{i}.exr'
                if os.path.exists(f):continue
                st.extra(k,i,8,s,lod=.45,fz=.6);shoot(f,R_EX[s],14,80)
                if i==0:shoot(O+f'ex_{k}_leg.exr',R_LEG[s],12,80)
                st.wipe(room)
if __name__=='__main__':go(sys.argv[1],sys.argv[2:])
