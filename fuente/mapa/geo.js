// Genera ../mapa.json a partir de ../cintas.json. Antes: npm install
const fs=require('fs'),tc=require('topojson-client'),ts=require('topojson-simplify');
const P=JSON.parse(fs.readFileSync(require.resolve('es-atlas/es/provinces.json'))),M=JSON.parse(fs.readFileSync(require.resolve('es-atlas/es/municipalities.json'))),D=JSON.parse(fs.readFileSync(__dirname+'/../cintas.json'));
const ZP={val:'12 46',ali:'03 30',cat:'08 17 25 43',mad:'28',ara:'22 44 50',eus:'01 20 48 31',and:'04 11 14 18 21 23 29 41',ibi:'07',nor:'33 39 15 27 32 36 05 09 24 34 37 40 42 47 49 02 13 16 19 45 06 10',x:'26 51 52',can:'35 38'};
const pz={};for(const z in ZP)ZP[z].split(' ').forEach(p=>pz[p]=z);
let T=ts.presimplify(P);T=ts.simplify(T,0.00025);T=ts.filter(T,ts.filterWeight(T,0.004));
const K=Math.cos(40*Math.PI/180),X=l=>(l+9.4)*K*90,Y=a=>(43.9-a)*90*1;
const G=T.objects.provinces.geometries;
const path=(g,f)=>g.coordinates.map(p=>p.map(r=>{let px,py,o='';r.forEach(([a,b],i)=>{const x=Math.round(f?f(a,b)[0]:X(a)),y=Math.round(f?f(a,b)[1]:Y(b));if(i&&x===px&&y===py)return;o+=i?`l${x-px} ${y-py}`:`M${x} ${y}`;px=x;py=y});return o+'z'}).join('')).join('').replace(/ -/g,'-');
const zones={};for(const z in ZP)zones[z]=path(tc.merge(T,G.filter(g=>pz[g.id]===z)),z==='can'?(a,b)=>[640+(a+18.2)*K*90*.75,642+(29.5-b)*90*.75]:null);
const ln=tc.mesh(T,T.objects.provinces,(a,b)=>a!==b&&pz[a.id]===pz[b.id]);
const lines=ln.coordinates.map(r=>r.map(([a,b],i)=>(i?'L':'M')+Math.round(X(a))+' '+Math.round(Y(b))).join('')).join('');
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const mu={};for(const g of M.objects.municipalities.geometries){const f=tc.feature(M,g),n=g.properties&&(g.properties.name||g.properties.rotulo)||'';if(!f.geometry)continue;
 const ps=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;let A=0,cx=0,cy=0;ps.forEach(p=>{const r=p[0];for(let i=0;i<r.length-1;i++){const c=r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1];A+=c;cx+=(r[i][0]+r[i+1][0])*c;cy+=(r[i][1]+r[i+1][1])*c}});
 const z=pz[String(g.id).slice(0,2)];for(const q of new Set([n,...n.split('/'),...n.split('/').map(s=>s.replace(/^(.*), (.*)$/,(m,a,b)=>b+(b.endsWith("'")?'':' ')+a))]))(mu[norm(q)]=mu[norm(q)]||[]).push([z,cx/3/A,cy/3/A,n])}
const AL=JSON.parse(fs.readFileSync(__dirname+'/alias.json'));
const cnt={};D.cintas.forEach(c=>cnt[c[2]]=(cnt[c[2]]||0)+1);
const loc={},miss={};
for(const k in D.salas){const [n,l,z]=D.salas[k];const id=z+'|'+l;if(z==='x'||loc[id]!==undefined)continue;
 let a=AL[id]!==undefined?AL[id]:AL[l],q=a===undefined?l:a;if(q===null||!l){loc[id]=null;continue}
 if(Array.isArray(q)){loc[id]=[q[0],q[3]||z,Math.round(X(q[1])),Math.round(Y(q[2]))];continue}
 let fz=z==='fes'?AL['fz|'+l]:z;const h=(mu[norm(q)]||[]).filter(m=>m[0]===fz);if(h.length!==1){miss[id]=h.length;continue}
 loc[id]=[q,fz,Math.round(X(h[0][1])),Math.round(Y(h[0][2]))]}
loc['fes|Andalucía']=[null,'and'];loc['fes|Galicia']=[null,'nor'];console.log('faltan',miss);
const seen={};for(const i in loc)if(loc[i]&&loc[i][0]){const t=loc[i];(seen[t[0]]=seen[t[0]]||new Set).add(t[1]+t[2]+','+t[3])}console.log(Object.entries(seen).filter(e=>e[1].size>1).map(e=>e[0]+[...e[1]]));const c={};Object.values(loc).forEach(t=>t&&t[0]&&(c[t[1]]=c[t[1]]||[]).push(t[2],t[3]));
fs.writeFileSync(__dirname+'/../mapa.json',JSON.stringify({z:zones,l:lines,t:loc}));console.log(fs.statSync(__dirname+'/../mapa.json').size,Object.values(zones).map(s=>s.length)+'',lines.length,X(4.4),Y(35.9),X(-18.2)+640,Y(29.5)-640,X(-13.3)+640,Y(27.6)-640);
