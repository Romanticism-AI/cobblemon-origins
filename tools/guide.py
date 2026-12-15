"""Standalone field atlas generated from the actual world, item sprites and crafting tables."""
from cosmetics import BUILD,ROOT
from lands import DATA,REALMS,PLACES,NODES,BOSS_NAMES,BOSSES,HUB,ALPHAS,FAMILY,resonators,bearing,CUTS,LANDMARKS,seals
from trades import CAT,RECIPES,GEAR,SPEC,skin
from zipfile import ZipFile
from charts import plots,continent
import json,base64,csv
from PIL import Image
from continent import PROFILES
from heraldry import BOOK
for d in SPEC.values():d['identity']=BOOK[d['s']]['note']
mask=Image.open(BUILD/'hab.png')
with open(BUILD/'habitats.csv',encoding='utf8') as f:
    biomes=[dict(name=row[1],pos=[p[0],0,p[1]],area=int(row[3]),alt=row[4]+'–'+row[5]) for row,p in zip(list(csv.reader(f,delimiter=';'))[1:],PROFILES,strict=True)]
assert all(sum(d['area'] for d in biomes[j:j+7])==3000000 for j in (0,7,14))
# Anchor every label on a dry patch of its own district, even on an estuary.
for i,d in enumerate(biomes,1):
    x,_,z=d['pos']
    points=((u,v) for u in range(-240,241,8) for v in range(-240,241,8))
    u,v=min(((u,v) for u,v in points if all(mask.getpixel((2048+x+u+a,2048+z+v+b))==i for a in (-20,0,20) for b in (-20,0,20))),key=lambda p:p[0]**2+p[1]**2)
    d['pos']=[x+u,0,z+v]
continent(biomes)
preview=base64.b64encode(mask.resize((512,512),Image.Resampling.NEAREST).tobytes()).decode()
def img(data):
    return 'data:image/png;base64,'+base64.b64encode(data).decode()
with ZipFile(BUILD/'ORIGINS-Models.zip') as z:
    icons={k:img(z.read('assets/origins_rpg/textures/item/sprite/'+str(k)+'.png')) for k in CAT}
    for g in GEAR:
        key=g['model']
        if key>=430000:g['icon']=key-430000
        else:
            g['icon']=key
            icons[key]=img(z.read(f'assets/origins_rpg/textures/item/equip/{key}.png'))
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
assert len(set(icons.values()))==len(icons)==1671
for d in DATA:
    if d['kind']!='site':continue
    key,r=d['site'],d['r']
    a,h,b=d['pos']
    d['biome']=mask.getpixel((2048+a,2048+b))-1
    if d['biome']<0:
        d['biome']=min(range(7*r,7*r+7),key=lambda i:(a-biomes[i]['pos'][0])**2+(b-biomes[i]['pos'][2])**2)
    d['direction'],d['distance']=bearing(d)
    if d.get('extra')=='vault':d['seals']=seals(d)
    if key in BOSSES:
        j=BOSSES.index(key)
        d['res']=resonators(r,j)
        d['alpha']=ALPHAS[r][j]
central=LANDMARKS[0]
data=dict(biomes=biomes,preview=preview,cuts=CUTS,land=[central,*DATA],realms=[*REALMS,'Asentamiento'],behavior={k:f['behavior'] for k,f in FAMILY.items()},nodes=NODES,cat=CAT,icons=icons,recipes=RECIPES,gear=GEAR,spec=SPEC,bosses=BOSSES,names=BOSS_NAMES,
          hides={n:skin(n) for n in SPEC})
sections=json.dumps((BUILD/'ORIGINS-Relieve.html').read_text(encoding='utf8'),ensure_ascii=False).replace('<',r'\u003c')
html=(ROOT/'tools/guide.html').read_text().replace('/*SECTIONS*/',sections).replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('MAP_IMAGE','data:image/webp;base64,'+base64.b64encode((BUILD/'relief.webp').read_bytes()).decode())
(BUILD/'ORIGINS-Tres-Coronas.html').write_text(html,encoding='utf-8')
print('Verified',len(GEAR),'equipment recipes and',len(icons),'unique sprites')
plots()
