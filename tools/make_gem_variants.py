# Builds the two forks of the sword socket app from gem_sockets/index.html:
#   gem_crit/   sapphires + emeralds only
#   gem_three/  rubies (+25), sapphires, emeralds
# Both use a 200 base-damage one-handed sword and open with empty sockets.
import os,re,shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(f'{ROOT}/gem_sockets/index.html').read()
a=src.index('const GEMS=['); b=src.index('const byId=')
GEMS='''const GEMS=[
  {id:'ruby',n:'Ruby',fx:`+${RUBY} base damage`,c:'--ruby'},
  {id:'sapphire',n:'Sapphire',fx:'+10% critical hit chance',c:'--sapph'},
  {id:'emerald',n:'Emerald',fx:'+50% critical hit damage',c:'--emer'}].filter(g=>USE.includes(g.id));
'''
VAR={
 'gem_crit':dict(use="['sapphire','emerald']",title='Crit balance puzzle',
   search="An action RPG damage puzzle: drag sapphires and emeralds into the six sockets of a one-handed sword. Sapphires add critical hit chance and emeralds add critical hit damage, and the page shows normal, critical and average (expected) damage per hit, so the player finds the best balance. A dark fantasy item screen in bronze frames, like a loot game's gem socketing window."),
 'gem_three':dict(use="['ruby','sapphire','emerald']",title='Three gem socket puzzle',
   search="An action RPG damage puzzle: drag rubies, sapphires and emeralds into the six sockets of a one-handed sword. Rubies add base damage, sapphires add critical hit chance and emeralds add critical hit damage, and the page shows normal, critical and average (expected) damage per hit. A dark fantasy item screen in bronze frames, like a loot game's gem socketing window."),
}
for d,v in VAR.items():
    h=src[:a]+f"const BASE=200,RUBY=25,USE={v['use']};\n"+GEMS+src[b:]
    reps=[
     ("const base=100+10*c.ruby,","const base=BASE+RUBY*c.ruby,"),
     ("for(let r=0;r<=6;r++)","for(let r=0;r<=(byId.ruby?6:0);r++)"),
     ("$('nhs').textContent=d.c.ruby?`100 + ${d.c.ruby*10} from rubies`:'base damage';",
      "$('nhs').textContent=d.c.ruby?`${BASE} + ${d.c.ruby*RUBY} from rubies`:'base damage';"),
     ("<div><span>Base damage</span><b>100</b></div>","<div><span>Base damage</span><b>200</b></div>"),
     ("let sockets=['ruby','ruby','sapphire','emerald','emerald','emerald'];","let sockets=Array(6).fill(null);"),
     ("<title>Sword socket puzzle</title>",f"<title>{v['title']}</title>"),
    ]
    for x,y in reps:
        assert h.count(x)==1,(d,x[:40]); h=h.replace(x,y)
    h=re.sub(r'<meta name="claude:search" content="[^"]*">',f'<meta name="claude:search" content="{v["search"]}">',h)
    os.makedirs(f'{ROOT}/{d}/gems',exist_ok=True)
    open(f'{ROOT}/{d}/index.html','w').write(h)
    shutil.copy(f'{ROOT}/gem_sockets/sword.png',f'{ROOT}/{d}/sword.png')
    for g in ('ruby','sapphire','emerald'):
        if g in v['use']: shutil.copy(f'{ROOT}/gem_sockets/gems/{g}.png',f'{ROOT}/{d}/gems/{g}.png')
    print('built',d)
