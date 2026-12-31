// Páginas sueltas (discoteca, zona, año y DJ): reproductor de Internet Archive, iVoox y Mixcloud, filtro por servicio, guardadas y aviso de idioma.
(()=>{
const en=document.documentElement.lang==='en',L=(a,b)=>en?b:a,B=document.body,leer=(k,d)=>{try{return localStorage.getItem(k)||d}catch{return d}},pon=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
// a quien no navega en español se le ofrece la versión inglesa, sin redirigirle
if(!en&&!leer('cintas-idioma','')&&!/^(es|ca|gl|eu)/i.test(navigator.language||'es')){
 const alt=document.querySelector('link[hreflang=en]'),a=document.querySelector('#lang'),d=document.createElement('div');
 if(alt||a.href){d.className='idi';d.lang='en';d.innerHTML='<div class="in"><a>Read this site in English</a><button>Close</button></div>';
 // la dirección del enlace sale de la página, relativa, para que valga en cualquier dominio
 const u=a.href||new URL((window.SITIO?SITIO.raiz:'')+'en/'+({s:'clubs/',m:'map/',r:'radio/',h:'story/'}[B.dataset.v]||''),location.href).href;
 d.querySelector('a').href=u;d.querySelector('a').onclick=()=>pon('cintas-idioma','en');d.querySelector('button').onclick=()=>{pon('cintas-idioma','es');d.remove()};B.prepend(d)}
}
if(window.SITIO)return;
const ini=location.pathname;addEventListener('popstate',()=>{if(location.pathname!==ini)location.reload()});
const cam=document.getElementById('lang');cam.onclick=()=>pon('cintas-idioma',L('en','es'));
// una guardada que era copia repetida pasa a la ficha que se ha quedado
let g;const mig=()=>document.querySelectorAll('.k[data-ot]').forEach(c=>JSON.parse(c.dataset.ot).forEach(o=>{if(g.delete(o[2]))g.add(c.dataset.id)}));
const lee=()=>{try{g=new Set(JSON.parse(leer('cintas-guardadas','[]')))}catch{g=new Set}mig();document.querySelector('#tf b').textContent=g.size>99?'99+':g.size||''};lee();addEventListener('pageshow',lee);
const D=document.createElement('div');D.id='dock';D.hidden=true;
D.innerHTML='<div class="in"><div id="yt" hidden></div><p><b></b><span></span><span id="dc"></span></p><a class="go" target="_blank" rel="noopener"></a><button class="o" id="dk"></button><button class="x" id="dx"></button></div>';B.append(D);
const q=s=>D.querySelector(s),yt=q('#yt'),W={a:'Internet Archive',m:'Mixcloud',s:'SoundCloud',i:'iVoox',y:'YouTube'};let k;
// filtro por servicio, igual que en la ficha de la aplicación: '*' son las que suenan sin salir de la web
const G=[...document.querySelectorAll('.pg .g')],K=G.flatMap(s=>[...s.querySelectorAll('.k')]),es=(c,v)=>!v||(v==='*'?c.classList.contains('aq'):c.dataset.h===v),num=n=>n.toLocaleString(L('es-ES','en-GB'),{useGrouping:'always'});
const sv=['a','i','y','m','s'].filter(v=>K.some(c=>es(c,v)));
if(sv.length>1){const F=document.createElement('div');F.className='zs sv';F.setAttribute('role','group');F.setAttribute('aria-label',L('Servicio donde está la cinta','Service hosting the tape'));
 F.innerHTML=['',...(K.some(c=>es(c,'*'))?['*']:[]),...sv].map(v=>`<button data-s="${v}" aria-pressed="${!v}">${!v?L('Todos los servicios','All services'):(v==='*'?'<i class="tr"></i>'+L('Suenan aquí','Play right here'):W[v])+' '+num(K.filter(c=>es(c,v)).length)}</button>`).join('');
 F.onclick=e=>{const b=e.target.closest('button');if(!b)return;F.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  G.forEach(s=>{let n=0;s.querySelectorAll('.k').forEach(c=>{c.hidden=!es(c,b.dataset.s);n+=!c.hidden});s.hidden=!n;s.querySelector('.h p').textContent=num(n)+(n===1?L(' cinta',' tape'):L(' cintas',' tapes'))})};
 G[0].before(F)}
// cada web pone su propio reproductor
const suena=(h,id)=>{const f=document.createElement('iframe');f.title=L('Reproductor de ','Player: ')+W[h];f.src=h==='i'?'https://www.ivoox.com/player_ej_'+id.match(/_rf_(\d+)/)[1]+'_6_1.html':h==='m'?'https://www.mixcloud.com/widget/iframe/?hide_cover=1&feed='+encodeURIComponent('/'+id+'/'):'https://archive.org/embed/'+id;if(h==='m')f.className='mc';f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;yt.replaceChildren(f);yt.hidden=false;B.classList.add('yt')};
const guarda=()=>q('#dk').textContent=g.has(k.dataset.id)?L('Quitar de guardadas','Remove from saved'):L('Guardar','Save');
q('#dx').textContent=L('Cerrar','Close');q('#dx').onclick=()=>{D.hidden=true;yt.innerHTML='';B.classList.remove('dock','yt');k.removeAttribute('aria-current');k.focus()};
q('#dk').onclick=()=>{lee();const i=k.dataset.id;g.has(i)?g.delete(i):g.add(i);pon('cintas-guardadas',JSON.stringify([...g]));lee();guarda()};
document.querySelector('.pg').addEventListener('click',e=>{const c=e.target.closest('.k');if(!c||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();
 if(k)k.removeAttribute('aria-current');k=c;c.setAttribute('aria-current','true');const h=c.dataset.h,ia='aim'.includes(h)&&location.protocol.startsWith('http'),t=c.getAttribute('aria-label').split(', ');
 q('p b').textContent=t[0];q('p span').textContent=t.slice(1).join(', ');const dc=q('#dc'),a=document.createElement('a');a.target='_blank';a.rel='noopener';a.href=c.dataset.u||c.href;a.textContent=c.dataset.u?c.querySelector('em').textContent:W.a;
 dc.replaceChildren(c.dataset.u?L('Subida por ','Uploaded by '):'e' in c.dataset?L('Conservada por Euskoteka en ','Preserved by Euskoteka on '):L('Conservada en ','Preserved on '),a,...(c.dataset.u?[L(' en ',' on ')+W[h]]:[]));
 // copia en iVoox por si el vídeo o el audio original deja de estar
 const iv=c.dataset.iv,mas=[];if(iv){const b=document.createElement('a');b.href='https://www.ivoox.com/'+L('','en/')+iv+'_1.html';b.target='_blank';b.rel='noopener';b.textContent='iVoox';b.onclick=e=>{if(!location.protocol.startsWith('http')||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();suena('i',iv)};mas.push(b)}
 // la misma sesión en otros canales
 JSON.parse(c.dataset.ot||'[]').forEach(([n,u])=>{const b=document.createElement('a');b.href=u;b.target='_blank';b.rel='noopener';b.textContent=n;mas.push(b)});
 mas.forEach((b,i)=>dc.append(i?', ':L('. También en ','. Also on '),b));
 const o=q('.in>a');o.href=c.href;o.className=ia?'o':'go';o.textContent=(ia?L('Abrir en ','Open on '):L('Escuchar en ','Listen on '))+W[h];guarda();
 B.classList.remove('yt');yt.innerHTML='';yt.hidden=true;if(ia)suena(h,c.dataset.id);
 B.classList.add('dock');D.hidden=false});
})();
