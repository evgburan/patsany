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
const VOICES=[/*VOICES*/];const IVV={/*IVV*/};
const PHR=/*PHR*/;
const DEV=location.hash.indexOf('dev')>=0;

/* ============ гости ============ */
const G=[
 {id:'buran',name:'Буран',trait:'Хозяин бани. Очки за него двойные.',x2:true,order:['soap','venik','water'],need:16,skin:[0.6,0.36,0.25],robe:[0.52,0.1,0.06],hi:['Парьтесь, пацаны!','Ну что, мужики, начнём?']},
 {id:'kim',name:'Ким',trait:'Товарищ Ким. Любит пожарче: держи от 85°.',lo:85,hiT:108,order:['soap','venik','water'],need:18,skin:[0.62,0.375,0.255],robe:[0.16,0.3,0.52],hi:['Товарищи, начинаем.','Поддай как следует!']},
 {id:'pasha',name:'Паша3000',trait:'Железный человек, частично. Руку не мочить: коротнёт!',robot:true,order:['soap','venik','water'],need:16,skin:[0.64,0.41,0.3],robe:[0.62,0.43,0.1],hi:['Руку не мочить!','Обновился до 3000.']},
 {id:'danila',name:'Данила',trait:'Мысленно в Дублине. Размах большой, работы много.',order:['soap','venik','water'],need:20,skin:[0.66,0.41,0.3],robe:[0.38,0.6,0.62],hi:['Тёмного нет? Тогда пару.','Там есть где развернуться.']},
 {id:'kirill',name:'Кирилл',trait:'Самый компанейский. Любит, чтоб от души.',order:['soap','venik','water'],need:20,skin:[0.425,0.232,0.132],robe:[0.76,0.72,0.63],hi:['Здорово, пацаны!','О, вся банда тут!']},
 {id:'tim',name:'Тимур',trait:'Торопится, колено бережёт. Чаевые больше.',fast:true,tip:1.5,order:['soap','water','venik'],need:16,skin:[0.64,0.4,0.285],robe:[0.14,0.38,0.2],hi:['Салам, мужики! Я на пять минут.','На колено не лить!']},
];
const IVAN={id:'ivan',name:'Иван'};
// у каждого свой характер: хлёстко, жарко, холодно, конец, ушёл, в лёд, сзади
const TALK={
 buran:{hit:['Вот это по-нашему!','Хозяин одобряет!'],end:['С меня чай!','Парьтесь, пацаны. Всех люблю.'],go:['Я тут хозяин, а меня недомыли!'],ice:['Кто воду трогал?! Моя баня!'],bg:['Парьтесь, пацаны!','Всех люблю.','Всех люблю. Не геи, если что.','Чаю кому?','Баня моя, правила мои.']},
 kim:{hit:['Одобряю!','Принято единогласно!'],end:['Народ доволен.','Прошу занести в протокол: хорошо.'],go:['Вопрос снят с повестки.'],ice:['Кто голосовал за лёд?!'],bg:['Нет, другой Ким.','Товарищи, аплодисменты.','План по пару перевыполнен.','Слушайте, что расскажу…']},
 pasha:{hit:['Датчики в норме!','Урон поглощён.'],end:['Прошивка обновлена.','Паша3001 готов!'],go:['Ошибка 404: веник не найден.'],ice:['КОРОТИТ! КОРОТИТ!'],bg:['Хром не ржавеет. Почти.','Заряд 87 процентов.','Вторую руку тоже закажу.','Масло или мыло? Масло.','Проснись, самурай, баня стынет.']},
 danila:{hit:['Во! Большой палец вверх!','Ха-ха-ха, ещё!'],end:['Пинту этому мастеру!','Как в Дублине, только жарко.'],go:['В Дублине бы домыли.'],ice:['Ирландский дождик пошёл!'],bg:['Пена должна отстояться.','Это не пиво, это Ирландия.','В Дублине тоже сыро.','Очки запотели, кто здесь?']},
 kirill:{hit:['Во, красавчик!','Давай-давай, хорошо идёт!'],end:['Ну всё, теперь за стол!','Красота, пацаны!'],go:['Ладно, посидим в другой раз.'],ice:['О, взбодрило! Кто следующий?'],bg:['Ну что, все в сборе?','Кому подлить?','Двигайтесь, места всем хватит.','Давайте на выходные ещё раз!','А давайте споём?','Кто голодный? Я пожарю.','Жена отпустила до десяти.']},
 tim:{hit:['Яхшы! Ещё!','Ого! Только не колено!'],end:['Рахмат, мужики!','С меня чак-чак!'],go:['Мужики, я опаздываю!'],ice:['АААА! КОЛЕНО!'],bg:['Чак-чак кто будет?','Чай с молоком есть?','Колено ноет. К дождю.','Моцик у бани, гляньте, стоит?','Завёл, поехал, упал. Классика.']},
 ivan:{bg:['На Кольском и не так парят!','Полотенце? Щас узнаешь.','Вода плюс четыре. Тёплая.','Красота, мужики!','Сияние видали?','Жару мало. Исправим.']}};
const byId=id=>id==='ivan'||id==='ivanp'?IVAN:G.find(g=>g.id===id),ROW={A:['buran','pasha','kirill'],B:['kim','danila','tim']},PER={buran:4.4,pasha:3.4,kirill:1.5,kim:3.6,danila:2.3,tim:4.8,ivan:2.6,ivanp:.55};
const THEMES=[ // пять бань, в каждой своя погода; L — цвет лампы
 {pl:0,name:'Кольский сруб, полярная ночь',L:[1.12,1.02,.92],W:[.30,.62,.95],F:1.35,s0:[.010,.022,.075],s1:[.05,.11,.24],tree:[.02,.03,.06],wth:[1,0,0,1],ex:1.08},
 {pl:0,name:'Кольский сруб, белая ночь',L:[1.02,.96,.90],W:[1.35,1.05,1.0],F:1.05,s0:[.22,.36,.62],s1:[1.05,.72,.42],tree:[.06,.075,.07],wth:[0,.5,0,0],ex:1.02},
 {pl:1,name:'Тольятти, общественная, дождь',L:[.86,1.0,.90],W:[.95,1.1,1.3],F:1.0,s0:[.28,.33,.38],s1:[.55,.58,.58],tree:[.2,.16,.1],wth:[0,0,1,0],ex:.98},
 {pl:1,name:'Тольятти, общественная, вечер',L:[.92,1.05,.90],W:[.35,.42,.85],F:1.1,s0:[.03,.045,.11],s1:[.17,.14,.20],tree:[.05,.05,.07],wth:[1,0,0,0],ex:1.0},
 {pl:2,name:'Московский люкс, ночь',L:[1.22,1.02,.86],W:[.45,.55,1.15],F:1.25,s0:[.02,.03,.09],s1:[.20,.13,.20],tree:[.02,.03,.06],wth:[0,0,0,0],ex:1.22},
 {pl:2,name:'Московский люкс, закат',L:[1.15,1.0,.88],W:[1.9,1.0,.60],F:1.1,s0:[.30,.24,.42],s1:[1.15,.55,.28],tree:[.05,.045,.06],wth:[0,1.0,0,0],ex:1.18},
 {pl:3,name:'Греция, полдень у моря',L:[.98,.95,.90],W:[1.8,2.0,2.2],F:.85,s0:[.08,.36,.90],s1:[.70,.90,1.05],tree:[.07,.20,.04],wth:[0,.9,0,0],ex:1.0},
 {pl:3,name:'Греция, закат',L:[1.0,.92,.82],W:[1.9,1.0,.55],F:1.0,s0:[.42,.26,.44],s1:[1.20,.58,.26],tree:[.07,.045,.03],wth:[0,1.3,0,0],ex:1.0},
 {pl:4,name:'Переволоки, лето на Волге',L:[.94,.90,.84],W:[1.8,2.0,2.1],F:.9,s0:[.22,.48,.86],s1:[.80,.92,1.0],tree:[.05,.14,.03],wth:[0,.9,0,0],ex:1.0},
 {pl:4,name:'Переволоки, вечер на Волге',L:[1.0,.92,.82],W:[1.9,1.0,.5],F:1.1,s0:[.42,.26,.36],s1:[1.12,.56,.22],tree:[.06,.075,.02],wth:[0,1.2,0,0],ex:1.0},
];
const PLACES=['kola','toly','msk','gre','per'];let plBag=[],plNow=0;
function nextTheme(){if(!plBag.length){plBag=shuffle([0,1,2,3,4]);if(plBag[0]===plNow)plBag.push(plBag.shift());}const p=plBag.shift();return pick(THEMES.filter(t=>t.pl===p));}
const TOOLN={soap:'Мочалка',venik:'Веник',water:'Ковш'};
const clamp=(x,a,b)=>x<a?a:x>b?b:x,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)],ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x);};
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}

/* ============ GL ============ */
const cv=$('cv');
const gl=cv.getContext('webgl',{alpha:false,antialias:false,depth:false,powerPreference:'high-performance',preserveDrawingBuffer:DEV});
if(!gl){fail('Браузер не дал WebGL. Открой ссылку в Safari или Chrome.');return;}
if(gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)<15){fail('Видеочип слишком старый для этой графики.');return;}
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();setTimeout(()=>location.reload(),300);});
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error('shader '+gl.getShaderInfoLog(o));return o;}
function prog(v,f){const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,v));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.bindAttribLocation(p,0,'p');gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error('link '+gl.getProgramInfoLog(p));
  const u={p};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name.replace('[0]','');u[a]=gl.getUniformLocation(p,a);}return u;}
const PS=prog(V_FULL,F_SCENE),PB=prog(V_FULL,F_BRIGHT),PG=prog(V_FULL,F_BLUR),PF=prog(V_FULL,F_FINAL),PR=prog(V_SPR,F_SPR),PH=prog(V_SPR,F_SHD),PT=prog(V_PT,F_PT),PC=prog(V_PT,F_PTC),PE=prog(V_FULL,F_EX);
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
const PA=2/3;let W=1,H=1,box=[0,0,1,1],view=[0,0,1,1],q=1,fbS,fbB1,fbB2,fbC1,fbC2,fbW,fbE;
function freeF(o){if(o){gl.deleteTexture(o.t);gl.deleteFramebuffer(o.f);}}
function resize(){W=innerWidth;H=innerHeight;const a=W/H;
  if(a<=PA){box=[0,0,1,1];const w=a/PA;let x=.522-w/2;x=clamp(x,0,1-w);view=[x,0,w,1];}else{const bw=PA/a;box=[(1-bw)/2,0,bw,1];view=[0,0,1,1];}
  const dpr=Math.min(devicePixelRatio||1,2);cv.width=Math.round(W*dpr*Math.max(q,.75));cv.height=Math.round(H*dpr*Math.max(q,.75));
  const sw=Math.max(200,Math.round(Math.min(W*box[2]*dpr,1080*view[2])*q)),sh2=Math.max(300,Math.round(sw*(H*box[3])/(W*box[2])));
  [fbS,fbB1,fbB2,fbC1,fbC2,fbW,fbE].forEach(freeF);fbS=fbo(sw,sh2);fbE=fbo(sw,sh2);const b=(k)=>fbo(Math.max(8,sw/k|0),Math.max(8,sh2/k|0));fbB1=b(4);fbB2=b(4);fbC1=b(12);fbC2=b(12);fbW=b(2);
  const st=$('stage');st.style.left=box[0]*W+'px';st.style.width=box[2]*W+'px';layoutUI();}
