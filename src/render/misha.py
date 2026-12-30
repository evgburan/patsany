"""Миша зашёл погреться: медведь в майке на месте второго гостя, хлопает в такт. python3 misha.py test|all"""
import sys,math,random,json,time;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,face,guest,stage as st,prod
from mathutils import Vector,Matrix,noise
face.CH['misha']=dict(txt='МИША',num='1',seed=9)
CX,CY=.455,1.05
def mats():
    def m(c,r=.5,coat=0):
        N=sc.NT('m');p=N.n('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Coat Weight'].default_value=coat;N.l(p.outputs[0],N.out.inputs[0]);return N.m
    def f(col):
        N=sc.NT('f');i=N.n('ShaderNodeHairInfo');p=N.n('ShaderNodeBsdfPrincipled');c=N.n('ShaderNodeVectorMath');c.operation='SCALE';c.inputs[0].default_value=col;N.l(N.math('ADD',.55,i.outputs['Random']),c.inputs['Scale']);N.l(c.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55;N.l(p.outputs[0],N.out.inputs[0]);return N.m
    return dict(B=m((.10,.050,.022),.8),L=m((.30,.18,.09),.8),K=m((.01,.008,.008),.22,.6),W=m((1,1,1),.2),T=m((.30,.04,.04),.4),fb=f((.15,.072,.030)),fl=f((.38,.235,.12)))
def bear(i,n=8,q=1.):
    u=i/(n-1);X=mats();rnd=random.Random(5)
    def ball(M,mat,seg=48):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1);o=bpy.context.object;o.matrix_world=M;o.data.materials.append(mat)
        for p in o.data.polygons:p.use_smooth=True
        return o
    def fur(M,num,ln,mat,ok=None,rad=.00065,down=.5):
        N3=M.to_3x3().inverted().transposed();out=[]
        for _ in range(int(num*q)):
            z=rnd.uniform(-1,1);a=rnd.uniform(0,2*math.pi);r=math.sqrt(1-z*z);p=Vector((r*math.cos(a),r*math.sin(a),z));w=M@p;nn=(N3@p).normalized()
            g=[rnd.gauss(0,.12) for _ in range(3)];l=ln*rnd.uniform(.6,1.2)
            if nn.y>.5 or (ok and not ok(w)):continue
            cl=Vector([noise.noise(p*7+Vector((k*7,0,0))) for k in range(3)]);d=(nn*.75+Vector((0,-.05,-down))+cl*.75+Vector(g)).normalized();s=[tuple(w)];b=w
            for j in range(4): d=(d+Vector((0,0,-.16))).normalized();b=b+d*l/4;s.append(tuple(b))
            out.append(s)
        guest.strands('fur',out,rad,mat)
    E=lambda c,s,R=Matrix.Identity(4):Matrix.Translation(Vector(c))@R@Matrix.Diagonal((*s,1))
    def limb(a,b,r0,num):
        a,b=Vector(a),Vector(b);R=(b-a).to_track_quat('Z','Y').to_matrix().to_4x4();M=E((a+b)/2,(r0,r0,(b-a).length/2+r0*.75),R);ball(M,X['B']);fur(M,num,.030,X['fb'])
    # корпус и майка
    TB=E((CX,CY,1.27),(.245,.20,.345));ball(TB,X['B'])
    def cutf(p): x=abs(p.x-CX);return min(1.515-p.z+.55*max(0,x-.06),(.205-x) if p.z>1.36 else .205-x+(1.36-p.z)*1.6)
    fur(TB,42000,.034,X['fb'],lambda w:cutf(w)<.004)
    V=ball(E((CX,CY,1.265),(.262,.216,.352)),X['B'],160);me=V.data;MW=V.matrix_world.copy();co=[MW@v.co for v in me.vertices]
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.array([(-(p.x-CX),CY-p.y,p.z) for p in co],np.float32).ravel());a=me.attributes.new('cut','FLOAT','POINT');a.data.foreach_set('value',np.array([cutf(p) for p in co],np.float32))
    me.materials.clear();me.materials.append(face.knit('misha',face.CH['misha'],(0,0,1.60),(.30,.10,.42),(.85,.78,.62)))
    # лапы
    for s in(-1,1):
        limb((CX+s*.13,CY-.10,1.045),(CX+s*.165,CY-.46,1.03),.092,15000);limb((CX+s*.165,CY-.50,1.0),(CX+s*.165,CY-.53,.64),.072,12000)
        F=E((CX+s*.17,CY-.60,.575),(.075,.125,.060));ball(F,X['B']);fur(F,9000,.022,X['fb'])
        sh=Vector((CX+s*.215,CY-.03,1.50));pw=Vector((CX+s*(.215*(1-u)+.047*u),CY-.36,1.36+.05*(1-u)));el=(sh+pw)/2+Vector((s*(.10+.05*u),.0,-.12));limb(sh,el,.075,13000);limb(el,pw,.062,12000)
        P=E(pw,(.070,.062,.080));ball(P,X['B']);fur(P,9000,.022,X['fb'])
        for k in(-1,0,1):ball(E(pw+Vector((k*.030,-.060,.058)),(.007,.020,.007)),X['K'],16)
    # голова
    S=.185;H=Matrix.Translation(Vector((CX,CY-.05,1.752+.010*u)))@Matrix.Rotation(math.radians(-9+15*u),4,'Y')@Matrix.Rotation(math.radians(8),4,'X')@Matrix.Rotation(-.18,4,'Z')@Matrix.Scale(S,4)
    J=lambda c,s:H@E(c,s)
    h=J((0,0,0),(1.0,.9,.92));ball(h,X['B']);fur(h,52000,.034,X['fb'])
    m=J((0,-.80,-.28),(.42,.42,.32));ball(m,X['L']);fur(m,14000,.015,X['fl'])
    for s in(-1,1):
        e=J((s*.72,-.05,.74),(.30,.16,.30));ball(e,X['B']);fur(e,9000,.022,X['fb']);k=J((s*.71,-.17,.74),(.17,.09,.17));ball(k,X['L']);fur(k,2500,.012,X['fl'])
        ball(J((s*.36,-1.0,.13),(.115,.09,.125)),X['K']);ball(J((s*.36+.035,-1.085,.17),(.026,.018,.026)),X['W'],16)
    ball(J((0,-1.20,-.10),(.17,.11,.12)),X['K']);ball(J((0,-1.22,-.50),(.19,.08,.035+.075*u)),X['T'])
    return H@Vector((0,-.6,.05))
