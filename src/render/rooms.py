"""Интерьеры: python3 rooms.py test|all kola|toly|msk|gre|per  — печь, окно и полки на тех же местах, всё остальное своё"""
import sys,math,random,os,time;sys.path.insert(0,'/home/claude/game/render')
import bpy,numpy as np,scene as sc,stage as st,face,human,prod
from mathutils import Vector,Matrix,noise
G='/home/claude/game/';pi=math.pi
def kill(*pre):
    for o in list(sc.S.objects):
        if o.name.split('.')[0] in pre:bpy.data.objects.remove(o,do_unlink=True)
def paint(m,*pre):
    for o in sc.S.objects:
        if o.name.split('.')[0] in pre and o.type=='MESH':
            o.data.materials.clear();o.data.materials.append(m)
def simple(name,col,rough=.5,metal=0,coat=0,bumpk=0,dirt=0,dcol=(.10,.07,.04),scale=6,sss=0):
    N=sc.NT(name);g=N.n('ShaderNodeNewGeometry');p=N.n('ShaderNodeBsdfPrincipled');v=g.outputs['Position'];a=N.noise(v,scale,8,.62);c=N.mix(N.math('MULTIPLY',a,.35),col,tuple(x*.72 for x in col))
    if dirt:c=N.mix(N.math('MULTIPLY',N.ramp(N.noise(v,3.1,9,.68),[(.46,0.),(.70,1.)]),dirt),c,dcol)
    N.l(c,p.inputs['Base Color']);p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat;p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.02,.018,.015)
    N.l(N.math('MULTIPLY_ADD',a,.25,rough-.12),p.inputs['Roughness'])
    if bumpk:N.l(N.bump(N.math('ADD',a,N.math('MULTIPLY',N.noise(v,scale*9,6,.6),.35)),bumpk,.012),p.inputs['Normal'])
    N.l(p.outputs[0],N.out.inputs[0]);return N.m
def tile(name,plane,c1,c2,mort,w,h,dirt=0,rough=.14,broken=0,off=0,band=None,mw=.005):
    """кафель по мировым координатам; plane: xz|yz|xy; band=(z0,z1,цвет)"""
    N=sc.NT(name);g=N.n('ShaderNodeNewGeometry');s=N.n('ShaderNodeSeparateXYZ');N.l(g.outputs['Position'],s.inputs[0]);cb=N.n('ShaderNodeCombineXYZ');i={'x':0,'y':1,'z':2};N.l(s.outputs[i[plane[0]]],cb.inputs[0]);N.l(s.outputs[i[plane[1]]],cb.inputs[1])
    b=N.n('ShaderNodeTexBrick');b.offset=off;N.l(cb.outputs[0],b.inputs['Vector']);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=w;b.inputs['Row Height'].default_value=h;b.inputs['Mortar Size'].default_value=mw;b.inputs['Mortar Smooth'].default_value=.3
    b.inputs['Color1'].default_value=(*c1,1);b.inputs['Color2'].default_value=(*c2,1);b.inputs['Mortar'].default_value=(*mort,1);c=b.outputs[0];v=g.outputs['Position'];p=N.n('ShaderNodeBsdfPrincipled')
    # своя случайность каждой плитке
    fl=N.n('ShaderNodeVectorMath',operation='FLOOR');dv=N.n('ShaderNodeVectorMath',operation='DIVIDE');N.l(cb.outputs[0],dv.inputs[0]);dv.inputs[1].default_value=(w,h,1);N.l(dv.outputs[0],fl.inputs[0]);wn=N.n('ShaderNodeTexWhiteNoise');N.l(fl.outputs[0],wn.inputs['Vector']);r=wn.outputs[0]
    if band:
        z=s.outputs[2]
        for z0,z1,bc in band:c=N.mix(N.math('MULTIPLY',N.math('GREATER_THAN',z,z0),N.math('LESS_THAN',z,z1)),c,bc)
    c=N.mix(N.math('MULTIPLY',r,.22),c,tuple(x*.6 for x in c1));nr=N.math('MULTIPLY',b.outputs[1],-1.)
    if dirt:
        d=N.ramp(N.noise(v,2.6,9,.7),[(.42,0.),(.72,1.)]);c=N.mix(N.math('MULTIPLY',d,dirt),c,(.23,.15,.06));c=N.mix(N.math('MULTIPLY',N.math('MULTIPLY',b.outputs[1],dirt),.8),c,(.045,.03,.018))
    ro=N.math('MULTIPLY_ADD',N.noise(v,9,5,.6),.25,rough-.08)
    if broken:
        k=N.math('GREATER_THAN',r,1-broken);cm=N.mix(N.noise(v,30,8,.7),(.10,.088,.075),(.24,.215,.185));c=N.mix(k,c,cm);nr=N.math('SUBTRACT',nr,N.math('MULTIPLY',k,2.2));ro=N.math('ADD',ro,N.math('MULTIPLY',k,.7))
        vo=N.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');vo.inputs['Scale'].default_value=5.5;N.l(v,vo.inputs['Vector']);ck=N.math('MULTIPLY',N.math('LESS_THAN',vo.outputs[0],.006),N.math('GREATER_THAN',N.noise(v,1.7,3),.54));c=N.mix(ck,c,(.05,.04,.03))
    N.l(c,p.inputs['Base Color']);N.l(ro,p.inputs['Roughness']);N.l(N.bump(nr,.6,.004),p.inputs['Normal']);N.l(p.outputs[0],N.out.inputs[0]);return N.m
def wall(name,p,mat,hole=None):
    return sc.obj(name,p,[tuple(range(len(p)))],mat,False)