const toCss=(u,v)=>[(box[0]+(u-view[0])/view[2]*box[2])*W-box[0]*W,(v-view[1])/view[3]*H];
const toUV=(x,y)=>[view[0]+((x/W-box[0])/box[2])*view[2],view[1]+(y/H)*view[3]];
function layoutUI(){const s=toCss(META.stones[0]+.03,META.stones[1]-.01);const h=$('stones');h.style.left=clamp(s[0],46,1e4)+'px';h.style.top=s[1]+'px';
  const f=toCss(.655,.50),bb=$('bub');f[0]=Math.min(f[0],(box[0]+box[2])*W-128);bb.style.left=f[0]+'px';bb.style.maxWidth=Math.max(120,Math.min(230,box[2]*W-f[0]-8))+'px';bb.style.top=f[1]+'px';}

/* ============ краска на спине (CPU) ============ */
const PW=120,PHH=132,N=PW*PHH,foam=new Float32Array(N),dirt=new Float32Array(N),wet=new Float32Array(N),red=new Float32Array(N),mB=new Uint8Array(N),mS=new Uint8Array(N),mR=new Uint8Array(N),pbuf=new Uint8Array(N*4);
const REG=META.reg,ptex=mkTex(PW,PHH,pbuf);let backN=1;const bc=[.52,.55];const cellsB=[];
const inReg=(u,v)=>[(u-REG[0])/REG[2],(v-REG[1])/REG[3]];
function cell(u,v){const r=inReg(u,v),x=r[0]*PW|0,y=r[1]*PHH|0;return(x<0||y<0||x>=PW||y>=PHH||r[0]<0||r[1]<0)?-1:y*PW+x;}
function stamp(u,v,rad,fn){const r=inReg(u,v),cx=r[0]*PW,cy=r[1]*PHH,R=rad*PW*.74,k=REG[3]*1.5/REG[2]*PW/PHH; // круг в пикселях кадра
  const y0=Math.max(0,cy-R/k-1|0),y1=Math.min(PHH-1,cy+R/k+1|0),x0=Math.max(0,cx-R-1|0),x1=Math.min(PW-1,cx+R+1|0);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const d=Math.hypot(x+.5-cx,(y+.5-cy)*k)/R;if(d<1){const i=y*PW+x;if(mS[i]>60)fn(i,1-d*d);}}}
function initPaint(im){const c=document.createElement('canvas');c.width=PW;c.height=PHH;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0,PW,PHH);const d=x.getImageData(0,0,PW,PHH).data;cellsB.length=0;
  const sx=rnd(0,99),sy=rnd(0,99);const ns=(a,b)=>{const i=Math.floor(a),j=Math.floor(b),f=a-i,g=b-j,h=(p,q2)=>{const s=Math.sin(p*127.1+q2*311.7)*43758.5;return s-Math.floor(s);};const u=f*f*(3-2*f),w=g*g*(3-2*g);return lerp(lerp(h(i,j),h(i+1,j),u),lerp(h(i,j+1),h(i+1,j+1),u),w);};
  for(let i=0;i<N;i++){mB[i]=d[i*4];mS[i]=d[i*4+1];mR[i]=d[i*4+2];foam[i]=0;wet[i]=0;red[i]=0;const X=i%PW,Y=i/PW|0;const n=ns(X/9+sx,Y/11+sy)*.6+ns(X/4+sy,Y/4+sx)*.4;
    dirt[i]=(mS[i]>60&&mR[i]<90)?ss(.34,.86,n)*(.35+.65*mB[i]/255)*(side==='b'?1:.22+.78*ss(.62,.72,REG[1]+(Y+.5)/PHH*REG[3])):0;
    const U=REG[0]+(X+.5)/PW*REG[2],V=REG[1]+(Y+.5)/PHH*REG[3];if(mB[i]>130&&mS[i]>150&&mR[i]<60&&V<.79&&V>.46&&U>.21&&U<.79)cellsB.push(i);}
  backN=Math.max(1,cellsB.length);let a=0,b=0;for(const i of cellsB){a+=i%PW;b+=i/PW|0;}bc[0]=REG[0]+a/backN/PW*REG[2];bc[1]=REG[1]+b/backN/PHH*REG[3];}
function uploadPaint(){for(let i=0,j=0;i<N;i++,j+=4){pbuf[j]=foam[i]*255;pbuf[j+1]=dirt[i]*255;pbuf[j+2]=wet[i]*255;pbuf[j+3]=red[i]*255;}gl.bindTexture(gl.TEXTURE_2D,ptex);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,PW,PHH,gl.RGBA,gl.UNSIGNED_BYTE,pbuf);}

/* ============ звук ============ */
let ac=null,master,rev,muted=false,ivSrc=null,ivEnd=0;const vbuf=[],ivb={};
function audio(){if(ac)return ac;const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;ac=new C();try{if(navigator.audioSession)navigator.audioSession.type='playback';}catch(e){}master=ac.createGain();master.gain.value=.9;const cmp=ac.createDynamicsCompressor();master.connect(cmp);cmp.connect(ac.destination);
  rev=ac.createConvolver();const L=ac.sampleRate*.7|0,b=ac.createBuffer(2,L,ac.sampleRate);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<L;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/L,3.2);}rev.buffer=b;const rg=ac.createGain();rg.gain.value=.22;rev.connect(rg);rg.connect(master);
  noiseB=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);const d=noiseB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  // гул огня
  const s=ac.createBufferSource();s.buffer=noiseB;s.loop=true;const f=ac.createBiquadFilter();f.type='lowpass';f.frequency.value=170;const g=ac.createGain();g.gain.value=.16;s.connect(f);f.connect(g);g.connect(master);s.start();
  loops.scrub=loop('bandpass',1700,.7);loops.pour=loop('bandpass',900,.5);
  for(const k in IVV)try{const bin=atob(IVV[k]),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);const p=ac.decodeAudioData(u.buffer,x=>{ivb[k]=x;},()=>{});if(p&&p.catch)p.catch(()=>{});}catch(e){}
  VOICES.forEach(v=>{try{const bin=atob(v.split(',')[1]),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);const p=ac.decodeAudioData(u.buffer,x=>vbuf.push(x),()=>{});if(p&&p.catch)p.catch(()=>{});}catch(e){}});return ac;}
let noiseB;const loops={};
function loop(ty,fr,qq){const s=ac.createBufferSource();s.buffer=noiseB;s.loop=true;const f=ac.createBiquadFilter();f.type=ty;f.frequency.value=fr;f.Q.value=qq;const g=ac.createGain();g.gain.value=0;s.connect(f);f.connect(g);g.connect(master);g.connect(rev);s.start();return{f,g};}
function burst(o){if(!ac||muted)return;const T=ac.currentTime+(o.at||0),s=ac.createBufferSource();s.buffer=noiseB;const f=ac.createBiquadFilter();f.type=o.ty||'bandpass';f.frequency.setValueAtTime(o.f,T);if(o.f2)f.frequency.exponentialRampToValueAtTime(o.f2,T+o.d);f.Q.value=o.q||.8;const g=ac.createGain();g.gain.setValueAtTime(.0001,T);g.gain.exponentialRampToValueAtTime(o.v,T+(o.a||.004));g.gain.exponentialRampToValueAtTime(.0001,T+o.d);s.connect(f);f.connect(g);g.connect(master);g.connect(rev);s.start(T,Math.random());s.stop(T+o.d+.05);}
function tone(f,f2,d,v,ty,at){if(!ac||muted)return;const T=ac.currentTime+(at||0),o=ac.createOscillator(),g=ac.createGain();o.type=ty||'sine';o.frequency.setValueAtTime(f,T);o.frequency.exponentialRampToValueAtTime(f2,T+d);g.gain.setValueAtTime(.0001,T);g.gain.exponentialRampToValueAtTime(v,T+.008);g.gain.exponentialRampToValueAtTime(.0001,T+d);o.connect(g);g.connect(master);g.connect(rev);o.start(T);o.stop(T+d+.05);}
const snd={slap(p){const m=rnd(.82,1.22);burst({f:2300*m,f2:700*m,d:.11,v:.55*p,q:.6});burst({f:5200*m,d:.13,v:.18*p,ty:'highpass',at:.01});tone(170*m,70,.09,.35*p);for(let i=0;i<2;i++)burst({f:rnd(3000,7000),d:.04,v:.06,at:.03+i*.03});},
  hiss(){burst({f:5200,f2:2200,d:2.2,v:.34,ty:'highpass',a:.05});burst({f:900,f2:300,d:.9,v:.25,q:.4,a:.03});for(let i=0;i<9;i++)tone(rnd(300,700),rnd(120,260),.05,.05,'sine',.05+i*rnd(.04,.12));},
  splash(){burst({f:1300,f2:420,d:.7,v:.5,q:.4,a:.01});burst({f:4200,d:.5,v:.16,ty:'highpass',a:.02});},
  drop(){tone(rnd(700,1300),rnd(1500,2400),.05,.05);},ok(){[392,523,659,784].forEach((f,i)=>tone(f,f*1.003,.42,.10,'triangle',i*.075));},perfect(){tone(880,1320,.14,.09,'triangle');},
  bad(){tone(210,120,.28,.16,'sawtooth');},spark(){for(let i=0;i<7;i++){burst({f:rnd(3000,8000),d:.05,v:.3,q:3,at:i*.05});tone(rnd(90,140),60,.05,.18,'square',i*.05);}},door(){tone(95,55,.22,.4);burst({f:300,d:.18,v:.3,ty:'lowpass'});},
  crack(){burst({f:rnd(1400,4200),d:rnd(.015,.05),v:rnd(.03,.12),q:1.5});},clank(){[523,1180,1730].forEach(f=>tone(f,f*.98,.35,.06,'triangle'));},
  ivan(k){this.ivStop();if(!ac||muted||!ivb[k])return false;const s=ac.createBufferSource();s.buffer=ivb[k];s.connect(master);s.connect(rev);s.start();ivSrc=s;ivEnd=ac.currentTime+ivb[k].duration;return true;},
  ivStop(){if(ivSrc)try{ivSrc.stop();}catch(e){}ivSrc=null;ivEnd=0;},
  voice(){if(!ac||muted||!vbuf.length||ac.currentTime<ivEnd)return false;const s=ac.createBufferSource();s.buffer=pick(vbuf);s.connect(master);s.connect(rev);s.start();return true;}};
