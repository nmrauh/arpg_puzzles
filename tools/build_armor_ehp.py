src=open('shield_block/index.html').read()
h=src
def rep(a,b):
    global h
    assert h.count(a)==1,a[:60]; h=h.replace(a,b)
rep('<title>Dodge and block puzzle</title>','<title>Armor and life puzzle</title>')
rep(h[h.index('<meta name="claude:search"'):h.index('>',h.index('<meta name="claude:search"'))+1],
 '<meta name="claude:search" content="An action RPG defence puzzle about effective health: drag bloodstones and onyxes into the six sockets of a steel breastplate. Bloodstones add life and onyxes add armor, and the page shows damage reduction, effective health and how many 100-damage hits you survive. A dark fantasy item screen in bronze frames, like a loot game\'s gem socketing window.">')
rep('--topaz:#f3a53c;--ameth:#b58cff;--hit:#e8553f;','--life:#e8553f;--arm:#c9ced6;')
a=h.index('/* 100 incoming attacks'); b=h.index('.out{')
h=h[:a]+'''/* hits survived: one pip per 100-damage hit, the last one partly filled */
.atk{display:grid;gap:10px;align-content:center;text-align:center}
.atk h3{font:600 16px Cinzel,serif;color:var(--dim);margin:0}
#hits{font:700 clamp(40px,6vw,56px)/1 Cinzel,serif;color:var(--gold)}
#hits small{display:block;font:500 17px "Alegreya Sans",sans-serif;color:var(--dim);margin-top:4px}
#pips{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;max-width:250px;margin:0 auto;width:100%}
#pips i{aspect-ratio:1;border-radius:4px;border:1px solid #0008;background:#3a2e23}
#bar{position:relative;height:22px;border:1px solid #000;border-radius:3px;background:#0f0c0a;overflow:hidden}
#bar i{position:absolute;inset:0 auto 0 0;background:repeating-linear-gradient(90deg,var(--life) 0 calc(var(--seg) - 2px),#0008 calc(var(--seg) - 2px) var(--seg));transition:width .35s ease}
.atk p{margin:0;color:var(--dim);font-size:16px}
'''+h[b:]
rep('#od{color:var(--topaz)}#ob{color:var(--ameth)}','#od{color:var(--life)}#ob{color:var(--arm)}')
rep('#shield{position:relative;width:min(78%,300px)}','#shield{position:relative;width:min(86%,320px)}')
rep('.sock{position:absolute;width:17.2%;','.sock{position:absolute;width:15%;')
rep('<h2>Heater shield <small id="count">0 / 6 sockets filled</small></h2>','<h2>Steel breastplate <small id="count">0 / 6 sockets filled</small></h2>')
rep('<div id="shield"><img data-asset="shield.png" width="812" height="1172" alt="A blue heater shield with a gold cross and six gem sockets along the cross"></div>',
    '<div id="shield"><img data-asset="armor.png" width="874" height="1153" alt="A steel breastplate with six gem sockets in two columns"></div>')
a=h.index('<div class="atk">'); b=h.index('<div class="out">')
h=h[:a]+'''<div class="atk">
        <h3>Hits of 100 damage you survive</h3>
        <div id="hits">–<small></small></div>
        <div id="pips" aria-hidden="true"></div>
        <div id="bar" role="img" aria-label=""><i></i></div>
        <p id="per"></p>
      </div>
    </div>
    '''+h[b:]
rep('<div><span>Dodge chance</span><b id="od">–</b><small id="ods"></small></div>','<div><span>Life</span><b id="od">–</b><small id="ods"></small></div>')
rep('<div><span>Block chance</span><b id="ob">–</b><small id="obs"></small></div>','<div><span>Damage reduction</span><b id="ob">–</b><small id="obs"></small></div>')
rep('<div class="avg"><span>Avoided</span><b id="oa">–</b><small>of all attacks</small></div>','<div class="avg"><span>Effective health</span><b id="oa">–</b><small>damage you can withstand</small></div>')
rep('''      <h3>Without gems</h3>
      <div><span>Innate dodge chance</span><b>10%</b></div>
      <div><span>Shield block chance</span><b>25%</b></div>
      <div><span>Cap on each</span><b>75%</b></div>''','''      <h3>Without gems</h3>
      <div><span>Life</span><b>300</b></div>
      <div><span>Armor</span><b>600</b></div>
      <div><span>Damage reduction</span><b>armor ÷ (armor + 1,000)</b></div>''')
