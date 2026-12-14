"""Standalone field atlas generated from the actual world, item sprites and crafting tables."""
from cosmetics import BUILD,ROOT
from lands import DATA,REALMS,PLACES,NODES,BOSS_NAMES,BOSSES,HUB,ALPHAS,FAMILY,resonators,bearing,CUTS,LANDMARKS,seals
from trades import CAT,RECIPES,GEAR,SPEC,skin
from zipfile import ZipFile
from charts import plots
import json,base64
def img(data):
    return 'data:image/png;base64,'+base64.b64encode(data).decode()
with ZipFile(BUILD/'ORIGINS-Models.zip') as z:
    icons={k:img(z.read('assets/origins_rpg/textures/item/sprite/'+str(k)+'.png')) for k in CAT}
with ZipFile(BUILD/'ORIGINS-Data.zip') as z:
    for g in GEAR:
        n=g['n']
        if g['cat'] in ('ring','pendant','relic'):
            text=z.read('data/origins/function/jewel/'+str(g['model']-430000)+'.mcfunction').decode()
        else:
            c=['weapon','armor','charm','shield'].index(g['cat'])+61
            text=z.read(f'data/origins/function/make/{n}/{c}.mcfunction').decode()
        for k,count in g['cost'].items():
            assert 'clear @s minecraft:echo_shard[custom_data~{origins:{mat:'+str(k)+'}}] '+str(count)+'\n' in text
assert len(set(icons.values()))==len(icons)==964
for d in DATA:
    if d['kind']!='site':continue
    key,r=d['site'],d['r']
    d['direction'],d['distance']=bearing(d)
    if d.get('extra')=='vault':d['seals']=seals(d)
    if key in BOSSES:
        j=BOSSES.index(key)
        d['res']=resonators(r,j)
        d['alpha']=ALPHAS[r][j]
central=LANDMARKS[0]
data=dict(cuts=CUTS,land=[central,*DATA],realms=[*REALMS,'Asentamiento'],behavior={k:f['behavior'] for k,f in FAMILY.items()},nodes=NODES,cat=CAT,icons=icons,recipes=RECIPES,gear=GEAR,spec=SPEC,bosses=BOSSES,names=BOSS_NAMES,
          hides={n:skin(n) for n in SPEC})
html=(ROOT/'tools/guide.html').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('MAP_IMAGE',img((BUILD/'relief.png').read_bytes()))
(BUILD/'ORIGINS-Tres-Coronas.html').write_text(html,encoding='utf-8')
print('Verified',len(GEAR),'equipment recipes and',len(icons),'unique sprites')
plots()