def shell(back,side,floor,ceil,hz=2.86,arch=False,rear=None):
    """коробка с проёмом под окно"""
    kill('lg','ls','mo','ce','bk','fl','wt','wb','wb2','ws','wm','wm2')
    cx,cz,w,h=sc.WIN;Y=sc.WY;x0,x1,z0,z1=cx-w/2,cx+w/2,cz-h/2,cz+h/2;y=Y-.02
    for a,b,c,d in((-1.32,x0,0,hz),(x1,1.32,0,hz),(x0,x1,0,z0),(x0,x1,z1,hz)):sc.obj('W',[(a,y,c),(b,y,c),(b,y,d),(a,y,d)],[(0,1,2,3)],back,False)
    for a,b,c,d in((x0,x0,z0,z1),(x1,x1,z0,z1)):sc.obj('W',[(a,y,c),(a,y+.12,c),(a,y+.12,d),(a,y,d)],[(0,1,2,3)],back,False)
    for c in(z0,z1):sc.obj('W',[(x0,y,c),(x1,y,c),(x1,y+.12,c),(x0,y+.12,c)],[(0,1,2,3)],back,False)
    if arch: # скругление верха проёма
        n=20;r=w/2;zc=z1-r;V=[];F=[]
        for i in range(n+1):
            a=pi*i/n;V+= [(cx+r*math.cos(a)*1.0,y-.004,zc+r*math.sin(a)),(cx+r*math.cos(a)*1.0,y-.004,z1+.01)]
        F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)];sc.obj('W',V,F,back,False)
    for sx in(-1.32,1.32):sc.obj('W',[(sx,-2.75,0),(sx,Y,0),(sx,Y,hz),(sx,-2.75,hz)],[(0,1,2,3)],side,False)
    sc.obj('W',[(-1.32,-2.75,0),(1.32,-2.75,0),(1.32,Y,0),(-1.32,Y,0)],[(0,1,2,3)],floor,False);sc.obj('W',[(-1.32,-2.75,hz),(1.32,-2.75,hz),(1.32,Y,hz),(-1.32,Y,hz)],[(0,1,2,3)],ceil,False)
    sc.obj('W',[(-1.32,-2.75,0),(1.32,-2.75,0),(1.32,-2.75,hz),(-1.32,-2.75,hz)],[(0,1,2,3)],rear or side,False)
def decal(name,lines,c,w,h,bg,fg,rot=(0,0,0),border=True,rust=0,rough=.4):
    from PIL import Image,ImageDraw,ImageFont
    H=700;W=int(H*w/h);im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im);n=len(lines)
    if border:d.rectangle((14,14,W-15,H-15),outline=fg,width=10)
    fp='/usr/share/fonts/truetype/google-fonts/ofl/oswald/Oswald[wght].ttf'
    if not os.path.exists(fp):fp='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
    for i,t in enumerate(lines):
        f=ImageFont.truetype(fp,400);f.set_variation_by_axes([700]);b=d.textbbox((0,0),t,font=f);k=min((W-90)/(b[2]-b[0]),(H-80)/n*.74/(b[3]-b[1]));f=ImageFont.truetype(fp,int(400*k));f.set_variation_by_axes([700]);b=d.textbbox((0,0),t,font=f);d.text((W/2-(b[0]+b[2])/2,40+(H-80)*(i+.5)/n-(b[1]+b[3])/2),t,font=f,fill=fg)
    fn=G+f'tex/{name}.png';im.save(fn);N=sc.NT(name);tc=N.n('ShaderNodeTexCoord');im_=N.n('ShaderNodeTexImage');im_.image=bpy.data.images.load(fn,check_existing=False);N.l(tc.outputs['UV'],im_.inputs[0]);p=N.n('ShaderNodeBsdfPrincipled');cc=im_.outputs[0]
    if rust:cc=N.mix(N.math('MULTIPLY',N.ramp(N.noise(tc.outputs['Object'],16,8,.7),[(.50,0.),(.62,1.)]),rust),cc,(.17,.055,.018))
    N.l(cc,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;N.l(p.outputs[0],N.out.inputs[0])
    o=sc.obj(name,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],N.m,False,[(0,0),(1,0),(1,1),(0,1)]);o.location=c;o.rotation_euler=rot;return o
def tube(pts,r,mat,name='tb',cyc=False):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=cyc
    for q,p in zip(s.points,pts):q.co=(*p,1)
    cu.materials.append(mat);o=bpy.data.objects.new(name,cu);sc.S.collection.objects.link(o);return o
def glow(c,s,col,k,lg='lamp',rot=(0,0,0)):
    o=sc.rbox('glow',c,s,sc.emis('glow',col,k),.001,rot);o.lightgroup=lg;return o
