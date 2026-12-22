"""Exact source-native input templates for proposed basic gear, no paid grant or active forge."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
from stage33_basic_gear_catalog import WORLD,CAT,CRAFT,HABITAT,build,source_book,need
sys.path.insert(0,str(WORLD/'economy'))
from field_gather_wear import material_digest
from workshop_native_cas import native_output

def template(graph,key,q):
    if key=='frostpine_timber':s='{components:{"minecraft:custom_data":{stillwing:{quality:'+str(q)+',timber:1b}},"minecraft:custom_model_data":423211,"minecraft:custom_name":'+chr(39)+'"Frostpine Timber · Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:stick"}'
    elif key=='stormfern_fiber':s='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(q)+',realm:2}},"minecraft:custom_model_data":423231,"minecraft:custom_name":'+chr(39)+'"Stormfern Fiber Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:string"}'
    elif key=='blackglass_copper':s='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(q)+',realm:3}},"minecraft:custom_model_data":423233,"minecraft:custom_name":'+chr(39)+'"Blackglass Copper Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:raw_copper"}'
    else:
        item=graph['items'][key]
        s='{components:{"minecraft:custom_data":{origins_craft:{key:"'+key+'",quality:'+str(q)+'}},"minecraft:custom_model_data":'+str(item['cmd'])+',"minecraft:custom_name":'+chr(39)+'"'+item['name']+' Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:'+item['base']+'"}'
    expected=material_digest(key,q) if key in ('frostpine_timber','stormfern_fiber','blackglass_copper') else native_output(key,q,graph['items'][key])
    need(sha256(b'origins/iceglass-native-unit/1\n'+s.encode()).hexdigest()==expected,'canonical native material template changed')
    return s
def export(catalog,craft,habitat):
    design=build(catalog,craft,habitat);graph=json.loads(craft);policy,_,drops=source_book(catalog)
    inputs={d['itemIdentity']:d['nativeStack'] for row in drops for d in row['drops']};common={};materials={};rows=[]
    for row in design['rows']:
        r=row['recipe'];key=r['commonDropIdentity'];common[key]=inputs[key]
        for m in (r['frameMaterial'],*r['postCraftProtectedReserves']):
            m=m.removesuffix('_q1')
            if m not in materials:materials[m]={str(q):template(graph,m,q) for q in (1,2,3)}
        rows.append({'identity':row['identity'],'realm':row['realm'],'profession':r['profession'],'tier':r['requiredProfessionTier'],
                     'frame':r['frameMaterial'],'frameCount':r['frameUnits'],'common':key,'commonCount':r['commonDropUnits'],
                     'reserves':r['postCraftProtectedReserves']})
    doc={'schema':'origins/stage33-basic-craft-native-index/1','catalog':CAT,'graph':CRAFT,'physicalCandidate':HABITAT,'lootPolicy':policy,
         'materials':materials,'common':common,'rows':rows,'nativeIssue':False}
    return (json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 a.out.write_bytes(export(a.catalog.read_bytes(),(WORLD/'profession_chains.json').read_bytes(),(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes()))
