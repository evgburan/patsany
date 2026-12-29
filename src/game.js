'use strict';
(function(){
const $=id=>document.getElementById(id);
const errBox=$('err');
function fail(e){errBox.style.display='block';errBox.textContent='Ошибка: '+((e&&e.message)||e)+'\n'+String((e&&e.stack)||'').split('\n').slice(0,4).join('\n');}
window.addEventListener('error',ev=>fail(ev.error||ev.message));
window.addEventListener('unhandledrejection',ev=>fail(ev.reason));
/*SHADERS*/
const A=/*ASSETS*/;
const META=/*META*/;
const VOICES=[/*VOICES*/];
const PHR=/*PHR*/;
const DEV=location.hash.indexOf('dev')>=0;

/* ============ гости ============ */
const G=[
 {id:'buran',name:'Буран',trait:'Хозяин бани. Очки за него двойные.',x2:true,order:['soap','venik','water'],need:7,skin:[.60,.34,.22],hi:['Ну что, мужики, начнём?','Легкого пару!']},
 {id:'kim',name:'Ким',trait:'Любит пожарче: держи от 85°.',lo:85,hiT:108,order:['venik','soap','water'],need:8,skin:[.50,.28,.165],hi:['Поддай как следует!','Чего так холодно?']},
 {id:'pasha',name:'Паша3000',trait:'Не лей воду на робо-руку: коротнёт!',robot:true,order:['soap','venik','water'],need:6,skin:[.62,.38,.27],hi:['Руку не мочить!','Обновился до 3000.']},
 {id:'danila',name:'Данила',trait:'Спина широкая, работы много.',order:['soap','venik','water'],need:9,skin:[.63,.37,.25],hi:['Там есть где развернуться.','Три сильнее!']},
 {id:'danila2',name:'Данила II',trait:'Второй сезон. Сначала веник, потом всё остальное.',order:['venik','soap','venik','water'],need:5,skin:[.64,.38,.265],hi:['Всё чётко, всё по кайфу.','Я тоже Данила.']},
 {id:'kirill',name:'Кирилл',trait:'Крепкий. Веником бей от души.',order:['soap','venik','water'],need:12,skin:[.48,.27,.155],hi:['Бей, не стесняйся.','Это всё? Сильнее!']},
 {id:'tim',name:'Тимур',trait:'Торопится, терпение короткое. Чаевые больше.',fast:true,tip:1.5,order:['soap','water','venik'],need:6,skin:[.63,.385,.27],hi:['Мужики, я на пять минут.','Чего там наверху?']},
];
const THEMES=[
 {name:'Летний полдень',L:[.92,.90,.88],W:[1.9,2.1,2.35],F:.85,s0:[.22,.48,.86],s1:[.80,.92,1.0],tree:[.07,.20,.04],wth:[0,.9,0,0],ex:1.0},
 {name:'Закат',L:[1.0,.94,.86],W:[2.0,.98,.46],F:1.0,s0:[.50,.25,.33],s1:[1.15,.50,.17],tree:[.07,.045,.03],wth:[0,1.3,0,0],ex:1.0},
 {name:'Зимняя ночь',L:[1.12,1.02,.92],W:[.30,.50,1.15],F:1.35,s0:[.012,.03,.10],s1:[.07,.13,.32],tree:[.02,.035,.075],wth:[1,.22,0,0],ex:1.06},
 {name:'Осенний дождь',L:[1.05,.97,.90],W:[1.0,1.15,1.35],F:1.1,s0:[.28,.33,.38],s1:[.55,.58,.58],tree:[.30,.13,.02],wth:[0,0,1,0],ex:1.02},
 {name:'Морозное утро',L:[.95,.92,.90],W:[1.9,1.9,2.2],F:1.05,s0:[.45,.60,.82],s1:[1.0,.80,.74],tree:[.20,.24,.32],wth:[1,.7,0,0],ex:1.0},
 {name:'Белая ночь',L:[1.02,.96,.90],W:[1.05,1.15,1.7],F:1.05,s0:[.20,.26,.48],s1:[.80,.55,.58],tree:[.035,.055,.06],wth:[0,.5,0,0],ex:1.02},
];
const TOOLN={soap:'Мочалка',venik:'Веник',water:'Ковш'};
const clamp=(x,a,b)=>x<a?a:x>b?b:x,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)],ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x);};
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}

/* ============ GL ============ */
const cv=$('cv');
const gl=cv.getContext('webgl',{alpha:false,antialias:false,depth:false,powerPreference:'high-performance',preserveDrawingBuffer:DEV});
if(!gl){fail('Браузер не дал WebGL. Открой ссылку в Safari или Chrome.');return;}
if(gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)<12){fail('Видеочип слишком старый для этой графики.');return;}
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();setTimeout(()=>location.reload(),300);});
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error('shader '+gl.getShaderInfoLog(o));return o;}
function prog(v,f){const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,v));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.bindAttribLocation(p,0,'p');gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error('link '+gl.getProgramInfoLog(p));
  const u={p};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name.replace('[0]','');u[a]=gl.getUniformLocation(p,a);}return u;}
const PS=prog(V_FULL,F_SCENE),PB=prog(V_FULL,F_BRIGHT),PG=prog(V_FULL,F_BLUR),PF=prog(V_FULL,F_FINAL),PR=prog(V_SPR,F_SPR),PH=prog(V_SPR,F_SHD),PT=prog(V_PT,F_PT),PC=prog(V_PT,F_PTC);
const quad=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,quad);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
const ptb=gl.createBuffer();
function useQuad(){gl.bindBuffer(gl.ARRAY_BUFFER,quad);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);}
function mkTex(w,h,data,filt){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,data||null);par(filt);return t;}
function par(f){gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,f||gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);}
function fbo(w,h){const t=mkTex(w,h),f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return {t,f,w,h};}
function bindT(u,i,t){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(u,i);}
function img(src){return new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error('картинка не загрузилась'));i.src=src;});}
function texOf(i,prem){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,i);par();return t;}
const blank=mkTex(1,1,new Uint8Array([0,0,0,255]));

/* ============ размеры ============ */
const PA=2/3;let W=1,H=1,box=[0,0,1,1],view=[0,0,1,1],q=1,fbS,fbB1,fbB2,fbC1,fbC2,fbW;
function freeF(o){if(o){gl.deleteTexture(o.t);gl.deleteFramebuffer(o.f);}}
function resize(){W=innerWidth;H=innerHeight;const a=W/H;
  if(a<=PA){box=[0,0,1,1];const w=a/PA;let x=.485-w/2;x=clamp(x,0,1-w);view=[x,0,w,1];}else{const bw=PA/a;box=[(1-bw)/2,0,bw,1];view=[0,0,1,1];}
  const dpr=Math.min(devicePixelRatio||1,2);cv.width=Math.round(W*dpr*Math.max(q,.75));cv.height=Math.round(H*dpr*Math.max(q,.75));
  const sw=Math.max(200,Math.round(Math.min(W*box[2]*dpr,1080*view[2])*q)),sh2=Math.max(300,Math.round(sw*(H*box[3])/(W*box[2])));
  [fbS,fbB1,fbB2,fbC1,fbC2,fbW].forEach(freeF);fbS=fbo(sw,sh2);const b=(k)=>fbo(Math.max(8,sw/k|0),Math.max(8,sh2/k|0));fbB1=b(4);fbB2=b(4);fbC1=b(12);fbC2=b(12);fbW=b(2);
  const st=$('stage');st.style.left=box[0]*W+'px';st.style.width=box[2]*W+'px';layoutUI();}