function vib(p){if(navigator.vibrate&&!muted)try{navigator.vibrate(p);}catch(e){}}

/* ============ состояние ============ */
let T=0,theme=THEMES[0],mode='load',guest=null,qGuests=[],gi=0,served=0,score=0,lives=3,combo=0,temp=72,pat=1,patMax=46,step=0,hits=0,tool='soap',has=0,steam=.35,burstA=0,burstT=9,frost=0,cold=0,dark=0,flash=0,hot=.4,prankIn=2,prankT=0,prank=null,best=0,timeIn=0,seen=0;
try{best=+localStorage.getItem('banya_best')||0;}catch(e){}
const face={i:0,w:0,b:0,bt:2,sx:0,sy:0};let talkT=0;
const hit={x:.5,y:.5,t:9,p:0},ptr={d:false,x:.6,y:.6,px:.6,py:.6,on:false,sp:0},tp={x:.79,y:.73,r:0,s:1};
const cur={L:[1,1,1],W:[1,1,1],F:1};
const water=[],leaves=[],sparks=[],flyL=[];let ladle=1,ring=0,venSw=9,hintT=0,stepDone=0,chatT=6,cracT=0;
const tex={},gt={};
const fmt=n=>Math.round(n).toLocaleString('ru-RU');

/* интерьеры */
let exA=1,showUp=1;const PNAME=[['Кольский','сруб в сопках'],['Тольятти','общественная баня'],['Московский люкс','баня с видом на Сити'],['Греция','терраса над морем'],['Переволоки','банька на Волге']];
let bgOn=-1;async function loadBg(p){if(p===bgOn)return;const b=A.bg[PLACES[p]],ks=['lamp','win','fire','aux'],im=await Promise.all(ks.map(k=>img(b[k])));ks.forEach((k,i)=>{if(tex[k])gl.deleteTexture(tex[k]);tex[k]=texOf(im[i]);});bgOn=p;plNow=p;}

/* двое на верхнем полке */
const exT={A:null,B:null},exFast={A:0,B:0},exP={A:0,B:.3};const exNow=()=>['A','B'].map(k=>exT[k]&&byId(exT[k].id)).filter(Boolean);
const exC={};function exLoad(id){return exC[id]||(exC[id]=Promise.all(['lamp','win','fire','al'].map(k=>img(A.ex[id][k]))));}
let ivanIn=0;async function seat(){for(const k of['A','B']){if(k==='B'&&ivanIn>0){ivanIn=0;exLoad('ivanp');if(!(exT.B&&exT.B.id==='ivan')){const im=await exLoad('ivan');delete exC.ivan;if(exT.B)exT.B.t.forEach(t=>gl.deleteTexture(t));exT.B={id:'ivan',t:im.map(texOf)};}exP.B=0;continue;}
    const o=ROW[k].filter(i=>!(guest&&guest.id===i)&&!(exT[k]&&exT[k].id===i&&ROW[k].length>2&&Math.random()<.75));const id=pick(o.length?o:ROW[k].filter(i=>!(guest&&guest.id===i)));if(exT[k]&&exT[k].id===id)continue;
    const im=await exLoad(id);delete exC[id];if(exT[k])exT[k].t.forEach(t=>gl.deleteTexture(t));exT[k]={id,t:im.map(texOf)};exP[k]=Math.random();}}
// 8 кадров туда-обратно; у каждого свой ритм
const CURVE={kirill:p=>p<.22?1-ss(0,.22,p):p<.30?.10*Math.sin((p-.22)/.08*Math.PI):ss(.30,.92,p),buran:p=>ss(.12,.42,p)-ss(.62,.95,p),danila:p=>.5-.5*Math.cos(p*4*Math.PI)*(.55+.45*Math.cos(p*2*Math.PI)),kim:p=>.5-.5*Math.cos(p*2*Math.PI+.5*Math.sin(p*4*Math.PI)),tim:p=>ss(.05,.38,p)-ss(.60,.95,p)};
CURVE.ivan=p=>ss(.05,.18,p)*(1-.30*ss(.24,.30,p)+.30*ss(.32,.38,p)-.30*ss(.42,.48,p)+.30*ss(.50,.56,p))-ss(.70,.92,p);
function exFrame(k){if(exT[k].id==='ivanp'){const f=exP[k]*8,i=Math.floor(f)%8;return[i,(i+1)%8,ss(.45,.95,f-Math.floor(f))];}const c=CURVE[exT[k].id],f=clamp(c?c(exP[k]):.5-.5*Math.cos(exP[k]*2*Math.PI),0,1)*7,i=Math.min(6,Math.floor(f));return[i,i+1,ss(.30,.70,f-i)];}
function exHit(u,v){for(const k of['A','B']){const e=exT[k];if(!e)continue;const q2=META.ex[e.id].r,c=k==='A'?.46:view[0]+view[2]<.88?.755:.80;if(Math.abs(u-c)<.12&&v>.04&&v<Math.min(q2[1]+q2[3],.40))return k;}return null;}
/* Иван заглядывает в окно; позовёшь — зайдёт с полотенцем и покажет московский прикол */
const bear={x:0,y:0,t:0,n:rnd(14,24),hi:false};let party=0;
function bearTick(dt){party=Math.max(0,party-dt);if(bear.t<=0){bear.n-=dt;bear.y=0;if(bear.n<=0&&mode!=='load'&&!PAN[theme.pl]&&!(exT.B&&exT.B.id==='ivan')&&!ivanIn&&!prankAt){bear.t=5.4;bear.x=rnd(-.10,.10);bear.hi=false;bear.said=false;}return;}
  bear.t-=dt;const p=5.4-bear.t;bear.y=.86*(ss(0,.8,p)-ss(4.7,5.4,p))+.018*Math.sin(p*5);bear.x+=Math.sin(p*1.7)*dt*.03;if(p>1&&!bear.said&&mode==='play'){bear.said=true;chat(null,pick(['Мужики, там Иван!','Это же Иван с Кольского!','Иван пришёл! Держите полотенца!']));}if(bear.t<=0)bear.n=rnd(35,70);}
const PAN={2:1,3:1},winR=()=>META.winRs[PLACES[theme.pl]]||META.winR;function bearTap(u,v){const r=META.winR;if(bear.y<.4||bear.hi||u<r[0]-.02||u>r[0]+r[2]+.02||v>r[1]+r[3]+.02)return false;bear.hi=true;party=3;bear.t=Math.min(bear.t,1.4);score+=200;hud();snd.ok();pop('Здорово, Иван! +200',.60,.20,'gold');ivanIn=1;setTimeout(()=>{if(mode==='play')chat(null,'Щас зайдёт. С полотенцем…');},900);return true;}
let gagN=rnd(11,18),gag=null;const GAGK=['splash','draft','dark'];let gagL='';
function gagTick(dt){if(mode!=='play'||prank){if(gag&&gag.k==='dark')dark=0;gag=null;return;}
  if(!gag){gagN-=dt;if(gagN<=0&&!ask&&!(prankAt&&timeIn>prankAt-6)&&!(stepDone>0)&&prgs<.75){let k;do k=pick(GAGK);while(k===gagL||(k==='splash'&&curStep()!=='venik'));gagL=k;gag={t:0,s:0,k};const g=pick(exNow());
      if(k==='splash')chat(g,pick(['Освежись!','Лови водички!','Ой, рука дрогнула!']));else if(k==='draft'){snd.door();chat(g,pick(['Кто дверь открыл?!','Сквозняк! Дверь!','Дует, мужики!']));}else{burst({f:220,d:.4,v:.4,ty:'lowpass'});chat(g,pick(['Кто свет выключил?!','Счётчик крутит? Экономим!','Пробки выбило!']));}
      exFast.A=exFast.B=2;}else if(gagN<=0)gagN=.5;return;}
  gag.t+=dt;const end=(tx,n)=>{party=2;if(n){score+=n;hud();pop(tx,.5,.46,'');}gag=null;gagN=rnd(13,22)*Math.max(.6,1-served*.03);};
  if(gag.k==='splash'){if(gag.t>.7&&gag.t<1.15){if(!gag.s){gag.s=1;snd.splash();snd.voice();vib(40);face.sy=.012;}for(let i=0;i<20;i++)water.push({x:rnd(.40,.60),y:rnd(.30,.38),vx:rnd(-.25,.25),vy:rnd(.3,1.),r:rnd(.006,.017),l:rnd(.4,.9),k:0});cold=Math.min(1,cold+dt*1.7);temp=Math.max(46,temp-dt*8);}
    if(gag.t>1.3){for(let i=0;i<N;i++)if(mS[i]>60)wet[i]=Math.max(wet[i],.7);say(pick(['Э! Холодная!','Ты чего творишь?!',...TALK[guest.id].ice]),2);end('Сосед удружил +50',50);}}
  else if(gag.k==='draft'){if(gag.t<1.3){temp=Math.max(50,temp-dt*17);cold=Math.min(.7,cold+dt*.8);frost=Math.min(.55,frost+dt*.7);if(Math.random()<dt*30)sparks.push({x:rnd(.1,.9),y:rnd(.1,.5),vx:rnd(.5,1.1),vy:rnd(-.05,.12),r:rnd(.002,.005),l:rnd(.4,.9),L:1,c:1});}
    else{say('Поддай скорее!',2);end();askNew('heat','Дует! Поддай!');}}
  else{dark=gag.t<.12?gag.t/.12*.86:gag.t<1.7?.86-.10*Math.max(0,Math.sin(T*31))*Math.random():Math.max(0,.86*(1-(gag.t-1.7)/.3));if(gag.t>2){dark=0;snd.ok();end('Дали свет +50',50);}}}
