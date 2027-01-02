<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Edar: how close, and how sure</title>
<style>
:root{color-scheme:light;--sky:#dfe9f1;--sheet:#f7fafc;--ink:#10253a;--soft:#4b6176;--line:#b9cad8;--blue:#257de0;--orange:#f47230;--aqua:#00b894}
*{box-sizing:border-box}body{margin:0;background:var(--sky);color:var(--ink);font:17px/1.55 Bahnschrift,"DIN Alternate","Barlow","Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 24px 72px}h1{font-size:clamp(32px,5vw,58px);line-height:1.04;font-weight:600;letter-spacing:-.015em;margin:0 0 14px;max-width:17ch;text-wrap:balance}
h2{font-size:29px;line-height:1.15;font-weight:600;margin:0 0 10px}p{max-width:66ch;margin:0 0 14px}.soft{color:var(--soft)}section{margin-top:76px}
.name{font-size:21px;font-weight:600;margin-bottom:34px}.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:36px;align-items:start}
.sheet{background:var(--sheet);border-radius:3px;padding:14px}.sheet svg{display:block;width:100%;height:auto}
.passes{list-style:none;margin:22px 0 0;padding:0}.passes button{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:1fr auto;gap:0 14px;width:100%;padding:9px 12px;border-left:4px solid transparent}
.passes button:hover{background:#ecf2f7}.passes button:focus-visible{outline:2px solid var(--ink);outline-offset:-2px}.passes [aria-pressed=true]{background:var(--sheet);border-color:var(--ink)}
.passes b{font-weight:600}.passes span{color:var(--soft);font-size:15px}.num{font-variant-numeric:tabular-nums;text-align:right}
.key{display:flex;flex-wrap:wrap;gap:6px 22px;font-size:15px;color:var(--soft);margin:10px 0 0}.key i{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:7px;vertical-align:-2px}
text{font-family:inherit;fill:var(--soft);font-size:14px}.none{align-self:center}.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}
table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;padding:9px 14px 9px 0;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:600}td.num,th.num{text-align:right}
ol{padding-left:22px;max-width:66ch}li{margin-bottom:9px}ol li::marker{font-weight:600}details{margin-top:12px}summary{cursor:pointer}.wide{overflow-x:auto}
.hero>.sheet{position:sticky;top:20px}@media(max-width:820px){.hero>.sheet{position:static}}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:#fff;padding:8px 11px;border-radius:3px;font-size:14px;line-height:1.45;opacity:0;white-space:pre}
@media(max-width:820px){.hero,.two{grid-template-columns:minmax(0,1fr)}main{padding:20px 16px 48px}section{margin-top:54px}}
</style></head><body><main>
<div class="name">Edar</div>
<div class="hero"><div><h1 id="head"></h1><p id="lead"></p><ul class="passes" id="list"></ul></div>
<div class="sheet"><svg id="plot" viewBox="0 0 700 620" role="img" aria-labelledby="cap"></svg><div class="key"><span><i style="background:var(--blue)"></i>Our satellite and our uncertainty, to scale</span><span><i style="background:var(--orange);opacity:.55"></i>The other object: 1, 2 and 3 sigma</span></div><p class="soft" id="cap" style="font-size:15px;margin:10px 0 0"></p></div></div>

<section><h2>Forecasts that hold up on days the model had never seen</h2>
<p>Edar is an independent judge of orbit forecasts. On this Bittensor subnet miners predict where satellites will be, and how sure they are. <a href="tebak.html" style="color:inherit">How sure would you be?</a> Try ten real cases against our model. See <a href="sasaran.html" style="color:inherit">what was promised against where the satellites really were</a>. We also keep a <a href="rapor.html" style="color:inherit">daily report card</a> on how honest Starlink's published uncertainty is, and a <a href="periksa.html" style="color:inherit">check for your own orbit files</a>. We froze our model and its settings, then scored it on 2 to 21 December 2026. It was closer to the measured orbit than the official GFZ prediction for GRACE-FO in <b id="wins"></b> comparisons.</p>
<div class="two"><div class="sheet"><b>GRACE-FO 1 and 2, median error</b><svg id="gf" viewBox="0 0 540 370"></svg></div><div class="sheet"><b>Sentinel-1C and 1D, median error</b><svg id="s1" viewBox="0 0 540 370"></svg></div><div class="sheet"><b>TerraSAR-X, median error</b><svg id="ts" viewBox="0 0 540 370"></svg></div><div class="none"><p><b>TerraSAR‑X was new to the model.</b> We added this satellite after the test and did not tune the model for it. It was closer than the official prediction in <b id="wins2"></b> comparisons. It fires its engine often, so fewer moments count.</p><p>The free starter model is what every miner gets. Beating it is what pays. We corrected it after the test, so its line is not blind.</p></div></div>
<div class="key"><span><i style="background:var(--blue)"></i>Better model</span><span><i style="background:var(--orange)"></i>Free starter model</span><span><i style="background:var(--aqua)"></i>Official GFZ prediction</span></div>
<details><summary>Show the numbers</summary><div class="wide"><table id="tab"></table></div></details>
<p class="soft" style="margin-top:14px">GFZ makes its prediction for laser stations, which need less accuracy than we ask for. Moments after an engine burn are left out.</p></section>

