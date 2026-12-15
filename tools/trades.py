"""Recipes and physical, tradeable resources. Numeric identities are stable across builds."""
from cosmetics import rows, designs, slot
from lands import NODES, FAMS
import json

ART={r['family']:r for r in rows('art')}
DROP={r['species']:r for r in rows('drops')}
CAT={}
SPEC={}
RECIPES={}
def register(code,name,shape,color,accent='ffe1a6',stage=1,**kwargs):
    assert code not in CAT,code
    CAT[code]=dict(code=code,name=name,shape=shape,base=color,accent=accent,stage=stage,**kwargs)
for family in FAMS:
    a=ART[family['id']]
    for stage,s in enumerate(family['stages'].split(','),1):
        n=10*int(a['series'])+stage
        row=DROP[s]
        SPEC[n]=dict(s=s,family=family['id'],stage=stage,wild=s in family['wild'].split(','),role=family['class'])
        base=a['colors'].split(',')[stage-1]
        register(n,row['name'],row['shape'],base,a['accent'],stage,kind='drop',ref=row['reference'],species=s)
        for j,(kind,label) in enumerate([('ring','Anillo'),('pendant','Colgante'),('relic','Reliquia')],1):
            register(1000*j+n,label+' de '+s,kind,base,a['accent'],stage,kind=kind,species=s)
for i,res in enumerate(NODES):
    register(4000+i,res[0],['ore','ore','crystal','wood','wood','wood','leaf','leaf','bud','leaf','shell','cloth'][i],
             'dc8754 a3afb5 b690e1 cea166 985c37 695472 73ae74 68a397 f8af43 6db9be 93b554 e68c69'.split()[i],stage=i%3+1,kind='node')
for i,(name,shape,col) in enumerate([('Cuero crudo','fur','aa673c'),('Fibra suave','cloth','decfbe'),('Escama flexible','scale','72bcca'),('Sal de veta','crystal','e1daf4'),('Resina','orb','e39b44'),('Polen','star','edcd59'),('Nácar','shell','7ad5d9'),('Sello del vigía','star','f1af4f')]):
    register(4020+i,name,shape,col,kind='secondary')
JOBS=['Blacksmithing','Carpentry','Tailoring','Leatherworking','Jewelry','Alchemy','Cooking','Armorer']
# The first stage of every trade uses only renewable, level-one inputs.
for t in range(3):
    ore,wood,plant,fish=[4000+3*j+t for j in range(4)]
    for j,(component,shape,inputs) in enumerate([
        ('Lingote','ore',{ore:3}),('Listón','wood',{wood:3}),('Tejido','cloth',{plant:3}),
        ('Cuero tratado','fur',{4020:1,plant:1}),('Engaste','ring',{ore:2,fish:1}),
        ('Catalizador','orb',{plant:2,fish:1}),('Caldo de ruta','cup',{4009:2,plant:1}),
        ('Placa','shell',{4100+t:1,wood:1})]):
        key=4100+j*10+t
        register(key,component+' '+['I','II','III'][t],shape,'ad8757' if j==3 else CAT[list(inputs)[0]]['base'],stage=t+1,kind='component')
        RECIPES[key]=dict(job=JOBS[j],tier=t+1,inputs=inputs)
    for j,(name,shape,inputs,job) in enumerate([
        ('Venda','cloth',{4120+t:1,4021:1},2),('Elixir de marea','cup',{4150+t:1,4022:1},5),
        ('Pulimento','orb',{4023:1,4024:1,4000+t:1},0),('Esencia de jardín','bud',{4025:1,4026:1,4006+t:1},5)]):
        key=4200+j*10+t
        register(key,name+' '+['I','II','III'][t],shape,['ffb0a4','55bccb','da8f52','82ca65'][j],stage=t+1,kind='consumable')
        RECIPES[key]=dict(job=JOBS[job],tier=t+1,inputs=inputs)
def skin(n):
    k=CAT[n]['shape']
    if k in ['scale','shell','fish','crystal','ore','magnet']:return 4022
    if k in ['feather','wing','cloth','bud','leaf','star','bell','egg','cup','orb','spoon']:return 4021
    return 4020
def kit(n,cat,kind):
    t=SPEC[n]['stage']-1
    if cat=='weapon':
        if kind in ('bow','crossbow'):a,b=4110,4120
        elif kind in ('staff','wand','whip'):a,b=4110,4150
        else:a,b=4100,4110
    elif cat=='armor':
        if kind in ('robe','cloak'):a,b=4120,4110
        elif kind in ('boots','gauntlets'):a,b=4130,4120
        else:a,b=4170,4120
    else:
        a,b={'shield':(4170,4110),'charm':(4140,4150),'ring':(4140,4100),'pendant':(4140,4120),'relic':(4150,4170)}[cat]
    cost={n:1+(cat=='relic'),a+t:1+(cat in ('armor','weapon') and t>0),b+t:1}
    if cat=='relic':cost[4027]=1
    return cost
def describe(cost):
    return ' + '.join(f"{amount} × {CAT[k]['name']}" for k,amount in cost.items())
def item(code):
    r=CAT[code]
    color=['aqua','light_purple','gold'][r['stage']-1]
    title=json.dumps(dict(text=r['name'],color=color,italic=False),ensure_ascii=False)
    extra=''
    kind=r['kind']
    if kind in ('ring','pendant','relic'):extra=',max_stack_size=1'
    meta='custom_data={origins:{mat:'+str(code)+',kind:"'+kind+'",tier:'+str(r['stage'])+'}},custom_model_data='+str(430000+code)
    return "minecraft:echo_shard["+meta+",custom_name='"+title+"'"+extra+"]"
def match(code):
    return 'minecraft:echo_shard[custom_data~{origins:{mat:'+str(code)+'}}]'
def gear_rows():
    for d in designs():
        n=10*int(d['series'])+int(d['stage'])
        cat=slot(d['kind'])
        yield dict(n=n,cat=cat,kind=d['kind'],name=d['name'],model=d['model'],cost=kit(n,cat,d['kind']))
    for n in SPEC:
        for j in range(1,4):
            r=CAT[n+1000*j]
            yield dict(n=n,cat=r['kind'],kind=r['kind'],name=r['name'],model=430000+r['code'],cost=kit(n,r['kind'],r['kind']))
GEAR=list(gear_rows())