/* соседи просят: успей тапнуть */
const ASK={buran:['Дай пять!','Чаю налей!'],kim:['Руку, товарищ!','Голосуем: жми!'],pasha:['Смажь руку!','Дай зарядку!'],danila:['Дай пять!','Чокнемся?'],kirill:['Обнимемся?','Держи кулак!'],tim:['Лови чак-чак!','Дай пять!'],ivan:['Дай пять!','Подержи полотенце!']},THX=['Красавчик!','Уважаю!','Вот это по-нашему!','Мужик!'];
let ask=null,askN=rnd(6,9);
function askNew(ty,tx){const k=Math.random()<.5?'A':'B';if(!exT[k])return;const id=byId(exT[k].id).id;ask={k,ty,t:0,d:ty==='heat'?4.2:3.4};const a=$('ask');a.firstElementChild.textContent=tx||pick(ASK[id]);a.className=ty;const p=toCss(k==='A'?.47:view[0]+view[2]<.88?.745:.80,.235);a.style.left=clamp(p[0],84,(box[0]+box[2])*W-84)+'px';a.style.top=p[1]+'px';void a.offsetWidth;a.classList.add('v');a.style.setProperty('--d',ask.d+'s');exFast[k]=2;tone(660,880,.12,.12,'triangle');tone(880,1180,.14,.10,'triangle',.09);}
function askEnd(ok){if(!ask)return;const a=ask;ask=null;$('ask').classList.remove('v');askN=rnd(6,10)*Math.max(.65,1-served*.025);if(ok){score+=120;hud();pat=Math.min(1,pat+.10);fev(.30);pop('+120',a.k==='A'?.46:.72,.20,'gold');party=Math.max(party,1.6);exFast[a.k]=3;snd.perfect();vib(16);chat(byId(exT[a.k].id),exT[a.k].id==='tim'?'Рахмат!':pick(THX));}else{pat-=.05;chat(byId(exT[a.k].id),pick(['Эх, ты…','Ладно, проехали.','Не заметил, бывает.']));}}
function askTick(dt){if(mode!=='play'||prank||has<1){if(ask){ask=null;$('ask').classList.remove('v');}return;}
  if(ask){ask.t+=dt;if(ask.t>ask.d)askEnd(false);return;}askN-=dt;if(askN<=0&&!gag&&timeIn>3.5&&!(prankAt&&timeIn>prankAt-6)){askNew(temp<(guest.hiT||98)-14&&Math.random()<.35?'heat':'tap',null);if(ask&&ask.ty==='heat')$('ask').firstElementChild.textContent=pick(['Поддай-ка!','Плесни на камни!','Парку бы!']);}}
/* ЖАРА: шкала растёт от чёткой работы; полная — всё ×2 */
let fever=0,heatT=0;function fev(d){if(heatT>0||mode!=='play')return;fever=clamp(fever+d,0,1);if(fever>=1){heatT=8;party=8;exFast.A=exFast.B=8;snd.ok();snd.perfect();if(Math.random()<.6)snd.voice();vib([20,30,20,30,60]);burstA=1;burstT=0;pop('ЖАРА! ×2',.5,.40,'big gold');document.body.classList.add('heat');}}
function fevTick(dt){if(heatT>0){heatT-=dt;fever=Math.max(0,heatT/8);if(heatT<=0||mode!=='play'){heatT=0;fever=0;document.body.classList.remove('heat');}}else if(mode==='play')fever=Math.max(0,fever-dt*.012);$('fev').style.transform='scaleX('+fever.toFixed(3)+')';}
let pokeT=0;function poke(k){if(pokeT>0)return;pokeT=1.2;exFast[k]=2.2;party=Math.max(party,1.2);chat(byId(exT[k].id));snd.drop();}

/* ============ интерфейс ============ */
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e;}
const btn={};['soap','venik','water'].forEach(k=>{const b=el('button','tool');b.dataset.k=k;b.setAttribute('aria-label',TOOLN[k]);const c=el('span','ic'),im=new Image();im.src=A.tools[k];im.alt='';c.appendChild(im);const r=document.createElementNS('http://www.w3.org/2000/svg','svg');r.setAttribute('viewBox','0 0 100 100');r.innerHTML='<circle class="bg" cx="50" cy="50" r="46"/><circle class="fg" cx="50" cy="50" r="46" pathLength="100"/>';b.append(r,c,el('span','tn',TOOLN[k]));b.addEventListener('pointerdown',e=>{e.stopPropagation();e.preventDefault();audio();if(ac&&ac.state==='suspended')ac.resume();setTool(k);});$('tools').appendChild(b);btn[k]=b;});
function setTool(k){tool=k;for(const n in btn)btn[n].classList.toggle('on',n===k);ptr.d=false;if(k==='water')snd.clank();}
function curStep(){return guest?guest.order[step]:null;}
let ringV=-1;function drawSteps(){for(const n in btn){const b=btn[n];b.classList.toggle('need',mode==='play'&&curStep()===n);}
  const o=$('order');o.textContent='';if(!guest)return;guest.order.forEach((k,i)=>{const d=el('span','st'+(i<step?' ok':i===step?' now':''),TOOLN[k]);o.appendChild(d);});}
function setRing(v){v=Math.round(clamp(v,0,1)*100);if(v===ringV)return;ringV=v;for(const n in btn)btn[n].querySelector('.fg').style.strokeDashoffset=100-(n===curStep()?v:0);}
let bubT=0;function say(t,d){const b=$('bub');b.textContent=t;b.classList.add('v');bubT=d||2.6;talkT=Math.min(1.7,.45+t.length*.05);}
let toT=0;function chat(who,tx){const g=who||pick(exNow()),t=$('toast');$('toimg').src=g.id==='ivan'?A.bear:A.g[g.id].photo;$('toname').textContent=g.name;$('totxt').textContent=tx||(TALK[g.id]&&(g.id==='ivan'||Math.random()<.6)?pick(TALK[g.id].bg):pick(PHR));t.classList.add('v');toT=3.2;}
function pop(txt,u,v,cls){const e=el('div','pop '+(cls||''),txt),p=toCss(u,v);e.style.left=clamp(p[0],60,box[2]*W-60)+'px';e.style.top=p[1]+'px';$('stage').appendChild(e);setTimeout(()=>e.remove(),1100);}
function hud(){$('score').textContent=fmt(score);const l=$('lives');l.textContent='';for(let i=0;i<3;i++)l.appendChild(el('i',i<lives?'':'off'));l.setAttribute('aria-label','Жизней: '+lives);}
let tShown=-1;function gauges(){const lo=guest&&guest.lo||68,hi=guest&&guest.hiT||98,p=x=>clamp((x-40)/80,0,1)*100;const t=Math.round(temp);if(t!==tShown){tShown=t;$('tnum').textContent=t+'°';$('mer').style.height=p(temp)+'%';$('zone').style.bottom=p(lo)+'%';$('zone').style.height=(p(hi)-p(lo))+'%';const ok=temp>=lo&&temp<=hi;$('therm').className=ok?'ok':temp<lo?'cold':'hotx';$('stones').classList.toggle('v',mode==='play'&&temp<lo+4);}
  $('pat').style.transform='scaleX('+clamp(pat,0,1).toFixed(3)+')';$('pat').className=pat<.25?'low':'';}
const inZone=()=>temp>=(guest.lo||68)&&temp<=(guest.hiT||98);

/* ============ ввод ============ */
cv.addEventListener('pointerdown',e=>{audio();if(ac&&ac.state==='suspended')ac.resume();if(prank){prankTap();return;}if(mode!=='play')return;const p=toUV(e.clientX,e.clientY);ptr.x=ptr.px=p[0];ptr.y=ptr.py=p[1];
  const sx=(p[0]-META.stones[0])*1.0,sy=(p[1]-META.stones[1]-.01)*1.5;if(Math.abs(sx)<.15&&Math.abs(sy)<.12&&!onBack(p[0],p[1])){splashStones();return;}
  if(bearTap(p[0],p[1]))return;
  const ek=exHit(p[0],p[1]);if(ek&&!aim(p[0],p[1])){poke(ek);return;}
  ptr.d=true;ptr.on=true;ptr.id=e.pointerId;try{cv.setPointerCapture(e.pointerId);}catch(_){}
  if(tool==='venik')swing();else if(tool!==curStep())wrong();});
cv.addEventListener('pointermove',e=>{const p=toUV(e.clientX,e.clientY);if(ptr.d||e.pointerType==='mouse'){ptr.x=p[0];ptr.y=p[1];ptr.on=true;}});
const up=()=>{ptr.d=false;};window.addEventListener('pointerup',up);window.addEventListener('pointercancel',up);window.addEventListener('blur',up);
cv.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault());
$('mute').addEventListener('click',()=>{audio();muted=!muted;$('mute').classList.toggle('off',muted);$('mute').setAttribute('aria-pressed',muted);if(master)master.gain.value=muted?0:.9;});
$('ask').addEventListener('pointerdown',e=>{e.stopPropagation();e.preventDefault();audio();if(!ask)return;if(ask.ty==='heat')splashStones();else askEnd(true);});$('prank').addEventListener('pointerdown',e=>{e.preventDefault();prankTap();});
$('stones').addEventListener('pointerdown',e=>{e.stopPropagation();e.preventDefault();audio();splashStones();});
document.addEventListener('visibilitychange',()=>{if(ac){if(document.hidden)ac.suspend();else ac.resume();}last=performance.now();});
window.addEventListener('keydown',e=>{const k={1:'soap',2:'venik',3:'water'}[e.key];if(k)setTool(k);if(e.key===' '&&mode==='play')splashStones();});
function aim(u,v){if(onBack(u,v))return[u,v];for(const d of[.025,.05,.075])for(let i=0;i<10;i++){const a=i*.628,x=u+Math.cos(a)*d,y=v+Math.sin(a)*d*.67;if(onBack(x,y))return[x,y];}return null;}
function onBack(u,v){const c=cell(u,v);return c>=0&&mS[c]>120;}

/* ============ действия ============ */
let wrongT=0;function wrong(){if(wrongT>0||!curStep())return;wrongT=1.6;fev(-.10);say({soap:'Сначала мочалкой!',venik:'Веником давай!',water:'Ополосни уже!'}[curStep()],1.6);const b=btn[curStep()];b.classList.remove('shake');void b.offsetWidth;b.classList.add('shake');}
let stT=0;function splashStones(){if(stT>0||mode!=='play'||prank)return;stT=.75;temp=Math.min(122,temp+15);if(ask&&ask.ty==='heat')askEnd(true);burstA=1;burstT=0;snd.hiss();vib(18);const s=META.stones;for(let i=0;i<46;i++)water.push({x:s[0]+rnd(-.05,.09),y:s[1]-rnd(.10,.17),vx:rnd(-.05,.05),vy:rnd(.1,.4),r:rnd(.008,.017),l:rnd(.16,.30),k:0});
  if(temp>(guest.hiT||98)+6)say(pick(['Уши горят!','Дышать нечем!','Ты хоть бы плюнул!']),1.8);else if(Math.random()<.35)say(pick(['Во-о-от!','Напержено как-то…','Хорошо пошла!']),1.6);}