const toCss=(u,v)=>[(box[0]+(u-view[0])/view[2]*box[2])*W-box[0]*W,(v-view[1])/view[3]*H];
const toUV=(x,y)=>[view[0]+((x/W-box[0])/box[2])*view[2],view[1]+(y/H)*view[3]];
function layoutUI(){const p=META.photo,a=toCss(p[3][0],p[3][1]),b=toCss(p[2][0],p[2][1]);const pl=$('plate');pl.style.left=(a[0]+b[0])/2+'px';pl.style.top=(a[1]+b[1])/2+H*.012+'px';
  const s=toCss(META.stones[0]+.005,META.stones[1]+.01);const h=$('stones');h.style.left=clamp(s[0],34,1e4)+'px';h.style.top=s[1]+'px';
  const t=toCss(p[0][0],p[0][1]),bb=$('bub');bb.style.right=(box[2]*W-t[0]+16)+'px';bb.style.maxWidth=Math.max(96,t[0]-30)+'px';bb.style.top=Math.max(t[1]+(a[1]-t[1])*.40,$('patw').offsetTop+$('patw').offsetHeight+36)+'px';}

/* ============ краска на спине (CPU) ============ */
const PW=96,PHH=140,N=PW*PHH,foam=new Float32Array(N),dirt=new Float32Array(N),wet=new Float32Array(N),red=new Float32Array(N),mB=new Uint8Array(N),mS=new Uint8Array(N),mR=new Uint8Array(N),pbuf=new Uint8Array(N*4);
const REG=META.reg,ptex=mkTex(PW,PHH,pbuf);let backN=1;const bc=[.52,.55];const cellsB=[];
const inReg=(u,v)=>[(u-REG[0])/REG[2],(v-REG[1])/REG[3]];
function cell(u,v){const r=inReg(u,v),x=r[0]*PW|0,y=r[1]*PHH|0;return(x<0||y<0||x>=PW||y>=PHH||r[0]<0||r[1]<0)?-1:y*PW+x;}
function stamp(u,v,rad,fn){const r=inReg(u,v),cx=r[0]*PW,cy=r[1]*PHH,R=rad*PW,k=REG[3]*1.5/REG[2]*PW/PHH; // круг в пикселях кадра
  const y0=Math.max(0,cy-R/k-1|0),y1=Math.min(PHH-1,cy+R/k+1|0),x0=Math.max(0,cx-R-1|0),x1=Math.min(PW-1,cx+R+1|0);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const d=Math.hypot(x+.5-cx,(y+.5-cy)*k)/R;if(d<1){const i=y*PW+x;if(mS[i]>60)fn(i,1-d*d);}}}
function initPaint(im){const c=document.createElement('canvas');c.width=PW;c.height=PHH;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,PW,PHH);const d=x.getImageData(0,0,PW,PHH).data;cellsB.length=0;
  const sx=rnd(0,99),sy=rnd(0,99);const ns=(a,b)=>{const i=Math.floor(a),j=Math.floor(b),f=a-i,g=b-j,h=(p,q2)=>{const s=Math.sin(p*127.1+q2*311.7)*43758.5;return s-Math.floor(s);};const u=f*f*(3-2*f),w=g*g*(3-2*g);return lerp(lerp(h(i,j),h(i+1,j),u),lerp(h(i,j+1),h(i+1,j+1),u),w);};
  for(let i=0;i<N;i++){mB[i]=d[i*4];mS[i]=d[i*4+1];mR[i]=d[i*4+2];foam[i]=0;wet[i]=0;red[i]=0;const X=i%PW,Y=i/PW|0;const n=ns(X/9+sx,Y/11+sy)*.6+ns(X/4+sy,Y/4+sx)*.4;
    dirt[i]=(mS[i]>60&&mR[i]<90)?ss(.34,.86,n)*(.35+.65*mB[i]/255):0;
    if(mB[i]>130&&mS[i]>150&&mR[i]<60)cellsB.push(i);}
  backN=Math.max(1,cellsB.length);let a=0,b=0;for(const i of cellsB){a+=i%PW;b+=i/PW|0;}bc[0]=REG[0]+a/backN/PW*REG[2];bc[1]=REG[1]+b/backN/PHH*REG[3];}
function uploadPaint(){for(let i=0,j=0;i<N;i++,j+=4){pbuf[j]=foam[i]*255;pbuf[j+1]=dirt[i]*255;pbuf[j+2]=wet[i]*255;pbuf[j+3]=red[i]*255;}gl.bindTexture(gl.TEXTURE_2D,ptex);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,PW,PHH,gl.RGBA,gl.UNSIGNED_BYTE,pbuf);}

/* ============ звук ============ */
let ac=null,master,rev,muted=false;const vbuf=[];
function audio(){if(ac)return ac;const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;ac=new C();try{if(navigator.audioSession)navigator.audioSession.type='playback';}catch(e){}master=ac.createGain();master.gain.value=.9;const cmp=ac.createDynamicsCompressor();master.connect(cmp);cmp.connect(ac.destination);
  rev=ac.createConvolver();const L=ac.sampleRate*.7|0,b=ac.createBuffer(2,L,ac.sampleRate);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<L;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/L,3.2);}rev.buffer=b;const rg=ac.createGain();rg.gain.value=.22;rev.connect(rg);rg.connect(master);
  noiseB=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);const d=noiseB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  // гул огня
  const s=ac.createBufferSource();s.buffer=noiseB;s.loop=true;const f=ac.createBiquadFilter();f.type='lowpass';f.frequency.value=170;const g=ac.createGain();g.gain.value=.16;s.connect(f);f.connect(g);g.connect(master);s.start();
  loops.scrub=loop('bandpass',1700,.7);loops.pour=loop('bandpass',900,.5);
  VOICES.forEach(v=>{try{const bin=atob(v.split(',')[1]),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);const p=ac.decodeAudioData(u.buffer,x=>vbuf.push(x),()=>{});if(p&&p.catch)p.catch(()=>{});}catch(e){}});return ac;}
