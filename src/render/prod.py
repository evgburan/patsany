"""Финальный рендер: python3 prod.py main|ex <гости…>|bg"""
import sys,time,json,os;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,face,guest,human,stage as st
from mathutils import Vector
G='/home/claude/game/';O=G+'exr4/'
R_MAIN=(0,0,1,.73);R_FACE=(.33,.285,.67,.565)
R_EX={'P':(.10,.44,.94,1),'A':(.02,.44,.78,1),'B':(.50,.44,1,1)};R_LEG={'P':(.10,.06,.94,.44),'A':(.02,.06,.78,.44),'B':(.50,.06,1,.44)}
SL=dict(buran='A',pasha='A',kirill='A',kim='B',danila='B',tim='B',ivan='B')
def shoot(path,reg,spp,pct=100):
    S=sc.S;S.render.filepath=path;S.cycles.samples=spp;S.render.resolution_percentage=pct;S.render.use_border=True;S.render.use_crop_to_border=True
    S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=reg
    t=time.time();bpy.ops.render.render(write_still=True);print('DONE',os.path.basename(path),round(time.time()-t),time.strftime('%H:%M:%S'),flush=True)
R_HEAD=(.26,.27,.74,.73)
def mask(k,x,room,reg=None):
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
    sk=sc.emis('mskin',(1,1,0),1);rb=sc.emis('mrobe',(.63,1,0),1);t=rb.node_tree;ou=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL');fs=ou.inputs[0].links[0].from_socket;ca=t.nodes.new('ShaderNodeAttribute');ca.attribute_name='cut';gt=t.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=0;tr=t.nodes.new('ShaderNodeBsdfTransparent');ms=t.nodes.new('ShaderNodeMixShader');t.links.new(ca.outputs['Fac'],gt.inputs[0]);t.links.new(gt.outputs[0],ms.inputs[0]);t.links.new(tr.outputs[0],ms.inputs[1]);t.links.new(fs,ms.inputs[2]);t.links.new(ms.outputs[0],ou.inputs[0]);bk=sc.emis('mblk',(0,0,0),0)
    for o in S.objects:
        if o in room or o.type not in('MESH','CURVE','CURVES'):continue
        n=o.name.split('.')[0];m=N.m if o is ob else rb if n.startswith('robe') else sk if n in('h','lash','mole') else bk
        for s in o.material_slots:s.material=m
    im.media_type='IMAGE';im.file_format='PNG';im.color_mode='RGBA';im.color_depth='8';S.view_settings.view_transform='Raw';S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=12;S.camera.data.dof.use_dof=True
    shoot(O+f'{k}_mask.png',reg or R_MAIN,12)
    im.color_mode='RGB';im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';S.cycles.max_bounces=5;S.render.film_transparent=False
    for o in room:o.is_holdout=False
    for o in lit:o.hide_render=False
