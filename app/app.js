{
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const leer=()=>({fav:[],alter:null,rabatt:{},ort:null});let S=leer(),D,T=[],Z=[],HEUTE,tag;
const VERSION='1.2',STAND='25. Dezember 2026';
const norm=o=>({fav:Array.isArray(o?.fav)?o.fav.filter(x=>typeof x==='string'):[],alter:Number.isInteger(o?.alter)&&o.alter>=0&&o.alter<=110?o.alter:null,rabatt:Object.fromEntries(Object.entries(o?.rabatt&&typeof o.rabatt==='object'?o.rabatt:{}).filter(([,v])=>typeof v==='number'&&v>0&&v<=100)),ort:typeof o?.ort?.n==='string'&&o.ort.m&&typeof o.ort.m==='object'?{n:o.ort.n,m:Object.fromEntries(Object.entries(o.ort.m).filter(([,v])=>typeof v==='number'&&v>0))}:null});
try{const o=JSON.parse(localStorage.getItem('ski2'));if(o)S=norm(o)}catch{}
const save=()=>{$('wegok').textContent='';try{localStorage.setItem('ski2',JSON.stringify(S))}catch{}};
const cl=x=>Math.max(0,Math.min(1,x)),pad=n=>String(n).padStart(2,'0'),iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const dat=(t,o)=>{const[y,m,d]=t.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('de-CH',o)},lang=t=>t===HEUTE?'Heute, '+dat(t,{day:'numeric',month:'long'}):dat(t,{weekday:'long',day:'numeric',month:'long'}),amTag=t=>t===HEUTE?'heute':'am '+dat(t,{weekday:'long'});
function ticket(p,r=0){const a=S.alter,x=a==null?p.find(q=>q[2]==='Erwachsene'):p.filter(q=>a>=q[0]).pop();return{voll:x[1],r,chf:Math.round(x[1]*(1-r/100)*20)/20,g:x[2]}}
// Zählbare Pistenkilometer. Tagsüber gilt die Meldung. Abends melden viele Gebiete fast nichts mehr offen, dann gilt mindestens das halbe Pistennetz.
// 40 Anlagen entsprechen 150 km. Ohne jede Meldung rechnet die App vorsichtig mit 25 km.
const pkm=g=>{const p=g.pisten,x=p?.km||p?.anlagen?.map(n=>n*3.75);return!x?25:D.pistenbetrieb||!x[0]?x[0]:Math.max(x[0],x[1]/2)};
// Auswahl von 0 bis 1: 150 km sind voll. Die Wurzel sorgt dafür, dass jeder zusätzliche Kilometer etwas weniger bringt.
const auswahl=g=>Math.sqrt(cl(pkm(g)/150));
// Abzug für lange Anfahrten: Punkte pro Stunde über 1 Stunde Fahrt, höchstens 24. Bei 0 wird die Fahrzeit nur angezeigt.
const ABZUG=0;
// Preis im Verhältnis zur Grösse: So viel Franken ergeben 0 Punkte, bei 20 km rund 80, ab 150 km 140.
const grenze=g=>45+95*auswahl(g);
function calc(g,t){const w=g.tage[t],k=ticket(w.preis,S.rabatt[g.id]),s=g.schnee,o=auswahl(g),sn=(s?.75*cl(s.hs/120):0)+.25*cl(frisch(g,t)/25);
const p={wetter:100*(.7*cl(w.sonne/7)+.3*cl((90-w.boe)/50))*(1-.4*cl(w.mm/10)),schnee:100*(.7*sn+.3*o),preis:100*cl(1-k.chf/grenze(g))};
const fahrt=S.ort?.m[g.id]||null,ab=fahrt?Math.min(24,Math.max(0,(fahrt-60)/60*ABZUG)):0;
return{...g,t,w,k,p,fahrt,ab,zu:o===0,score:o===0?0:Math.max(0,.4*p.wetter+.4*p.schnee+.2*p.preis-ab)}}
const dauer=m=>m<60?`${m} Min.`:`${Math.floor(m/60)} Std.${m%60?` ${m%60} Min.`:''}`;
// Begründung: die zwei grössten Vorteile gegenüber dem nächstbesten Gebiet, gewichtet wie die Punkte
function warum(a,b){if(!b||a.zu||b.zu)return'';const v=[],d=(x,y)=>Math.round(x-y),f=d(frisch(a,a.t),frisch(b,b.t)),h=a.schnee&&b.schnee?d(a.schnee.hs,b.schnee.hs):0,so=Math.round((a.w.sonne-b.w.sonne)*10)/10,bo=b.w.boe-a.w.boe,pr=Math.round(b.k.chf-a.k.chf),fa=a.fahrt&&b.fahrt?b.fahrt-a.fahrt:0,km=a.pisten?.km&&b.pisten?.km?d(a.pisten.km[D.pistenbetrieb?0:1],b.pisten.km[D.pistenbetrieb?0:1]):0,sg=28,pp=20*(a.p.preis-b.p.preis)/100;
if(f>=3)v.push([sg*.25*(cl(frisch(a,a.t)/25)-cl(frisch(b,b.t)/25)),`${f} cm mehr Neuschnee`]);
if(h>=5)v.push([sg*.75*(cl(a.schnee.hs/120)-cl(b.schnee.hs/120)),`${h} cm dickere Schneedecke`]);
if(km>=5)v.push([12*(auswahl(a)-auswahl(b))+(pr>=3?0:Math.max(0,pp)),`${km} km mehr ${D.pistenbetrieb?'offene ':''}Pisten`]);
if(so>=.5)v.push([28*(cl(a.w.sonne/7)-cl(b.w.sonne/7)),`${so} Stunden mehr Sonne`]);
if(bo>=10)v.push([12*(cl((90-a.w.boe)/50)-cl((90-b.w.boe)/50)),'weniger Wind']);
if(pr>=3)v.push([pp,`${pr} Franken günstiger`]);
if(fa>=10)v.push([b.ab-a.ab,`${dauer(fa)} kürzere Fahrt`]);
const g=v.filter(x=>x[0]>.3).sort((x,y)=>y[0]-x[0]).slice(0,2).map(x=>x[1]);
return g.length?`${a.score-b.score<1.5?'Knapp vor':'Besser als'} ${nk(b)}${a.t===b.t?'':' '+amTag(b.t)}: ${g.join(' und ')}.`:''}
const rang=t=>D.gebiete.filter(g=>S.fav.includes(g.id)&&g.tage[t]).map(g=>calc(g,t)).sort((a,b)=>b.score-a.score);
// Startseite: bestes Gebiet der Woche ist jenes mit dem besten einzelnen Skitag
const woche=()=>D.gebiete.filter(g=>S.fav.includes(g.id)).map(g=>Z.filter(t=>g.tage[t]).map(t=>calc(g,t)).sort((a,b)=>b.score-a.score)[0]).filter(Boolean).sort((a,b)=>b.score-a.score);
// Wettertext aus Bewölkung und Niederschlag am Vormittag, Mittag und Nachmittag
const lage3=w=>w.wolken.map((c,i)=>w.nass[i]>=.5?(w.regen?'Regen':'Schneefall'):c<.35?'sonnig':c<.7?'teils bewölkt':'bewölkt');
const gross=x=>x[0].toUpperCase()+x.slice(1);
const himmel=w=>satz(...lage3(w));
function satz(a,b,c){if(a===b&&b===c)return a;if(b===c)return`am Vormittag ${a}, ab Mittag ${b}`;if(a===b)return`bis 14 Uhr ${a}, dann ${c}`;if(a===c)return`${a}, am Mittag ${b}`;return`am Vormittag ${a}, am Mittag ${b}, später ${c}`}
const wind=b=>b>=75?`Sturmböen bis ${b} km/h, Anlagen können stillstehen.`:b>=50?`Windig, Böen bis ${b} km/h.`:'';
// Neuschnee seit dem Vortag. Für heute zählt auch die Messung vom Morgen.
const frisch=(g,t)=>{const w=g.tage[t];if(t===HEUTE&&g.schnee?.datum===t)return Math.max(w.neu,g.schnee.neu);const k=iso(new Date(new Date(t+'T12:00').getTime()-864e5));return w.neu+(g.tage[k]?.neu??(g.schnee?.datum===k?g.schnee.neu:0))};
function schneeText(g,t){const w=g.tage[t],f=frisch(g,t);
return f>=20&&w.tmax<=4?`Rund ${f} cm frischer Schnee, neben der Piste viel Tiefschnee.`:w.neu>=3?`Rund ${w.neu} cm Neuschnee.`:f>=10?`Rund ${f} cm frischer Schnee vom Vortag, tagsüber mild.`:w.tmax>=5?'Mild, der Schnee wird am Nachmittag weich.':''}
const wetterText=(g,t)=>[gross(himmel(g.tage[t]))+'.',wind(g.tage[t].boe),schneeText(g,t)].filter(Boolean).join(' ');
function gesamt(alle){const offen=alle.filter(g=>!g.zu),R=offen.length?offen:alle,n=R.length,L=R.map(g=>himmel(g.w));
// Je Tagesabschnitt gilt das Wetter, das in den meisten offenen Gebieten herrscht
const meist=l=>[...l].sort((a,b)=>l.filter(x=>x===b).length-l.filter(x=>x===a).length)[0],z=[0,1,2].map(i=>meist(R.map(g=>lage3(g.w)[i]))),gleich=L.every(x=>x===L[0]);
const x=[`${n===1?'In '+nk(R[0]):gleich?'Überall':'In den meisten Gebieten'} ${satz(...z)}.`],boe=[...R].sort((a,b)=>b.w.boe-a.w.boe)[0],neu=[...R].sort((a,b)=>frisch(b,b.t)-frisch(a,a.t))[0],so=[...R].sort((a,b)=>b.w.sonne-a.w.sonne);
if(!gleich&&so[0].w.sonne-so[n-1].w.sonne>=2)x.push(`Am meisten Sonne hat ${nk(so[0])}.`);
if(boe.w.boe>=50)x.push(n>1?`Am windigsten ist es in ${nk(boe)} mit Böen bis ${boe.w.boe} km/h.`:wind(boe.w.boe));else x.push('Der Wind bleibt schwach.');
const f=frisch(neu,neu.t),tief=f>=20&&neu.w.tmax<=4;
x.push(f>=3?`${n>1?`Am meisten frischen Schnee gibt es in ${nk(neu)}, rund ${f} cm`:`Dazu rund ${f} cm frischer Schnee`}${tief?', neben der Piste mit viel Tiefschnee':''}.`:'Neuschnee ist kaum zu erwarten.');
return`<h3>Wetterlage</h3><p>${esc(x.join(' '))}</p>${tief?`<p class="law">${lawine(neu,neu.t).s?`${esc(lawine(neu,neu.t).x)} in ${esc(nk(neu))}. `:''}Neben der Piste vorher das <a href="https://whiterisk.ch/de/conditions">Lawinenbulletin</a> lesen.</p>`:''}`}
const zahl=x=>x%1?x.toFixed(2):x,fr=k=>k.chf?'CHF '+zahl(k.chf):'Gratis',rab=k=>k.r&&k.voll;
function zeige(v){for(const x of['start','wetter','vergleich','einst'])$(x).hidden=x!==v;$(v).scrollTop=0;if(v==='einst'&&D){$('q').value='';liste();$('einst').scrollTop=0}
document.querySelectorAll('nav button').forEach(b=>b.dataset.v===v?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current'))}
const nichts='<p style="color:var(--soft);margin-bottom:20px">Noch nichts ausgewählt. Wähle mindestens zwei Skigebiete, um sie zu vergleichen.</p><button class="haupt" type="button" data-v="einst">Skigebiete wählen</button>';
const DL=x=>`<dl>${x.map(([a,b])=>`<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>`,teil=(t,v,x)=>`<div class="w"><div><span>${t}</span><b>${Math.round(v)}</b></div><div class="m"><i style="width:${Math.round(v)}%"></i></div>${x}</div>`;
const preisZeile=k=>`${rab(k)?`<s>${esc(zahl(k.voll))}</s>`:''}${esc(fr(k))}`;
const ring=n=>`<span class="ring"><svg viewBox="0 0 76 76" aria-hidden="true"><circle cx="38" cy="38" r="35"/><circle cx="38" cy="38" r="35" stroke-dasharray="${2.199*n} 220"/></svg><em>${n}</em></span>`;
// Lawinenlage: Bulletin für den gültigen Tag, Tendenz des SLF für den Tag danach, sonst noch keine Angabe
const STUFEN=['','gering','mässig','erheblich','gross','sehr gross'];
const stufe=([a,b])=>a===b?STUFEN[b]:`${STUFEN[a]} bis ${STUFEN[b]}`;
function lawine(g,t){const l=g.lawine;if(!l||Date.now()>new Date(l.bis))return{x:'Kein aktuelles Lawinenbulletin'};
const s=l.tage[t];return s?{s,tendenz:t!==l.tag,x:`Lawinengefahr ${stufe(s)}${t!==l.tag?' (Tendenz)':''}`}:{x:t===HEUTE?'Für heute kein aktuelles Lawinenbulletin':'Lawinenbulletin folgt am Vorabend'}}
const lawZeile=(g,t,k='')=>{const l=lawine(g,t);return`<span class="lw ${k}">${l.s?`<i data-s="${l.s[1]}">${l.s[1]}</i>`:'<i aria-hidden="true">–</i>'}${esc(l.x)}</span>`};
function lawTeil(g,t){const l=lawine(g,t),b=g.lawine,ok=b&&Date.now()<=new Date(b.bis),n=l.s?.[1]||0;
const bis=ok&&new Date(b.bis).toLocaleString('de-CH',{weekday:'long',day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Zurich'});
return`<div class="w law"><div><span>Lawinengefahr</span><b>${n?(l.s[0]===n?n:l.s[0]+' bis '+n)+' von 5':'offen'}</b></div><div class="stufen" aria-hidden="true">${[1,2,3,4,5].map(i=>`<i${i<=n?` data-s="${n}"`:''}></i>`).join('')}</div>
<p class="wtx">${n?`Stufe ${n}, ${STUFEN[n]}${l.s[0]===n?'':', je nach Teil des Gebiets auch tiefer'}.${l.tendenz?' Das ist die Tendenz des SLF, das Bulletin folgt am Vorabend.':''}`:esc(l.x)+'.'}</p>
${ok?`${l.s&&!l.tendenz?'':`<p>Zurzeit gilt Stufe ${b.tage[b.tag][1]}, ${STUFEN[b.tage[b.tag][1]]}:</p>`}${b.texte.map(x=>`${x.art.length?`<h4>${esc(x.art.join(' und '))}</h4>`:''}<p>${esc([x.kern,x.text].filter(Boolean).join(' '))}</p>`).join('')}<p>Bulletin für die Region ${esc(b.region)}, gültig bis ${esc(bis)}.</p>`:''}
<p>Die Stufe gilt abseits der gesicherten Pisten und zählt nicht für die Punkte. Quelle: <a href="https://www.slf.ch/">SLF</a>. <a href="https://whiterisk.ch/de/conditions">Ganzes Bulletin ansehen</a></p></div>`}
const vier=g=>{const p=g.pisten;return`<span class="vier"><span>Sonne<b>${esc(g.w.sonne)} h</b></span><span>Schnee<b>${g.schnee?esc(g.schnee.hs)+' cm':'k. A.'}</b></span><span>${p?.km&&!D.pistenbetrieb&&p.km[0]?'Pisten total':p?.km||!p?.anlagen?'Pisten offen':'Anlagen offen'}<b>${p?.km?esc(p.km[D.pistenbetrieb||!p.km[0]?0:1])+' km':p?.anlagen?esc(p.anlagen.join('/')):'k. A.'}</b></span><span>Tageskarte<b>${esc(fr(g.k))}</b></span></span>`};
function karte(g,n,l){return`<button type="button" class="karte" data-g="${esc(g.id)}"><span class="o"><h3>${esc(nk(g))}</h3><span class="q">${Math.round(g.score)}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg><small>${g.zu?'Zurzeit alle Pisten geschlossen':(n?`Platz ${n+1}`:'Lohnt sich am meisten')+(g.fahrt?`, ${esc(dauer(g.fahrt))} Fahrt`:'')}</small></span>${n||!warum(g,l[1])?'':`<span class="warum">${esc(warum(g,l[1]))}</span>`}<span class="wt">${esc(wetterText(g,g.t))}</span>${lawZeile(g,g.t)}${vier(g)}</button>`}
const NK={villars:'Villars-Diablerets',andermatt:'Andermatt-Sedrun',champery:'Champéry',toggenburg:'Toggenburg'},nk=g=>NK[g.id]||g.name;
const wt=t=>t===HEUTE?'Heute':dat(t,{weekday:'short'}).replace('.',''),kurz=t=>dat(t,{day:'numeric',month:'numeric',year:'numeric'});
function start(B){const a=B[0],n=x=>Math.round(x.score),st=new Date(D.prognose);
const tage=Z.map(t=>rang(t)[0]),max=Math.max(...tage.map(x=>x?x.score:0));
return`<button type="button" class="hero" data-g="${esc(a.id)}" data-am="${esc(a.t)}"><span class="mark"><b><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 19 6.500-12 4 7 2-3L21 19z"/></svg>SnowScout</b></span><span class="sieg"><span><p class="l">Lohnt sich diese Woche am meisten</p><h1 style="--n:${nk(a).length}">${esc(nk(a))}</h1><p>${esc(lang(a.t))}</p>${a.fahrt?`<p class="fa">${esc(dauer(a.fahrt))} Fahrt</p>`:''}</span>${ring(n(a))}</span></button>
${vier(a)}${warum(a,B[1])?`<p class="warum">${esc(warum(a,B[1]))}</p>`:''}<p class="hw">${esc(wetterText(a,a.t))}</p>${lawZeile(a,a.t,'start-lw')}<button class="haupt" type="button" data-g="${esc(a.id)}" data-am="${esc(a.t)}">Alle Details ansehen</button>
<div class="ab"><h2>Die nächsten 7 Tage</h2></div><div class="saul">${tage.map((x,i)=>x?`<button type="button" data-woche="${esc(Z[i])}" class="${x.score===max?'top':''}" aria-label="${esc(lang(Z[i]))}: ${esc(x.name)}, ${n(x)} Punkte. Vergleich öffnen"><b>${n(x)}</b><i style="--h:${n(x)}%"></i>${esc(wt(Z[i]))}</button>`:'<span></span>').join('')}</div>
<div class="ab"><h2>Weitere Gebiete</h2>${B.length>1?`<button type="button" data-woche="${esc(a.t)}">Vergleichen</button>`:''}</div>${B.slice(1,4).map(x=>`<button type="button" class="reihe" data-g="${esc(x.id)}" data-am="${esc(x.t)}"><span><h3>${esc(nk(x))}</h3><small>${x.zu?'Zurzeit geschlossen':'Am besten '+esc(amTag(x.t))}</small></span><span class="p">${esc(fr(x.k))}</span><b>${n(x)}</b></button>`).join('')||'<p class="fein" style="margin:0 0 14px">Wähle weitere Gebiete, damit die App vergleichen kann.</p><button class="neben" type="button" data-v="einst">Skigebiete wählen</button>'}
<p class="fein">Punkte von 0 bis 100 aus Schnee, Wetter und Preis. Prognose von ${esc(st.toLocaleString('de-CH',{weekday:'long',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Zurich'}))}.</p>`}
// Reiter Wetter: Sonne, Wind und Niederschlag der 7 Tage für ein gewähltes Gebiet, ohne Bewertung
const ZEICHEN={regen:'<path d="M7.500 15h9.500a4 4 0 0 0 .5-8 6 6 0 0 0-11.500-.5A4.300 4.300 0 0 0 7.500 15zM8 18l-1 3M12.500 18l-1 3M17 18l-1 3"/>',schnee:'<path d="M7.500 15h9.500a4 4 0 0 0 .5-8 6 6 0 0 0-11.500-.5A4.300 4.300 0 0 0 7.500 15z"/><path d="M8 19h.01M12 21h.01M16 19h.01" stroke-width="2.600"/>',sonne:'<g class="so"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.600 5.600 7 7M17 17l1.400 1.400M18.400 5.600 17 7M7 17l-1.400 1.400"/></g>',teils:'<path class="so" d="M8 3v1.500M3 8h1.500M4.500 4.500l1 1M11.500 4.500l-1 1M5.500 10.300A3.200 3.200 0 1 1 11 7.300"/><path d="M9 20h8.500a3.500 3.500 0 0 0 .4-7 5.200 5.200 0 0 0-10-.6A3.800 3.800 0 0 0 9 20z"/>',wolken:'<path d="M7.500 19h9.500a4 4 0 0 0 .5-8 6 6 0 0 0-11.500-.5A4.300 4.300 0 0 0 7.500 19z"/>'};
const zeichen=w=>{const c=w.wolken.reduce((a,b)=>a+b)/3;return`<svg class="wi" viewBox="0 0 24 24" aria-hidden="true">${ZEICHEN[w.nass.filter(n=>n>=.5).length>1?w.regen?'regen':'schnee':c<.35?'sonne':c<.7?'teils':'wolken']}</svg>`};
const nass=w=>w.regen&&w.mm>=.1?[w.mm+' mm','Regen']:w.neu>=1?[w.neu+' cm','Schnee']:w.mm>=.1?[w.mm+' mm','Schnee']:['0 mm',''];
let wo;
function wetterSeite(){const l=woche(),g=l.find(x=>x.id===wo)||l[0];$('wwahl').hidden=l.length<2;
$('wwahl').innerHTML=l.map(x=>`<button type="button" data-w="${esc(x.id)}" aria-pressed="${x===g}">${esc(nk(x))}</button>`).join('');
$('wo').textContent=g?nk(g):'Nächste 7 Tage';
$('wtage').innerHTML=g?`<div class="wz wk" aria-hidden="true"><span></span><span></span><span>Sonne</span><span>Wind</span><span>Niederschlag</span></div>${T.filter(t=>g.tage[t]).map(t=>{const w=g.tage[t],[n,art]=nass(w);return`<button type="button" class="wz" data-g="${esc(g.id)}" data-am="${esc(t)}" aria-label="${esc(`${lang(t)}: ${himmel(w)}, ${w.sonne} Stunden Sonne, Böen bis ${w.boe} km/h, Niederschlag ${n} ${art}`)}"><span class="wd">${esc(wt(t))}<b>${esc(dat(t,{day:'numeric'}).replace('.',''))}</b></span>${zeichen(w)}<b>${esc(w.sonne)}<small> h</small></b><b>${esc(w.boe)}<small> km/h</small></b><b>${esc(n.split(' ')[0])}<small> ${esc(n.split(' ')[1])}${art?' '+art:''}</small></b></button>`}).join('')}<p class="fein">Prognose für ${esc(g.punkt)}. Sonne, Wind und Regen gelten von 8 bis 16 Uhr, Wind heisst stärkste Böe. Schnee ist der Neuschnee seit dem Vorabend, aus der Prognose geschätzt.</p>`:'<p style="color:var(--soft);margin-bottom:20px">Wähle deine Skigebiete. Dann siehst du hier das Wetter der nächsten 7 Tage.</p><button class="haupt" type="button" data-v="einst">Skigebiete wählen</button>'}
function draw(){wetterSeite();const B=woche(),a=B[0],R=rang(tag);
$('held').hidden=!a;$('neu').hidden=!!a;$('neu').style.marginTop='auto';$('start').classList.toggle('da',!!a);
$('vtage').hidden=!a;$('vtage').innerHTML=T.map(t=>`<button type="button" data-t="${esc(t)}" aria-pressed="${t===tag}" aria-label="${esc(lang(t))}">${esc(wt(t))}<b>${esc(dat(t,{day:'numeric'}).replace('.',''))}</b></button>`).join('');
if(a)$('held').innerHTML=start(B);
$('vt').textContent=a?tag===HEUTE?lang(tag):dat(tag,{weekday:'short',day:'numeric',month:'long'}):'';
$('lage').hidden=!R.length;if(R.length)$('lage').innerHTML=gesamt(R);
$('liste').innerHTML=R.map(karte).join('')||nichts;
$('oh').textContent=S.ort?'Die Fahrzeit mit dem Auto wird angezeigt. Sie zählt nicht für die Punkte.':'Freiwillig. Damit siehst du die Fahrzeit mit dem Auto.';
$('fz').textContent=`${S.fav.length} von ${D.gebiete.length}`;$('fertig').disabled=!S.fav.length;$('fertig').textContent=S.fav.length?'Empfehlung ansehen':'Wähle ein Skigebiet';
$('ah').textContent=S.alter==null?'Ohne Angabe rechnet die App mit Erwachsenenpreisen.':'Die Ticketpreise sind auf dein Alter abgestimmt.'}
function liste(){const q=$('q').value.trim().toLowerCase();
$('favl').innerHTML=D.gebiete.filter(g=>(g.name+' '+g.kt).toLowerCase().includes(q)).sort((a,b)=>S.fav.includes(b.id)-S.fav.includes(a.id)||a.name.localeCompare(b.name,'de')).map(g=>`<div class="g"><button type="button" class="z" id="f-${esc(g.id)}" data-f="${esc(g.id)}" aria-pressed="${S.fav.includes(g.id)}"><span>${esc(g.name)}<small>Kanton ${esc(g.kt)}</small></span><svg viewBox="0 0 24 24"><path d="M12 20S4 15 4 9.300A4.300 4.300 0 0 1 12 7a4.300 4.300 0 0 1 8 2.300C20 15 12 20 12 20z"/></svg></button><div class="rab" ${S.fav.includes(g.id)?'':'hidden'}><input aria-label="Dein Rabatt in Prozent für ${esc(g.name)}" id="r-${esc(g.id)}" data-r="${esc(g.id)}" type="number" inputmode="decimal" min="0" max="100" placeholder="Rabatt" value="${S.rabatt[g.id]??''}"><span>%</span></div></div>`).join('')||'<p style="color:var(--soft);padding-top:16px">Kein Skigebiet gefunden.</p>'}
const preisText=g=>{const s=g.w.preisstand;
return s==='tag'?`Onlinepreis der Bergbahn für diesen Tag, abgefragt am ${kurz(g.w.preisam)}${!g.w.anteilig||['Erwachsene','gratis'].includes(g.k.g)||!g.k.chf?'':', für dein Alter anteilig gerechnet'}.`:s==='richt'?`Richtwert: Onlinepreis für Samstag, 23. Januar 2027.`:s==='offen'?'Nicht offiziell bestätigt. Die Bergbahn zeigt den Preis nur in ihrem Ticketshop.':'Offizieller Tarif der Bergbahn, Winter 2026/27.'};
const pisteText=g=>{const p=g.pisten;if(!p?.km&&!p?.anlagen)return'Das Gebiet meldet keine offenen Pisten an Schweiz Tourismus. Die Punkte rechnen darum vorsichtig mit 25 km.';return`Pisten gemeldet an Schweiz Tourismus, abgefragt am ${pam()}.${D.pistenbetrieb?'':` Am späten Nachmittag sind oft schon Pisten geschlossen.${pkm(g)>(p.km?.[0]??1e9)?` Die Punkte rechnen darum bis zur nächsten Meldung am Tag mit der Hälfte des Gebiets, ${Math.round(pkm(g))} km.`:''}`}`};
const pam=()=>new Date(D.pistenam).toLocaleString('de-CH',{day:'numeric',month:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Zurich'});
let offen;
function detail(id){offen=id;const roh=D.gebiete.find(x=>x.id===id),g=calc(roh,tag),s=g.schnee,p=g.pisten,w=g.w;
$('blatt').innerHTML=`<div class="k"><div><h2 id="dn">${esc(g.name)}</h2><p>${esc(lang(tag))}</p></div><button type="button" id="zu" aria-label="Schliessen"><svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg></button></div>
<p class="wl">Punkte und Preis in CHF pro Tag</p><div class="wo" role="group" aria-label="Skitag wählen">${T.map(t=>{if(!roh.tage[t])return'<span></span>';const c=calc(roh,t);return`<button type="button" data-t="${esc(t)}" aria-pressed="${t===tag}" aria-label="${esc(lang(t))}: ${Math.round(c.score)} Punkte, ${esc(fr(c.k))}">${esc(wt(t))}<b>${Math.round(c.score)}</b>${c.k.chf?esc(zahl(c.k.chf)):'gratis'}</button>`}).join('')}</div>
${teil('Wetter',g.p.wetter,`<p class="wtx">${esc(wetterText(g,tag))}</p>`+DL([['Sonne',esc(w.sonne)+' Stunden'],['Temperatur',esc(w.tmax)+' °C'],['Böen',esc(w.boe)+' km/h'],['Niederschlag tagsüber',esc(w.mm)+' mm']])+`<p>Prognose für ${esc(g.punkt)}.</p>`)}
${teil('Schnee und Pisten',g.p.schnee,DL([['Schneehöhe',s?esc(s.hs)+' cm':'k. A.'],['Neuschnee, letzte Messung',s?esc(s.neu)+' cm':'k. A.'],['Frisch seit dem Vortag',esc(frisch(g,tag))+' cm'],['Offene Pisten',p?.km?`${esc(p.km[0])} von ${esc(p.km[1])} km`:'k. A.'],...(p?.anlagen&&(D.pistenbetrieb||!p.km)?[['Offene Anlagen',`${esc(p.anlagen[0])} von ${esc(p.anlagen[1])}`]]:[])])+`<p>${s?`Schnee gemessen bei ${esc(s.station)}, etwa ${esc(s.km)} km entfernt.`:'Kein aktueller Schneemesswert.'} ${esc(pisteText(g))}</p>`)}
${lawTeil(g,tag)}
${g.fahrt?`<div class="w"><div><span>Anreise</span><b>${esc(dauer(g.fahrt))}</b></div><p>Etwa so lange dauert die Fahrt mit dem Auto ab ${esc(S.ort.n)} bis zur Talstation, ohne Stau. Sie zählt nicht für die Punkte.${g.id==='zermatt'?' Mit dem Zug ab Täsch, weil Zermatt autofrei ist.':''}</p></div>`:''}
${teil('Tageskarte',g.p.preis,DL([['Preis'+(g.k.g==='gratis'?'':`, ${esc(g.k.g)}`),preisZeile(g.k)],...(rab(g.k)?[['Dein Rabatt',esc(g.k.r)+' %']]:[])])+`<p>${g.zu||!g.k.chf?'':`Für die Punkte zählt der Preis im Verhältnis zu ${Math.round(pkm(g))} km Pisten. `}${esc(preisText(g))} ${esc(g.notiz)}</p>`)}
<a class="haupt" href="${esc(g.quelle)}">Offizielle Preise ansehen</a><a class="haupt zweit" href="https://${esc(g.web)}/">Zur Website des Skigebiets</a>`;if(!$('dlg').open){$('dlg').showModal();$('dlg').scrollTop=0}}
const PS=()=>{const f=D.gebiete.filter(g=>g.preisart==='tag'),a=f.map(g=>g.tage[T[0]]?.preisam).filter(Boolean).sort();return`Bei ${f.length} Gebieten ändert der Preis je nach Tag. Diese Preise wurden ${a[0]===a[a.length-1]?'':'je nach Gebiet zwischen '+kurz(a[0])+' und '}${a[0]===a[a.length-1]?'am ':''}${kurz(a[a.length-1])} abgefragt und können beim Kauf leicht abweichen.`};
const felder=()=>{$('alter').value=S.alter??'';$('ort').value=S.ort?.n||'';$('orte').innerHTML=''};
// Ortsliste mit Fahrzeiten: wird erst beim Antippen des Feldes geladen, gesucht wird nur auf dem Gerät
let O,laden;const ohne=x=>x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const ortLaden=()=>laden||=fetch('orte.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{O={ids:j.ids,l:j.orte.map(z=>{const[n,p,k,m]=z.split('|');return{n,p,k,m,s:ohne(n)}})}}).catch(()=>{laden=null;$('oh').textContent='Die Ortsliste lädt nicht. Versuche es später noch einmal.'});
let treffer=[];
async function ortSuche(){const roh=$('ort').value.trim();if(!roh){S.ort=null;save();$('orte').innerHTML='';draw();return}
await ortLaden();if(!O||$('ort').value.trim()!==roh)return;const q=ohne(roh.replace(/^\d{4}\s+(?=\D)/,'')),z=/^\d+$/.test(roh);
treffer=O.l.filter(o=>z?o.p.startsWith(roh):o.s.startsWith(q)||o.s.includes(' '+q)).sort((a,b)=>z?a.p.localeCompare(b.p):(b.s===q)-(a.s===q)||b.s.startsWith(q)-a.s.startsWith(q)||a.n.length-b.n.length||a.p.localeCompare(b.p)).filter((o,i,l)=>z||l.findIndex(y=>y.n===o.n&&y.k===o.k)===i).slice(0,5);
$('orte').innerHTML=treffer.map((o,i)=>`<button type="button" data-o="${i}">${esc(o.n)}<span>${esc(o.p)} ${esc(o.k)}</span></button>`).join('')||'<p class="fein">Kein Ort gefunden.</p>'}
function ortWahl(o){S.ort={n:`${o.p} ${o.n}`,m:Object.fromEntries(O.ids.map((id,i)=>{let c=o.m.charCodeAt(i);if(c>92)c--;return[id,(c-40)*5]}))};save();felder();draw();$('ort').blur()}

function alter(a,von){S.alter=a;save();if(!von)felder();draw()}
function waehle(t){tag=t;draw()}
zeige('start');if($('version'))$('version').textContent=`Version ${VERSION}, ${STAND}`;
fetch('data.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{D=d;
const n=new Date(),h=iso(n),e7=iso(new Date(n.getFullYear(),n.getMonth(),n.getDate()+7));HEUTE=h;T=[...new Set(D.gebiete.flatMap(g=>Object.keys(g.tage)))].sort().filter(t=>t>=h&&t<=e7);
// Die Empfehlung auf der Startseite zählt heute nur bis 11 Uhr mit
Z=T.filter(t=>t>h||n.getHours()<11).slice(0,7);if(!Z.length)throw 0;
tag=woche()[0]?.t||Z[0];
$('ps').textContent=PS();$('pi').textContent=`Die Pistendaten wurden am ${pam()} abgefragt${D.pistenbetrieb?'':'. Weil abends schon vieles geschlossen ist, rechnen die Punkte bis zur nächsten Meldung am Tag mit mindestens der Hälfte jedes Gebiets'}.`;const st=new Date(D.prognose);$('stand').textContent=`Prognose von ${st.toLocaleString('de-CH',{weekday:'long',day:'numeric',month:'long',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Zurich'})}.${Date.now()-st>36*36e5?' Achtung: Die Daten sind älter als eineinhalb Tage.':''}`;
felder();liste();waehle(tag);
// Vom Home-Bildschirm bleibt die App oft lange offen: beim Zurückkommen neu laden, wenn ein neuer Tag begonnen hat oder die Daten über eine Stunde alt sind
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&(iso(new Date())!==h||Date.now()-n>36e5))location.reload()});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const x=b.dataset;
if(x.o)ortWahl(treffer[x.o]);else if(x.v){felder();zeige(x.v)}else if(x.woche){waehle(x.woche);zeige('vergleich');$('vergleich').scrollTop=0}else if(x.t){waehle(x.t);const d=$('dlg').open;if(d)detail(offen);(d?$('blatt'):$('vtage')).querySelector('[aria-pressed=true]').focus({preventScroll:true})}else if(x.w){wo=x.w;wetterSeite();const c=$('wwahl').querySelector('[aria-pressed=true]');c.focus({preventScroll:true});c.scrollIntoView({block:'nearest',inline:'center'})}else if(x.g){if(x.am)waehle(x.am);detail(x.g)}
else if(x.f){const an=!S.fav.includes(x.f);S.fav=an?[...S.fav,x.f]:S.fav.filter(i=>i!==x.f);b.setAttribute('aria-pressed',an);b.nextElementSibling.hidden=!an;save();draw()}
else if(b.id==='zu'||b.id==='zui')b.closest('dialog').close();else if(b.id==='mehr'){$('wegok').textContent='';$('idlg').showModal();$('idlg').scrollTop=0}else if(b.id==='fertig'){felder();zeige('start')}
else if(b.id==='minus')alter(Math.max(0,(S.alter??31)-1));else if(b.id==='plus')alter(Math.min(110,(S.alter??29)+1));
else if(b.id==='weg'){S=leer();try{localStorage.removeItem('ski2');localStorage.removeItem('ski1')}catch{}$('q').value='';felder();liste();draw();$('wegok').textContent='Alter, Wohnort, Skigebiete und Rabatte sind gelöscht.'}});
$('ort').onfocus=()=>{ortLaden();$('ort').select()};$('ort').oninput=ortSuche;$('ort').onkeydown=e=>{if(e.key==='Enter'&&$('orte').firstElementChild?.dataset.o)ortWahl(treffer[0])};
for(const d of[$('dlg'),$('idlg')])d.onclick=e=>{if(e.target===d)d.close()};
$('alter').oninput=e=>{const v=e.target.value,a=Number(v);alter(v!==''&&Number.isInteger(a)&&a>=0&&a<=110?a:null,true)};
$('q').oninput=liste;
$('favl').oninput=e=>{const i=e.target.dataset.r,v=Number(e.target.value);if(!i)return;if(v>0&&v<=100)S.rabatt[i]=v;else delete S.rabatt[i];e.target.setAttribute('aria-invalid',v<0||v>100);save();draw()};
}).catch(()=>{$('neu').hidden=true;$('vtage').hidden=true;$('held').hidden=false;$('start').classList.remove('da');$('held').innerHTML='<h1>Keine aktuellen Daten</h1><p>Wetter und Schneelage fehlen oder sind veraltet. Öffne die App später noch einmal.</p>'})
}
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