let noiseB;const loops={};
function loop(ty,fr,qq){const s=ac.createBufferSource();s.buffer=noiseB;s.loop=true;const f=ac.createBiquadFilter();f.type=ty;f.frequency.value=fr;f.Q.value=qq;const g=ac.createGain();g.gain.value=0;s.connect(f);f.connect(g);g.connect(master);g.connect(rev);s.start();return{f,g};}
function burst(o){if(!ac||muted)return;const T=ac.currentTime+(o.at||0),s=ac.createBufferSource();s.buffer=noiseB;const f=ac.createBiquadFilter();f.type=o.ty||'bandpass';f.frequency.setValueAtTime(o.f,T);if(o.f2)f.frequency.exponentialRampToValueAtTime(o.f2,T+o.d);f.Q.value=o.q||.8;const g=ac.createGain();g.gain.setValueAtTime(.0001,T);g.gain.exponentialRampToValueAtTime(o.v,T+(o.a||.004));g.gain.exponentialRampToValueAtTime(.0001,T+o.d);s.connect(f);f.connect(g);g.connect(master);g.connect(rev);s.start(T,Math.random());s.stop(T+o.d+.05);}
function tone(f,f2,d,v,ty,at){if(!ac||muted)return;const T=ac.currentTime+(at||0),o=ac.createOscillator(),g=ac.createGain();o.type=ty||'sine';o.frequency.setValueAtTime(f,T);o.frequency.exponentialRampToValueAtTime(f2,T+d);g.gain.setValueAtTime(.0001,T);g.gain.exponentialRampToValueAtTime(v,T+.008);g.gain.exponentialRampToValueAtTime(.0001,T+d);o.connect(g);g.connect(master);g.connect(rev);o.start(T);o.stop(T+d+.05);}
const snd={slap(p){burst({f:2300,f2:700,d:.13,v:.55*p,q:.6});burst({f:5200,d:.20,v:.20*p,ty:'highpass',at:.01});tone(170,70,.10,.35*p);for(let i=0;i<4;i++)burst({f:rnd(3000,7000),d:.04,v:.06,at:.03+i*.03});},
  hiss(){burst({f:5200,f2:2200,d:2.2,v:.34,ty:'highpass',a:.05});burst({f:900,f2:300,d:.9,v:.25,q:.4,a:.03});for(let i=0;i<9;i++)tone(rnd(300,700),rnd(120,260),.05,.05,'sine',.05+i*rnd(.04,.12));},
  splash(){burst({f:1300,f2:420,d:.7,v:.5,q:.4,a:.01});burst({f:4200,d:.5,v:.16,ty:'highpass',a:.02});},
  drop(){tone(rnd(700,1300),rnd(1500,2400),.05,.05);},ok(){[392,523,659,784].forEach((f,i)=>tone(f,f*1.003,.42,.10,'triangle',i*.075));},perfect(){tone(880,1320,.14,.09,'triangle');},
  bad(){tone(210,120,.28,.16,'sawtooth');},spark(){for(let i=0;i<7;i++){burst({f:rnd(3000,8000),d:.05,v:.3,q:3,at:i*.05});tone(rnd(90,140),60,.05,.18,'square',i*.05);}},door(){tone(95,55,.22,.4);burst({f:300,d:.18,v:.3,ty:'lowpass'});},
  crack(){burst({f:rnd(1400,4200),d:rnd(.015,.05),v:rnd(.03,.12),q:1.5});},clank(){[523,1180,1730].forEach(f=>tone(f,f*.98,.35,.06,'triangle'));},
  voice(){if(!ac||muted||!vbuf.length)return false;const s=ac.createBufferSource();s.buffer=pick(vbuf);s.connect(master);s.connect(rev);s.start();return true;}};
function vib(p){if(navigator.vibrate&&!muted)try{navigator.vibrate(p);}catch(e){}}

/* ============ состояние ============ */
let T=0,theme=THEMES[0],mode='load',guest=null,qGuests=[],gi=0,served=0,score=0,lives=3,combo=0,temp=72,pat=1,patMax=46,step=0,hits=0,tool='soap',has=0,steam=.35,burstA=0,burstT=9,frost=0,cold=0,dark=0,flash=0,hot=.4,prankIn=3+Math.floor(Math.random()*8),prank=null,best=0,timeIn=0,seen=0;
try{best=+localStorage.getItem('banya_best')||0;}catch(e){}
const hit={x:.5,y:.5,t:9,p:0},ptr={d:false,x:.6,y:.6,px:.6,py:.6,on:false,sp:0},tp={x:.80,y:.73,r:0,s:1};
const cur={L:[1,1,1],W:[1,1,1],F:1};
const water=[],leaves=[],sparks=[],flyL=[];let ladle=1,ring=0,venSw=9,hintT=0,stepDone=0,chatT=6,cracT=0;
const tex={},gt={};
const fmt=n=>Math.round(n).toLocaleString('ru-RU');

/* ============ интерфейс ============ */
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e;}
const btn={};['soap','venik','water'].forEach(k=>{const b=el('button','tool');b.dataset.k=k;b.setAttribute('aria-label',TOOLN[k]);const c=el('span','ic'),im=new Image();im.src=A.tools[k];im.alt='';c.appendChild(im);const r=document.createElementNS('http://www.w3.org/2000/svg','svg');r.setAttribute('viewBox','0 0 100 100');r.innerHTML='<circle class="bg" cx="50" cy="50" r="46"/><circle class="fg" cx="50" cy="50" r="46" pathLength="100"/>';b.append(r,c,el('span','tn',TOOLN[k]));b.addEventListener('pointerdown',e=>{e.stopPropagation();e.preventDefault();audio();if(ac&&ac.state==='suspended')ac.resume();setTool(k);});$('tools').appendChild(b);btn[k]=b;});
function setTool(k){tool=k;for(const n in btn)btn[n].classList.toggle('on',n===k);ptr.d=false;if(k==='water')snd.clank();}
function curStep(){return guest?guest.order[step]:null;}
let ringV=-1;function drawSteps(){for(const n in btn){const b=btn[n];b.classList.toggle('need',mode==='play'&&curStep()===n);}
  const o=$('order');o.textContent='';if(!guest)return;guest.order.forEach((k,i)=>{const d=el('span','st'+(i<step?' ok':i===step?' now':''),TOOLN[k]);o.appendChild(d);});}