let pend=null;/* веник: частая дробь. Темп задаёт сам игрок: чем плотнее удары, тем длиннее серия */
const RING=.34;let venA=0;function swing(){if(venSw<.11)return;const iv=venSw;venSw=0;venA=rnd(-.30,.22);pend=[ptr.x,ptr.y,iv];}
function strike(x,y,ph){if(mode!=='play')return;const A2=aim(x,y),on=!!A2;if(on){x=A2[0];y=A2[1];}const perf=ph<.44,good=ph<.64;snd.slap(on?(perf?1:.75):.35);
  if(!on){pop('мимо',x,y,'dim');combo=0;return;}
  const r=inReg(x,y);hit.x=r[0];hit.y=r[1];hit.t=0;hit.p=perf?1:.7;cam.vy+=.11;cam.vx+=rnd(-.08,.08);face.sx=clamp((.5-x)*.10,-.010,.010)+rnd(-.003,.003);face.sy=.005;vib(perf?14:9);
  for(let i=0;i<5;i++)stamp(x+rnd(-.05,.05),y+rnd(-.03,.03),rnd(.06,.10),(c,k)=>{if(mB[c]>200)red[c]=Math.min(1,red[c]+k*(perf?.085:.07));foam[c]*=1-.16*k;});
  for(let i=0;i<(perf?4:3);i++)flyL.push({x:x+rnd(-.05,.05),y:y+rnd(-.03,.03),vx:rnd(-.35,.35),vy:rnd(-.5,.05),a:rnd(0,6),va:rnd(-7,7),s:rnd(.017,.028),l:rnd(.7,1.4),i:Math.floor(Math.random()*4)});
  if(Math.random()<.7){const lx=x+rnd(-.07,.07),ly=y+rnd(-.05,.05);if(onBack(lx,ly)&&leaves.length<44)leaves.push({x:lx,y:ly,a:rnd(0,6.3),s:rnd(.018,.028),i:Math.floor(Math.random()*4),v:0,o:1});}
  for(let i=0;i<5;i++)water.push({x:x+rnd(-.05,.05),y:y+rnd(-.03,.03),vx:rnd(-.4,.4),vy:rnd(-.5,.1),r:rnd(.003,.007),l:rnd(.3,.6),k:0});
  if(curStep()!=='venik'){wrong();return;}
  combo=ph<.64?combo+1:1;hits+=(perf?1:good?.8:.6)*(heatT>0?1.5:1);fev(perf?.036+.004*Math.min(combo,8):.012);add(perf?8+Math.min(combo,14):6);
  if(combo%6===0){snd.perfect();party=Math.max(party,1.8);exFast.A=exFast.B=1.6;pop('Хлёстко ×'+combo,.5,.40,'gold');if(combo%12===6)say(pick(TALK[guest.id].hit),1.4);}else pop(pick(['пах!','пах!','хлысь!','шлёп!']),x+rnd(-.07,.07),y-.05+rnd(-.02,.02),'pah');
  if(hits>=guest.need)nextStep();}
function add(n){score+=n*(heatT>0?2:1)*(guest&&guest.x2?2:1)*(guest&&inZone()?1.5:1);$('score').textContent=fmt(score);}
function nextStep(){if(stepDone>0)return;add(60);stepDone=.7;snd.ok();step++;hits=0;combo=0;pop('Готово',.5,.44,'big');
  if(step>=guest.order.length){finish();return;}drawSteps();ringV=-1;const ns_=guest.sides[step],tn=ns_!==side;if(tn){$('veil').classList.add('v');stepDone=1.05;}setTimeout(()=>{if(tn){turnTo(ns_);$('veil').classList.remove('v');}if(mode==='play'){setTool(guest.order[step]);say(tn?{soap:'Повернулся. Три!',venik:ns_==='b'?'По спине! Чаще!':'Теперь спереди! Чаще!',water:'Разворот! Окати-ка!'}[guest.order[step]]:{soap:'Теперь потри как следует.',venik:'Веником! Чаще, чаще!',water:'Окати-ка!'}[guest.order[step]],1.8);}},tn?480:420);}
function finish(){if(mode!=='play')return;mode='out';const b=Math.round(pat*200*(guest.tip||1));add(100+b);const gr=pat>.62?['Мастер пара!',150]:pat>.32?['Чисто сработано',60]:null;if(gr){add(gr[1]);setTimeout(()=>pop(gr[0]+' +'+gr[1],.5,.53,'gold'),420);}served++;hud();if(!snd.voice())snd.ok();vib([15,50,15]);party=2.4;say(pick([...TALK[guest.id].end,...TALK[guest.id].end,'Как заново родился!','Никому не расскажем.']),2.2);
  pop('С лёгким паром!',.5,.44,'big gold');burstA=1.15;burstT=0;setTimeout(()=>served%4===2?rest():swap(false),1250);}
function leave(){if(mode!=='play')return;mode='out';lives--;hud();snd.bad();snd.door();say(pick([...TALK[guest.id].go,'Недомыли!']),2);pop('Ушёл недомытым',.5,.44,'big dim');setTimeout(()=>lives<=0?over():swap(false),1300);}
async function swap(first){mode='swap';document.body.classList.remove('playing');$('bub').classList.remove('v');$('toast').classList.remove('v');$('veil').classList.add('v');if(!first)snd.door();await wait(first?50:520);water.length=leaves.length=flyL.length=0;has=0;
  if(gi>=qGuests.length||!qGuests.length){const lastG=guest;qGuests=shuffle(G.slice());if(qGuests[0]===lastG)qGuests.push(qGuests.shift());gi=0;}
  guest=qGuests[gi++];const th=nextTheme();const il=--prankIn<=0||ivanIn>0||prankAt>0||(served>0&&T-prankT>65);prankAt=0;if(il){prankIn=2+(Math.random()<.4?1:0);ivanIn=1;}
  await Promise.all([loadGuest(guest),seat(),loadBg(th.pl)]);theme=th;cur.L=th.L.slice();cur.W=th.W.slice();cur.F=th.F;bear.t=0;bear.y=0;step=0;hits=0;combo=0;pat=1;timeIn=0;cold=0;frost=0;seen=0;temp=clamp(temp,64,92);patMax=Math.max(12,46*Math.pow(.942,served))*(guest.fast?.78:1);tShown=-1;ringV=-1;has=1;
  $('plate').textContent=guest.name;$('phimg').src=A.g[guest.id].photo;$('cimg').src=A.g[guest.id].photo;$('cname').textContent=guest.name;$('ctrait').textContent=guest.trait;$('ctheme').textContent=theme.name;const co=$('corder');co.textContent=guest.order.map(k=>TOOLN[k].toLowerCase()).join(', ');
showUp=0;exA=0;has=0;$('pn').textContent=PNAME[th.pl][0];$('pt').textContent=(round>1?'Заход '+round+': ':'')+PNAME[th.pl][1];$('veil').classList.remove('v');$('place').classList.add('v');preload(qGuests[gi]);await wait(met.size<5?1500:1050);$('place').classList.remove('v');showUp=1;await wait(330);
  if(!met.has(guest.id)){met.add(guest.id);$('card').classList.add('v');await wait(1700);$('card').classList.remove('v');await wait(240);}
  mode='play';setTool(guest.order[0]);drawSteps();ringV=-1;setRing(0);
  const ag=A.g[guest.id];if(ag.photo2){[ag.photo,ag.photo2]=[ag.photo2,ag.photo];}document.body.classList.add('playing');say(pick(guest.hi),2.2);chatT=rnd(6,10);
  if(il){prankAt=rnd(5.6,6.8);prankT=T;ivSaid=false;}}
const met=new Set();let round=1;let prankAt=0;const wait=ms=>new Promise(r=>setTimeout(r,ms));
/* МОСКОВСКИЙ ПРИКОЛ: Иван крутит полотенце под потолком, жар летит на всех; тапай — махать быстрее */
let ivSaid=false;
const PRD=6;async function startPrank(){if(prank)return;prankAt=0;prank={t:0,s:0,n:0,w:0,ph:0};document.body.classList.add('prk');ptr.d=false;$('pn2').textContent='';$('prank').classList.add('v');vib([40,60,40]);$('toast').classList.remove('v');$('bub').classList.remove('v');tone(120,60,.6,.3,'sawtooth');
  const im=await exLoad('ivanp');if(!prank)return;prank.old=exT.B;exT.B={id:'ivanp',t:im.map(texOf)};exP.B=0;prank.on=true;prank.h=0;snd.ivan('help');}
function prankTap(){if(!prank||!prank.on||prank.t>PRD-.4)return;prank.n++;prank.w=Math.min(1,prank.w+.16);score+=20;$('score').textContent=fmt(score);$('pn2').textContent='×'+prank.n;vib(8);}
function runPrank(dt){const p=prank;p.t+=dt;if(!p.on){if(p.t>4){prank=null;$('prank').classList.remove('v');document.body.classList.remove('prk');}return;}
  p.w=Math.max(0,p.w-dt*.55);const rps=(1.15+1.35*p.w)*ss(0,.5,p.t);p.ph+=rps*dt;exP.B=p.ph%1;
  if(Math.floor(p.ph*2)!==p.s){p.s=Math.floor(p.ph*2);burst({f:rnd(380,520),f2:rnd(900,1300),d:.24,v:.26+.2*p.w,q:.7,a:.08});cam.vx+=(p.s%2?1:-1)*(.05+.07*p.w);}
  if(!p.h&&p.t>3.3&&p.n<8){p.h=1;snd.ivan('help');}
  temp=Math.min(112,temp+dt*(3+9*p.w));burstA=Math.max(burstA,.55+.45*p.w);if(burstT>1.4)burstT=.3;flash=Math.max(flash,.02*p.w);
  if(Math.random()<dt*(24+50*p.w)){const a=p.ph*6.28+rnd(-.5,.5);sparks.push({x:.52+Math.cos(a)*rnd(.10,.30),y:.12+Math.sin(a)*.03,vx:-Math.sin(a)*rnd(.4,.9),vy:rnd(-.05,.45),r:rnd(.002,.006),l:rnd(.3,.8),L:1,c:1});}
  if(p.t>PRD){$('prank').classList.remove('v');document.body.classList.remove('prk');$('pn2').textContent='';const q=exT.B;exT.B=p.old;q.t.forEach(t=>gl.deleteTexture(t));exP.B=0;const n=p.n;prank=null;party=4;exFast.A=exFast.B=4;const b=150+n*10;add(b);pat=Math.min(1,pat+.5);fev(.35);hintT=7;temp=clamp(temp,(guest.lo||68)+6,(guest.hiT||98)-4);
    pop(n>14?'ВЕРТОЛЁТ! +'+Math.round(b):'+'+Math.round(b),.5,.44,'gold big');say(pick(['УХ, ЖАРИЩА!','Уши свернулись!','Вот это веет!','Ещё! Нет, хватит!']),2.4);if(!snd.voice())snd.ok();setTimeout(()=>{if(mode==='play')chat(IVAN,pick(['Вот он, московский прикол!','А на Кольском так каждый день.','Полотенце сырое — жар злее.','Ладно, я на минутку. Вернусь!','Вентилятор на Кольском не нужен.']));},900);}}