a=h.index('// Rules, in whole percent'); b=h.index('let sockets=')
h=h[:a]+'''// Rules. Damage reduction = armor / (armor + K); effective health = life / (1 - reduction) = life * (1 + armor / K).
const LIFE=300,ARMOR=600,K=1000,PER_LIFE=100,PER_ARM=300,HIT=100;
// Socket centres on armor.png, in % of the image: two columns of three on the plate.
const SOCK=[[35.5,33],[64.5,33],[35.5,50.3],[64.5,50.3],[35.5,65.9],[64.5,65.9]];
// Gems are Cycles renders (tools/render_cabochons.py): bloodstone and banded onyx cabochons.
const GEMS=[
  {id:'bloodstone',n:'Bloodstone',fx:`+${PER_LIFE} life`,c:'--life'},
  {id:'onyx',n:'Onyx',fx:`+${PER_ARM} armor`,c:'--arm'}];
const byId=Object.fromEntries(GEMS.map(g=>[g.id,g]));
const $=i=>document.getElementById(i);
const img=id=>`<img class="${id}" src="gems/${id}.png" alt="" draggable="false">`;
const fmt=(x,d=1)=>(Math.round(x*10**d)/10**d).toLocaleString('en-US',{maximumFractionDigits:d});
const calc=s=>{const c={bloodstone:0,onyx:0};s.forEach(g=>g&&c[g]++);
  const life=LIFE+PER_LIFE*c.bloodstone,arm=ARMOR+PER_ARM*c.onyx,dr=arm/(arm+K),ehp=life*(arm+K)/K;
  return{c,life,arm,dr,ehp,taken:HIT*(1-dr),hits:ehp/HIT}};
let BEST=0;
for(let t=0;t<=6;t++){const x=calc([...Array(t).fill('bloodstone'),...Array(6-t).fill('onyx')]).ehp;if(x>BEST)BEST=x}
const MAXLIFE=LIFE+6*PER_LIFE;

'''+h[b:]
a=h.index('  const capNote='); b=h.index("  const w=$('win');")
h=h[:a]+'''  $('od').textContent=r.life.toLocaleString('en-US');
  $('ods').textContent=`${LIFE} base`+(r.c.bloodstone?` + ${r.c.bloodstone*PER_LIFE} bloodstone`:'');
  $('ob').textContent=fmt(r.dr*100)+'%';
  $('obs').textContent=`${r.arm.toLocaleString('en-US')} armor ÷ ${(r.arm+K).toLocaleString('en-US')}`;
  $('oa').textContent=fmt(r.ehp,0);
  const full=Math.floor(r.hits+1e-9),part=r.hits-full;
  $('hits').firstChild.textContent=fmt(r.hits);
  $('hits').querySelector('small').textContent='hits';
  $('pips').innerHTML=Array.from({length:Math.ceil(r.hits-1e-9)},(_,i)=>i<full?'<i style="background:var(--life)"></i>':`<i style="background:linear-gradient(90deg,var(--life) ${fmt(part*100)}%,#3a2e23 ${fmt(part*100)}%)"></i>`).join('');
  $('bar').style.setProperty('--seg',(r.taken/r.life*100)+'%');
  $('bar').firstChild.style.width=(r.life/MAXLIFE*100)+'%';
  $('bar').setAttribute('aria-label',`${r.life} life, ${fmt(r.taken)} lost per hit`);
  $('per').textContent=`Each hit takes ${fmt(r.taken)} of your ${r.life.toLocaleString('en-US')} life`;
  $('eqn').innerHTML=`${r.life.toLocaleString('en-US')} life × (1 + ${r.arm.toLocaleString('en-US')}/${K.toLocaleString('en-US')}) = <b>${fmt(r.ehp,0)}</b> effective health`;
'''+h[b:]
rep("w.textContent='Maximum avoidance!'","w.textContent='Maximum effective health!'")
rep("w.textContent='All sockets filled. More avoidance is possible.'","w.textContent='All sockets filled. More effective health is possible.'")
rep("if(Math.abs(r.avoid-BEST)<1e-9)","if(Math.abs(r.ehp-BEST)<1e-9)")
import sys
open(sys.argv[1] if len(sys.argv)>1 else 'armor_ehp/index.html','w').write(h)