function setRing(v){v=Math.round(clamp(v,0,1)*100);if(v===ringV)return;ringV=v;for(const n in btn)btn[n].querySelector('.fg').style.strokeDashoffset=100-(n===curStep()?v:0);}
let bubT=0;function say(t,d){const b=$('bub');b.textContent=t;b.classList.add('v');bubT=d||2.6;}
let toT=0;function chat(){const o=G.filter(g=>g!==guest),g=pick(o),t=$('toast');$('toimg').src=A.g[g.id].photo;$('toname').textContent=g.name;$('totxt').textContent=pick(PHR);t.classList.add('v');toT=3.2;}
function pop(txt,u,v,cls){const e=el('div','pop '+(cls||''),txt),p=toCss(u,v);e.style.left=clamp(p[0],60,box[2]*W-60)+'px';e.style.top=p[1]+'px';$('stage').appendChild(e);setTimeout(()=>e.remove(),1100);}
function hud(){$('score').textContent=fmt(score);const l=$('lives');l.textContent='';for(let i=0;i<3;i++)l.appendChild(el('i',i<lives?'':'off'));l.setAttribute('aria-label','Жизней: '+lives);}
let tShown=-1;function gauges(){const lo=guest&&guest.lo||68,hi=guest&&guest.hiT||98,p=x=>clamp((x-40)/80,0,1)*100;const t=Math.round(temp);if(t!==tShown){tShown=t;$('tnum').textContent=t+'°';$('mer').style.height=p(temp)+'%';$('zone').style.bottom=p(lo)+'%';$('zone').style.height=(p(hi)-p(lo))+'%';const ok=temp>=lo&&temp<=hi;$('therm').className=ok?'ok':temp<lo?'cold':'hotx';$('stones').classList.toggle('v',mode==='play'&&temp<lo+4);}
  $('pat').style.transform='scaleX('+clamp(pat,0,1).toFixed(3)+')';$('pat').className=pat<.25?'low':'';}
const inZone=()=>temp>=(guest.lo||68)&&temp<=(guest.hiT||98);

/* ============ ввод ============ */
cv.addEventListener('pointerdown',e=>{audio();if(ac&&ac.state==='suspended')ac.resume();if(mode!=='play'||prank)return;const p=toUV(e.clientX,e.clientY);ptr.x=ptr.px=p[0];ptr.y=ptr.py=p[1];
  const sx=(p[0]-META.stones[0])*1.0,sy=(p[1]-META.stones[1]-.01)*1.5;if(Math.abs(sx)<.115&&Math.abs(sy)<.12&&!onBack(p[0],p[1])){splashStones();return;}
  ptr.d=true;ptr.on=true;ptr.id=e.pointerId;try{cv.setPointerCapture(e.pointerId);}catch(_){}
  if(tool==='venik')swing();else if(tool!==curStep())wrong();});
cv.addEventListener('pointermove',e=>{const p=toUV(e.clientX,e.clientY);if(ptr.d||e.pointerType==='mouse'){ptr.x=p[0];ptr.y=p[1];ptr.on=true;}});
const up=()=>{ptr.d=false;};window.addEventListener('pointerup',up);window.addEventListener('pointercancel',up);window.addEventListener('blur',up);
cv.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault());
$('mute').addEventListener('click',()=>{audio();muted=!muted;$('mute').classList.toggle('off',muted);$('mute').setAttribute('aria-pressed',muted);if(master)master.gain.value=muted?0:.9;});
$('stones').addEventListener('pointerdown',e=>{e.stopPropagation();e.preventDefault();audio();splashStones();});
document.addEventListener('visibilitychange',()=>{if(ac){if(document.hidden)ac.suspend();else ac.resume();}last=performance.now();});
window.addEventListener('keydown',e=>{const k={1:'soap',2:'venik',3:'water'}[e.key];if(k)setTool(k);if(e.key===' '&&mode==='play')splashStones();});
function aim(u,v){if(onBack(u,v))return[u,v];for(const d of[.025,.05,.075])for(let i=0;i<10;i++){const a=i*.628,x=u+Math.cos(a)*d,y=v+Math.sin(a)*d*.67;if(onBack(x,y))return[x,y];}return null;}
function onBack(u,v){const c=cell(u,v);return c>=0&&mS[c]>120;}

/* ============ действия ============ */
let wrongT=0;function wrong(){if(wrongT>0||!curStep())return;wrongT=1.6;say({soap:'Сначала мочалкой!',venik:'Веником давай!',water:'Ополосни уже!'}[curStep()],1.6);const b=btn[curStep()];b.classList.remove('shake');void b.offsetWidth;b.classList.add('shake');}
let stT=0;function splashStones(){if(stT>0||mode!=='play'||prank)return;stT=.75;temp=Math.min(122,temp+15);burstA=1;burstT=0;snd.hiss();vib(18);const s=META.stones;for(let i=0;i<46;i++)water.push({x:s[0]+rnd(-.07,.07),y:s[1]-rnd(.10,.17),vx:rnd(-.05,.05),vy:rnd(.1,.4),r:rnd(.008,.017),l:rnd(.16,.30),k:0});
  if(temp>(guest.hiT||98)+6)say(pick(['Уши горят!','Дышать нечем!','Ты хоть бы плюнул!']),1.8);else if(Math.random()<.35)say(pick(['Во-о-от!','Напержено как-то…','Хорошо пошла!']),1.6);}
let pend=null;const RING=.92;function swing(){if(venSw<.24)return;venSw=0;pend=[ptr.x,ptr.y,Math.min(ring,RING-ring)/RING];}
function strike(x,y,ph){if(mode!=='play')return;const A2=aim(x,y),on=!!A2;if(on){x=A2[0];y=A2[1];}const perf=ph<.11,good=ph<.25;snd.slap(on?(perf?1:.75):.35);
  if(!on){pop('мимо',x,y,'dim');combo=0;return;}
  const r=inReg(x,y);hit.x=r[0];hit.y=r[1];hit.t=0;hit.p=perf?1:.7;vib(perf?[22]:[10]);
  for(let i=0;i<5;i++)stamp(x+rnd(-.05,.05),y+rnd(-.03,.03),rnd(.05,.09),(c,k)=>{red[c]=Math.min(1,red[c]+k*(perf?.26:.17));foam[c]*=1-.35*k;});
  for(let i=0;i<(perf?9:5);i++)flyL.push({x:x+rnd(-.05,.05),y:y+rnd(-.03,.03),vx:rnd(-.35,.35),vy:rnd(-.5,.05),a:rnd(0,6),va:rnd(-7,7),s:rnd(.017,.028),l:rnd(.7,1.4),i:Math.floor(Math.random()*4)});
  for(let i=0;i<(perf?3:2);i++){const lx=x+rnd(-.07,.07),ly=y+rnd(-.05,.05);if(onBack(lx,ly)&&leaves.length<44)leaves.push({x:lx,y:ly,a:rnd(0,6.3),s:rnd(.018,.028),i:Math.floor(Math.random()*4),v:0,o:1});}
  for(let i=0;i<10;i++)water.push({x:x+rnd(-.05,.05),y:y+rnd(-.03,.03),vx:rnd(-.4,.4),vy:rnd(-.5,.1),r:rnd(.003,.007),l:rnd(.3,.6),k:0});
  if(curStep()!=='venik'){wrong();return;}
  if(perf){hits+=1;combo++;snd.perfect();pop(combo>1?'Хлёстко ×'+combo:'Хлёстко!',x,y-.05,'gold');add(20+combo*5);}else if(good){hits+=.7;combo=0;pop('Норм',x,y-.05);add(8);}else{hits+=.35;combo=0;pop('Не в такт',x,y-.05,'dim');}
  if(hits>=guest.need)nextStep();}