/* ТЕПЕРЬ ОТДЫХАЕМ: общий план за столом, чай, все в обнимку */
const RTX={buran:['Всех люблю. Не геи.','Парьтесь, пацаны. Всех люблю.'],kim:['Чай объявляю народным.','Хорошо сидим, товарищи.'],pasha:['Железная рука чай не чувствует.','Охлаждение: чай. Парадокс.'],danila:['Тёмный. Почти стаут.','Пинту чая мне!'],kirill:['Вот ради этого и собираемся!','Кому подлить?'],tim:['Рахмат, мужики. Блаженство.','С молоком бы, но и так яхшы.']};
let rs=null;
function rest(){mode='rest';prankAt=0;bear.t=0;document.body.classList.add('resting');const R=$('rest'),w=$('rw');if(!w.dataset.ok){w.dataset.ok=1;$('rbase').src=A.rest.bliss;const D=META.rest;for(const id in D.h){const c=D.h[id];for(const v of['open','ha']){const e=document.createElement('div');e.className='hd '+v;e.id='h_'+id+'_'+v;const rx=.125,ry=.098,x0=c[0]-rx,y0=c[1]-.012-ry;e.style.cssText=`left:${x0*100}%;top:${y0*100}%;width:${rx*200}%;height:${ry*200}%;background-image:url(${A.rest[v]});background-size:${100/(rx*2)}% ${D.v[1]/(ry*2)*100}%;background-position:${x0/(1-rx*2)*100}% ${(y0-D.v[0])/(D.v[1]-ry*2)*100}%`;w.appendChild(e);}
      const b=document.createElement('button');b.className='hb';b.setAttribute('aria-label',byId(id).name);b.style.cssText=`left:${(c[0]-.10)*100}%;top:${(c[1]-.075)*100}%`;b.onclick=()=>restTap(id);w.appendChild(b);}}
  rs={t:0,n:{},puff:[],look:2,ids:Object.keys(META.rest.h),L:0};if(lives<3){lives++;rs.life=true;}hud();$('rsub').textContent=rs.life?'Крепкий чай. Печь держит: +1 жизнь':'Крепкий чай, лимон и сушки';
  document.querySelectorAll('#rw .hd').forEach(e=>e.classList.remove('v'));$('rbub').classList.remove('v');R.classList.add('v');restSize();snd.clank();if(!snd.voice())snd.ok();setTimeout(()=>{if(mode==='rest')restTap('buran',true);},1900);}
function restSize(){const c=$('rst'),w=$('rw').getBoundingClientRect();c.width=Math.max(2,Math.round(w.width));c.height=Math.max(2,Math.round(w.height));}
function restTap(id,own){if(!rs||mode!=='rest')return;audio();const h=$('h_'+id+'_ha');h.classList.add('v');clearTimeout(h._t);h._t=setTimeout(()=>h.classList.remove('v'),1700);rs.n[id]=(rs.n[id]||0)+(own?0:1);const c=META.rest.h[id],b=$('rbub'),i=(rs.n[id]||0)%RTX[id].length;b.textContent=own?'Теперь отдыхаем. '+RTX[id][1]:RTX[id][i];b.style.left=clamp(c[0]*100,36,64)+'%';b.style.top=(c[1]-.115)*100+'%';b.classList.add('v');clearTimeout(b._t);b._t=setTimeout(()=>b.classList.remove('v'),2300);
  if(!own){snd.clank();vib(12);if(rs.n[id]<=2){score+=50;hud();}if(rs.n[id]===1&&rs.ids.every(k=>rs.n[k]>0)&&!rs.all){rs.all=true;score+=500;hud();snd.ok();$('rsub').textContent='Чокнулся со всеми: +500';if(!snd.voice())snd.perfect();rs.ids.forEach((k,j)=>setTimeout(()=>{const e=$('h_'+k+'_ha');e.classList.add('v');setTimeout(()=>e.classList.remove('v'),2200);},j*70));}}}
function restTick(dt){const r=rs;r.t+=dt;r.look-=dt;if(r.look<0){r.look=rnd(.9,2.2);const e=$('h_'+pick(r.ids)+'_open');e.classList.add('v');setTimeout(()=>e.classList.remove('v'),rnd(1100,2400));}
  const c=$('rst'),x=c.getContext('2d'),w=c.width,h=c.height,D=META.rest;r.L-=dt;if(r.L<0){r.L=.07;const cup=Math.random()<.6,s=cup?pick(D.cup):D.h[pick(r.ids)];r.puff.push({x:s[0]+rnd(-.02,.02)*(cup?.5:3),y:s[1]-(cup?0:.07),r:cup?.008:.022,l:0,k:cup?.42:.22,v:rnd(-.012,.012),a:Math.random()*9});}
  if(!r.sw){r.sw=[];for(const id of r.ids)for(let i=0;i<9;i++){const an=rnd(0,6.28),q2=Math.sqrt(Math.random());r.sw.push({c:D.h[id],x:Math.cos(an)*q2*.058,y:-.012+Math.sin(an)*q2*.050,v:Math.random()<.35?rnd(.002,.006):0,s:rnd(.0016,.0034),p:rnd(0,6.28)});}}
  x.clearRect(0,0,w,h);for(const d of r.sw){d.y+=d.v*dt;if(d.y>.05){d.y=-.045;d.x=rnd(-.045,.045);}const X=(d.c[0]+d.x)*w,Y=(d.c[1]+d.y)*h,R=d.s*w;x.globalAlpha=.55+.25*Math.sin(r.t*1.6+d.p);x.fillStyle='rgba(90,30,12,.30)';x.beginPath();x.ellipse(X,Y+R*.35,R*.95,R*(d.v?1.7:1.15),0,0,7);x.fill();x.fillStyle='rgba(255,244,228,.92)';x.beginPath();x.ellipse(X-R*.25,Y-R*.30,R*.42,R*.5,0,0,7);x.fill();x.globalAlpha=1;}
  for(let i=r.puff.length-1;i>=0;i--){const p=r.puff[i];p.l+=dt/3.2;if(p.l>=1){r.puff.splice(i,1);continue;}p.y-=dt*.034;p.x+=(p.v+.012*Math.sin(p.a+p.l*6))*dt;const R=(p.r+p.l*.050)*w,a=p.k*Math.sin(Math.PI*Math.min(1,p.l*1.05))*.5;const g=x.createRadialGradient(p.x*w,p.y*h,0,p.x*w,p.y*h,R);g.addColorStop(0,`rgba(255,238,215,${a})`);g.addColorStop(1,'rgba(255,238,215,0)');x.fillStyle=g;x.fillRect(p.x*w-R,p.y*h-R,R*2,R*2);}}
function restEnd(){if(mode!=='rest')return;mode='swap';round++;$('rest').classList.remove('v');document.body.classList.remove('resting');rs=null;swap(false);}
function over(){mode='over';document.body.classList.remove('playing');const nb=score>best;if(nb){best=score;try{localStorage.setItem('banya_best',Math.round(best));}catch(e){}}$('oscore').textContent=fmt(score);$('oserved').textContent=served;$('obest').textContent=nb?'Новый рекорд':'Рекорд: '+fmt(best);$('over').classList.add('v');snd.voice();}
function start(){audio();if(ac&&ac.state==='suspended')ac.resume();$('menu').classList.remove('v');$('over').classList.remove('v');score=0;lives=3;served=0;round=1;snd.ivStop();prankIn=2;prankAt=0;prankT=T;ivanIn=0;fever=0;heatT=0;document.body.classList.remove('heat');temp=76;qGuests=[];gi=0;guest=null;hud();swap(true).catch(fail);}
$('go').addEventListener('click',start);$('again').addEventListener('click',start);

/* ============ загрузка ============ */
const PK=['lamp','win','fire','aux','mask','al','fx'];const cache={};
function preload(g){if(!g)return null;if(cache[g.id])return cache[g.id];const a=A.g[g.id];return cache[g.id]=Promise.all(['f','b'].map(k=>Promise.all(PK.map(n=>a[k][n]?img(a[k][n]):null))));}
async function loadGuest(g){const im=await preload(g);['f','b'].forEach((k,q)=>{const o=gt[k];if(o)for(const n in o)if(o[n])gl.deleteTexture(o[n]);gt[k]={};PK.forEach((n,i)=>{gt[k][n]=im[q][i]?texOf(im[q][i]):null;});});
  // мочалка и ковш с одной стороны, веник с другой
  const s0=Math.random()<.85?'f':'b',s1=s0==='f'?'b':'f';guest.sides=g.order.map(t=>t==='venik'?s1:s0);
  for(const k of guest.sides[0]==='f'?['b','f']:['f','b']){side=k;initPaint(im[k==='f'?0:1][4]);savePaint();}
  uploadPaint();for(const k in cache)if(k!==g.id&&!(qGuests[gi]&&qGuests[gi].id===k))delete cache[k];}
let side='f';const store={f:null,b:null},PARR=()=>[foam,dirt,wet,red,mB,mS,mR];
function savePaint(){store[side]={a:PARR().map(x=>x.slice()),c:cellsB.slice(),n:backN,b:bc.slice()};}
function turnTo(k){if(k===side)return;savePaint();store[side].seen=true;side=k;const o=store[k];PARR().forEach((x,i)=>x.set(o.a[i]));cellsB.length=0;for(const c of o.c)cellsB.push(c);backN=o.n;bc[0]=o.b[0];bc[1]=o.b[1];leaves.length=water.length=0;
  if(!o.seen){const soaped=guest.order.indexOf('soap')<step;for(let i=0;i<N;i++){if(soaped){dirt[i]*=.10;wet[i]=mS[i]>60?.55:0;}}}
  face.i=0;face.w=0;uploadPaint();}