<section><h2>Try to cheat, and see what you earn</h2>
<div class="wide"><table><thead><tr><th>What you do</th><th>What happens</th><th>Tested by</th></tr></thead><tbody id="cheat"></tbody></table></div></section>

<section><h2>One round</h2><ol>
<li><b>Seal.</b> Miners publish a fingerprint of their forecast that the chain opens for everybody at the same moment.</li>
<li><b>Close.</b> The forecast starts after entries are closed, so the answer does not exist yet.</li>
<li><b>Wait.</b> The satellites fly for 24 hours. Nobody can influence where they go.</li>
<li><b>Settle.</b> Validators read the published orbits, drop every moment touched by an engine burn, and score.</li>
<li><b>Pay.</b> Only improvement over the free model that is proven at 99% is paid. The best miner gets the largest share, and the rest is burned.</li></ol></section>

<section><h2>What this does not show yet</h2><p>We measure on five satellites, because these have precise public orbits. Positions of debris come from the public catalogue, which is off by about a kilometre, so a line in the list above is a reason to look closer and not a reason to move a satellite. The chance of a collision assumes a combined size of 20 m. Dead satellites are only partly in the catalogue we use.</p></section>
</main><div id="tip"></div>
<script>
const D=/*DATA*/null,N={S1C:'Sentinel-1C',S1D:'Sentinel-1D',GF1:'GRACE-FO 1',GF2:'GRACE-FO 2',TSX:'TerraSAR‑X'},$=i=>document.getElementById(i),P=D.scan.close
const dist=m=>m<1000?m+'\u00a0m':(m/1000).toFixed(1)+'\u00a0km',chance=c=>c<1e-9?'less than 1 in a billion':'about 1 in '+Number((1/c).toPrecision(2)).toLocaleString('en'),clock=t=>t.slice(11,16)+' UTC, '+Number(t.slice(8,10))+' '+['January','December'][+(t.slice(5,7)=='12')]
const title=s=>s.replace(/\bDEB\b/,'debris').replace(/\bR\/B\b/,'rocket stage')
function draw(i){const p=P[i],q=p.plane,g=q.theirs[2]*Math.PI/180,W=Math.abs(q.at[0])/2+3.1*Math.hypot(q.theirs[0]*Math.cos(g),q.theirs[1]*Math.sin(g)),H=Math.abs(q.at[1])/2+3.1*Math.hypot(q.theirs[0]*Math.sin(g),q.theirs[1]*Math.cos(g)),S=Math.min(340/W,265/H),X=x=>350+S*x,Y=y=>285-S*y
 const mid=[q.at[0]/2,q.at[1]/2],cx=x=>X(x-mid[0]),cy=y=>Y(y-mid[1]),el=(at,e,k,a)=>`<ellipse cx="${cx(at[0])}" cy="${cy(at[1])}" rx="${S*k*e[0]}" ry="${S*k*e[1]}" transform="rotate(${-e[2]} ${cx(at[0])} ${cy(at[1])})" ${a}/>`
 const L=[100,200,500,1000,2000,5000].filter(v=>v*S<190).pop()||100
 $('plot').innerHTML=`<clipPath id="c"><rect width="700" height="620"/></clipPath><g clip-path="url(#c)">`+[3,2,1].map(k=>el(q.at,q.theirs,k,`fill="#f47230" fill-opacity="${[.34,.2,.1][k-1]}" stroke="#f47230" stroke-opacity=".5"`)).join('')+
 `<line x1="${cx(0)}" y1="${cy(0)}" x2="${cx(q.at[0])}" y2="${cy(q.at[1])}" stroke="#10253a" stroke-width="2"/><circle cx="${cx(q.at[0])}" cy="${cy(q.at[1])}" r="5" fill="#10253a"/>`+el([0,0],q.ours,3,'fill="#257de0" stroke="#257de0" stroke-width="2"')+`<circle cx="${cx(0)}" cy="${cy(0)}" r="11" fill="none" stroke="#257de0" stroke-width="2"/></g>`+
 `<text x="${cx(0)+20}" y="${cy(0)+22}" style="font-size:17px;fill:#10253a">${N[p.sat]}</text><text x="${cx(q.at[0])+14}" y="${cy(q.at[1])-10}" style="font-size:17px;fill:#10253a">${title(p.other)}</text><text x="${(cx(0)+cx(q.at[0]))/2+12}" y="${(cy(0)+cy(q.at[1]))/2}" style="font-size:20px;font-weight:600;fill:#10253a;paint-order:stroke;stroke:#f7fafc;stroke-width:5px">${dist(p.miss)}</text>`+
 `<path d="M24 588v8h${L*S}v-8" fill="none" stroke="#10253a" stroke-width="2"/><text x="24" y="580">${dist(L).replace('.0','')}</text><text x="676" y="598" text-anchor="end">Up is away from Earth</text>`
 $('cap').textContent=`The pass seen along the direction of flight, at ${(p.speed/1000).toFixed(1)} km/s. One sigma along the track: ours ${Math.max(1,Math.round(p.ours[1]))} m, theirs ${Math.round(p.theirs[1])} m. Chance of a hit: ${chance(p.chance)}.`
 $('head').textContent=`${N[p.sat]} passes ${dist(p.miss)} from ${title(p.other)}`
 $('lead').textContent=`At ${clock(p.time)}. The danger is not only how close they come, but how little is known about where the other one is.`
 document.querySelectorAll('#list button').forEach((b,j)=>b.setAttribute('aria-pressed',j==i))}