if __name__=='__main__':
    mode=sys.argv[1];st.begin(16,'/tmp/x.exr');S=sc.S;room=set(S.objects)
    if mode=='test':
        st.png('/tmp/m.png');S.view_settings.exposure=.4
        from PIL import Image
        ims=[]
        for i in(0,7):
            bear(i,q=.6);prod.shoot('/tmp/m.png',(.42,.36,1,1),10,60);ims.append(Image.open('/tmp/m.png').convert('RGB'));st.wipe(room)
        im=Image.new('RGB',(ims[0].width*2,ims[0].height));im.paste(ims[0],(0,0));im.paste(ims[1],(ims[0].width,0));im.save('/home/claude/game/cmp.png')
    else:
        S.render.film_transparent=True;S.camera.data.dof.aperture_fstop=9;C=S.cycles;C.adaptive_threshold=.04;C.max_bounces=5;C.diffuse_bounces=3
        for o in room:
            if o.type not in('LIGHT','CAMERA'):o.is_holdout=True
        for i in range(8):
            bear(i);prod.shoot(prod.O+f'ex_misha_{i}.exr',prod.R_EX['B'],22,80)
            if i==0:prod.shoot(prod.O+'ex_misha_leg.exr',prod.R_LEG['B'],16,80)
            st.wipe(room)