/* ============ симуляция ============ */
function scrub(dt){const dx=ptr.x-ptr.px,dy=(ptr.y-ptr.py)*1.5,d=Math.hypot(dx,dy);ptr.sp=lerp(ptr.sp,d/Math.max(dt,.001),.3);
  if(ptr.d&&onBack(ptr.x,ptr.y)&&d>.0004){face.sx=clamp(face.sx+dx*.10,-.012,.012);face.sy=clamp(face.sy+(ptr.y-ptr.py)*.08,-.008,.008);const n=Math.min(12,Math.ceil(d/.012)),k0=(curStep()==='soap'?1:.3)*(inZone()?1.35:temp<(guest.lo||68)?.75:1)*(heatT>0?1.5:1)*1.12;if(curStep()===tool)fev(dt*(inZone()?.075:.04));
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
  for(let i=leaves.length-1;i>=0;i--){const l=leaves[i];const c=cell(l.x,l.y);if(tool==='water'&&c>=0&&ptr.d&&Math.abs(l.x-ptr.x)<.07&&l.y>ptr.y-.06)l.v=lerp(l.v,.5,dt*4);else l.v*=1-dt*2;l.y+=l.v*dt;l.a+=l.v*dt*3;if(c<0||mS[c]<60||l.y>.84){l.o-=dt*3;if(l.o<=0)leaves.splice(i,1);}}
  for(let i=flyL.length-1;i>=0;i--){const l=flyL[i];l.l-=dt;if(l.l<=0){flyL.splice(i,1);continue;}l.vy+=1.1*dt;l.vx*=1-dt*1.6;l.vy*=1-dt*1.2;l.x+=l.vx*dt;l.y+=l.vy*dt;l.a+=l.va*dt;}
  for(let i=sparks.length-1;i>=0;i--){const s=sparks[i];s.l-=dt;if(s.l<=0){sparks.splice(i,1);continue;}s.vy+=(s.c?.35:1.6)*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;}}
function drip(dt){// пена медленно сползает, вода сохнет
  for(let y=PHH-1;y>0;y--)for(let x=0;x<PW;x++){const i=y*PW+x;if(foam[i-PW]>.72&&mS[i]>60){const f=foam[i-PW]*dt*.10;foam[i-PW]-=f;foam[i]=Math.min(1,foam[i]+f*.9);}wet[i]*=1-dt*.018;red[i]*=1-dt*.012;}}
let progT=0,prgs=0;function progress(){const s=curStep();if(!s)return 0;if(s==='venik')return hits/guest.need;let n=0;if(s==='soap'){for(const c of cellsB)if(foam[c]>.40&&dirt[c]<.30)n++;return n/backN/.80;}
  for(const c of cellsB)if(foam[c]<.22&&wet[c]>.3)n++;return n/backN/.80;}

/* ============ кадр ============ */
let last=performance.now(),fa=0,fn=0;
const cam={x:0,y:0,z:0,vx:0,vy:0,tx:0,ty:0,gx:0,gy:0,n:1};
function camTick(dt){cam.n-=dt;if(cam.n<=0){cam.n=rnd(.7,2.6);const a=Math.random();cam.gx=a<.35?0:rnd(-1,1);cam.gy=a<.35?0:rnd(-.7,.8);}
  let gx=cam.gx,gy=cam.gy;if(ptr.d){gx=clamp((ptr.x-.5)*3.2,-1,1);gy=clamp((ptr.y-.56)*2.6,-.8,1);}if(hit.t<.4){gx=clamp((.5-hit.x)*4,-1,1);gy=.9;}if(prank&&prank.on){gx=Math.cos(prank.ph*6.283)*.9;gy=-.7;}
  const k=1-Math.exp(-dt*(ptr.d||hit.t<.4?9:4.2));cam.tx+=(gx*.0260-cam.tx)*k;cam.ty+=(gy*.0190-cam.ty)*k;
  const ax=ptr.on?(ptr.x-.5)*.010:0,ay=ptr.on?(ptr.y-.5)*.006:0;cam.vx+=((ax-cam.x)*26-cam.vx*7)*dt;cam.vy+=((ay-cam.y)*60-cam.vy*7)*dt;cam.x+=cam.vx*dt;cam.y+=cam.vy*dt;cam.z+=((party>0?.022*Math.abs(Math.sin(T*3.75)):0)-cam.z)*Math.min(1,dt*6);}
function mimic(dt){let i=0,w=0;const nearF=ptr.d&&Math.hypot(ptr.x-.5,(ptr.y-.55)*1.5)<.15;
  if(prank&&prank.on){i=0;w=.95;}else if(heatT>0&&talkT<=0&&hit.t>.42&&!ptr.d){i=0;w=0;}else if(hit.t<.42){i=0;w=.95;}else if(cold>.45){i=1;w=.8;}else if(tool==='soap'&&nearF){i=0;w=1;}else if(tool==='water'&&ptr.d&&ladle>0&&Math.abs(tp.x-.5)<.16){i=0;w=1;}
  else if(talkT>0){i=2;w=clamp(.55+.75*Math.sin(T*17)*Math.sin(T*6.3+1),0,1);}
  if(side==='b')w=0;
  if(i!==face.i){face.w-=dt*14;if(face.w<=0){face.w=0;face.i=i;}}else face.w+=clamp(w-face.w,-dt*(i===2?9:7),dt*(i===2?9:16));
  talkT-=dt;face.bt-=dt;if(face.bt<0){face.bt=Math.random()<.18?.32:rnd(1.8,4.8);face.bb=.17;}face.bb=Math.max(0,(face.bb||0)-dt);face.b=face.i===0&&face.w>.5?0:Math.sin(Math.PI*clamp(face.bb/.17,0,1));face.b=side==='b'?0:Math.min(1,face.b*1.5);
  face.sx*=1-dt*5;face.sy*=1-dt*5;pokeT-=dt;for(const k of['A','B']){const e=exT[k];if(!e)continue;exFast[k]=Math.max(0,exFast[k]-dt);exP[k]=(exP[k]+dt/PER[e.id]*(exFast[k]>0?1.8:1))%1;}}
function step1(dt){if(mode!=='load'){exA=clamp(exA+(showUp?dt*3.2:0),0,1);if(guest&&showUp)has=Math.min(1,has+dt*3.2);}if(mode==='rest'){T+=dt;restTick(dt);return;}T+=dt;camTick(dt);mimic(dt);bearTick(dt);gagTick(dt);askTick(dt);fevTick(dt);ring=(ring+dt)%RING;venSw+=dt;if(pend&&venSw>=.045){const p=pend;pend=null;strike(p[0],p[1],p[2]);}hit.t+=dt;burstT+=dt;stT-=dt;wrongT-=dt;stepDone-=dt;flash=Math.max(0,flash-dt*2.2);burstA*=1-dt*.55;
  cracT-=dt;if(cracT<0){cracT=rnd(.05,.7);snd.crack();}
  if(bubT>0&&(bubT-=dt)<=0)$('bub').classList.remove('v');if(toT>0&&(toT-=dt)<=0)$('toast').classList.remove('v');
  const play=mode==='play';temp=Math.max(42,temp-dt*(play?1.55:.3)*(1+served*.02));hot=lerp(hot,clamp((temp-45)/60,0,1),dt*1.5);steam=lerp(steam,clamp((temp-50)/75,.10,.95)*.72+burstA*.25,dt*.8);
  if(!prank){cold=Math.max(0,cold-dt*.16);frost=Math.max(0,frost-dt*.30);}
  if(play){timeIn+=dt;if(prankAt>0&&!ivSaid&&timeIn>prankAt-4.2&&!prank){ivSaid=true;party=3;snd.ivan('hi');chat(IVAN,'Парни!.. Сейчас я вас всех…');toT=9;setTimeout(()=>{if(mode==='play'&&ivSaid)chat(IVAN,'…а потом ко мне в баню поедем!');},2350);}
    if(prankAt>0&&timeIn>prankAt&&!prank){prankAt=0;startPrank();}
    if(prank)runPrank(dt);else{const lo=guest.lo||68,hi=guest.hiT||98;pat-=dt/patMax*(temp<lo-6?1.6:temp>hi+4?2:1);if(temp<lo-8&&hintT<=0){hintT=6;say(pick(['Холодно! Поддай!','Поддай ещё!','Парку бы…']),1.8);}hintT-=dt;
      if(tool==='soap')scrub(dt);else if(loops.scrub)loops.scrub.g.gain.setTargetAtTime(0,ac.currentTime,.03);pour(dt);
      progT-=dt;if(progT<=0){progT=.12;prgs=progress();setRing(prgs);if(prgs>=1&&curStep()!=='venik')nextStep();}
      if(pat<=0)leave();chatT-=dt;if(chatT<0){chatT=rnd(5,9);chat();}}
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
  const fl=1+.10*Math.sin(T*11.3)*Math.sin(T*7.1)+.07*Math.sin(T*23.7+1.3),lampF=(1+.012*Math.sin(T*50))*(prank&&prank.on?1-.34*Math.max(0,Math.sin(prank.ph*6.283+.6)):1)*(heatT>0?1.10+.06*Math.sin(T*11):1),fk=cur.F*(.40+.36*hot)*fl;
  uploadPaint();gl.disable(gl.BLEND);
  // живая камера: слои едут с разной скоростью
  const px=.0085*Math.sin(T*.31)+.0050*Math.sin(T*.83)+cam.x,py=.0050*Math.sin(T*.43+1)+cam.y,zm=1.034+.012*Math.sin(T*.23)+cam.z;
  const lay=k=>[.5+(view[0]-.5)/zm+px*k,.5+(view[1]-.5)/zm+py*k,view[2]/zm,view[3]/zm],vB=lay(.35),vE=lay(.75);
  const cl=[cur.L[0]*lampF,cur.L[1]*lampF,cur.L[2]*lampF],cf=[fk,fk*.97,fk*.94];
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbE.f);gl.viewport(0,0,fbE.w,fbE.h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  if(exT.A&&exT.B){const fl_=exT.B.id==='ivanp',eA=fl_?exT.B:exT.A,eB=fl_?exT.A:exT.B,e=PE,a=META.ex[eA.id],b0=META.ex[eB.id],shB=(b0.sh||0)*(1-ss(.89,.935,view[0]+view[2])),b={leg:b0.leg,r:[b0.r[0]-shB,b0.r[1],b0.r[2],b0.r[3]]};gl.useProgram(e.p);useQuad();[e.aL,e.aW,e.aF,e.aK].forEach((l,i)=>bindT(l,i,eA.t[i]));[e.cL_,e.cW_,e.cF_,e.cK].forEach((l,i)=>bindT(l,4+i,eB.t[i]));
    gl.uniform4fv(e.uView,vE);gl.uniform4fv(e.uRa,a.r);gl.uniform4fv(e.uRc,b.r);gl.uniform2f(e.uLg,a.leg,b.leg);{const m=party>0?.028:.012,w=party>0?7.5:1.9;gl.uniform4f(e.uSwy,m*Math.sin(T*w),party>0?.010*Math.abs(Math.sin(T*w)):0,m*Math.sin(T*w+1.1),party>0?.010*Math.abs(Math.sin(T*w+.8)):0);}gl.uniform3fv(e.uFa,exFrame(fl_?'B':'A'));gl.uniform3fv(e.uFc,exFrame(fl_?'A':'B'));gl.uniform3fv(e.uL,cl);gl.uniform3fv(e.uW,cur.W);gl.uniform3fv(e.uF,cf);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);}
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbS.f);gl.viewport(0,0,fbS.w,fbS.h);gl.useProgram(PS.p);useQuad();const u=PS;
  bindT(u.bL,0,tex.lamp);bindT(u.bW,1,tex.win);bindT(u.bF,2,tex.fire);bindT(u.bA,3,tex.aux);bindT(u.gL,4,(gt[side]&&gt[side].lamp)||blank);bindT(u.gW,5,(gt[side]&&gt[side].win)||blank);bindT(u.gF,6,(gt[side]&&gt[side].fire)||blank);bindT(u.gA,7,(gt[side]&&gt[side].aux)||blank);bindT(u.gM,8,(gt[side]&&gt[side].mask)||blank);bindT(u.uPaint,9,ptex);bindT(u.uFoam,10,tex.foam);bindT(u.uEx,11,fbE.t);bindT(u.uBr,14,tex.bear||blank);gl.uniform3f(u.uBear,bear.x,bear.y,party>0?7:2.2);bindT(u.gK,12,(gt[side]&&gt[side].al)||blank);bindT(u.uFx,13,(gt[side]&&gt[side].fx)||blank);
  gl.uniform4fv(u.uView,vB);gl.uniform2f(u.uGp,px*1.05/REG[2],py*1.05/REG[3]);gl.uniform2f(u.uTurn,cam.tx,cam.ty);gl.uniform1f(u.uLean,cam.tx*.75+.014*Math.sin(T*.9)+(party>0?.022*Math.sin(T*7.5):0));gl.uniform1f(u.T,T);gl.uniform4fv(u.uReg,REG);gl.uniform3fv(u.cL,cl);gl.uniform3fv(u.cW,cur.W);gl.uniform3fv(u.cF,cf);gl.uniform1f(u.uHas,has);gl.uniform1f(u.uBreath,Math.sin(T*1.55)+.25*Math.sin(T*3.1));gl.uniform1f(u.uCold,cold);
  gl.uniform4f(u.uHit,hit.x,hit.y,hit.t,hit.p);gl.uniform3fv(u.uSkin,guest?guest.skin:[.6,.4,.3]);gl.uniform3fv(u.uRobe,guest?guest.robe:[.6,.5,.4]);gl.uniform4fv(u.uFace,META.face);gl.uniform3f(u.uXp,face.i,face.w,face.b);gl.uniform2f(u.uSway,face.sx+.0022*Math.sin(T*.73)+.0012*Math.sin(T*1.9),face.sy+.0016*Math.sin(T*1.13));gl.uniform2f(u.uSt,META.stones[0],META.stones[1]);gl.uniform4fv(u.uWinR,winR());gl.uniform1f(u.uPan,PAN[theme.pl]?1:0);gl.uniform4fv(u.uDoor,META.doorR);gl.uniform3fv(u.uS0,theme.s0);gl.uniform3fv(u.uS1,theme.s1);gl.uniform3fv(u.uTree,theme.tree);gl.uniform4fv(u.uWth,theme.wth);
  gl.uniform1f(u.uFire,(.62+.5*hot)*fl);gl.uniform1f(u.uSteam,steam);gl.uniform1f(u.uHot,hot);gl.uniform1f(u.uPl,theme.pl);gl.uniform1f(u.uExA,exA);gl.uniform3f(u.uBurst,burstA*Math.exp(-burstT*.35),Math.min(1.6,burstT*.55),0);gl.uniform1f(u.uExpo,theme.ex);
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
function moveTool(dt){let tx=ptr.x,ty=ptr.y;if(!ptr.on){tx=.79;ty=.73;}const k=1-Math.pow(.0000005,dt);tp.x=lerp(tp.x,tx,k);tp.y=lerp(tp.y,ty,k);tp.r=lerp(tp.r||0,tool==='water'&&ptr.d&&ladle>0?1:0,1-Math.pow(.0005,dt));}
function drawTool(dt,li){let a=0,s=.09,t=tex[tool];let ox=0,oy=0,lift=.012;
  if(tool==='soap'){s=.082;a=Math.sin(tp.x*14)*.35+Math.sin(tp.y*17)*.25;lift=ptr.d?.004:.018;}
  else if(tool==='venik'){s=.190;li=[li[0]*1.45,li[1]*1.45,li[2]*1.35];const w=venSw<.045?venSw/.045:Math.exp(-(venSw-.045)*13);a=1.05+venA-w*(.75+venA);ox=.055*(1-w*.6);oy=.055*(1-w);s*=1-.10*w;lift=.02*(1-w)+.004;
    // метроном-кольцо
    if(curStep()==='venik'){const el2=$('beat'),ph=venSw<.64?Math.min(1,venSw/RING):ring/RING,p=toCss(ptr.on?ptr.x:bc[0],ptr.on?ptr.y:bc[1]);el2.style.transform='translate('+p[0]+'px,'+p[1]+'px)';$('beatr').style.transform='scale('+(1+1.5*(1-ph)).toFixed(3)+')';$('beatr').style.opacity=(.15+.85*ph).toFixed(2);}}
  else{s=.150;a=.06+tp.r*.50;ox=.085;oy=-.135-.012*tp.r;lift=.02;}
  
  const x=tp.x+ox,y=tp.y+oy;gl.useProgram(PH.p);useQuad();bindT(PH.t,0,t);spr(PH,0,x-lift*.8,y+lift*1.2,s*1.03,a,li,.42);gl.useProgram(PR.p);bindT(PR.t,0,t);spr(PR,0,x,y,s,a,li,1);}
let manual=false;function frame(now){const dt=clamp((now-last)/1000,.001,.05);last=now;try{fa+=now-(frame.p||now);frame.p=now;fn++;if(fn===70){const m=fa/fn;if(m>27&&q>.55&&!DEV){q*=.82;resize();}fa=0;fn=0;}
    if(!manual){step1(dt);if(mode!=='rest')draw(dt);}}catch(e){fail(e);return;}requestAnimationFrame(frame);}
/* ============ старт ============ */
(async function(){resize();window.addEventListener('resize',()=>{resize();if(mode==='rest')restSize();});$('rgo').onclick=restEnd;hud();
  await loadBg(0);const im=await Promise.all([A.foam,A.tools.soap,A.tools.venik,A.tools.water,A.leaf,A.bear].map(img));['foam','soap','venik','water','leaf','bear'].forEach((k,i)=>tex[k]=texOf(im[i]));
  G.forEach(g=>{const i=new Image();i.src=A.g[g.id].photo;i.alt=g.name;$('mfaces').appendChild(i);});$('mbest').textContent=best?'Рекорд: '+fmt(best):'';
  await seat();mode='menu';$('load').classList.remove('v');$('menu').classList.add('v');last=performance.now();requestAnimationFrame(frame);
  if(DEV)window.__bot=(sec,sk)=>{// «живой» игрок: дрожит рука, запаздывает реакция
    const B=window.__bs||(window.__bs={sw:0,rt:0,st:0,tg:0,log:[]});for(let n=0;n<sec*60;n++){const dt=1/60;if(mode==='play'){const k=curStep();if(prank){if(!B.pp){B.pp=1;(B.pr=B.pr||[]).push(Math.round(T));}B.st-=dt;if(B.st<0){prankTap();B.st=rnd(.18,.34)/sk;}}
      else{B.pp=0;if(tool!==k&&(B.rt+=dt)>.55/sk){setTool(k);B.rt=0;}if(tool===k)B.rt=0;
        if(ask){B.tg+=dt;if(B.tg>rnd(.8,1.6)/sk){if(Math.random()<.55+.4*sk){if(ask.ty==='heat')splashStones();else askEnd(true);}else B.tg=-9;}}else B.tg=0;
        if(temp<(guest.lo||68)-4/sk){B.st+=dt;if(B.st>.8/sk){splashStones();B.st=0;}}
        const t=T;if(tool==='soap'||tool==='water'){ptr.on=true;ptr.d=Math.sin(t*1.1)>-.86;ptr.x=bc[0]+.17*Math.sin(t*(tool==='soap'?6.2*sk:2.2))+.05*Math.sin(t*1.7);ptr.y=tool==='soap'?.49+.28*((t*.30*sk)%1):.48+.12*((t*.25)%1);}
        else if(tool==='venik'){ptr.d=false;ptr.on=true;B.sw-=dt;if(B.sw<0){B.sw=rnd(.20,.38)/sk;ptr.x=bc[0]+rnd(-.08,.08);ptr.y=bc[1]+rnd(-.05,.05);swing();}}}
      if(guest!==B.g){B.g=guest;B.log.push([guest.id,0,0,0]);}const L=B.log[B.log.length-1];if(L){L[1]=Math.round(timeIn*10)/10;L[2]=Math.round(pat*100);L[3]=Math.round(score);}}
      else ptr.d=false;step1(dt);if(mode==='over')return'over';}return mode;};
  if(DEV)window.__b={dbg(){return{hits,combo,ring,on:onBack(ptr.x,ptr.y),p:[ptr.x,ptr.y],backN}},get s(){return{side,mode,step,prog:prgs,temp,pat,score,lives,served,hits,q,guest:guest&&guest.id,water:water.length};},prank(){startPrank();},bear(){bear.t=0;bear.n=0;},ivan(){ivanIn=1;},ask(t){askNew(t||"tap");},gagk(k){gagN=0;gagL="";gag={t:0,s:0,k};},fever(){fev(1);},async empty(i){await this.place(i);showUp=0;exA=0;has=0;const t=THEMES[i].pl;$('pn').textContent=PNAME[t][0];$('pt').textContent=PNAME[t][1];$('place').classList.add('v');document.body.classList.remove('playing');$('bub').classList.remove('v');draw(.016);},rest(){return rest();},async place(i){await loadBg(THEMES[i].pl);theme=THEMES[i];cur.L=theme.L.slice();cur.W=theme.W.slice();cur.F=theme.F;},gag(){gagN=0;},setG(id){qGuests=[G.find(g=>g.id===id)].concat(shuffle(G.filter(g=>g.id!==id)));gi=0;},theme(){},fill(){for(let i=0;i<N;i++)if(mS[i]>60){foam[i]=.9;dirt[i]=0;wet[i]=1;}},set(o){if('temp'in o)temp=o.temp;if('pat'in o)pat=o.pat;if('lives'in o)lives=o.lives;if('score'in o)score=o.score;},go(id){qGuests=[G.find(g=>g.id===id)].concat(shuffle(G.filter(g=>g.id!==id)));gi=0;return swap(true);},toCss,ring:()=>ring/RING,man(v){manual=v;},draw(){draw(.016);},
    sim(sec,kind){let n=0;const st0=step;for(;n<sec*60;n++){const t=n/60;if(kind==='soap'||kind==='water'){ptr.on=true;ptr.d=true;ptr.x=bc[0]+.20*Math.sin(t*(kind==='soap'?9:2.4));ptr.y=kind==='soap'?.49+.28*((t*.45)%1):.50+.10*((t*.3)%1);}
      else if(kind==='venik'){ptr.on=true;if(venSw>.26){ptr.x=bc[0]+.08*Math.sin(n);ptr.y=bc[1]+.05*Math.cos(n*1.3);swing();}}else ptr.d=false;
      if(kind&&temp<76)splashStones();step1(1/60);if(kind&&(step!==st0||mode!=='play'))break;}ptr.d=false;return +(n/60).toFixed(2);}};
})().catch(fail);
})();
