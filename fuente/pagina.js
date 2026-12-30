// Páginas sueltas (discoteca, zona, año y DJ): reproductor de Internet Archive e iVoox, guardadas y aviso de idioma.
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
let g;const lee=()=>{try{g=new Set(JSON.parse(leer('cintas-guardadas','[]')))}catch{g=new Set}document.querySelector('#tf b').textContent=g.size>99?'99+':g.size||''};lee();addEventListener('pageshow',lee);
const D=document.createElement('div');D.id='dock';D.hidden=true;
D.innerHTML='<div class="in"><div id="yt" hidden></div><p><b></b><span></span><span id="dc"></span></p><a class="go" target="_blank" rel="noopener"></a><button class="o" id="dk"></button><button class="x" id="dx"></button></div>';B.append(D);
const q=s=>D.querySelector(s),yt=q('#yt'),W={a:'Internet Archive',m:'Mixcloud',s:'SoundCloud',i:'iVoox',y:'YouTube'};let k;
// cada web pone su propio reproductor
const suena=(h,id)=>{const f=document.createElement('iframe');f.title=L('Reproductor de ','Player: ')+W[h];f.src=h==='i'?'https://www.ivoox.com/player_ej_'+id.match(/_rf_(\d+)/)[1]+'_6_1.html':'https://archive.org/embed/'+id;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;yt.replaceChildren(f);yt.hidden=false;B.classList.add('yt')};
const guarda=()=>q('#dk').textContent=g.has(k.dataset.id)?L('Quitar de guardadas','Remove from saved'):L('Guardar','Save');
q('#dx').textContent=L('Cerrar','Close');q('#dx').onclick=()=>{D.hidden=true;yt.innerHTML='';B.classList.remove('dock','yt');k.removeAttribute('aria-current');k.focus()};
q('#dk').onclick=()=>{lee();const i=k.dataset.id;g.has(i)?g.delete(i):g.add(i);pon('cintas-guardadas',JSON.stringify([...g]));lee();guarda()};
document.querySelector('.pg').addEventListener('click',e=>{const c=e.target.closest('.k');if(!c||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();
 if(k)k.removeAttribute('aria-current');k=c;c.setAttribute('aria-current','true');const h=c.dataset.h,ia=(h==='a'||h==='i')&&location.protocol.startsWith('http'),t=c.getAttribute('aria-label').split(', ');
 q('p b').textContent=t[0];q('p span').textContent=t.slice(1).join(', ');const dc=q('#dc'),a=document.createElement('a');a.target='_blank';a.rel='noopener';a.href=c.dataset.u||c.href;a.textContent=c.dataset.u?c.querySelector('em').textContent:W.a;
 dc.replaceChildren(c.dataset.u?L('Subida por ','Uploaded by '):L('Conservada en ','Preserved on '),a,...(c.dataset.u?[L(' en ',' on ')+W[h]]:[]));
 // copia en iVoox por si el vídeo o el audio original deja de estar
 const iv=c.dataset.iv;if(iv){const b=document.createElement('a');b.href='https://www.ivoox.com/'+L('','en/')+iv+'_1.html';b.target='_blank';b.rel='noopener';b.textContent='iVoox';b.onclick=e=>{if(!location.protocol.startsWith('http')||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();suena('i',iv)};dc.append(L('. También en ','. Also on '),b)}
 const o=q('.in>a');o.href=c.href;o.className=ia?'o':'go';o.textContent=(ia?L('Abrir en ','Open on '):L('Escuchar en ','Listen on '))+W[h];guarda();
 B.classList.remove('yt');yt.innerHTML='';yt.hidden=true;if(ia)suena(h,c.dataset.id);
 B.classList.add('dock');D.hidden=false});
})();
