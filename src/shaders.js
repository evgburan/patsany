// ---------- шейдеры ----------
const V_FULL='attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const NZ=`
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
`;
// v.y вверх, координаты кадра uv: (0,0) — левый верх
const F_SCENE=`precision highp float;varying vec2 v;
uniform vec4 uView;uniform float T;
uniform sampler2D bL,bW,bF,bA,gL,gW,gF,gA,gM,gK,uPaint,uFoam,uEx,uFx,uBr;uniform vec3 uBear;
uniform vec4 uReg;uniform vec3 cL,cW,cF;uniform float uHas,uBreath,uCold;
uniform vec4 uHit;uniform vec3 uSkin,uRobe;uniform vec4 uFace;uniform vec3 uXp;uniform vec2 uSway,uSt,uGp,uTurn;uniform float uLean;
uniform vec4 uWinR;uniform vec3 uS0,uS1,uTree;uniform vec4 uWth;uniform vec4 uDoor;uniform float uFire,uSteam,uHot;uniform vec3 uBurst;uniform float uExpo;
${NZ}
vec3 dec(vec3 c){return c*c;}
vec3 tone(vec3 x){x*=uExpo;x=max(x,0.);return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 view(vec2 q){ // вид за запотевшим стеклом
  vec2 f=q+ (vec2(n2(q*70.),n2(q*70.+9.))-.5)*.035;
  vec3 c=mix(uS1,uS0,smoothstep(.0,.95,1.-f.y));
  float hz=.60+.05*sin(f.x*5.+1.)+.03*sin(f.x*13.);
  float far=smoothstep(hz-.10,hz+.06,f.y+.12*fbm(vec2(f.x*9.,1.)));
  c=mix(c,mix(uS1,uTree,.55),far*.75);
  float tr=0.;for(int i=0;i<4;i++){float k=float(i);float x=.12+.27*k+.05*sin(k*7.);float w=(f.y-.18-.10*sin(k*3.7))*(.20+.05*sin(k*2.1));tr=max(tr,smoothstep(.05,-.05,abs(f.x-x+.05*(n2(vec2(f.y*16.,k*9.))-.5))-max(w,0.)*(.7+.6*n2(vec2(f.x*20.,f.y*24.+k)))));}
  c=mix(c,uTree*(.55+.5*n2(f*22.)),tr*.86);
  c=mix(c,uWth.x>.5?vec3(.78,.85,.98)*(.25+.75*uS1.b):uTree*.7,smoothstep(.80,.90,f.y+.02*n2(vec2(f.x*8.,3.))));
  c+=uWth.y*vec3(1.,.93,.78)*(.9*exp(-dot(f-vec2(.7,.22),f-vec2(.7,.22))*46.)+.35*exp(-dot(f-vec2(.7,.22),f-vec2(.7,.22))*8.));
  if(uWth.x>.5||uWth.z>.5){for(int i=0;i<3;i++){float k=float(i)+1.;vec2 g=q*vec2(7.,7.)*k;g.y-=T*(uWth.z>.5?9.:1.3)*(1.+.3*k)*.9;g.x+=sin(T*.6+k)*.5*uWth.x;vec2 id=floor(g),u=fract(g)-.5;float r=h2(id+k*17.);vec2 o=(vec2(h2(id+3.),h2(id+7.))-.5)*.6;vec2 d=u-o;if(uWth.z>.5)d.y*=.12;c+=step(.45,r)*smoothstep(.11,.02,length(d))*(uWth.z>.5?.10:.55)*(.3+uS1);}}
  // конденсат и потёки
  float mist=.45+.35*fbm(q*3.+2.);vec2 cr=abs(q-.5)*2.;mist+=.35*smoothstep(.55,1.05,max(cr.x,cr.y));
  float run=smoothstep(.62,.7,n2(vec2(q.x*26.,q.y*1.2+floor(T*.05))));mist*=1.-.7*run*step(.2,q.y);
  c=mix(c,(uS0+uS1)*.5+.04,clamp(mist,0.,.9)*.62);
  return c;}
float cat(float x){float s=fract(x*2.3+.13);return .010+.150*s*(1.-s);}
vec3 flame(vec2 q,float t){q.x+=.05*sin(q.y*9.+t*5.);
  float n=fbm(vec2(q.x*4.5,q.y*2.6+t*2.3))*.62+fbm(vec2(q.x*11.,q.y*5.+t*4.1))*.42;
  float f=smoothstep(.30,1.02,n+(q.y-.50)*1.05);
  vec3 c=vec3(1.25,.17,.012)*f+vec3(1.9,.72,.09)*smoothstep(.50,1.05,f+.02)+vec3(1.6,1.2,.55)*smoothstep(1.0,1.38,f+n*.35);
  float bed=smoothstep(.72,.92,q.y+.12*n2(vec2(q.x*12.,3.)));c=mix(c,vec3(1.5,.24,.03)*(.25+1.3*n2(q*vec2(16.,12.)+vec2(0.,t*.25))),bed*.85);
  return c;}
void main(){
  vec2 uv=vec2(uView.x+v.x*uView.z,uView.y+(1.-v.y)*uView.w);
  if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.){gl_FragColor=vec4(0.);return;}
  // марево над каменкой
  vec2 hs=uv-uSt+vec2(0.,.05);float hz=exp(-dot(hs*vec2(5.,3.),hs*vec2(5.,3.)))*step(uv.y,uSt.y+.03)*uHot;
  uv+=(vec2(n2(vec2(uv.x*30.,uv.y*22.+T*2.4)),n2(vec2(uv.x*30.+7.,uv.y*22.+T*2.6)))-.5)*.0055*hz;
  vec3 L=dec(texture2D(bL,uv).rgb),W=dec(texture2D(bW,uv).rgb)*1.5,F=dec(texture2D(bF,uv).rgb)*4.;
  vec4 A=texture2D(bA,uv);float depth=A.b;
  vec2 r=(uv-uReg.xy)/uReg.zw;vec3 skinAdd=vec3(0.);float body=0.;vec4 P=vec4(0.);vec2 rn=vec2(0.);vec3 foamC=vec3(0.);float fc=0.,fe=0.;vec3 M=vec3(0.);
  float win=0.,door=0.;
  float K=0.,sk=0.;
  if(uHas>0.&&r.x>0.&&r.x<1.&&r.y>0.&&r.y<1.){
    float w=smoothstep(0.,.05,r.y)*uHas;
    // дыхание, качание головы, дрожь от удара
    vec2 c0=vec2(.5,.72);float bz=exp(-dot((r-c0)*vec2(2.6,3.),(r-c0)*vec2(2.6,3.)));
    vec2 hc=(uFace.xy+uFace.zw*vec2(.5,.45)-uReg.xy)/uReg.zw;vec2 hq=(r-hc)*vec2(5.2,4.6);hq.y*=hq.y<0.?.62:1.;float hb=exp(-dot(hq,hq));
    vec2 rr=r+uGp-vec2(uLean*pow(max(0.,1.-r.y),1.3),0.)-(r-c0)*bz*uBreath*.014-vec2(0.,-.004*uBreath*bz)-uSway*hb;
    // поворот головы: центр лица едет сильнее, контур стоит
    vec2 hr=(r+uGp-vec2(uLean*.62,0.)-hc)*vec2(9.2,7.0);float hz2=max(0.,1.-dot(hr,hr));rr-=uTurn*hz2*hz2*(1.+.35*hz2);
    vec2 hd=r-uHit.xy;float hl=length(hd);rr+=normalize(hd+1e-4)*sin(hl*46.-uHit.z*34.)*exp(-hl*11.)*exp(-uHit.z*6.)*uHit.w*.008;
    rr=clamp(rr,.001,.999);
    vec3 l=dec(texture2D(gL,rr).rgb),n=dec(texture2D(gW,rr).rgb)*1.5,f=dec(texture2D(gF,rr).rgb)*4.;vec4 a=texture2D(gA,rr);M=texture2D(gM,rr).rgb;P=texture2D(uPaint,rr);K=texture2D(gK,rr).r*w;
    // мимика
    vec2 fq=(uReg.xy+rr*uReg.zw-uFace.xy)/uFace.zw;
    if(fq.x>0.&&fq.x<1.&&fq.y>0.&&fq.y<1.){vec2 fe2=smoothstep(vec2(0.),vec2(.13,.10),fq)*smoothstep(vec2(0.),vec2(.13,.07),1.-fq);float fw=fe2.x*fe2.y;vec2 cq=clamp(fq,.004,.996)/3.;
      float bw=fw*uXp.z*smoothstep(.17,.25,fq.y)*smoothstep(.50,.42,fq.y);float ew=fw*uXp.y;
      if(ew>.003){vec2 e0=cq+vec2(uXp.x/3.,0.);l=mix(l,dec(texture2D(uFx,e0).rgb),ew);n=mix(n,dec(texture2D(uFx,e0+vec2(0.,1./3.)).rgb)*1.5,ew);f=mix(f,dec(texture2D(uFx,e0+vec2(0.,2./3.)).rgb)*4.,ew);}
      if(bw>.003){l=mix(l,dec(texture2D(uFx,cq).rgb),bw);n=mix(n,dec(texture2D(uFx,cq+vec2(0.,1./3.)).rgb)*1.5,bw);f=mix(f,dec(texture2D(uFx,cq+vec2(0.,2./3.)).rgb)*4.,bw);}}
    l*=1.+.32*K;n*=1.+.25*K;float wb=max(K,w*smoothstep(.34,.66,r.y));L=mix(L,l,wb);W=mix(W,n,wb);F=mix(F,f,wb);depth=mix(depth,.95,K);rn=(a.rg*2.-1.)*w;body=M.g*w*(1.-M.b);sk=smoothstep(.70,.90,M.r/max(M.g,.05));M*=w;
    if(P.r>.03){vec2 pxr=rr*vec2(1080.,1183.);vec2 wq=pxr+18.*vec2(n2(pxr/60.),n2(pxr/60.+7.));vec3 f1=texture2D(uFoam,fract(wq/205.)).rgb;f1*=f1;float fv=P.r;
    vec2 lp=pxr/62.;float lump=n2(lp)*.65+n2(lp*2.1+3.)*.35,lx=n2(lp+vec2(.10,0.))*.65+n2(lp*2.1+3.+vec2(.21,0.))*.35-lump,ly=n2(lp+vec2(0.,.10))*.65+n2(lp*2.1+3.+vec2(0.,.21))*.35-lump;
    float px=1./120.,py=1./132.;float gx=texture2D(uPaint,rr+vec2(px,0.)).r-texture2D(uPaint,rr-vec2(px,0.)).r,gy=texture2D(uPaint,rr+vec2(0.,py)).r-texture2D(uPaint,rr-vec2(0.,py)).r;
    float th=fv*1.25+(lump-.5)*.40+(f1.g-.6)*.30;fc=smoothstep(.34,.48,th)*clamp(M.g*3.,0.,1.)*w;fe=smoothstep(.48,.95,th);
    foamC=mix(vec3(.50),vec3(1.06),f1)*(.84+.14*fe+clamp(-(lx+ly*1.9)*1.5,-.16,.14)+.20*clamp(-gx-gy*1.5,-1.,1.));}
  }
  float dn=0.;if(body>.01){vec2 du=vec2(uv.x+uv.y*.35,uv.y*1.5-uv.x*.3);dn=n2(du*vec2(230.,70.))*.45+n2(uv*vec2(420.,620.))*.30+fbm(uv*vec2(26.,38.))*.5;}
  vec3 mulc=vec3(1.);
  float dirt=smoothstep(.10,1.05,P.g*(.25+1.35*dn))*body;mulc*=mix(vec3(1.),mix(vec3(.20,.185,.175),vec3(.135,.205,.245),sk),dirt*.90);
  float red=P.a*body*sk;mulc*=mix(vec3(1.),vec3(1.12,.60,.54),clamp(red,0.,1.)*.75);
  mulc*=mix(vec3(1.),vec3(.80,.93,1.16),uCold*body);mulc*=mix(1.,.56,clamp(P.b,0.,1.)*body*(1.-sk));
  vec3 irr=min((L*cL+W*cW+F*cF)/(mix(uRobe,uSkin,sk)+.03),vec3(1.9));
  vec3 col=L*cL*mulc+W*cW*mulc+F*cF*mulc;
  // мокрый блеск с каплями
  float wet=clamp(P.b,0.,1.)*body*sk*(1.-dirt*.7);
  if(wet>.01){vec2 g=uv*vec2(150.,225.);vec2 id=floor(g),u=fract(g)-.5;vec2 o=(vec2(h2(id),h2(id+5.))-.5)*.5;float rs=.10+.24*h2(id+11.);float d=length((u-o)*vec2(1.,.8));float k=smoothstep(rs,rs*.55,d)*step(.42,h2(id+2.));
    float st=smoothstep(.60,.72,n2(vec2(uv.x*95.,uv.y*7.-T*.10)));
    vec3 N=normalize(vec3(rn+(u-o)*k*3.4+vec2((n2(uv*vec2(260.,40.))-.5)*st*.8,0.),.62));
    float s1=pow(max(dot(N,normalize(vec3(.42,.62,.66))),0.),60.),s2=pow(max(dot(N,normalize(vec3(-.75,-.25,.55))),0.),30.),s3=pow(max(dot(N,normalize(vec3(.25,.85,.2))),0.),24.);
    float br=.24+1.05*k+.22*st;col=mix(col,col*.80,wet*.8);
    col+=wet*br*(s1*cL*vec3(1.,.72,.45)*1.25+s2*cF*vec3(1.,.42,.12)*.9+s3*cW*.7);}
  col*=1.-.45*smoothstep(.0,.6,fc)*(1.-fc);vec3 ig=mix(irr,vec3(dot(irr,vec3(.33))),.38);col=mix(col,ig*foamC*.80+.012,fc*mix(.80,1.,fe));
  // окно и огонь (маски из рендера)
  vec2 wq=(uv-uWinR.xy)/uWinR.zw;if(wq.x>-.02&&wq.x<1.02&&wq.y>-.02&&wq.y<1.02){vec3 vw=view(clamp(wq,0.,1.));
    vec2 bq=vec2((wq.x-.5-uBear.x)/.92+.5,(wq.y-1.+uBear.y)/.83);if(uBear.y>.01&&bq.x>0.&&bq.x<1.&&bq.y>0.&&bq.y<1.){vec4 bt=texture2D(uBr,bq);vec3 bl=(uS0+uS1)*.55+.10+cL*.18;vw=mix(vw,mix(bt.rgb*bt.rgb*bl*1.15,(uS0+uS1)*.5,.025),bt.a);}
    col=mix(col,vw*1.15,A.r*(1.-K));}
  // гирлянда
  if(uv.y<.12){float wy=cat(uv.x);col*=1.-.75*smoothstep(.0016,.0007,abs(uv.y-wy));float id0=floor(uv.x/.040);
    for(int i=-1;i<2;i++){float id=id0+float(i);vec2 bp=vec2((id+.5)*.040,0.);bp.y=cat(bp.x)+.0075;vec2 bd2=(uv-bp)*vec2(1.,1.35);float d=length(bd2),m4=mod(id,4.);vec3 bc=m4<.5?vec3(1.,.10,.05):m4<1.5?vec3(.12,.9,.2):m4<2.5?vec3(.15,.35,1.):vec3(1.,.68,.12);
      float on=.30+.70*smoothstep(-.2,.6,sin(T*uBear.z+id*2.1));col=mix(col,bc*(.25+1.5*on)+.25*on,smoothstep(.0072,.0050,d));col+=bc*on*.34*exp(-d*d*1100.);}}
  vec2 dq=(uv-uDoor.xy)/uDoor.zw;if(dq.x>-.05&&dq.x<1.05&&dq.y>-.05&&dq.y<1.05)col=mix(col,flame(dq,T)*uFire,A.g*(1.-K));
  // угли в каменке
  vec2 sq=uv-uSt-vec2(0.,.055);col+=vec3(1.7,.30,.03)*uHot*.22*exp(-dot(sq*vec2(14.,26.),sq*vec2(14.,26.)))*smoothstep(.45,.75,n2(uv*vec2(60.,80.)))*(.75+.25*sin(T*3.))*(1.-K);
  // мужики на верхнем полке
  vec4 X4=texture2D(uEx,v);X4.a*=1.-K;col=mix(col,X4.rgb*X4.rgb*1.6/max(texture2D(uEx,v).a,.02),X4.a);depth=mix(depth,.5,X4.a);
  // объёмный пар: ближе к камере — гуще
  float dz=1.-clamp(depth,0.,1.);vec2 sp=vec2(uv.x*2.2,uv.y*3.1);
  float s1=fbm(sp*1.3+vec2(T*.035,T*.085)),s2=fbm(sp*2.6+vec2(-T*.05+s1*1.4,T*.15));
  float dens=(smoothstep(.32,.85,s1*.62+s2*.5))*(.20+.95*dz)*uSteam*(1.15-.55*uv.y);
  float bd=length((uv-uSt+vec2(0.,.02+.16*uBurst.y))*vec2(1.1,1.35));float bn=fbm(vec2(uv.x*7.,uv.y*9.+T*.9)+s2*2.);float bu=uBurst.x*exp(-bd*bd/(.022+.11*uBurst.y))*smoothstep(.22,.78,bn*.75+s2*.45);dens+=bu*1.5;
  dens=1.-exp(-dens*1.25);dens=min(dens,.88);
  vec3 sc=cL*vec3(.42,.32,.22)*(.55+.55*exp(-length(uv-vec2(.355,.03))*2.6))+cW*.24*exp(-length((uv-vec2(.63,.22))*vec2(1.3,1.))*2.5)+cF*vec3(.95,.36,.09)*.75*exp(-length(uv-vec2(.15,.66))*3.4);
  // лучи из окна
  vec2 sh=uv-vec2(.627,.07);float ang=atan(sh.x+.0001,sh.y);float ray=smoothstep(.42,.05,abs(ang+.50))*smoothstep(1.,.12,length(sh))*(.55+.7*n2(vec2(ang*24.,T*.12)))*step(0.,sh.y);
  col+=cW*ray*.045*(.5+uSteam)*(.6+.8*s2);
  col=mix(col,sc,dens);
  col=tone(col);gl_FragColor=vec4(sqrt(col),1.);}`;
const F_BRIGHT=`precision highp float;varying vec2 v;uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec3 s=texture2D(t,v+(vec2(float(x),float(y))-.5)*px).rgb;c+=s*s;}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(sqrt(c*smoothstep(.42,1.,l)),1.);}`;
const F_BLUR=`precision highp float;varying vec2 v;uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=float(i),g=exp(-k*k/14.);vec3 s=texture2D(t,v+d*k).rgb;c+=s*s*g;w+=g;}gl_FragColor=vec4(sqrt(c/w),1.);}`;
const F_FINAL=`precision highp float;varying vec2 v;uniform sampler2D t,b,b2,w;uniform vec4 uView,uBox;uniform float T,uDark,uFlash,uFrost,uAsp;uniform vec2 wpx;
${NZ}
void main(){vec2 q=(v-uBox.xy)/uBox.zw;bool in_=q.x>=0.&&q.x<=1.&&q.y>=0.&&q.y<=1.;vec3 c;
  if(in_){float a=texture2D(w,q).r,ax=texture2D(w,q+vec2(wpx.x,0.)).r-texture2D(w,q-vec2(wpx.x,0.)).r,ay=texture2D(w,q+vec2(0.,wpx.y)).r-texture2D(w,q-vec2(0.,wpx.y)).r;
    float m=smoothstep(.16,.40,a);vec2 n=vec2(ax,ay)*m;
    // иней по краям
    float fr=0.;if(uFrost>0.){vec2 cc=abs(q-.5)*2.;float e=max(cc.x,cc.y);vec2 fq=q*vec2(9.,19.);float ic=abs(fbm(fq+fbm(fq*2.)*1.3)-.47)*5.;ic=min(ic,abs(fbm(fq*2.7+4.)-.47)*6.);ic=clamp(ic,0.,1.);fr=smoothstep(.98-uFrost*.26,1.62-uFrost*.26,e+.30*(1.-ic))*min(uFrost*1.6,1.);n+=(vec2(n2(q*vec2(120.,240.)),n2(q*vec2(120.,240.)+3.))-.5)*fr*.05;}
    vec2 s=q-n*.085;c=texture2D(t,s).rgb;c*=c;
    vec3 N=normalize(vec3(-n*3.2,1.));float sp=pow(max(dot(N,normalize(vec3(.5,.7,.6))),0.),42.);float ed=length(n);
    c=mix(c,c*vec3(.93,1.,1.03)+.018,m);c+=m*(sp*vec3(1.,.86,.66)*.9+ed*.10);
    vec3 g=texture2D(b,s).rgb,g2=texture2D(b2,s).rgb;c+=g*g*.20+g2*g2*.26;c=mix(c,vec3(.80,.90,1.)*(.16+.78*dot(c,vec3(.33))),fr*.62);
  }else{vec2 s=clamp(q,vec2(0.),vec2(1.));s.x=q.x<0.?-q.x*.55:q.x>1.?1.-(q.x-1.)*.55:q.x;s=clamp(s+(vec2(h2(v*911.),h2(v*577.+3.))-.5)*vec2(.05,.035),.02,.98);vec3 g=vec3(0.);for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++){vec3 k=texture2D(t,s+vec2(float(i),float(j))*vec2(.022,.015)).rgb;g+=k*k;}c=g/49.*.34*smoothstep(1.6,0.,abs(q.x-.5)-.5);}
  float l=dot(c,vec3(.3,.6,.1));c=mix(c,c*vec3(1.05,1.,.93),.5);c=mix(vec3(l),c,1.06);c=mix(c,c*c*(3.-2.*c),.22);
  vec2 cc=v-.5;c*=1.-.55*dot(cc*vec2(min(uAsp,1.)*1.1,1.),cc*vec2(min(uAsp,1.)*1.1,1.))*1.6;
  c*=1.-uDark;c+=uFlash;c=sqrt(max(c,0.));c+=(h2(gl_FragCoord.xy*.013+fract(T)*7.)-.5)*.028;gl_FragColor=vec4(c,1.);}`;
// спрайты: инструменты, листья
const V_SPR='attribute vec2 p;uniform vec4 uM;uniform vec2 uO;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(mat2(uM.x,uM.y,uM.z,uM.w)*p+uO,0.,1.);}';
const F_SPR='precision highp float;varying vec2 v;uniform sampler2D t;uniform vec4 uC;uniform vec4 uRc;void main(){vec4 c=texture2D(t,uRc.xy+v*uRc.zw);gl_FragColor=vec4(c.rgb*uC.rgb*c.a,c.a)*uC.a;}';
const F_SHD='precision highp float;varying vec2 v;uniform sampler2D t;uniform vec4 uC;uniform vec4 uRc;void main(){float a=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)a+=texture2D(t,uRc.xy+clamp(v+vec2(float(i),float(j))*.022,0.,1.)*uRc.zw).a;a/=25.;gl_FragColor=vec4(0.,0.,0.,a*uC.a);}';
const V_PT='attribute vec4 a;uniform vec4 uView;uniform float uS;varying float k;void main(){gl_Position=vec4((a.x-uView.x)/uView.z*2.-1.,1.-(a.y-uView.y)/uView.w*2.,0.,1.);gl_PointSize=a.z*uS;k=a.w;}';
const F_PT='precision highp float;varying float k;void main(){vec2 q=gl_PointCoord*2.-1.;float d=dot(q,q);if(d>1.)discard;float h=(1.-d);gl_FragColor=vec4(h*h*k);}';
const F_PTC='precision highp float;varying float k;uniform vec3 uCol;void main(){vec2 q=gl_PointCoord*2.-1.;float d=dot(q,q);if(d>1.)discard;gl_FragColor=vec4(uCol*(1.-d)*k,(1.-d)*k*.2);}';

// двое на заднем плане: 8 кадров по кругу + неподвижные ноги, тот же релайт
const F_EX=`precision highp float;varying vec2 v;uniform vec4 uView;uniform sampler2D aL,aW,aF,aK,cL_,cW_,cF_,cK;uniform vec4 uRa,uRc;uniform vec2 uLg;uniform vec4 uSwy;uniform vec3 uFa,uFc,uL,uW,uF;
vec3 lit(sampler2D l,sampler2D w,sampler2D f,vec2 q){vec3 a=texture2D(l,q).rgb,b=texture2D(w,q).rgb,c=texture2D(f,q).rgb;return a*a*uL+b*b*1.5*uW+c*c*4.*uF;}
vec2 cell(vec2 q,float i){return (clamp(q,.003,.997)+vec2(mod(i,3.),floor(i/3.+.01)))/3.;}
vec4 one(sampler2D l,sampler2D w,sampler2D f,sampler2D k,vec4 R,float leg,vec3 fr,vec2 uv,vec2 sw){vec2 q=(uv-R.xy)/R.zw;float up=max(0.,1.-q.y);q+=vec2(sw.x*up*up,sw.y*up);if(q.x<0.||q.x>1.||q.y<0.||q.y>1.+leg)return vec4(0.);
  if(q.y>1.){vec2 c=cell(vec2(q.x,q.y-1.),8.);return vec4(lit(l,w,f,c),texture2D(k,c).r);}
  vec2 a=cell(q,fr.x),b=cell(q,fr.y);return mix(vec4(lit(l,w,f,a),texture2D(k,a).r),vec4(lit(l,w,f,b),texture2D(k,b).r),fr.z);}
void main(){vec2 uv=vec2(uView.x+v.x*uView.z,uView.y+(1.-v.y)*uView.w);vec4 A=one(aL,aW,aF,aK,uRa,uLg.x,uFa,uv,uSwy.xy),B=one(cL_,cW_,cF_,cK,uRc,uLg.y,uFc,uv,uSwy.zw);
  vec3 c=A.rgb+B.rgb*(1.-A.a);gl_FragColor=vec4(sqrt(clamp(c/1.6,0.,1.)),1.-(1.-A.a)*(1.-B.a));}`;