function add(n){score+=n*(guest&&guest.x2?2:1)*(guest&&inZone()?1.5:1);$('score').textContent=fmt(score);}
function nextStep(){if(stepDone>0)return;add(60);stepDone=.7;snd.ok();step++;hits=0;combo=0;pop('Готово',.52,.52,'big');
  if(step>=guest.order.length){finish();return;}drawSteps();ringV=-1;setTimeout(()=>{if(mode==='play'){setTool(guest.order[step]);say({soap:'Теперь потри как следует.',venik:'Давай веником!',water:'Окати-ка!'}[guest.order[step]],1.8);}},420);}
function finish(){if(mode!=='play')return;mode='out';const b=Math.round(pat*200*(guest.tip||1));add(100+b);served++;hud();if(!snd.voice())snd.ok();vib([15,50,15]);say(pick(['Как заново родился!','С лёгким паром!','Ух, благодать!','Никому не расскажем.']),2.2);
  pop('С лёгким паром!',.52,.44,'big gold');burstA=1.15;burstT=0;setTimeout(()=>swap(false),1500);}
function leave(){if(mode!=='play')return;mode='out';lives--;hud();snd.bad();snd.door();say(pick(['Всё, я пошёл.','Не, так не пойдёт.','Недомыли!']),2);pop('Ушёл недомытым',.52,.44,'big dim');setTimeout(()=>lives<=0?over():swap(false),1500);}
async function swap(first){mode='swap';$('veil').classList.add('v');if(!first)snd.door();await wait(first?50:520);water.length=leaves.length=flyL.length=0;has=0;
  if(gi>=qGuests.length||!qGuests.length){const lastG=guest;qGuests=shuffle(G.slice());if(qGuests[0]===lastG)qGuests.push(qGuests.shift());gi=0;}
  guest=qGuests[gi++];let th;do{th=pick(THEMES);}while(th===theme);theme=th;cur.L=th.L.slice();cur.W=th.W.slice();cur.F=th.F;
  await loadGuest(guest);step=0;hits=0;combo=0;pat=1;timeIn=0;cold=0;frost=0;seen=0;temp=clamp(temp,64,92);patMax=Math.max(24,48*Math.pow(.955,served))*(guest.fast?.78:1);tShown=-1;ringV=-1;has=1;
  $('plate').textContent=guest.name;$('cimg').src=A.g[guest.id].photo;$('cname').textContent=guest.name;$('ctrait').textContent=guest.trait;$('ctheme').textContent=theme.name;const co=$('corder');co.textContent=guest.order.map(k=>TOOLN[k].toLowerCase()).join(', ');
  $('card').classList.add('v');$('veil').classList.remove('v');preload(qGuests[gi]);await wait(first?2300:1900);$('card').classList.remove('v');await wait(260);
  mode='play';setTool(guest.order[0]);drawSteps();ringV=-1;setRing(0);document.body.classList.add('playing');say(pick(guest.hi),2.2);chatT=rnd(6,10);
  if(--prankIn<=0){prankIn=3+Math.floor(Math.random()*8);prankAt=rnd(5,9);}}
let prankAt=0;const wait=ms=>new Promise(r=>setTimeout(r,ms));
/* МОСКОВСКИЙ ПРИКОЛ: гаснет свет, на гостя летит ведро ледяной воды, через 3 секунды всё возвращается */
function startPrank(){prank={t:0,s:0};ptr.d=false;burst({f:220,d:.5,v:.5,ty:'lowpass'});tone(120,40,.7,.35,'sawtooth');$('prank').classList.add('v');vib([40,60,40]);$('toast').classList.remove('v');$('bub').classList.remove('v');}
function runPrank(dt){const p=prank;p.t+=dt;dark=p.t<.22?p.t/.22*.92:p.t<1.3?.92:p.t<2.55?.92-.24*ss(1.3,1.6,p.t):Math.max(0,.68*(1-(p.t-2.55)/.45));
  if(p.t>1.35&&p.t<2.3){if(!p.s){p.s=1;snd.splash();snd.splash();snd.voice();vib([80]);}for(let i=0;i<34;i++)water.push({x:rnd(.30,.74),y:rnd(.24,.32),vx:rnd(-.12,.12),vy:rnd(.6,1.4),r:rnd(.008,.022),l:2,k:1});cold=Math.min(1,cold+dt*1.6);frost=Math.min(1,frost+dt*1.2);}
  if(p.t>=3){prank=null;dark=0;$('prank').classList.remove('v');for(let i=0;i<N;i++){foam[i]*=.1;dirt[i]*=.35;wet[i]=mS[i]>60?1:0;}leaves.length=0;temp=Math.max(46,temp-24);pat=Math.min(1,pat+.35);add(150);hintT=7;say(pick(['КТО ЭТО СДЕЛАЛ?!','Это лёд?! Вы чего?!','А-А-А! Мужики!']),2.4);pop('+150',.52,.5,'gold');}}
function over(){mode='over';document.body.classList.remove('playing');const nb=score>best;if(nb){best=score;try{localStorage.setItem('banya_best',Math.round(best));}catch(e){}}$('oscore').textContent=fmt(score);$('oserved').textContent=served;$('obest').textContent=nb?'Новый рекорд':'Рекорд: '+fmt(best);$('over').classList.add('v');snd.voice();}
function start(){audio();if(ac&&ac.state==='suspended')ac.resume();$('menu').classList.remove('v');$('over').classList.remove('v');score=0;lives=3;served=0;temp=76;qGuests=[];gi=0;guest=null;hud();swap(true).catch(fail);}
$('go').addEventListener('click',start);$('again').addEventListener('click',start);

/* ============ загрузка ============ */
const cache={};function preload(g){if(!g)return null;if(cache[g.id])return cache[g.id];const a=A.g[g.id];return cache[g.id]=Promise.all([a.lamp,a.win,a.fire,a.aux,a.mask,a.photo].map(img));}
async function loadGuest(g){const im=await preload(g);['lamp','win','fire','aux','mask','photo'].forEach((k,i)=>{if(gt[k])gl.deleteTexture(gt[k]);gt[k]=texOf(im[i]);});initPaint(im[4]);uploadPaint();for(const k in cache)if(k!==g.id&&!(qGuests[gi]&&qGuests[gi].id===k))delete cache[k];}

