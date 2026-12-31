# Escribe sitio/: la aplicación en español e inglés y una página por discoteca, zona, año y DJ,
# con sus títulos, descripciones, enlaces entre idiomas, datos estructurados y mapa del sitio.
# La dirección pública sale de web.json: si cambia el dominio, basta con cambiarla ahí.
import collections,hashlib,html,json,os,re,shutil,unicodedata
from bs4 import BeautifulSoup

NOM='Iberian Club Tapes'
E=lambda s:html.escape(str(s),quote=True)
norm=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).lower()
slug=lambda s:re.sub(r'[^a-z0-9]+','-',norm(s).replace("'",'').replace('’','')).strip('-') or 'x'
# DJ de una sola palabra que son nombres artísticos: los nombres de pila sueltos (Iván, Marta...) no tienen
# página porque pueden juntar a personas distintas.
SOLOS={'napo','pepo','yke','takoni','pastis','buenri','sideral','skudero','kultur','julius','tomillo','juandy','rafis','manoley'}
NO_DJ={'los gemelos','los gemelos javi','julen e idoia'}
MIN_DJ=3
IGUALES={'Vicente Mafia':'Vicente Maffia'} # la misma persona escrita de dos formas
VISTAS={'c':('',''),'s':('discotecas/','clubs/'),'m':('mapa/','map/'),'r':('radio/','radio/'),'h':('historia/','story/')}
# zonas que han cambiado de nombre después de publicarse: conservan su dirección
ZONAS_FIJAS={'ibi':('ibiza','ibiza')}
CARPETAS={'u':('discotecas/','clubs/'),'z':('zonas/','regions/'),'y':('anos/','years/'),'d':('dj/','dj/')}

def objeto(t,nombre):
    """Lee del template un objeto de textos de JavaScript, para no escribirlos dos veces."""
    m=re.search(r'const '+nombre+r'=\{(.*?)\};\n',t)
    return {a or b:v.replace("\\'","'") for a,b,v in re.findall(r"(?:'([^']+)'|(\w+)):\[?'((?:[^'\\]|\\.)*)'",m[1])}