def go(cmd,keys):
    st.begin(24,O+'x.exr');S=sc.S;C=S.cycles;C.adaptive_threshold=.04;C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=2;C.sample_clamp_indirect=2
    if cmd in('bg','main'):
        st.proxies();room=set(S.objects)
        if cmd=='bg': json.dump(st.corners(),open(G+'meta2.json','w'));shoot(O+'bg.exr',(0,0,1,1),40)
        for k in keys:
            for e in('n','b','shut','wow','talk'):
                f=O+f'{k}_{e}.exr';h=O+f'H_{k}_{e}.exr';mk=O+f'{k}_{e}_mask.png';full=e in('n','b')
                if os.path.exists(f) and (not full or (os.path.exists(h) and os.path.exists(mk))):continue
                x,TW=st.rear(k) if e=='b' else st.main(k,e)
                if not os.path.exists(f):shoot(f,R_MAIN if full else R_FACE,11 if full else 22)
                if full:
                    if not os.path.exists(h):shoot(h,R_HEAD,32 if e=='n' else 18)
                    mask(k+'_'+e,x,room)
                st.wipe(room)
    if cmd=='heads':
        st.proxies();room=set(S.objects)
        for k in keys:
            for e in('n','b','shut','wow','talk'):
                f=O+(f'H_{k}_{e}.exr')
                if os.path.exists(f) and (e not in('n','b') or os.path.exists(O+f'H_{k}_{e}_mask.png')):continue
                x,TW=st.rear(k) if e=='b' else st.main(k,e);shoot(f,R_HEAD if e in('n','b') else R_FACE,30 if e=='n' else 22)
                if e in('n','b'):mask(f'H_{k}_{e}',x,room,R_HEAD)
                st.wipe(room)
    if cmd=='exh':
        room=set(S.objects);S.render.film_transparent=True;S.camera.data.dof.aperture_fstop=14
        from bpy_extras.object_utils import world_to_camera_view as wc
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
        for k in keys:
            for i in range(8):
                h=O+f'H_ex_{k}_{i}.exr'
                if os.path.exists(h):continue
                x,TW=st.extra(k,i,8,SL[k],lod=.8);bpy.context.view_layer.update();c=wc(S,S.camera,TW@x['mid']);X=round(c.x*864);Y=round(c.y*1296)
                x0,y0,x1,y1=max(0,X-96),Y-88,min(864,X+96),min(1296,Y+124);shoot(h,((x0+.01)/864,(y0+.01)/1296,(x1+.01)/864,(y1+.01)/1296),34,80)
                json.dump([x0,1296-y1,x1-x0,y1-y0],open(O+f'H_ex_{k}_{i}.json','w'));st.wipe(room)
    if cmd=='knee':
        O_=1
        room=set(S.objects);S.render.film_transparent=True;from bpy_extras.object_utils import world_to_camera_view as wc
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
        x,TW=st.extra('tim',0,8,'B',lod=.4);bpy.context.view_layer.update();c=wc(S,S.camera,TW@Vector(x['jp']['lowerleg01.R']));X=round(c.x*864);Y=round(c.y*1296);print('knee',X,1296-Y)
        x0,y0,x1,y1=X-80,Y-84,min(864,X+80),Y+84;shoot(O+'knee_tim.exr',((x0+.01)/864,(y0+.01)/1296,(x1+.01)/864,(y1+.01)/1296),30,80);json.dump([x0,1296-y1],open(O+'knee_tim.json','w'))
    if cmd=='legs': # голени без досок полка: иначе ноги утопают в досках
        room=set(S.objects);S.render.film_transparent=True
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
            if o.name.startswith(('ub','uf')):o.hide_render=True
        for k in keys:
            s=SL[k];rk='P' if k=='pasha' else s;f=O+f'ex_{k}_leg.exr'
            if os.path.exists(f):continue
            x,TW=st.extra(k,0,8,s,lod=.3,fz=.6);shoot(f,R_LEG[rk],14,80);st.wipe(room)
    if cmd=='patch': shoot(O+'patch.exr',(.17,.55,.34,.67),40)
    if cmd=='ex':
        room=set(S.objects);S.render.film_transparent=True
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
        for k in keys:
            s=SL[k];rk='P' if k=='pasha' else s
            for i in range(8):
                f=O+f'ex_{k}_{i}.exr';h=O+f'ex_{k}_{i}_h.exr'
                if os.path.exists(f) and os.path.exists(h):continue
                x,TW=st.extra(k,i,8,s,lod=.8,fz=.6)
                if not os.path.exists(f):shoot(f,R_EX[rk],10,80)
                from bpy_extras.object_utils import world_to_camera_view as wc
                bpy.context.view_layer.update();c=wc(S,S.camera,TW@x['mid']);X=round(c.x*864);Y=round(c.y*1296);fs=S.camera.data.dof.aperture_fstop;S.camera.data.dof.aperture_fstop=14
                x0,y0,x1,y1=max(0,X-104),Y-104,min(864,X+104),min(1296,Y+128);shoot(h,((x0+.01)/864,(y0+.01)/1296,(x1+.01)/864,(y1+.01)/1296),34,80);S.camera.data.dof.aperture_fstop=fs
                json.dump([x0,1296-y1,x1-x0,y1-y0],open(O+f'ex_{k}_{i}_h.json','w'));st.wipe(room)
if __name__=='__main__':go(sys.argv[1],sys.argv[2:])