/* ============ симуляция ============ */
function scrub(dt){const dx=ptr.x-ptr.px,dy=(ptr.y-ptr.py)*1.5,d=Math.hypot(dx,dy);ptr.sp=lerp(ptr.sp,d/Math.max(dt,.001),.3);
  if(ptr.d&&onBack(ptr.x,ptr.y)&&d>.0004){const n=Math.min(12,Math.ceil(d/.012)),k0=(curStep()==='soap'?1:.3)*(inZone()?1.3:temp<(guest.lo||68)?.75:1);
    for(let i=1;i<=n;i++){const x=lerp(ptr.px,ptr.x,i/n),y=lerp(ptr.py,ptr.y,i/n);stamp(x,y,.125,(c,k)=>{const w=k*k0*Math.min(1,.26+d*3)/Math.sqrt(n);foam[c]=Math.min(1,foam[c]+w*.14);dirt[c]=Math.max(0,dirt[c]-w*.115);wet[c]=Math.min(1,wet[c]+w*.5);red[c]=Math.min(.35,red[c]+w*.01);});}
    for(let i=leaves.length-1;i>=0;i--){const l=leaves[i];if(Math.hypot(l.x-ptr.x,(l.y-ptr.y)*1.5)<.06){l.x+=dx*.8;l.y+=(ptr.y-ptr.py)*.8;if(Math.random()<.03)leaves.splice(i,1);}}
    if(Math.random()<.16)sparks.push({x:ptr.x+rnd(-.06,.06),y:ptr.y+rnd(-.04,.04),vx:rnd(-.12,.12),vy:rnd(-.18,0),r:rnd(.003,.007),l:rnd(.4,.9),L:1,c:1});}
  const v=ptr.d&&tool==='soap'&&onBack(ptr.x,ptr.y)?clamp(ptr.sp*.10,0,.30):0;if(loops.scrub){loops.scrub.g.gain.setTargetAtTime(v,ac.currentTime,.03);loops.scrub.f.frequency.setTargetAtTime(1000+ptr.sp*900,ac.currentTime,.03);}}
function pour(dt){const on=ptr.d&&tool==='water'&&ladle>0;if(on){ladle=Math.max(0,ladle-dt*.30);const n=9;for(let i=0;i<n;i++)water.push({x:tp.x-.035+rnd(-.022,.022),y:tp.y-.100+rnd(-.008,.016),vx:rnd(-.02,.06),vy:rnd(.25,.6),r:rnd(.007,.015),l:2.2,k:1});if(curStep()!=='water')wrong();}
  else if(ladle<1){ladle=Math.min(1,ladle+dt*(ptr.d&&tool==='water'?1.1:1.7));}
  if(loops.pour)loops.pour.g.gain.setTargetAtTime(on?.22:0,ac.currentTime,.05);}
let zapT=0;function simWater(dt){zapT-=dt;const m=water;for(let i=m.length-1;i>=0;i--){const w=m[i];w.l-=dt;if(w.l<=0||w.y>1.05){m[i]=m[m.length-1];m.pop();continue;}
    if(w.st){w.vy=lerp(w.vy,w.sv,dt*6);w.x+=(w.vx=lerp(w.vx,Math.sin(w.y*60+w.ph)*.05,dt*5))*dt;w.y+=w.vy*dt;w.r*=1-dt*.35;const c=cell(w.x,w.y);if(c<0||mS[c]<60){w.st=0;w.vy=.3;w.k=0;w.l=Math.min(w.l,.5);}else if(w.k)stamp(w.x,w.y,.034+w.r,(q2,k)=>{const f=dt*k;foam[q2]=Math.max(0,foam[q2]-f*9);dirt[q2]=Math.max(0,dirt[q2]-f*1.6);wet[q2]=Math.min(1,wet[q2]+f*9);red[q2]*=1-f*.25;});}
    else{w.vy+=2.6*dt;w.x+=w.vx*dt;w.y+=w.vy*dt;if(w.k){const c=cell(w.x,w.y);if(c>=0&&mS[c]>120&&Math.random()<dt*16){w.st=1;w.r*=rnd(.42,.8);w.sv=rnd(.22,.75);w.ph=rnd(0,6);w.l=rnd(.5,1.3);w.vy*=.3;
        if(guest&&guest.robot&&mR[c]>120&&!prank&&zapT<=0){zapT=1.5;snd.spark();flash=.35;pat-=.12;say('РУКУ НЕ МОЧИТЬ!!!',1.8);vib([30,30,30]);for(let j=0;j<40;j++)sparks.push({x:w.x,y:w.y,vx:rnd(-.6,.6),vy:rnd(-.8,.2),r:rnd(.002,.005),l:rnd(.2,.6),L:.5,c:0});}
        if(Math.random()<.25)m.push({x:w.x,y:w.y,vx:rnd(-.35,.35),vy:rnd(-.45,-.1),r:rnd(.002,.005),l:.5,k:0});}}}}
  if(m.length>1100)m.splice(0,m.length-1100);
  for(let i=leaves.length-1;i>=0;i--){const l=leaves[i];const c=cell(l.x,l.y);if(tool==='water'&&c>=0&&ptr.d&&Math.abs(l.x-ptr.x)<.07&&l.y>ptr.y-.06)l.v=lerp(l.v,.5,dt*4);else l.v*=1-dt*2;l.y+=l.v*dt;l.a+=l.v*dt*3;if(c<0||mS[c]<60||l.y>.80){l.o-=dt*3;if(l.o<=0)leaves.splice(i,1);}}
  for(let i=flyL.length-1;i>=0;i--){const l=flyL[i];l.l-=dt;if(l.l<=0){flyL.splice(i,1);continue;}l.vy+=1.1*dt;l.vx*=1-dt*1.6;l.vy*=1-dt*1.2;l.x+=l.vx*dt;l.y+=l.vy*dt;l.a+=l.va*dt;}
  for(let i=sparks.length-1;i>=0;i--){const s=sparks[i];s.l-=dt;if(s.l<=0){sparks.splice(i,1);continue;}s.vy+=(s.c?.35:1.6)*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;}}
function drip(dt){// пена медленно сползает, вода сохнет
  for(let y=PHH-1;y>0;y--)for(let x=0;x<PW;x++){const i=y*PW+x;if(foam[i-PW]>.72&&mS[i]>60){const f=foam[i-PW]*dt*.10;foam[i-PW]-=f;foam[i]=Math.min(1,foam[i]+f*.9);}wet[i]*=1-dt*.018;red[i]*=1-dt*.012;}}
let progT=0,prgs=0;function progress(){const s=curStep();if(!s)return 0;if(s==='venik')return hits/guest.need;let n=0;if(s==='soap'){for(const c of cellsB)if(foam[c]>.40&&dirt[c]<.30)n++;return n/backN/.80;}
  for(const c of cellsB)if(foam[c]<.22&&wet[c]>.3)n++;return n/backN/.80;}

