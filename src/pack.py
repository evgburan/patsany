import base64,json,sys,os,subprocess,numpy as np
G='/home/claude/game/';AS=G+'assets6/';A1=G+'assets/';OLD='/tmp/claude-0/s/810164978498/scratchpad/'
b=lambda p,m='image/webp':'data:%s;base64,'%m+base64.b64encode(open(p,'rb').read()).decode()
ids='buran kim pasha danila kirill tim'.split()
A={'bg':{p:{k:b(AS+f'bg_{p}_{k}.webp') for k in('lamp','win','fire','aux')} for p in('kola','toly','msk','gre','per')},'rest':{k:b(AS+f'rest_{k}.webp') for k in('bliss','open','ha')},'g':{i:{**{v:{k:b(AS+f'{i}{v}_{k}.webp') for k in('lamp','win','fire','aux','mask','al')+(('fx',) if v=='f' else ())} for v in 'fb'},'photo':b(A1+i+'_photo.webp')} for i in ids},'ex':{i:{k:b(AS+f'ex_{i}_{k}.webp') for k in('lamp','win','fire','al')} for i in ids+['ivan','ivanp']},'bear':b(AS+'ivan.webp'),'foam':b(A1+'foam.webp'),'leaf':b(A1+'leaf.webp'),'tools':{'soap':b(A1+'mochalka.webp'),'venik':b(A1+'venik.webp'),'water':b(A1+'kovsh.webp')}}
A['g']['danila']['photo2']=A['g']['danila']['photo'];A['g']['danila']['photo']=b(A1+'danila2_photo.webp')
m=json.load(open(G+'meta2.json'));m.update(json.load(open(G+'layout6.json')))
def rect(q):
    x=[a[0] for a in q];y=[a[1] for a in q];return [min(x),min(y),max(x)-min(x),max(y)-min(y)]
m['rest']=json.load(open(G+'rest/meta.json'));wr=json.load(open(G+'winr.json'));m['winRs']={k:[0,0,1,round(v[1]+v[3],4)] for k,v in wr.items()};m['winR']=rect(m['win']);m['doorR']=rect(m['door'])
F=G+'npm/node_modules/';fonts=''
for fam,dirn,name,w in(('Oran','@fontsource/oranienbaum/files/oranienbaum-%s-400-normal.woff2','oran','400'),('Golos','@fontsource-variable/golos-text/files/golos-text-%s-wght-normal.woff2','golos','400 900')):
    for sub,rng in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+2000-206F,U+20AC,U+2212')):
        src=F+dirn%sub;out=A1+f'{name}_{sub}.woff2'
        if not os.path.exists(out): subprocess.run([sys.executable,'-m','fontTools.subset',src,'--unicodes='+('U+0400-045F,U+2116' if sub=='cyrillic' else 'U+0020-007E,U+00A0,U+00AB,U+00B0,U+00BB,U+00D7,U+2013,U+2014,U+2026'),'--flavor=woff2','--output-file='+out,'--layout-features=*'],check=True)
        fonts+="@font-face{font-family:%s;font-weight:%s;font-display:swap;src:url(%s) format('woff2');unicode-range:%s}\n"%(fam,w,b(out,'font/woff2'),rng)
js=open(G+'src/game.js').read();js=js.replace('/*SHADERS*/',open(G+'src/shaders.js').read()).replace('/*ASSETS*/',json.dumps(A)).replace('/*META*/',json.dumps(m)).replace('/*VOICES*/',open(G+'voices_ruaalberto/voices.txt').read()).replace('/*IVV*/',','.join(k+':"'+base64.b64encode(open(G+'voices_ivan/'+k+'.mp3','rb').read()).decode()+'"' for k in('hi','help'))).replace('/*PHR*/',open(OLD+'phr.txt').read())
s=open(G+'src/index.html').read().replace('/*FONTS*/',fonts).replace('/*GAME*/',js)
open(G+'index.html','w').write(s);open('/tmp/chk.js','w').write(js);print(len(s)/1e6,'MB')
