# Genera la web: sitio/ (la que se publica, con seo.py) y artifact/ (sin reproductor, para claude.ai).
# Necesita lo que hay en requirements.txt.
import json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
j=json.load(open('cintas.json'));G=json.load(open('logos.json'))
# logotipos en láminas de 5x10 casillas, por número de cintas
import collections,glob
from PIL import Image
n=collections.Counter(c[2] for c in j['cintas']);K=[k for k,_ in n.most_common() if k in G];W,H=384,248
for o in('artifact','sitio'):
    os.makedirs(o,exist_ok=True)
    for f in glob.glob(o+'/logos*.webp'):os.remove(f)
for v in j['salas'].values():del v[3:]
for p in range(0,len(K),50):
    L=Image.new('RGB',(W*5,H*10),'#888')
    for q,k in enumerate(K[p:p+50]):
        b=Image.new('RGB',(W,H),G[k][1]);a=Image.open('logos/'+G[k][0]+'.webp').convert('RGB');z=min(344/a.width,212/a.height);a=a.resize((round(a.width*z),round(a.height*z)),Image.LANCZOS)
        b.paste(a,((W-a.width)//2,(H-a.height)//2));L.paste(b,(q%5*W,q//5*H));j['salas'][k].append(p+q)
    for o in('artifact','sitio'):L.save(f'{o}/logos{p//50}.webp',quality=80,method=6)
d=json.dumps(j,ensure_ascii=False,separators=(',',':'));t=open('template.html').read()
f=lambda n:f'{n:,}'.replace(',','.')
# artifact/: todo en una página, con los datos en cintas.json
open('artifact/index.html','w').write(t.replace('@@PLAYER@@','enlace').replace('@@DATA@@',"await(await fetch('cintas.json')).json()").replace('@@MAPA@@',open('mapa.json').read().strip()).replace('@@NE@@',f'{len(j["cintas"]):,}').replace('@@SE@@',f'{len(j["salas"]):,}').replace('@@N@@',f(len(j['cintas']))).replace('@@S@@',f(len(j['salas']))))
open('artifact/cintas.json','w').write(d)
# sitio/: una dirección por idioma, discoteca, zona, año y DJ
import seo
seo.genera(j,G,json.load(open('mapa.json')),t)