/* ============ кадр ============ */
let last=performance.now(),fa=0,fn=0;
function step1(dt){T+=dt;ring=(ring+dt)%RING;venSw+=dt;if(pend&&venSw>=.07){const p=pend;pend=null;strike(p[0],p[1],p[2]);}hit.t+=dt;burstT+=dt;stT-=dt;wrongT-=dt;stepDone-=dt;flash=Math.max(0,flash-dt*2.2);burstA*=1-dt*.55;
  cracT-=dt;if(cracT<0){cracT=rnd(.05,.7);snd.crack();}
  if(bubT>0&&(bubT-=dt)<=0)$('bub').classList.remove('v');if(toT>0&&(toT-=dt)<=0)$('toast').classList.remove('v');
  const play=mode==='play';temp=Math.max(42,temp-dt*(play?1.55:.3)*(1+served*.02));hot=lerp(hot,clamp((temp-45)/60,0,1),dt*1.5);steam=lerp(steam,clamp((temp-50)/75,.10,.95)*.72+burstA*.25,dt*.8);
  if(!prank){cold=Math.max(0,cold-dt*.16);frost=Math.max(0,frost-dt*.30);}
  if(play){timeIn+=dt;if(prankAt>0&&timeIn>prankAt&&!prank){prankAt=0;startPrank();}
    if(prank)runPrank(dt);else{const lo=guest.lo||68,hi=guest.hiT||98;pat-=dt/patMax*(temp<lo-6?1.6:temp>hi+4?2:1);if(temp<lo-8&&hintT<=0){hintT=6;say(pick(['Холодно! Поддай!','Поддай ещё!','Парку бы…']),1.8);}hintT-=dt;
      if(tool==='soap')scrub(dt);else if(loops.scrub)loops.scrub.g.gain.setTargetAtTime(0,ac.currentTime,.03);pour(dt);
      progT-=dt;if(progT<=0){progT=.12;prgs=progress();setRing(prgs);if(prgs>=1&&curStep()!=='venik')nextStep();}
      if(pat<=0)leave();chatT-=dt;if(chatT<0){chatT=rnd(7,12);chat();}}
    gauges();}
  else{if(loops.scrub){loops.scrub.g.gain.setTargetAtTime(0,ac.currentTime,.05);loops.pour.g.gain.setTargetAtTime(0,ac.currentTime,.05);}}
  moveTool(dt);simWater(dt);dripT+=dt;if(dripT>.05){if(has)drip(dripT);dripT=0;}
  ptr.px=ptr.x;ptr.py=ptr.y;}
let dripT=0;
function mats(x,y,s,a,sq){const c=Math.cos(a)*s,d=Math.sin(a)*s,k=sq||1;return[[c*3/view[2],d*2/view[3],-d*k*3/view[2],c*k*2/view[3]],[(x-view[0])/view[2]*2-1,1-(y-view[1])/view[3]*2]];}
function spr(P,t,x,y,s,a,col,al,rc,sq){const m=mats(x,y,s,a,sq);gl.uniform4fv(P.uM,m[0]);gl.uniform2fv(P.uO,m[1]);gl.uniform4f(P.uC,col[0],col[1],col[2],al);gl.uniform4fv(P.uRc,rc||[0,0,1,1]);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);}
const pdat=new Float32Array(4*1400);
function points(list,P,target,mul,col){let n=0;for(const w of list){if(n>=1390)break;const j=n*4;pdat[j]=w.x;pdat[j+1]=w.y;pdat[j+2]=w.r*mul;pdat[j+3]=w.L?Math.min(1,w.l*3):Math.min(1,w.l*5)*.85;n++;}if(!n)return;gl.useProgram(P.p);if(col)gl.uniform3fv(P.uCol,col);gl.uniform4fv(P.uView,view);gl.uniform1f(P.uS,target.w/view[2]);gl.bindBuffer(gl.ARRAY_BUFFER,ptb);gl.bufferData(gl.ARRAY_BUFFER,pdat.subarray(0,n*4),gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,0,0);gl.drawArrays(gl.POINTS,0,n);}
function draw(dt){for(let i=0;i<3;i++){cur.L[i]=lerp(cur.L[i],theme.L[i],dt*3);cur.W[i]=lerp(cur.W[i],theme.W[i],dt*3);}cur.F=lerp(cur.F,theme.F,dt*3);
  const fl=1+.10*Math.sin(T*11.3)*Math.sin(T*7.1)+.07*Math.sin(T*23.7+1.3),lampF=1+.012*Math.sin(T*50)+(prank?0:0),fk=cur.F*(.40+.36*hot)*fl;
  uploadPaint();gl.disable(gl.BLEND);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbS.f);gl.viewport(0,0,fbS.w,fbS.h);gl.useProgram(PS.p);useQuad();const u=PS;
  bindT(u.bL,0,tex.lamp);bindT(u.bW,1,tex.win);bindT(u.bF,2,tex.fire);bindT(u.bA,3,tex.aux);bindT(u.gL,4,gt.lamp||blank);bindT(u.gW,5,gt.win||blank);bindT(u.gF,6,gt.fire||blank);bindT(u.gA,7,gt.aux||blank);bindT(u.gM,8,gt.mask||blank);bindT(u.uPaint,9,ptex);bindT(u.uFoam,10,tex.foam);bindT(u.uPhoto,11,gt.photo||blank);
  gl.uniform4fv(u.uView,view);gl.uniform1f(u.T,T);gl.uniform4fv(u.uReg,REG);gl.uniform3f(u.cL,cur.L[0]*lampF,cur.L[1]*lampF,cur.L[2]*lampF);gl.uniform3fv(u.cW,cur.W);gl.uniform3f(u.cF,fk,fk*.97,fk*.94);gl.uniform1f(u.uHas,has);gl.uniform1f(u.uBreath,Math.sin(T*1.55)+.25*Math.sin(T*3.1));gl.uniform1f(u.uCold,cold);
  gl.uniform4f(u.uHit,hit.x,hit.y,hit.t,hit.p);gl.uniform3fv(u.uSkin,guest?guest.skin:[.6,.4,.3]);gl.uniformMatrix3fv(u.uPH,false,META.ph);gl.uniform4fv(u.uWinR,META.winR);gl.uniform4fv(u.uDoor,META.doorR);gl.uniform3fv(u.uS0,theme.s0);gl.uniform3fv(u.uS1,theme.s1);gl.uniform3fv(u.uTree,theme.tree);gl.uniform4fv(u.uWth,theme.wth);
  gl.uniform1f(u.uFire,(.62+.5*hot)*fl);gl.uniform1f(u.uSteam,steam);gl.uniform1f(u.uHot,hot);gl.uniform3f(u.uBurst,burstA*Math.exp(-burstT*.35),Math.min(1.6,burstT*.55),0);gl.uniform1f(u.uExpo,theme.ex);
  gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  $('beat').classList.toggle('v',tool==='venik'&&curStep()==='venik'&&mode==='play'&&!prank);
  // предметы
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);const li=[.80*cur.L[0],.78*cur.L[1],.76*cur.L[2]];
  const lr=i=>[(i&1)*.5,(i>>1)*.5,.5,.5];
  if(leaves.length||flyL.length){gl.useProgram(PH.p);useQuad();bindT(PH.t,0,tex.leaf);leaves.forEach(l=>spr(PH,0,l.x+.003,l.y+.003,l.s*1.1,l.a,li,.40*l.o,lr(l.i)));gl.useProgram(PR.p);bindT(PR.t,0,tex.leaf);leaves.forEach(l=>spr(PR,0,l.x,l.y,l.s,l.a,li,l.o,lr(l.i)));flyL.forEach(l=>spr(PR,0,l.x,l.y,l.s*1.25,l.a,li,Math.min(1,l.l*3),lr(l.i),.35+.65*Math.abs(Math.cos(l.a*1.7))));}
  if(mode==='play'&&!prank)drawTool(dt,li);
  points(sparks.filter(s=>s.c),PC,fbS,1.6,[.75,.72,.68]);points(sparks.filter(s=>!s.c),PC,fbS,2.4,[1,.75,.35]);
  // вода
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbW.f);gl.viewport(0,0,fbW.w,fbW.h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.blendFunc(gl.ONE,gl.ONE);points(water,PT,fbW,2.5);gl.disable(gl.BLEND);useQuad();
  // свечение
  const pass=(P,src,dst,x,y)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,dst.f);gl.viewport(0,0,dst.w,dst.h);gl.useProgram(P.p);bindT(P.t,0,src.t);if(P.px)gl.uniform2f(P.px,1/src.w,1/src.h);if(P.d)gl.uniform2f(P.d,x,y);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);};
  pass(PB,fbS,fbB1);pass(PG,fbB1,fbB2,1/fbB1.w,0);pass(PG,fbB2,fbB1,0,1/fbB1.h);pass(PG,fbB1,fbC1,1.6/fbC1.w,0);pass(PG,fbC1,fbC2,0,1.6/fbC1.h);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);gl.useProgram(PF.p);bindT(PF.t,0,fbS.t);bindT(PF.b,1,fbB1.t);bindT(PF.b2,2,fbC2.t);bindT(PF.w,3,fbW.t);gl.uniform4fv(PF.uBox,box);gl.uniform1f(PF.T,T);gl.uniform1f(PF.uDark,dark);gl.uniform1f(PF.uFlash,flash);gl.uniform1f(PF.uFrost,frost);gl.uniform1f(PF.uAsp,W/H);gl.uniform2f(PF.wpx,1/fbW.w,1/fbW.h);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);}
