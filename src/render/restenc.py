import json,sys;sys.path.insert(0,'/home/claude/game/render')
from PIL import Image
G='/home/claude/game/';h=json.load(open(G+'rest/heads.json'))
a=Image.open(G+'rest/bliss.png').convert('RGB');a.save(G+'assets5/rest_bliss.webp',quality=86,method=6)
for k in('open','ha'):
    b=Image.open(G+f'rest/{k}.png').convert('RGB');print(k,b.size,a.size);b.save(G+f'assets5/rest_{k}.webp',quality=82,method=6)
# пар идёт от стаканов
json.dump(dict(h=h,v=[.14,b.height/a.height],cup=json.load(open(G+'rest/cups.json'))),open(G+'rest/meta.json','w'))