def genera(j,logos,mapa,t):
    cfg=json.load(open('web.json'));URL=cfg['url'].rstrip('/')+'/'
    out='sitio';láminas={f:open(f'{out}/{f}','rb').read() for f in os.listdir(out) if re.fullmatch(r'logos\d+\.webp',f)}
    shutil.rmtree(out);os.makedirs(out)
    for f,b in láminas.items():open(f'{out}/{f}','wb').write(b)
    def escribe(ruta,txt):
        p=os.path.join(out,ruta,'index.html') if ruta=='' or ruta.endswith('/') else os.path.join(out,ruta)
        os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w').write(txt)

    # ---- textos y datos
    Zes,Zen,ZTes,ZTen,Hes,Hen,MES=(objeto(t,n) for n in('Z','ENZ','ZT','ENT','H','ENH','MES'))
    COL=dict(re.findall(r"(\w+):\['[^']*','(#\w+)'\]",re.search(r'const Z=\{(.*?)\};\n',t)[1]))
    ALIAS=json.loads(re.search(r'const ALIAS=(\{.*?\})',t)[1]) # otros nombres de un DJ
    P=r'[^\W\d_]'
    def ordinal(n):return f'{n}'+('th' if 10<n%100<14 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th'))
    def tf(s): # fechas en inglés, igual que tf() en la página
        if not s:return s
        r=re.sub(rf'Noche de Reyes|(?<!{P})Reyes(?!{P})','Epiphany',s)
        for a,b in(('Año nuevo','New Year'),('Fin de año','New Year’s Eve'),('Semana Santa','Easter week')):r=re.sub(a,b,r,flags=re.I)
        r=re.sub(r'(\d+)\s*(?:[ºª°]|er)(?=\s*aniversario)',lambda m:ordinal(int(m[1])),r,flags=re.I)
        r=re.sub(f'{P}+',lambda m:MES.get(m[0].lower(),m[0]),r)
        return r[0].upper()+r[1:] if re.match('[A-ZÁÉÍÓÚÑ]',s) else r
    def tl(s):
        s=re.sub(r'^Tienda de discos, ','Record shop, ',s);s=re.sub(r'^Provincia de (.*)$',r'\1 province',s)
        return s.replace('Andalucía','Andalusia').replace(' y Jerez',' and Jerez')
    num=lambda n,l:f'{n:,}' if l=='en' else f'{n:,}'.replace(',','.')
    cin=lambda n,l:num(n,l)+(' tape' if l=='en' else ' cinta')+('' if n==1 else 's')
    dur=lambda m:(f'{m//60} h'+(f' {m%60} min' if m%60 else '')) if m>=60 else f'{m} min'
    CI=[dict(zip(('src','id','s','y','f','dj','m','de','ch'),(*c,-1)[:9])) for c in j['cintas']]
    porsala=collections.defaultdict(list)
    for c in CI:porsala[c['s']].append(c)
    djs=lambda c:[(lambda n:IGUALES.get(n,n))(re.sub(r'\s*\(.*?\)$','',d).strip()) for d in re.split(r', | y | and | e (?=[IÍ])',c['dj']) if d.strip()]
    sn=lambda k,l:'Unidentified club' if l=='en' and k=='anon' else j['salas'][k][0]
    clave=lambda d:slug(d).replace('-',' ') # une las variantes de un DJ: «F.E.O.S.» y «F.E.O.S»
    slg=lambda k,l:tl(j['salas'][k][1]) if l=='en' else j['salas'][k][1]
    szo=lambda k:j['salas'][k][2]
    pueblo=lambda k:(mapa['t'].get(szo(k)+'|'+j['salas'][k][1]) or [''])[0]
    def años(cs):
        y=[c['y'] for c in cs if c['y']];return (min(y),max(y)) if y else None
    def ran(cs,l,vacío=''):
        a=años(cs);return vacío if not a else str(a[0]) if a[0]==a[1] else f'{a[0]}–{a[1]}'
    orden=sorted(j['salas'],key=lambda k:(-len(porsala[k]),norm(j['salas'][k][0])))

    # ---- direcciones: rutas.json guarda las ya publicadas para que no cambien nunca. Entre las salas nuevas,
    # la que tiene más cintas se queda el nombre corto si está libre; las demás añaden localidad
    fijas=json.load(open('rutas.json'));rutas={k:v for k,v in fijas.items() if k in j['salas']};usadas=set(fijas.values())
    for k in orden:
        if k in rutas:continue
        v=j['salas'][k];b=slug(v[0]);ops=[b,f'{b}-{slug(pueblo(k) or v[2])}',f'{b}-{slug(k)}']
        r=next(o for o in ops+[f'{b}-{i}' for i in range(2,99)] if o not in usadas);usadas.add(r);rutas[k]=r
    json.dump({**fijas,**rutas},open('rutas.json','w'),ensure_ascii=False,indent=0,sort_keys=True)
    ZS={z:ZONAS_FIJAS.get(z) or (slug(Zes[z]),slug(Zen[z])) for z in Zes}
    var=collections.defaultdict(collections.Counter);pordj=collections.defaultdict(list)
    for c in CI:
        for d in dict.fromkeys(x for x in djs(c) if '?' not in x):var[clave(d)][d]+=1;pordj[clave(d)].append(c)
    # dj.json: DJ con página publicada; la conservan aunque al unir cintas repetidas bajen del mínimo
    fijos=set(json.load(open('dj.json')));DJ={}
    for d,cs in sorted(pordj.items(),key=lambda x:(-len(x[1]),x[0])):
        if (len(cs)<MIN_DJ and slug(d) not in fijos) or d in NO_DJ or (' ' not in d and d not in SOLOS) or re.search('aniversario|homenaje|residente|varios|noche|fiesta',d):continue
        nombre=max(var[d],key=lambda n:(var[d][n],n));DJ[d]=(slug(nombre),nombre)
    vistos=collections.Counter(v[0] for v in DJ.values());assert max(vistos.values())==1,vistos.most_common(3)
    if fijos-set(vistos):print('AVISO: DJ ya publicados que se quedan sin página:',*sorted(fijos-set(vistos)))
    json.dump(sorted(fijos|set(vistos)),open('dj.json','w'),ensure_ascii=False,indent=0)
    AN=sorted({c['y'] for c in CI if c['y']})
    def R(tipo,k,l):
        i=l=='en';pre='en/' if i else ''
        if tipo in VISTAS:return pre+VISTAS[tipo][i]
        return pre+CARPETAS[tipo][i]+({'u':lambda:rutas[k]+'/','z':lambda:ZS[k][i]+'/','y':lambda:f'{k}/','d':lambda:DJ[k][0]+'/' if k else ''}[tipo]())

    # ---- archivos comunes
    css=t[t.index('<style>')+7:t.index('</style>')];js=t[t.rindex('<script>')+8:t.rindex('</script>')]
    j['rutas']=rutas
    js=js.replace('@@DATA@@','DATOS[0]').replace('@@MAPA@@','DATOS[1]')
    comunes={'estilo.css':css.strip()+'\n','app.js':js.strip()+'\n','pagina.js':open('pagina.js').read(),
        'datos.js':'var DATOS='+json.dumps([{k:j[k] for k in('salas','cintas','canales','radio','iv','otras','rutas')},mapa],ensure_ascii=False,separators=(',',':'))+';\n'}
    ver={}
    for f,b in comunes.items():ver[f]=f+'?v='+hashlib.sha256(b.encode()).hexdigest()[:8];escribe(f,b)
    for f in os.listdir('imagenes'):shutil.copyfile('imagenes/'+f,f'{out}/{f}')
    os.makedirs(out+'/logos')
    for k in logos:
        if k in j['salas']:shutil.copyfile(f'logos/{logos[k][0]}.webp',f'{out}/logos/{logos[k][0]}.webp')

    mapaweb=[]
    raiz=lambda ruta:'../'*ruta.count('/')
    def cabeza(tit,desc,res,en,l,ld,indexar=True):
        ruta=en if l=='en' else res;r=raiz(ruta);can=URL+ruta;h=[
         '<meta charset="utf-8">',f'<title>{E(tit)}</title>',f'<meta name="description" content="{E(desc)}">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">','<meta name="referrer" content="strict-origin-when-cross-origin">']
        if indexar:
            h+=[f'<link rel="canonical" href="{can}">',f'<link rel="alternate" hreflang="es" href="{URL+res}">',f'<link rel="alternate" hreflang="en" href="{URL+en}">',f'<link rel="alternate" hreflang="x-default" href="{URL+res}">','<meta name="robots" content="max-image-preview:large">']
            if l=='es':mapaweb.append((res,en))
        else:h+=['<meta name="robots" content="noindex,follow">']
        h+=[f'<meta property="og:site_name" content="{NOM}">','<meta property="og:type" content="website">',f'<meta property="og:title" content="{E(tit)}">',f'<meta property="og:description" content="{E(desc)}">',f'<meta property="og:url" content="{can}">',
         f'<meta property="og:image" content="{URL}compartir.png">','<meta property="og:image:width" content="1200">','<meta property="og:image:height" content="630">',f'<meta property="og:image:alt" content="{NOM}">',
         f'<meta property="og:locale" content="{"en_GB" if l=="en" else "es_ES"}">','<meta name="twitter:card" content="summary_large_image">',
         f'<link rel="icon" href="{r}icono.svg" type="image/svg+xml">',f'<link rel="icon" href="{r}icono.png" sizes="192x192" type="image/png">',f'<link rel="apple-touch-icon" href="{r}icono.png">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Host+Grotesk:wght@400;500;600;700&display=swap">',f'<link rel="stylesheet" href="{r}{ver["estilo.css"]}">']
        if ruta=='' :
            if cfg.get('google'):h.append(f'<meta name="google-site-verification" content="{E(cfg["google"])}">')
            if cfg.get('bing'):h.append(f'<meta name="msvalidate.01" content="{E(cfg["bing"])}">')
        h.append('<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':ld},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>')
        return '\n'.join(h)
    WEB=lambda l:{'@type':'WebSite','@id':URL+'#web','name':NOM,'url':URL,'inLanguage':['es','en']}
    def migas(l,*p):return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':URL+u} for i,(n,u) in enumerate(((NOM,R('c',0,l)),)+p)]}

    chip=lambda r,ruta,txt,col='':f'<a href="{r}{ruta}"'+(f' style="--c:{col}"><i></i>' if col else '>')+f'{E(txt)}</a>'
    topdj=list(DJ)[:18]
    def explora(l,r):
        L=lambda a,b:b if l=='en' else a
        return (f'<nav class="exp" aria-label="{L("Explorar el archivo","Browse the archive")}"><div class="in"><h2>{L("Discotecas por zona","Clubs by region")}</h2><div class="zs">'
         +''.join(chip(r,R('z',z,l),(Zen if l=='en' else Zes)[z],COL[z]) for z in Zes)+f'</div><h2>{L("Cintas por año","Tapes by year")}</h2><div class="zs">'
         +''.join(chip(r,R('y',y,l),y) for y in AN)+f'</div><h2>{L("Sesiones por DJ","Sets by DJ")}</h2><div class="zs">'
         +''.join(chip(r,R('d',d,l),DJ[d][1]) for d in topdj)+chip(r,R('d','',l),L('Todos los DJ','All DJs'))+'</div></div></nav>')

    HOSTS={'a':'Internet Archive','m':'Mixcloud','s':'SoundCloud','i':'iVoox','y':'YouTube'}
    from urllib.parse import quote
    def enlace(c,l='es'):
        return {'i':lambda:'https://www.ivoox.com/'+('en/' if l=='en' else '')+c['id']+'_1.html','s':lambda:'https://soundcloud.com/'+c['id'],'m':lambda:'https://www.mixcloud.com/'+quote(c['id'],safe="/-_.!~*'();?:@&=+$,#")+'/','a':lambda:'https://archive.org/details/'+c['id'],'y':lambda:'https://www.youtube.com/watch?v='+c['id']}[c['src']]()
    def canal(c):return j['canales'][c['ch']] if c['ch']>=0 else None
    def otras(c,l): # copias de la misma sesión en otros canales: [texto, enlace, id]
        return [['Internet Archive' if n<0 else f"{HOSTS[s]}: {j['canales'][n][0]}",enlace({'src':s,'id':i},l),i] for s,i,n in j.get('otras',{}).get(c['id'],[])]
    suena=lambda c:' aq' if c['src'] in 'aim' else '' # suena sin salir de la web
    def casete(c,l,gordo,fino):
        L=lambda a,b:b if l=='en' else a
        f=tf(c['f']) if l=='en' else c['f'];dj=re.sub(' y ',' and ',c['dj']) if l=='en' else c['dj'];n=sn(c['s'],l)
        inf=', '.join(str(x) for x in(n,f,c['y'] or L('sin fecha','undated'),dj) if x)
        val={'sala':n,'dj':dj,'f':f,'dur':dur(c['m']) if c['m'] else '','y':str(c['y'] or L('s/f','n.d.'))}
        b=next(val[x] for x in gordo if val[x]);s=next((val[x] for x in fino if val[x] and val[x]!=b),'');ch=canal(c)
        cn=ch[0] if ch else 'Internet Archive'
        return (f'<a class="k{suena(c)}" href="{E(enlace(c,l))}" target="_blank" rel="noopener" data-id="{E(c["id"])}" data-h="{c["src"]}"'+(f' data-u="{E(ch[1])}"' if ch else '')+(' data-e' if c['de']=='Euskoteka' and not ch else '')+(f' data-iv="{E(j["iv"][c["id"]])}"' if c['id'] in j.get('iv',{}) else '')+(f' data-ot="{E(json.dumps(otras(c,l),ensure_ascii=False,separators=(",",":")))}"' if c['id'] in j.get('otras',{}) else '')+f' style="--c:{COL[szo(c["s"])]}" aria-label="{E(inf)}">'
         f'<span><b>{E(b)}</b><small>{E(s)}</small></span><em>{E(cn)}</em></a>')
    # radio y promos: tarjetas de la pestaña Radio, que la página vuelve a dibujar al cargar
    FR=re.findall(r"\['([^']*)','([^']*)'\]",re.search(r'const FR=\[(.*?)\];\n',t)[1])
    def fr(s):
        for a,b in FR:s=re.sub(re.escape(a),lambda m:b[0].lower()+b[1:] if m[0][0]==m[0][0].lower() else b,s,flags=re.I)
        return tf(s).replace('promo cD','promo CD') if s else s
    COLR=dict(re.findall(r"(\w):'(#\w+)'",re.search(r'const RC=\{(.*?)\}',t)[1]))
    def radio(l):
        L=lambda a,b:b if l=='en' else a
        g=collections.defaultdict(list)
        for x in j['radio']:g[x[2],x[4]].append(dict(zip(('src','id','k','y','n','l','f','dj','m','ch'),(*x,-1)[:10])))
        h=''
        for (k,n),cs in sorted(g.items(),key=lambda x:(x[0][0]!='r',-len(x[1]),norm(x[0][1]))):
            w=''
            for c in sorted(cs,key=lambda c:c['y'] or 9999):
                f=fr(c['f']) if l=='en' else c['f'];dj=c['dj'].replace(' y ',' and ') if l=='en' else c['dj'];y=str(c['y'] or L('sin fecha','undated'))
                w+=f'<a class="k{suena(c)}" href="{E(enlace(c,l))}" target="_blank" rel="noopener" style="--c:{COLR[k]}"><span><b>{E(dj or f or n)}</b><small>{E(" ".join(x for x in(y,f if dj else "") if x))}</small></span><em>{E(canal(c)[0] if canal(c) else HOSTS[c["src"]])}</em></a>'
            lu=cs[0]['l'];lu=tl(lu) if l=='en' else lu
            h+=f'<section class="g"><div class="h"><h2 style="font-size:28px">{E(n)}</h2><p>{E((lu+", " if lu and all(c["l"]==cs[0]["l"] for c in cs) else "")+num(len(cs),l)+(L(" grabación"," recording") if len(cs)==1 else L(" grabaciones"," recordings")))}</p></div><div class="wall">{w}</div></section>'
        return h
    # ---- la aplicación: portada, discotecas, mapa e historia en cada idioma
    N,S,Y0,Y1=len(CI),len(j['salas']),AN[0],AN[-1]
    TXT={'es':{'c':(f'{NOM}: sesiones de la Ruta del Bakalao, Makina y Techno',f'Escucha {num(N,"es")} sesiones de discoteca grabadas entre {Y0} y {Y1} en {num(S,"es")} salas de España: Ruta del Bakalao, Makina, Techno y los primeros festivales.'),
     's':(f'Discotecas de los 80, 90 y 2000 en España: {num(S,"es")} salas | {NOM}',f'Encuentra tu discoteca entre {num(S,"es")} salas y festivales de España y escucha sus cintas: Barraca, Chocolate, Spook Factory, Attica, Florida 135, Pont Aeri…'),
     'm':(f'Mapa de discotecas de los 80, 90 y 2000 en España | {NOM}','Mapa de las discotecas de la Ruta del Bakalao, la Makina catalana, el Techno de Madrid y Fraga y las salas de Euskadi, con las cintas grabadas en cada pueblo.'),
     'r':(f'Radio y cintas promocionales de los 90 | {NOM}',f'{len(j["radio"])} programas de radio y cintas promocionales de la época: Tendance, Mundo Evassion, Zona 3, Calambre Techno y las cintas que regalaban las discotecas.'),
     'h':(f'Historia de la Ruta del Bakalao y la Makina | {NOM}','Qué fue la Ruta Destroy, de dónde viene «bakalao», cómo nació la Makina en Cataluña y qué pasó en Madrid, Aragón y Euskadi. Con las cintas de cada discoteca.')},
     'en':{'c':(f'{NOM}: Ruta del Bakalao, Makina and Spanish Techno',f'Listen to {num(N,"en")} club sessions taped between {Y0} and {Y1} at {num(S,"en")} venues across Spain: Ruta del Bakalao, Makina, Techno and the first festivals.'),
     's':(f'Spanish clubs of the 80s, 90s and 2000s: {num(S,"en")} venues | {NOM}',f'Browse {num(S,"en")} clubs and festivals in Spain and listen to the sessions taped there: Barraca, Chocolate, Spook Factory, Attica, Florida 135, Pont Aeri and more.'),
     'm':(f'Map of Spain’s clubs, 80s to 2000s | {NOM}','A map of the clubs of the Ruta del Bakalao, Catalan Makina, the Techno of Madrid and Fraga and the Basque Country, with the tapes recorded in each town.'),
     'r':(f'Spanish 90s radio shows and promo tapes | {NOM}',f'{len(j["radio"])} radio shows and promo tapes from the era: Tendance, Mundo Evassion, Zona 3, Calambre Techno and the tapes that Spanish clubs gave away.'),
     'h':(f'The story of the Ruta del Bakalao and Makina | {NOM}','What the Ruta Destroy was, where the word “bakalao” comes from, how Makina grew in Catalonia, and what happened in Madrid, Aragon and the Basque Country.')}}
    cuerpo=t[t.index('<body'):t.rindex('<script>')]+'</body>'
    for a,b in(('@@NE@@',num(N,'en')),('@@SE@@',num(S,'en')),('@@N@@',num(N,'es')),('@@S@@',num(S,'es'))):cuerpo=cuerpo.replace(a,b)
    FIJ=re.search(r'const FIJ=\[(.*?)\]\.map',t,re.S)[1]
    fijos=re.findall(r"\['([^']+)','([^']+)'(?:,'([^']+)')?\]",FIJ)
    def lomo(k,l,r):
        c=porsala[k];return (f'<a class="sp" href="{r}{R("u",k,l)}" style="--c:{COL[szo(k)]}">'
         +(f'<img class="lg" loading="lazy" width="96" height="62" src="{r}logos/{logos[k][0]}.webp" alt="" style="background:{logos[k][1]};object-fit:contain">' if k in logos else '<span class="lg no"></span>')
         +f'<span class="tx"><b>{E(sn(k,l))}</b><small>{E(", ".join(x for x in(slg(k,l),ran(c,l,"undated" if l=="en" else "sin fecha")) if x))}</small></span><i>{len(c)}</i></a>')
    for l in('es','en'):
        L=lambda a,b:b if l=='en' else a
        for v in VISTAS:
            ruta=R(v,0,l);r=raiz(ruta);b=BeautifulSoup(cuerpo,'html.parser')
            for x in b.select('.'+L('en','es')):x.decompose()
            if l=='en':
                for q,en,at in fijos:
                    x=b.select_one(re.sub(r'\[([\w-]+)=(\w+)\]',r'[\1="\2"]',q));assert x is not None,q
                    if at:x[at]=en
                    else:x.string=en
            b.body['data-v']=v
            for x in b.select('.tabs [data-v]'):
                x.name='a';w=x['data-v'];x['href']=r+(R('c',0,l)+'#guardadas' if w=='f' else R(w,0,l)) or './'
                if w==v:x['aria-current']='page'
                elif x.has_attr('aria-current'):del x['aria-current']
            g=b.select_one('#lang');g.string=L('EN','ES')
            for x in b.select('#st [data-k]'):x.name='a';x['href']=r+R('u',x['data-k'],l);x.string=sn(x['data-k'],l);x['style']='--c:'+COL[szo(x['data-k'])]
            if v=='s':b.select_one('#shelf').append(BeautifulSoup(''.join(lomo(k,l,r) for k in orden),'html.parser'))
            if v=='r':b.select_one('#rw').append(BeautifulSoup(radio(l),'html.parser'))
            b.select_one('.about').insert_before(BeautifulSoup(explora(l,r),'html.parser'))
            tit,desc=TXT[l][v];u=URL+ruta
            ld=[WEB(l),{'@type':'CollectionPage' if v!='h' else 'WebPage','@id':u,'url':u,'name':tit,'description':desc,'inLanguage':l,'isPartOf':{'@id':URL+'#web'}}]
            if v!='c':ld.append(migas(l,(b.select_one({'s':'.tabs [data-v="s"]','m':'.tabs [data-v="m"]','r':'.tabs [data-v="r"]','h':'.tabs [data-v="h"]'}[v]).get_text(),ruta)))
            datos=json.dumps({'raiz':r or './','t':{w:TXT[l][w][0] for w in VISTAS}},ensure_ascii=False)
            # quien ya eligió inglés va a su portada; a quien navega en otro idioma se le ofrece, sin redirigirle
            escribe(ruta,f'<!DOCTYPE html>\n<html lang="{l}" data-l="{l}" data-player="archivo"><head>\n{cabeza(tit,desc,R(v,0,"es"),R(v,0,"en"),l,ld)}\n<script>window.SITIO={datos}'
             +(";try{if(localStorage.getItem('cintas-idioma')==='en'&&!location.hash)location.replace('en/')}catch{}" if ruta=='' else '')
             +f'</script>\n</head>{str(b.body)[:-7]}<script src="{r}{ver["datos.js"]}"></script>\n<script src="{r}{ver["app.js"]}"></script>\n'
             +(f'<script src="{r}{ver["pagina.js"]}"></script>\n' if l=='es' else '')+'</body></html>\n')

    # ---- páginas sueltas
    def grupo(t,p,cs,l,g,f,r='',u=''):
        chico='' if re.fullmatch('[0-9]{4}',str(t)) else ' style="font-size:28px"'
        t=f'<a href="{r}{u}" style="color:inherit;text-decoration:none">{E(t)}</a>' if u else E(t)
        return f'<section class="g"><div class="h"><h2{chico}>{t}</h2><p>{E(p)}</p></div><div class="wall">'+''.join(casete(c,l,g,f) for c in cs)+'</div></section>'
    def poraño(cs,l,g,f,r):
        d=collections.defaultdict(list)
        for c in cs:d[c['y']].append(c)
        return ''.join(grupo(y or ('Undated' if l=='en' else 'Sin fecha'),cin(len(d[y]),l),d[y],l,g,f,r,R('y',y,l) if y else '') for y in sorted(d,key=lambda y:y or 9999))
    def pagina(tipo,k,l,tit,desc,h1,dentro,mig,ld,indexar=True,logo=''):
        L=lambda a,b:b if l=='en' else a
        ruta=R(tipo,k,l);otra=R(tipo,k,'es' if l=='en' else 'en');r=raiz(ruta);act={'u':'s','z':'s'}.get(tipo)
        tabs=''.join(f'<a data-v="{v}" href="{r}{R(v,0,l) if v!="f" else R("c",0,l)+"#guardadas"}"'+(' aria-current="page"' if v==act else '')+f'>{n}</a>' for v,n in(('c',L('Cintas','Tapes')),('s',L('Discotecas','Clubs')),('m',L('Mapa','Map')),('r','Radio'),('h',L('Historia','Story'))))
        tabs+=f'<a data-v="f" id="tf" href="{r}{R("c",0,l)}#guardadas" title="{L("Tus cintas guardadas","Your saved tapes")}"><span class="hz" aria-hidden="true">♥</span><span class="tx">{L("Guardadas","Saved")}</span><b></b></a><a id="lang" class="idioma" href="{r}{otra}" lang="{L("en","es")}" hreflang="{L("en","es")}" aria-label="{L("Read this page in English","Ver esta página en español")}">{L("EN","ES")}</a>'
        cab=cabeza(tit,desc,R(tipo,k,'es'),R(tipo,k,'en'),l,[{'@type':'CollectionPage','@id':URL+ruta,'url':URL+ruta,'name':h1,'description':desc,'inLanguage':l,'isPartOf':{'@type':'WebSite','name':NOM,'url':URL},**ld},migas(l,*mig,(h1,ruta))],indexar)
        nav=f'<nav class="mig" aria-label="{L("Estás en","You are here")}">'+' / '.join([f'<a href="{r or "./"}{R("c",0,l)}">{NOM}</a>']+[f'<a href="{r}{u}">{E(n)}</a>' for n,u in mig])+'</nav>'
        nota=L('Sala, fecha y DJ son los que indica el título de cada grabación, así que puede haber errores. Aquí no se aloja ningún audio: cada cinta se escucha en el canal de quien la subió, y las de Internet Archive, iVoox y Mixcloud también en esta página.','Club, date and DJ are those given in the title of each recording, so there may be mistakes. No audio is hosted here: each tape plays on the channel of whoever uploaded it, and those on Internet Archive, iVoox and Mixcloud also play on this page.')
        escribe(ruta,f'<!DOCTYPE html>\n<html lang="{l}" data-l="{l}" data-player="archivo"><head>\n{cab}\n</head><body data-r="{r}">\n<nav class="tabs" aria-label="{L("Secciones","Sections")}"><div class="in">{tabs}</div></nav>\n<main class="pg"><div class="in">{nav}{logo}<h1>{E(h1)}</h1>{dentro(r)}</div></main>\n{explora(l,r)}\n<section class="about"><div class="in" style="display:block"><p>{nota}</p><p><a href="{r}{R("h",0,l)}">{L("Qué fue esta escena","What this scene was")}</a></p></div></section>\n<script src="{r}{ver["pagina.js"]}"></script>\n</body></html>\n')
    def lista(ns,l):
        ns=list(ns);return ns[0] if len(ns)==1 else ', '.join(ns[:-1])+(' and ' if l=='en' else ' e ' if re.match(r'h?i(?!e)',norm(ns[-1])) else ' y ')+ns[-1]
    def entre(cs,l):
        a=años(cs)
        if not a:return ''
        if a[0]==a[1]:return (' from ' if l=='en' else ' de ')+str(a[0])
        return f' from {a[0]} to {a[1]}' if l=='en' else f' de {a[0]} a {a[1]}'
    def frec(cs):
        n=collections.Counter(clave(d) for c in cs for d in dict.fromkeys(djs(c)) if '?' not in d and not re.search('aniversario|homenaje|noche|fiesta',norm(d)))
        return [(d,max(var[d],key=lambda x:(var[d][x],x)),c) for d,c in sorted(n.items(),key=lambda x:(-x[1],x[0]))]
    def recorta(s,n=158):return s if len(s)<=n else s[:n].rsplit(' ',1)[0].rstrip(' ,.;:(')+'…'
    def cabe(s,fin):return s+fin if len(s+fin)<=160 else recorta(s)
    for l in('es','en'):
        L=lambda a,b:b if l=='en' else a
        Zn=Zen if l=='en' else Zes
        for k in orden:
            cs=sorted(porsala[k],key=lambda c:c['y'] or 9999);n=sn(k,l);lu=slg(k,l);z=szo(k);pu=pueblo(k);fr=frec(cs);a=ran(cs,l)
            donde=f' ({pu})' if pu and norm(pu) not in norm(n) else ''
            tit=f'{n}{donde}: '+L('sesiones en cinta','taped sessions')+(f', {a}' if a else '')+f' | {NOM}'
            ss=L('sesión grabada' if len(cs)==1 else 'sesiones grabadas','taped session' if len(cs)==1 else 'taped sessions')
            sitio=lu if lu and norm(lu)!=norm(n) else ''
            frase=f'{num(len(cs),l)} {ss} '+L('en ','at ')+n+(f' ({sitio})' if sitio else '')+entre(cs,l)+'.'
            pin=(L(' Con ',' With ')+lista([x[1] for x in fr[:4]],l)+'.') if fr else ''
            desc=cabe(frase+pin,L(' Escúchalas en su canal original.' if len(cs)>1 else ' Escúchala en su canal original.',' Listen on the original channel.'))
            def dentro(r):
                h=f'<p class="ent">{E(frase+pin)}</p>'
                if len(fr)>1:h+='<div class="zs w">'+''.join(chip(r,R('d',d,l),f'{nn} {c}') for d,nn,c in fr if d in DJ)+'</div>'
                h+=poraño(cs,l,('dj','f','sala'),('f','dur','y'),r)
                ot=[x for x in orden if szo(x)==z and x!=k and x!='anon'];cerca=[x for x in ot if pu and pueblo(x)==pu];ot=(cerca+[x for x in ot if x not in cerca])[:12]
                if ot:h+=f'<h2 class="t">{L("Otras salas de la zona","More clubs in the region") if z!="fes" else L("Otros festivales","Other festivals")}</h2><div class="shelf">'+''.join(lomo(x,l,r) for x in ot)+f'</div><a class="go" href="{r}{R("z",z,l)}">{E(Zn[z])}</a>'
                return h
            ld={}
            if z not in('fes','x') and not lu.startswith(('Tienda','Record shop')):
                ld={'about':{'@type':'NightClub','name':n,'address':{'@type':'PostalAddress',**({'addressLocality':pu} if pu else {}),'addressCountry':'ES'}}}
            r=raiz(R('u',k,l))
            im=f'<img class="lg xl" width="300" height="194" src="{r}logos/{logos[k][0]}.webp" alt="{E(L("Logotipo de ","Logo of ")+n)}" style="background:{logos[k][1]};--c:{COL[z]}">' if k in logos else ''
            pagina('u',k,l,tit,desc,n,dentro,((L('Discotecas','Clubs'),R('s',0,l)),(Zn[z],R('z',z,l))),ld,k!='anon',im)
        for z in Zes:
            ks=[k for k in orden if szo(k)==z];cs=[c for k in ks for c in porsala[k]]
            fest=z=='fes';que=L('festivales' if fest else 'discotecas','festivals' if fest else 'clubs')
            h1=Zn[z] if fest or z=='x' else L('Discotecas de ','Clubs of ')+(re.sub(r'\bAsturias, Galicia y las Castillas','Asturias, Galicia y las Castillas',Zn[z]))
            tit=(L('Festivales techno pioneros en España','Spain’s pioneering techno festivals') if fest else h1+('' if z=='x' else L(', de los 80 a los 2000',', 80s to 2000s')))+f' | {NOM}'
            if z=='val' and l=='es':tit=f'Discotecas de la Ruta del Bakalao: València y Castellón | {NOM}'
            if z=='val' and l=='en':tit=f'Clubs of the Ruta del Bakalao: Valencia and Castellón | {NOM}'
            tx=(ZTen if l=='en' else ZTes)[z]
            fr2=f'{num(len(ks),l)} {que} '+L('y ','and ')+f'{cin(len(cs),l)}{entre(cs,l)}.'
            pagina('z',z,l,tit,recorta(f'{tx} {fr2}'),h1,lambda r:f'<p class="ent">{E(tx+" "+fr2)}</p><div class="shelf">'+''.join(lomo(k,l,r) for k in ks)+'</div>',((L('Discotecas','Clubs'),R('s',0,l)),),{},z!='x')
        for y in AN:
            cs=[c for c in CI if c['y']==y];tx=(Hen if l=='en' else Hes).get(str(y),'');top=[sn(k,l) for k,_ in collections.Counter(c['s'] for c in cs).most_common(6) if k!='anon'][:4]
            ns=len({c['s'] for c in cs});fr2=L(f'{cin(len(cs),l)} de {y} de {ns} sala{"s" if ns>1 else ""}: ',f'{cin(len(cs),l)} from {y}, from {ns} club{"s" if ns>1 else ""}: ')+lista(top,l)+('.' if len(top)>=ns else L(' y más.',' and more.') if len(top)<2 else L(', entre otras.',', among others.'))
            def dentro(r):
                h=f'<p class="ent">{E(((tx+" ") if tx else "")+fr2)}</p><div class="zs w">'+''.join(chip(r,R('y',q,l),t) for q,t in((y-1,f'← {y-1}'),(y+1,f'{y+1} →')) if q in AN)+'</div>'
                for z in Zes:
                    v=[c for c in cs if szo(c['s'])==z]
                    if v:h+=grupo(Zn[z],cin(len(v),l),v,l,('sala',),('dj','f','dur'),r,R('z',z,l))
                return h
            pagina('y',y,l,L(f'Sesiones de discoteca de {y}',f'Spanish club sessions from {y}')+f' | {NOM}',recorta(fr2+(' '+tx if tx else '')),str(y),dentro,(),{})
        for d,(sg,n) in DJ.items():
            cs=sorted(pordj[d],key=lambda c:c['y'] or 9999);sal=collections.Counter(c['s'] for c in cs).most_common();a=ran(cs,l)
            top=[sn(k,l) for k,_ in sal if k!='anon'][:4]
            fr2=f'{num(len(cs),l)} '+L('sesiones de ','sessions by ')+n+(f' ({ALIAS[n]})' if n in ALIAS else '')+L(' grabadas en cinta',' recorded on tape')+entre(cs,l)+(L(', en ',', at ')+lista(top,l) if top else '')+('' if len(top)>=len(sal) or len(top)<2 else L(', entre otras salas',', among other clubs'))+'.'
            pagina('d',d,l,f'{n}: '+L('sesiones en cinta','taped sessions')+(f', {a}' if a else '')+f' | {NOM}',cabe(fr2,L(' Escúchalas en su canal original.',' Listen on the original channel.')),n,
             lambda r:f'<p class="ent">{E(fr2)}</p><div class="zs w">'+''.join(chip(r,R('u',k,l),f'{sn(k,l)} {c}',COL[szo(k)]) for k,c in sal[:12])+'</div>'+poraño(cs,l,('sala',),('f','dur','y'),r),((L('DJ','DJs'),R('d','',l)),),{'about':{'@type':'Person','name':n,**({'alternateName':ALIAS[n]} if n in ALIAS else {})}} if ' ' in n or n in ALIAS else {})
        pagina('d','',l,L('DJ de la Ruta, la Makina y el Techno: sesiones en cinta','DJs of the Ruta, Makina and Spanish Techno')+f' | {NOM}',L(f'Sesiones en cinta de {len(DJ)} DJ que pincharon en las discotecas de España entre {Y0} y {Y1}: ',f'Taped sessions by {len(DJ)} DJs who played in Spain’s clubs between {Y0} and {Y1}: ')+lista([DJ[d][1] for d in topdj[:4]],l)+L(', entre otros.',', among others.'),L('Sesiones por DJ','Sets by DJ'),
         lambda r:f'<p class="ent">{L("DJ con al menos tres cintas en el archivo. No están quienes solo aparecen por su nombre de pila, porque puede ser más de una persona.","DJs with at least three tapes in the archive. Those listed only by a first name are left out, because it may be more than one person.")}</p><div class="zs w">'+''.join(chip(r,R('d',d,l),f'{DJ[d][1]} {len(pordj[d])}') for d in DJ if len(pordj[d])>=MIN_DJ)+'</div>',(),{})

    # ---- mapa del sitio, robots y página de error
    fila=lambda u,a,b:f'<url><loc>{URL+u}</loc>'+''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{URL+x}"/>' for h,x in(('es',a),('en',b),('x-default',a)))+'</url>'
    escribe('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+'\n'.join(fila(u,a,b) for a,b in mapaweb for u in(a,b))+'\n</urlset>\n')
    escribe('robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: {URL}sitemap.xml\n')
    base=re.sub(r'^https?://[^/]+','',URL)
    escribe('404.html',f'<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8"><title>Página no encontrada | {NOM}</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><link rel="icon" href="{base}icono.svg"><link rel="stylesheet" href="{base}{ver["estilo.css"]}"></head><body><main class="pg"><div class="in"><h1>Esta cinta no está</h1><p class="ent">La página que buscas no existe o ha cambiado de dirección. <span lang="en">This page does not exist or has moved.</span></p><p class="row"><a class="go" href="{base}">Ir a la portada</a><a class="go" href="{base}discotecas/">Discotecas</a><a class="go" href="{base}en/" lang="en">English</a></p></div></main></body></html>\n')
    print(f'sitio/: {len(mapaweb)*2} direcciones en el mapa del sitio, {len(DJ)} DJ, {len(rutas)} salas')