function moveTool(dt){let tx=ptr.x,ty=ptr.y;if(!ptr.on){tx=.80;ty=.73;}const k=1-Math.pow(.0000005,dt);tp.x=lerp(tp.x,tx,k);tp.y=lerp(tp.y,ty,k);tp.r=lerp(tp.r||0,tool==='water'&&ptr.d&&ladle>0?1:0,1-Math.pow(.0005,dt));}
function drawTool(dt,li){let a=0,s=.09,t=tex[tool];let ox=0,oy=0,lift=.012;
  if(tool==='soap'){s=.082;a=Math.sin(tp.x*14)*.35+Math.sin(tp.y*17)*.25;lift=ptr.d?.004:.018;}
  else if(tool==='venik'){s=.215;const w=venSw<.07?venSw/.07:Math.exp(-(venSw-.07)*7);a=1.05-w*.55;ox=.055*(1-w*.6);oy=.055*(1-w);s*=1-.10*w;lift=.02*(1-w)+.004;
    // метроном-кольцо
    if(curStep()==='venik'){const el2=$('beat'),ph=ring/RING,p=toCss(ptr.on?ptr.x:bc[0],ptr.on?ptr.y:bc[1]);el2.style.transform='translate('+p[0]+'px,'+p[1]+'px)';$('beatr').style.transform='scale('+(1+1.5*(1-ph)).toFixed(3)+')';$('beatr').style.opacity=(.15+.85*ph).toFixed(2);}}
  else{s=.150;a=.06+tp.r*.50;ox=.085;oy=-.135-.012*tp.r;lift=.02;}
  
  const x=tp.x+ox,y=tp.y+oy;gl.useProgram(PH.p);useQuad();bindT(PH.t,0,t);spr(PH,0,x-lift*.8,y+lift*1.2,s*1.03,a,li,.42);gl.useProgram(PR.p);bindT(PR.t,0,t);spr(PR,0,x,y,s,a,li,1);}
let manual=false;function frame(now){const dt=clamp((now-last)/1000,.001,.05);last=now;try{fa+=now-(frame.p||now);frame.p=now;fn++;if(fn===70){const m=fa/fn;if(m>27&&q>.55&&!DEV){q*=.82;resize();}fa=0;fn=0;}
    if(!manual){step1(dt);draw(dt);}}catch(e){fail(e);return;}requestAnimationFrame(frame);}
/* ============ старт ============ */
(async function(){resize();window.addEventListener('resize',resize);hud();
  const b=A.bg;const im=await Promise.all([b.lamp,b.win,b.fire,b.aux,A.foam,A.tools.soap,A.tools.venik,A.tools.water,A.leaf].map(img));['lamp','win','fire','aux','foam','soap','venik','water','leaf'].forEach((k,i)=>tex[k]=texOf(im[i]));
  G.forEach(g=>{const i=new Image();i.src=A.g[g.id].photo;i.alt=g.name;$('mfaces').appendChild(i);});$('mbest').textContent=best?'Рекорд: '+fmt(best):'';
  gt.photo=texOf(await img(A.g[pick(G).id].photo));mode='menu';$('load').classList.remove('v');$('menu').classList.add('v');last=performance.now();requestAnimationFrame(frame);
  if(DEV)window.__b={dbg(){return{hits,combo,ring,on:onBack(ptr.x,ptr.y),p:[ptr.x,ptr.y],backN}},get s(){return{mode,step,prog:prgs,temp,pat,score,lives,served,hits,q,guest:guest&&guest.id,water:water.length};},prank(){startPrank();},setG(id){qGuests=[G.find(g=>g.id===id)].concat(shuffle(G.filter(g=>g.id!==id)));gi=0;},theme(i){theme=THEMES[i];},fill(){for(let i=0;i<N;i++)if(mS[i]>60){foam[i]=.9;dirt[i]=0;wet[i]=1;}},set(o){if('temp'in o)temp=o.temp;if('pat'in o)pat=o.pat;if('lives'in o)lives=o.lives;if('score'in o)score=o.score;},go(id){qGuests=[G.find(g=>g.id===id)].concat(shuffle(G.filter(g=>g.id!==id)));gi=0;return swap(true);},toCss,ring:()=>ring/RING,man(v){manual=v;},draw(){draw(.016);},
    sim(sec,kind){let n=0;const st0=step;for(;n<sec*60;n++){const t=n/60;if(kind==='soap'||kind==='water'){ptr.on=true;ptr.d=true;ptr.x=bc[0]+.125*Math.sin(t*(kind==='soap'?9:2.4));ptr.y=bc[1]+(kind==='soap'?-.12+.24*((t*.45)%1):-.17+.10*((t*.3)%1));}
      else if(kind==='venik'){ptr.on=true;if(ring<.017||ring>RING-.017){ptr.x=bc[0]+.08*Math.sin(n);ptr.y=bc[1]+.05*Math.cos(n*1.3);swing();}}else ptr.d=false;
      if(kind&&temp<76)splashStones();step1(1/60);if(kind&&(step!==st0||mode!=='play'))break;}ptr.d=false;return +(n/60).toFixed(2);}};
})().catch(fail);
})();