$('list').innerHTML=P.map((p,i)=>`<li><button aria-pressed="false" data-i="${i}"><b>${title(p.other)}</b><b class="num">${dist(p.miss)}</b><span>${N[p.sat]}</span><span class="num">${clock(p.time)}</span></button></li>`).join('')
$('list').onclick=e=>{const b=e.target.closest('button');if(b)draw(+b.dataset.i)}
P.length?draw(0):($('head').textContent='No close passes in the next 24 hours',$('lead').textContent=`Checked ${D.scan.catalogue.toLocaleString('en')} objects.`)
for(const[i,g]of[['wins','GF'],['wins2','TS']])$(i).textContent=D.wins[g].join(' of ')
const C={serius:'#257de0',awal:'#f47230',resmi:'#00b894'},M={serius:'Better model',awal:'Free starter model',resmi:'Official GFZ prediction'},m=v=>(v<10?v.toFixed(1):Math.round(v))+' m'
for(const [id,g,lo,hi] of [['gf','GF',1,1000],['s1','S1',.1,100],['ts','TS',1,1000]]){const E=D.error[g],x=i=>58+i*105,y=v=>320-280*Math.log10(v/lo)/Math.log10(hi/lo);let h='',last=0
 for(let v=lo;v<=hi*1.01;v*=10)h+=`<line x1="50" x2="500" y1="${y(v)}" y2="${y(v)}" stroke="#dbe5ed"/><text x="42" y="${y(v)+5}" text-anchor="end">${v<1?v.toFixed(1):Math.round(v)} m</text>`
 D.hours.forEach((t,i)=>h+=`<text x="${x(i)}" y="348" text-anchor="middle">${t} h</text>`)
 for(const n of ['resmi','awal','serius']){const v=E[n];if(v[0]==null)continue;h+=`<polyline fill="none" stroke="${C[n]}" stroke-width="2" points="${v.map((q,i)=>x(i)+','+y(q))}"/>`+v.map((q,i)=>`<circle cx="${x(i)}" cy="${y(q)}" r="5" fill="${C[n]}" stroke="#f7fafc" stroke-width="2"/>`).join('')+`<text x="${x(4)+13}" y="${last=Math.max(y(v[4])+5,last+17)}" style="fill:#10253a">${m(v[4])}</text>`}
 h+=D.hours.map((t,i)=>`<rect x="${x(i)-52}" y="20" width="104" height="310" fill="transparent" data-i="${i}"/>`).join('');const s=$(id);s.innerHTML=h
 s.onpointermove=e=>{const i=e.target.dataset&&e.target.dataset.i;if(i==null)return $('tip').style.opacity=0;$('tip').textContent=D.hours[i]+' h ahead\n'+['resmi','awal','serius'].filter(n=>E[n][0]!=null).map(n=>M[n]+': '+m(E[n][i])).join('\n');Object.assign($('tip').style,{opacity:1,left:Math.min(e.clientX+14,innerWidth-250)+'px',top:e.clientY+14+'px'})};s.onpointerleave=()=>$('tip').style.opacity=0}
$('tab').innerHTML='<tr><th>Median error</th>'+D.hours.map(h=>`<th class="num">${h} h</th>`).join('')+'</tr>'+[['GF','GRACE-FO'],['S1','Sentinel-1'],['TS','TerraSAR-X']].flatMap(([g,t])=>Object.keys(M).filter(n=>D.error[g][n][0]!=null).map(n=>`<tr><td>${t}, ${M[n].toLowerCase().replace('gfz','GFZ')}</td>`+D.error[g][n].map(v=>`<td class="num">${m(v)}</td>`).join('')+'</tr>')).join('')
$('cheat').innerHTML=[['Hand in the free starter model','You earn nothing. Every validator computes the same model itself every round, and you have to beat it.','Simulation'],['Copy a sealed forecast','It is rejected, because the file names its real author.','Local chain run'],['Hand in after the deadline','It is not counted, even when the chain accepts it.','Local chain run'],['Run 200 accounts and hope for luck','All of them together collect about 4% of the pay.','Simulation'],['Clone a good miner 20 times','The original keeps its pay: 0.43 instead of 0.44.','Simulation'],['State a tiny uncertainty','You lose on the second mechanism, which rewards honest uncertainty.','Rule test']].map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')
</script></body></html>
