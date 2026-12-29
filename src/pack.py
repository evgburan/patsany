import base64,json,sys,os,subprocess,numpy as np
G='/home/claude/game/';AS=G+'assets/';OLD='/tmp/claude-0/s/810164978498/scratchpad/'
b=lambda p,m='image/webp':'data:%s;base64,'%m+base64.b64encode(open(p,'rb').read()).decode()
ids='buran kim pasha danila kirill tim'.split()
A={'bg':{k:b(AS+f'bg_{k}.webp') for k in('lamp','win','fire','aux')},'g':{i:{k:b(AS+f'{i}_{k}.webp') for k in('lamp','win','fire','aux','mask','photo')} for i in ids},'foam':b(AS+'foam.webp'),'leaf':b(AS+'leaf.webp'),'tools':{'soap':b(AS+'mochalka.webp'),'venik':b(AS+'venik.webp'),'water':b(AS+'kovsh.webp')}}
A['g']['danila']['photo2']=A['g']['danila']['photo'];A['g']['danila']['photo']=b(AS+'danila2_photo.webp')
m=json.load(open(G+'meta.json'));p=[q[:2] for q in m['photo']]
# гомография кадр -> фото
M=[];Y=[]
for (x,y),(u,v) in zip(p,[(0,0),(1,0),(1,1),(0,1)]):
    M+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];Y+=[u,v]
h=list(np.linalg.solve(np.array(M,float),np.array(Y,float)))+[1]
m['ph']=[h[0],h[3],h[6],h[1],h[4],h[7],h[2],h[5],h[8]]
def rect(q):
    x=[a[0] for a in q];y=[a[1] for a in q];return [min(x),min(y),max(x)-min(x),max(y)-min(y)]
m['winR']=rect(m['win']);m['doorR']=rect(m['door']);m['reg']=json.load(open(G+'reg.json'))
F=G+'npm/node_modules/';fonts=''
for fam,dirn,name,w in(('Oran','@fontsource/oranienbaum/files/oranienbaum-%s-400-normal.woff2','oran','400'),('Golos','@fontsource-variable/golos-text/files/golos-text-%s-wght-normal.woff2','golos','400 900')):
    for sub,rng in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+2000-206F,U+20AC,U+2212')):
        src=F+dirn%sub;out=AS+f'{name}_{sub}.woff2'
        if not os.path.exists(out): subprocess.run([sys.executable,'-m','fontTools.subset',src,'--unicodes='+('U+0400-045F,U+2116' if sub=='cyrillic' else 'U+0020-007E,U+00A0,U+00AB,U+00B0,U+00BB,U+00D7,U+2013,U+2014,U+2026'),'--flavor=woff2','--output-file='+out,'--layout-features=*'],check=True)
        fonts+="@font-face{font-family:%s;font-weight:%s;font-display:swap;src:url(%s) format('woff2');unicode-range:%s}\n"%(fam,w,b(out,'font/woff2'),rng)
js=open(G+'src/game.js').read();js=js.replace('/*SHADERS*/',open(G+'src/shaders.js').read()).replace('/*ASSETS*/',json.dumps(A)).replace('/*META*/',json.dumps(m)).replace('/*VOICES*/',open(G+'voices_ruaalberto/voices.txt').read()).replace('/*PHR*/',open(OLD+'phr.txt').read())
s=open(G+'src/index.html').read().replace('/*FONTS*/',fonts).replace('/*GAME*/',js)
open(G+'index.html','w').write(s);open('/tmp/chk.js','w').write(js);print(len(s)/1e6,'MB')