def lampkill():kill('ca','ct','Sphere')
# ---------------------------------------------------------------- комнаты
def kola():
    """поморский сруб: сеть с поплавками, вяленая рыба, рога"""
    R=sc.linen((.36,.30,.20));NET=simple('net',(.16,.22,.17),.9);FL=simple('float',(.62,.22,.05),.5);rn=random.Random(2)
    # сеть на задней стене справа от окна и по боку
    def nt(u,v):
        x=.46+u*.86;z=2.30-v*(.62+.10*math.sin(u*9))-.06*math.sin(u*pi*2.)**2;return Vector((x,1.485-.035*math.sin(v*5+u*7)-.02*math.sin(u*23),z))
    n,m=15,11
    for k in range(-m,n):
        a=[nt((k+i)/n,i/m) for i in range(m+1) if 0<=k+i<=n]
        if len(a)>1:tube(a,.0022,NET)
        a=[nt((k+m-i)/n,i/m) for i in range(m+1) if 0<=k+m-i<=n]
        if len(a)>1:tube(a,.0022,NET)
    tube([nt(i/30,0)+Vector((0,-.006,0)) for i in range(31)],.006,R)
    for i in range(6):
        o=sc.lathe('fl_',[(0,-.045),(.022,-.04),(.034,-.015),(.034,.015),(.022,.04),(0,.045)],FL,24);o.location=nt((i+.4)/6,0)+Vector((0,-.02,-.005));o.rotation_euler=(0,pi/2+rn.uniform(-.3,.3),0)
    # вяленая рыба на верёвке над печью
    SK=sc.NT('fish');tc=SK.n('ShaderNodeTexCoord');p=SK.n('ShaderNodeBsdfPrincipled');s=SK.n('ShaderNodeSeparateXYZ');SK.l(tc.outputs['Object'],s.inputs[0]);SK.l(SK.ramp(SK.math('MULTIPLY_ADD',s.outputs[0],16.,.5),[(.15,(.60,.52,.40)),(.5,(.34,.33,.30)),(.8,(.07,.08,.085))]),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.32;p.inputs['Metallic'].default_value=.35;vo=SK.n('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=190;SK.l(tc.outputs['Object'],vo.inputs['Vector']);SK.l(SK.bump(vo.outputs[0],.5,.002),p.inputs['Normal']);SK.l(p.outputs[0],SK.out.inputs[0])
    tube([(-1.32,1.36,2.33),(-.75,1.33,2.23),(-.15,1.36,2.33)],.004,R)
    for i,x in enumerate((-1.02,-.86,-.68,-.36,-.24)):
        z=2.27-.05*math.sin((x+1.3)/1.15*pi);L=.30*rn.uniform(.8,1.1)
        V=[];F=[];prof=[(0,.006),(.05,.022),(.18,.036),(.40,.047),(.62,.036),(.80,.017),(.88,.010),(.93,.030),(1.,.050)]
        for t,w in prof:
            for j in range(12):
                a=j/12*2*pi;V.append((math.cos(a)*w*L/.30,math.sin(a)*(w*.34 if t<.85 else .003),-t*L))
        F=[(i_*12+j,i_*12+(j+1)%12,(i_+1)*12+(j+1)%12,(i_+1)*12+j) for i_ in range(len(prof)-1) for j in range(12)]
        o=sc.obj('fish',V,F,SK.m);q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2;o.location=(x,1.33,z);o.rotation_euler=(rn.uniform(-.06,.06),rn.uniform(-.08,.08),rn.uniform(-.5,.5));tube([(x,1.34,z+.02),(x,1.33,z-.01)],.0025,R)
def toly():
    """общественная баня, Тольятти: битый кафель, ржавая труба, лозунги"""
    D=.75;W=(.70,.72,.66);W2=(.62,.67,.62)
    bd=[(2.12,2.20,(.05,.20,.24))]
    shell(tile('tb_','xz',W,W2,(.20,.17,.13),.15,.15,D,.13,.085,band=bd),tile('ts_','yz',W,W2,(.20,.17,.13),.15,.15,D,.13,.085,band=bd),tile('tf_','xy',(.30,.13,.075),(.22,.10,.06),(.08,.06,.05),.10,.10,.9,.2,.05),simple('ceil',(.50,.48,.40),.9,bumpk=.6,dirt=.95,dcol=(.17,.13,.08),scale=4))
    PB=simple('pblue',(.055,.20,.27),.38,bumpk=.35,dirt=.8,dcol=(.33,.20,.10),scale=11);CO=tile('tr_','xz',(.10,.30,.33),(.09,.26,.30),(.16,.14,.11),.10,.10,.7,.15,.10)
    paint(PB,'ub','lb','ub2','lf');kill('uf','up');z=.415;sc.rbox('uf',(.55,.62,.42),(1.5,.05,.86),CO,.004)
    WF=simple('wf',(.66,.66,.60),.45,bumpk=.5,dirt=.7,dcol=(.30,.20,.10),scale=10);cx,cz,w,h=sc.WIN;y=sc.WY-.05
    for s in(-1,1):
        sc.rbox('w1',(cx+s*(w/2+.02),y,cz),(.05,.06,h+.09),WF,.004);sc.rbox('w1',(cx,y,cz+s*(h/2+.02)),(w+.09,.06,.05),WF,.004)
    sc.rbox('w1',(cx+.05,y+.03,cz),(.024,.03,h),WF,.003);sc.rbox('w1',(cx,y+.03,cz+.08),(w,.03,.022),WF,.003);sc.rbox('w1',(cx,y-.05,cz-h/2-.03),(w+.16,.16,.03),WF,.004)
    RU=sc.metal('rpipe',(.20,.12,.08),.55,.95);GR=simple('gpipe',(.10,.24,.17),.4,bumpk=.3,dirt=.9,dcol=(.21,.075,.025),scale=14)
    tube([(-1.32,1.44,1.86),(-.05,1.44,1.86)],.026,GR);tube([(-.05,1.44,1.86),(-.02,1.44,1.80),(-.02,1.44,.9)],.026,GR);tube([(.52,1.44,2.45),(1.32,1.44,2.42)],.036,RU);tube([(.70,1.44,2.45),(.70,1.44,.95)],.020,RU);tube([(-1.32,1.40,2.62),(1.32,1.40,2.58)],.045,RU)
    q=sc.lathe('vent',[(.0,0),(.012,0),(.012,.05),(0,.05)],RU,16);q.location=(.70,1.42,1.62);q.rotation_euler=(pi/2,0,0);RD=simple('vred',(.45,.035,.02),.4,dirt=.6)
    tube([(.70+.055*math.cos(a/20*2*pi),1.365,1.62+.055*math.sin(a/20*2*pi)) for a in range(20)],.008,RD,cyc=True)
    for a in range(3):tube([(.70-.05*math.cos(a*pi/3),1.366,1.62-.05*math.sin(a*pi/3)),(.70+.05*math.cos(a*pi/3),1.366,1.62+.05*math.sin(a*pi/3))],.005,RD)
    paint(tile('tst','xz',(.60,.52,.38),(.52,.46,.36),(.16,.12,.09),.12,.12,.8,.2,.12),'br')
    lampkill();x=-.28
    sc.rbox('lt',(x,1.44,2.36),(.62,.07,.05),simple('lth',(.55,.55,.50),.5,dirt=.6),.006,(0,.07,0));o=sc.lathe('tubeL',[(.0,-.28),(.014,-.28),(.014,.28),(0,.28)],sc.emis('flu',(.80,1.,.82),13),24);o.location=(x,1.39,2.325);o.rotation_euler=(0,pi/2+.07,0);o.lightgroup='lamp'
    tube([(x-.3,1.40,2.38),(x-.36,1.42,2.5),(x-.33,1.42,2.6)],.005,simple('wire',(.02,.02,.02),.6))
    decal('s1_',['НЕ ПЛЕСКАТЬ!','АДМИНИСТРАЦИЯ'],(.27,1.505,1.62),.56,.25,(214,206,178),(150,24,16),(0,-.06,0),rust=.2)
    decal('s2_',['ВЕНИКИ В УНИТАЗ','НЕ БРОСАТЬ'],(.36,.592,.66),.52,.20,(226,220,196),(28,40,90),(0,.03,0),rust=.12)
    decal('s3_',['СЛАВА','АВТОВАЗУ'],(.93,1.505,1.66),.36,.25,(160,26,18),(236,214,150),(0,.05,0),rust=.15)
    # шайка
    AL=simple('alu',(.62,.62,.60),.35,1.,bumpk=.2,scale=20);q=sc.lathe('shaika',[(0,.0),(.12,.0),(.165,.10),(.172,.105),(.168,.108),(.158,.10),(.115,.008),(0,.008)],AL,48);q.location=(1.02,.80,.952)
def pane(x0,x1,z0,z1,y):
    """большое остекление: маска для живого вида из окна"""
    kill('pane');o=sc.obj('pane',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],sc.emis('pane',(1,1,1),1),False);o.lightgroup='mask';WINR[0]=(x0,x1,z0,z1,y)
    for l in [q for q in sc.S.objects if q.type=='LIGHT' and q.name.startswith('win')]:bpy.data.objects.remove(l,do_unlink=True)
    sc.light('AREA','winL',((x0+x1)/2,y-.03,(z0+z1)/2),(0,-.6,1.1),58,(1,1,1),'win',x1-x0,z1-z0)
WINR=[None]
def msk():
    """МОСКОВСКИЙ ЛЮКС: панорама во всю стену, чёрный мрамор с золотом, латунь"""
    MB=sc.NT('marb');g=MB.n('ShaderNodeNewGeometry');v=g.outputs['Position'];p=MB.n('ShaderNodeBsdfPrincipled');a=MB.noise(v,1.7,9,.62,1.9);b=MB.noise(v,4.2,8,.6,1.2);e=MB.math('MINIMUM',MB.math('ABSOLUTE',MB.math('SUBTRACT',a,.5)),MB.math('ADD',MB.math('ABSOLUTE',MB.math('SUBTRACT',b,.5)),.006))
    MB.l(MB.ramp(e,[(0,(.86,.58,.22)),(.005,(.50,.33,.14)),(.013,(.035,.032,.032)),(.05,(.012,.012,.014))]),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.08;p.inputs['Coat Weight'].default_value=.6;MB.l(p.outputs[0],MB.out.inputs[0]);MB=MB.m
    GO=sc.metal('brass',(.86,.60,.26),.18,.03);BK=simple('mblk',(.015,.015,.017),.30,.6);DW=sc.wood('dw',(.060,.032,.018),(.125,.070,.038),(.20,.120,.070),0,.35,crack=0,grain=.6);cw=sc.WIN;sc.WIN=(5,5,.1,.1);shell(BK,MB,tile('slate','xy',(.030,.030,.034),(.022,.022,.026),(.10,.07,.035),.60,.60,0,.08,mw=.003),BK);sc.WIN=cw;Y=sc.WY
    kill('W');sc.obj('W',[(-1.32,-2.75,0),(-1.32,Y+.3,0),(-1.32,Y+.3,2.86),(-1.32,-2.75,2.86)],[(0,1,2,3)],MB,False);sc.obj('W',[(1.32,-2.75,0),(1.32,Y+.3,0),(1.32,Y+.3,2.86),(1.32,-2.75,2.86)],[(0,1,2,3)],DW,False)
    sc.obj('W',[(-1.32,-2.75,0),(1.32,-2.75,0),(1.32,Y,0),(-1.32,Y,0)],[(0,1,2,3)],tile('slate2','xy',(.030,.030,.034),(.022,.022,.026),(.10,.07,.035),.60,.60,0,.08,mw=.003),False);sc.obj('W',[(-1.32,-2.75,2.86),(1.32,-2.75,2.86),(1.32,Y,2.86),(-1.32,Y,2.86)],[(0,1,2,3)],DW,False);sc.obj('W',[(-1.32,-2.75,0),(1.32,-2.75,0),(1.32,-2.75,2.86),(-1.32,-2.75,2.86)],[(0,1,2,3)],DW,False)
    pane(-1.32,1.32,.90,2.86,Y+.06);sc.rbox('mb',(0,Y+.02,.46),(2.64,.06,.90),MB,.002)
    for x in(-.86,-.20,.46,1.12):sc.rbox('mu',(x,Y+.02,1.88),(.022,.05,1.98),BK,.002);sc.rbox('mug',(x,Y-.006,1.88),(.006,.006,1.98),GO,.001)
    sc.rbox('mu',(0,Y+.02,.915),(2.64,.06,.03),GO,.002)
    AB=sc.wood('abachi',(.36,.205,.11),(.52,.33,.19),(.64,.44,.28),0,.32,crack=0.,grain=.7);paint(AB,'ub','lb','ub2','lf');kill('uf','up');sc.rbox('uf',(.55,.66,.42),(1.5,.03,.86),MB,.003);sc.rbox('ug',(.55,.555,.885),(1.5,.012,.016),GO,.002);sc.rbox('ug',(.1,-.475,.40),(2.5,.012,.016),GO,.002)
    kill('cg','cp','cv','dg','dh','s1','s2','s3','sb','df','pipe','pj');paint(MB,'br');x,y,D=sc.STX,sc.STY,st.DZ
    # каменка-колонна в латуни
    sc.rbox('sk',(x,y,.28+D),(.60,.50,.09),BK,.006);sc.rbox('sk',(x,y+.02,.76+D),(.60,.46,.17),BK,.006)
    for a in(-1,1):sc.rbox('sk',(x+a*.235,y,.50+D),(.13,.48,.42),BK,.006);sc.rbox('gk',(x+a*.166,y-.243,.49+D),(.010,.012,.345),GO,.002)
    sc.rbox('sk',(x,y+.20,.5+D),(.5,.05,.4),BK,.006);sc.rbox('gk',(x,y-.243,.662+D),(.342,.012,.010),GO,.002);sc.rbox('gk',(x,y-.243,.318+D),(.342,.012,.010),GO,.002)
    for i in range(23):
        for a in(-1,1):sc.rbox('gr',(x-.29+i*.0264,y+a*.238,.99+D),(.007,.007,.30),GO,.001)
    for i in range(18):
        for a in(-1,1):sc.rbox('gr',(x+a*.293,y-.225+i*.0264,.99+D),(.007,.007,.30),GO,.001)
    for zz in(.85,1.135):
        for a in(-1,1):sc.rbox('gr',(x,y+a*.238,zz+D),(.60,.014,.014),GO,.002);sc.rbox('gr',(x+a*.293,y,zz+D),(.014,.48,.014),GO,.002)
    lampkill();C=(1.,.66,.34);glow((.55,.60,.862),(1.46,.010,.010),C,18);glow((.1,-.47,.345),(2.4,.01,.010),C,9);glow((0,Y-.10,2.33),(2.5,.012,.010),C,14)
    for i,(xx,zz) in enumerate(((.10,2.02),(.27,2.16),(.44,1.98))):
        q=sc.lathe('drop',[(0,-.085),(.030,-.075),(.044,-.04),(.036,.01),(.014,.055),(.006,.09)],sc.emis('dg_%d'%i,(1,.72,.38),13),32);q.location=(xx,1.30,zz);q.lightgroup='lamp';tube([(xx,1.30,zz+.09),(xx,1.30,2.86)],.003,GO)
    # шампанское во льду
    GL=simple('bott',(.012,.045,.018),.08,coat=1.);q=sc.lathe('bot',[(0,0),(.040,.0),(.042,.02),(.042,.17),(.034,.215),(.016,.265),(.0145,.32),(0,.32)],GL,40);q.location=(1.05,.86,1.02);q.rotation_euler=(.10,.28,0);q=sc.lathe('foil',[(.0165,.262),(.0155,.322),(0,.328)],GO,32);q.location=(1.05,.86,1.02);q.rotation_euler=(.10,.28,0)
    q=sc.lathe('ved',[(0,.0),(.075,.0),(.095,.16),(.101,.165),(.097,.170),(.088,.16),(.07,.01),(0,.01)],sc.metal('silv',(.80,.80,.82),.12,.02),56);q.location=(1.06,.86,.955);rn=random.Random(5);IC=simple('icc',(.70,.84,.92),.08,coat=1.,sss=.5)
    for i in range(14):a=rn.uniform(0,6.28);d=.07*rn.random()**.5;sc.rbox('ic',(1.06+d*math.cos(a),.86+d*math.sin(a),.955+.150+rn.uniform(0,.02)),(.032,.030,.030),IC,.005,(rn.uniform(0,3),rn.uniform(0,3),0))
def gre():
    """терраса над Эгейским морем: белая аркада, дорические колонны, мрамор"""
    PL=simple('plast',(.80,.78,.73),.85,bumpk=.75,scale=2.6);BLU=(.018,.10,.36)
    TF=tile('gf','xy',(.60,.55,.46),(.50,.47,.42),(.30,.26,.20),.20,.20,.15,.25,off=.5)
    cw=sc.WIN;sc.WIN=(5,5,.1,.1);shell(PL,PL,TF,PL);sc.WIN=cw;MA=sc.NT('gm');g=MA.n('ShaderNodeNewGeometry');v=g.outputs['Position'];p=MA.n('ShaderNodeBsdfPrincipled');a=MA.noise(v,2.2,9,.6,1.8);MA.l(MA.ramp(MA.math('ABSOLUTE',MA.math('SUBTRACT',a,.5)),[(0,(.42,.44,.47)),(.03,(.68,.68,.67)),(.10,(.80,.78,.74))]),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.18;p.inputs['Subsurface Weight'].default_value=.3;p.inputs['Subsurface Radius'].default_value=(.02,.02,.02);MA.l(p.outputs[0],MA.out.inputs[0])
    kill('ub','uf','up','ub2','lb','lf');sc.rbox('ub',(.55,1.05,.925),(1.52,1.02,.055),MA.m,.015);sc.rbox('uf',(.55,1.10,.45),(1.48,.94,.90),PL,.02);sc.rbox('lb',(.1,-.02,.43),(2.5,1.0,.05),MA.m,.015);sc.rbox('lf',(.1,.02,.2),(2.46,.94,.42),PL,.02)
    # меандр
    from PIL import Image,ImageDraw
    U=140;im=Image.new('RGB',(U*8,U),(228,224,212));d=ImageDraw.Draw(im);B=(22,70,150)
    for i in range(8):
        x=i*U;pts=[(0,126),(112,126),(112,28),(38,28),(38,92),(78,92),(78,62)];d.line([(x+a,b) for a,b in pts],fill=B,width=14,joint='curve');d.line([(x+112,126),(x+140,126)],fill=B,width=14)
    d.rectangle((0,0,U*8,8),fill=B);d.rectangle((0,U-6,U*8,U),fill=B);im.save(G+'tex/meandr.png')
    N=sc.NT('mea');tc=N.n('ShaderNodeTexCoord');I=N.n('ShaderNodeTexImage');I.image=bpy.data.images.load(G+'tex/meandr.png');N.l(tc.outputs['UV'],I.inputs[0]);p=N.n('ShaderNodeBsdfPrincipled');N.l(I.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.15;N.l(p.outputs[0],N.out.inputs[0])
    def strip(a,b,z,h):
        L=(Vector(b)-Vector(a)).length;k=L/(h*8);sc.obj('mea',[(a[0],a[1],z),(b[0],b[1],z),(b[0],b[1],z+h),(a[0],a[1],z+h)],[(0,1,2,3)],N.m,False,[(0,0),(k,0),(k,1),(0,1)])
    Y=sc.WY-.026;strip((-1.32,Y+.0),(1.32,Y+.0),.88,.10);strip((-1.315,-2.7),(-1.315,Y),1.66,.10);strip((1.315,Y),(1.315,-2.7),1.66,.10);strip((-.21,.624),(1.29,.624),.70,.085);strip((-1.1,-.456),(1.3,-.456),.27,.07)
    # печь: белый купол-камин
    x,y,D=sc.STX,sc.STY,st.DZ;kill('cg','cp','cv','dg','dh','pipe','pj','s1','s2','s3','sb','df');f=y-.22
    paint(PL,'br');z0,z1,dw=.33+D,.65+D,.30;V=[];nn=24;R=.36
    sc.rbox('gs',(x-.24,y+.02,.50+D),(.18,.46,.50),PL,.03);sc.rbox('gs',(x+.24,y+.02,.50+D),(.18,.46,.50),PL,.03);sc.rbox('gs',(x,y+.02,.72+D),(.64,.48,.17),PL,.03);sc.rbox('gs',(x,y+.02,.15+D),(.66,.48,.36),PL,.03);sc.rbox('gs',(x,y+.22,.5+D),(.6,.05,.5),simple('soot',(.03,.025,.02),.9),.01)
    BT=simple('gblue',BLU,.25,coat=.5);
    for s in(-1,1):sc.rbox('gb',(x+s*.165,f-.012,.49+D),(.030,.03,.36),BT,.004)
    for zz in(.32,.66):sc.rbox('gb',(x,f-.012,zz+D),(.36,.03,.030),BT,.004)
    q=sc.lathe('basin',[(.0,.80),(.24,.80),(.30,.86),(.325,.95),(.335,.955),(.335,.975),(.305,.975),(.28,.88),(.22,.83),(0,.83)],MA.m,64);q.location=(x,y,D-.02);q.scale=(1,.86,1)
    # аркада на море вместо глухой стены
    for o in [q for q in sc.S.objects if q.name.startswith('W') and q.type=='MESH' and min((v.co.y for v in q.data.vertices),default=0)>1.3]:bpy.data.objects.remove(o,do_unlink=True)
    Y0=sc.WY;pane(-1.32,1.32,.90,2.86,Y0+.42);cxs=(-.88,-.14,.60,1.34);rr=.29;zs=1.86
    V=[];F=[]
    for c0 in cxs: # перемычка с арками
        n=28
        for i in range(n+1):
            a=pi*i/n;X=c0+rr*math.cos(a);Z=zs+rr*math.sin(a);b=len(V);V+=[(X,Y0-.06,Z),(X,Y0-.06,2.9),(X,Y0+.20,Z)]
            if i:F+=[(b-3,b-2,b+1,b),(b-3,b,b+2,b-1)]
        b=len(V);xl=c0-rr;xr=c0+rr
    sc.obj('ark',V,F,PL,False)
    for c0 in cxs:sc.rbox('ark',(c0+.37,Y0+.07,2.38),(.165,.26,1.04),PL,.004)
    sc.rbox('par',(0,Y0+.07,.50),(2.64,.26,.98),PL,.01);sc.rbox('par',(0,Y0+.05,1.0),(2.64,.32,.035),MA.m,.008)
    for c0 in cxs: # колонны с каннелюрами
        xx=c0+.37;q=sc.lathe('col',[(.082,0),(.080,.02),(.078,.40),(.066,.74),(.066,.76)],MA.m,96,lambda P,a,t:(P[0]*(1-.075*abs(math.sin(a*8))),P[1]*(1-.075*abs(math.sin(a*8))),P[2]));q.location=(xx,Y0+.05,1.02)
        q=sc.lathe('cap',[(.066,0),(.070,.01),(.095,.045),(.098,.055),(0,.055)],MA.m,64);q.location=(xx,Y0+.05,1.78);sc.rbox('cap',(xx,Y0+.05,1.853),(.205,.24,.035),MA.m,.005);q=sc.lathe('bas',[(0,0),(.10,0),(.104,.015),(.092,.032),(.084,.04)],MA.m,64);q.location=(xx,Y0+.05,1.012)
    # бугенвиллея справа вверху
    rn=random.Random(8);PK=[simple(f'pk{i}',c,.6,sss=.4) for i,c in enumerate(((.72,.03,.25),(.60,.02,.33),(.80,.09,.33)))];GN=simple('gn',(.05,.14,.03),.5);BR=simple('brn',(.10,.06,.035),.9)
    vs=[]
    for k in range(5):
        p_=Vector((1.26,1.36,2.44-.03*k));d=Vector((-1,-.10,-.10-.13*k)).normalized();a=[tuple(p_)]
        for i in range(16):d=(d+Vector((rn.gauss(0,.20),rn.gauss(0,.10),rn.gauss(-.07,.16)))).normalized();p_=p_+d*.048;p_.y=min(p_.y,1.44);a.append(tuple(p_));vs.append(p_.copy())
        tube(a,.004,BR)
    for mi,(mat,cnt,s) in enumerate(((PK[0],420,.026),(PK[1],320,.026),(PK[2],260,.024),(GN,330,.030))):
        V=[];F=[]
        for i in range(cnt):
            c=rn.choice(vs)+Vector([rn.gauss(0,.040) for _ in range(3)]);c.y=min(c.y,1.46);d=Vector([rn.gauss(0,1) for _ in range(3)]).normalized();e=d.cross(Vector([rn.gauss(0,1) for _ in range(3)])).normalized();g_=d.cross(e);s_=s*rn.uniform(.7,1.2);b=len(V);V+=[c,c+d*s_*.5+e*s_*.42+g_*s_*.15,c+d*s_,c+d*s_*.5-e*s_*.42+g_*s_*.15];F.append((b,b+1,b+2,b+3))
        sc.obj('bug',V,F,mat,False)
    AM=simple('amph',(.50,.20,.09),.7,bumpk=.3,scale=9);q=sc.lathe('amph',[(0,0),(.05,.0),(.062,.02),(.085,.07),(.125,.16),(.130,.23),(.105,.30),(.055,.35),(.042,.38),(.044,.43),(.062,.45),(.055,.455),(.036,.43)],AM,48);q.location=(1.06,1.18,.955)
    for s in(-1,1):tube([(1.06+s*(.045+.075*math.sin(pi*t/10)**.8),1.18,.955+.43-.17*t/10) for t in range(11)],.011,AM)
    BA=simple('bnd',BLU,.4)
    for zz in(.165,.235):q=sc.lathe('bnd',[(.1285,zz),(.1335,zz+.002),(.1335,zz+.014),(.1285,zz+.016)],BA,48);q.location=(1.06,1.18,.955)
    lampkill();q=sc.lathe('gl',[(0,-.07),(.045,-.06),(.062,-.01),(.05,.05),(.02,.075),(0,.075)],sc.emis('gb_',(1,.66,.34),22),32);q.location=(-.25,1.40,2.22);q.lightgroup='lamp';IR=simple('gir',(.03,.03,.03),.5,.8)
    for a in range(6):tube([(-.25+.07*math.cos(a*pi/3)*math.sin(t/8*pi)**.6,1.40+.07*math.sin(a*pi/3)*math.sin(t/8*pi)**.6,2.13+.18*t/8) for t in range(9)],.003,IR)
    tube([(-.25,1.40,2.31),(-.25,1.40,2.40),(-.25,1.53,2.40)],.006,IR)
def per():
    """деревенская банька в Переволоках: белёная печь, занавеска, веники под потолком"""
    A=simple('plb',(.17,.36,.47),.55,bumpk=.55,dirt=.9,dcol=(.42,.32,.20),scale=8);AY=simple('plb2',(.16,.34,.45),.55,bumpk=.55,dirt=.9,dcol=(.42,.32,.20),scale=8);G_=simple('gap',(.02,.013,.008),1.)
    shell(G_,G_,sc.wood('pf',(.12,.08,.05),(.27,.19,.12),(.40,.29,.19),1,.6,wet=.6),G_);cx,cz,w,h=sc.WIN;Y=sc.WY;rn=random.Random(6);z=.0;i=0
    while z<2.86:
        hh=rn.uniform(.125,.165)
        if abs(z+hh/2-cz)<h/2+hh/2:sg=((-1.32,cx-w/2-.01),(cx+w/2+.01,1.32))
        else:sg=((-1.32,1.32),)
        for a,b in sg:sc.rbox('pl',((a+b)/2,Y-.035+rn.uniform(-.004,.004),z+hh/2),(b-a,.03,hh-.005),A,.004,(0,rn.uniform(-.004,.004),0))
        for sx in(-1.31,1.31):sc.rbox('ply',(sx,-.6,z+hh/2),(.03,4.4,hh-.005),AY,.004)
        z+=hh
    for i in range(18):sc.rbox('cl',(-1.25+i*.15,-.6,2.84),(.143,4.4,.03),AY,.004)
    OL=sc.wood('old',(.21,.14,.085),(.42,.31,.20),(.58,.45,.31),0,.55,wet=.6,crack=.7);paint(OL,'ub','lb','ub2','lf','uf','up')
    # печь белёная
    WB=sc.NT('wb_');g=WB.n('ShaderNodeNewGeometry');v=g.outputs['Position'];s=WB.n('ShaderNodeSeparateXYZ');WB.l(v,s.inputs[0]);cb=WB.n('ShaderNodeCombineXYZ');WB.l(WB.math('ADD',s.outputs[0],s.outputs[1]),cb.inputs[0]);WB.l(s.outputs[2],cb.inputs[1]);b=WB.n('ShaderNodeTexBrick');WB.l(cb.outputs[0],b.inputs[0]);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.21;b.inputs['Row Height'].default_value=.072;b.inputs['Mortar Size'].default_value=.007;b.inputs['Mortar Smooth'].default_value=.6
    p=WB.n('ShaderNodeBsdfPrincipled');c=WB.mix(WB.ramp(WB.noise(v,5.5,9,.7),[(.58,0.),(.70,1.)]),(.74,.71,.64),(.38,.15,.08));c=WB.mix(WB.math('MULTIPLY',WB.ramp(WB.noise(v,2.4,6,.6),[(.45,0.),(.75,.5)]),1.),c,(.25,.20,.15));WB.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95;WB.l(WB.bump(WB.math('SUBTRACT',WB.math('MULTIPLY',WB.noise(v,30,6,.6),.5),b.outputs[1]),.7,.007),p.inputs['Normal']);WB.l(p.outputs[0],WB.out.inputs[0])
    x,y,D=sc.STX,sc.STY,st.DZ;paint(WB.m,'br','s1','s2','s3','sb');kill('cg','cp','cv');f=y-.23
    for a in(-1,1):sc.rbox('bw',(x+a*.265,y,.90+D),(.09,.50,.22),WB.m,.012)
    sc.rbox('bw',(x,y-.235,.86+D),(.60,.07,.14),WB.m,.012);sc.rbox('bw',(x,y+.24,1.6),(.66,.16,3.2),WB.m,.012);kill('pipe','pj')
    # занавески в красную клетку
    N=sc.NT('ging');tc=N.n('ShaderNodeTexCoord');u=N.n('ShaderNodeSeparateXYZ');N.l(tc.outputs['UV'],u.inputs[0]);sq=lambda o,k:N.math('GREATER_THAN',N.math('SINE',N.math('MULTIPLY',o,k)),0.);t=N.math('MULTIPLY',N.math('ADD',sq(u.outputs[0],62.),sq(u.outputs[1],75.)),.5);p=N.n('ShaderNodeBsdfPrincipled');cc=N.mix(t,(.82,.78,.70),(.62,.035,.03));N.l(cc,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95;tr=N.n('ShaderNodeBsdfTranslucent');N.l(cc,tr.inputs[0]);mx=N.n('ShaderNodeMixShader');mx.inputs[0].default_value=.45;N.l(p.outputs[0],mx.inputs[1]);N.l(tr.outputs[0],mx.inputs[2]);N.l(mx.outputs[0],N.out.inputs[0])
    for s in(-1,1):
        V=[];F=[];U=[];nx,nz=40,24
        for j in range(nz+1):
            for i in range(nx+1):
                a=i/nx;b_=j/nz;wd=(.13-.055*math.sin(pi*min(1,b_*1.25)));X=cx+s*(w/2+.055-a*wd);V.append((X,Y-.085+.012*math.sin(a*34+b_*2)*(.4+.6*b_),cz+h/2+.045-b_*(h+.03)));U.append((a*.5,b_))
        F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)];sc.obj('cur',V,F,N.m,True,U)
    tube([(cx-w/2-.09,Y-.085,cz+h/2+.05),(cx+w/2+.09,Y-.085,cz+h/2+.05)],.005,simple('rod',(.5,.4,.2),.4,.8))
    WW=simple('ww',(.62,.66,.64),.6,bumpk=.5,dirt=.5,scale=12)
    for a in(-1,1):sc.rbox('w1',(cx+a*(w/2+.02),Y-.05,cz),(.045,.05,h+.08),WW,.004);sc.rbox('w1',(cx,Y-.05,cz+a*(h/2+.02)),(w+.08,.05,.045),WW,.004)
    sc.rbox('w1',(cx,Y-.03,cz),(.020,.03,h),WW,.003);sc.rbox('w1',(cx,Y-.03,cz+.03),(w,.03,.018),WW,.003);sc.rbox('w1',(cx,Y-.08,cz-h/2-.035),(w+.16,.13,.03),WW,.004)
    # веники сушатся
    tube([(.48,1.36,2.47),(1.32,1.36,2.45)],.004,sc.linen((.5,.42,.28)))
    for i,xx in enumerate((.56,.74,.93,1.12)):
        sc.venik(Matrix.Translation((xx,1.36,2.32))@Matrix.Rotation(pi+(-.08,.05,-.03,.07)[i],4,'Y')@Matrix.Scale(.62,4),20+i,240)
    for m in bpy.data.materials:
        if m.name.startswith('leaf'):
            for n in m.node_tree.nodes:
                if n.type=='VALTORGB' and len(n.color_ramp.elements)==3 and n.color_ramp.elements[0].color[1]>.05:
                    for e,c in zip(n.color_ramp.elements,((.10,.11,.030),(.17,.17,.050),(.27,.24,.09))):e.color=(*c,1)
    # эмалированный таз и ковш на стене
    EN=simple('enam',(.72,.74,.72),.2,coat=.6);BE=simple('ebl',(.02,.06,.25),.25);q=sc.lathe('taz',[(0,.02),(.12,.02),(.17,-.045),(.185,-.05),(.18,-.055),(.16,-.04),(.115,.01),(0,.01)],EN,56);q.location=(1.02,Y-.075,1.62);q.rotation_euler=(pi/2,0,0);q=sc.lathe('tazr',[(.181,-.058),(.189,-.053),(.189,-.046),(.183,-.043)],BE,56);q.location=(1.02,Y-.075,1.62);q.rotation_euler=(pi/2,0,0)
ROOMS=dict(kola=kola,toly=toly,msk=msk,gre=gre,per=per)
def proxies():
    """невидимые тела: двое наверху и гость, дают тени на полки"""
    c=face.CH['tim']
    for s,at,seat,yaw in(('A',(*st.SLOT['A'],),.965,pi),('B',(*st.SLOT['B'],),.965,pi),('G',(0,-.20),.4525,pi)):
        ob,jp,M,P,RV,used=human.make('px'+s,.2,.3,.1,[],face.sitpose(),sc.linen((.5,.40,.34)));pel=np.array(jp['pelvis.L']);nr=(abs(P[:,0])<.2)&(P[:,1]<pel[1]+.1)&(P[:,1]>pel[1]-.2)&np.isin(np.arange(len(P)),used)
        ob.matrix_world=Matrix.Translation((at[0],at[1]-(.09 if s!='G' else 0),seat-P[nr,2].min()+.012))@Matrix.Rotation(yaw,4,'Z')@Matrix.Translation((0,-pel[1],0));ob.visible_camera=False
if __name__=='__main__':
    mode=sys.argv[1]
    for k in sys.argv[2:]:
        t=time.time();out=G+f'exr5/bg_{k}.exr'
        if mode=='all' and os.path.exists(out):continue
        st.begin(24,out);C=sc.S.cycles;C.adaptive_threshold=.04;C.max_bounces=4;C.diffuse_bounces=3;C.glossy_bounces=3;C.sample_clamp_indirect=2
        WINR[0]=None;ROOMS[k]()
        if WINR[0]:
            from bpy_extras.object_utils import world_to_camera_view as wc
            import json;bpy.context.view_layer.update();a0,a1,b0,b1,yy=WINR[0];p0=wc(sc.S,sc.S.camera,Vector((a0,yy,b1)));p1=wc(sc.S,sc.S.camera,Vector((a1,yy,b0)));fn=G+'winr.json';d=json.load(open(fn)) if os.path.exists(fn) else {};d[k]=[p0.x,1-p0.y,p1.x-p0.x,p0.y-p1.y];json.dump(d,open(fn,'w'));print(d)
        if mode=='test':
            st.png(f'/tmp/room_{k}.png',.35);C.samples=int(os.environ.get('SPP',14));sc.S.render.resolution_percentage=int(os.environ.get('PCT',45));bpy.ops.render.render(write_still=True)
        elif mode=='clean':
            if not os.path.exists(G+f'exr5/c6_{k}.exr'):prod.shoot(G+f'exr5/c6_{k}.exr',(0,0,1,1),15)
        elif mode=='patch':prod.shoot(G+f'exr5/pt_{k}.exr',(.0,.50,.40,.74),26)
        else:proxies();prod.shoot(out,(0,0,1,1),20)
        print('ROOM',k,round(time.time()-t),flush=True)
