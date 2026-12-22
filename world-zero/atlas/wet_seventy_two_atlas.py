"""Exact 72-bed native wet geometry atlas. Real block raster; no simulated terrain or runtime claim."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import wet_hunt_fans_atlas as prior
from realm_footprint import bounded_read,owners

atlas=prior.atlas;textures=prior.textures;WORLD=prior.WORLD;parent=prior.parent
PIN='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
POLICY='f26ca26833cf6191089c6258ec166e6fd78d90f3147c6d339099fcb74a9f8347'
PROOF='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
OLD_COUNTS={'articuno':1282959,'zapdos':1194276,'moltres':1240590,'neutral':17946}
def checked(path,expected):
    atlas.verify(path,expected);return json.loads(path.read_bytes())
def census(reference,new,mask):
    atlas.verify(reference,prior.PIN);atlas.verify(new,PIN);atlas.verify(mask,atlas.MASK)
    ownership,_=owners(bounded_read(mask));counts=Counter(OLD_COUNTS)
    def count(top,rx,rz):
        result=Counter()
        for x,z in top:
            ck=(x//16+rx*32,z//16+rz*32);realm=next((k for k,bits in ownership.get(ck,{}).items() if bits[z%16]&(1<<(x%16))),'neutral');result[realm]+=1
        return result
    with ZipFile(reference) as a,ZipFile(new) as b:
        m0=json.loads(a.read('geometry-receipt.json'))['regions'];m1=json.loads(b.read('geometry-receipt.json'))['regions']
        if set(m0)!=set(m1) or len(m1)!=55:raise ValueError('wrong exact native region set')
        for name,row in m1.items():
            if row['sha256']==m0[name]['sha256']:continue
            rx,rz=map(int,atlas.REGION.fullmatch(name).groups())
            counts.subtract(count(prior.surface(a.read(name),rx,rz),rx,rz))
            counts.update(count(prior.surface(b.read(name),rx,rz),rx,rz))
    return dict(counts)

def markers():
    policy=checked(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json',POLICY)
    proof=checked(WORLD/'qa/evidence/Renewable-Seventy-Two-Wet-Geometry-Compatibility-OFF.json',PROOF)
    if policy['archive']!=PIN or proof['archive']!=PIN or not proof['all72HomeRoutesProved'] or len(policy['slots'])!=72 or len(proof['rows'])!=72:raise ValueError('wrong exact seventy-two source')
    witnesses={r['cellWitness']:r for r in proof['rows']}
    out=[]
    for s in policy['slots']:
        r=witnesses.pop(s['witness'])
        if any(s[k]!=r[k] for k in ('bed','observer','realm','level','family','species','site')) or not r['compatible'] or not r['insertionEnvelopeComplete']:raise ValueError('wrong physical slot evidence')
        name=s['site'].replace('-',' ').title()
        species=s['species'].split(':')[1].replace('_',' ').title()
        out.append({'name':name,'species':species,'realm':s['realm'].lower(),'category':'hunt_candidate','level':s['level'],
            'feet':s['observer'],'bed':s['bed'],'steps':r['homeToObserver'],'slot':s['slot'],
            'milestone':s['requiredRegionalMilestoneLevel'],'detail':f"Lv {s['level']} · {species} · {r['homeToObserver']:,} dry steps from sanctuary. Physical bed verified; wildlife OFF."})
    if witnesses or Counter(p['realm'] for p in out)!={'articuno':24,'zapdos':24,'moltres':24}:raise ValueError('unexpected realm allocation')
    return out,proof['levelDistribution']

def build(old,reference,new,client,routes,mask,out):
    counts=census(reference,new,mask);spots,distribution=markers()
    extras=[p for p in (*atlas.AUTHORED_ACCESS,*parent.final.POINTS,*parent.final.NEW,*parent.RESOURCES,prior.previous.FORGE) if p.get('category','access')!='hunt_candidate']
    extras.append({'realm':'articuno','name':'Lower Meltwater Pocket','feet':[-1289,105,-441],'category':'resource_candidate','detail':'Fishing · five exact source-water blocks; native fishing OFF.'})
    unique={}
    for p in extras:unique[(p['name'],tuple(p['feet']))]=p
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=counts;atlas.AUTHORED_ACCESS=tuple(spots)+tuple(unique.values())
        atlas.surface=prior.surface;atlas.supported=prior.supported
        textures.TOP_NAMES={**saved[5],'podzol':'podzol_top','smithing_table':'smithing_table_top','water':'water_still'}
        textures.TINT={**saved[6],'water':(.25,.58,.90)}
        result=atlas.build(old,new,client,routes,mask,out,authored=True,template_path=Path(__file__).with_suffix('.html'),
            extra_data={'huntDistribution':distribution,'physicalHunts':72,'rootSpecies':43,'geometrySourceWater':5,'runtimeActivated':False})
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT=saved
    return {**result,'geometry':PIN,'realmCounts':counts,'physicalHunts':72,'rootSpecies':43,'sourceWater':5,'nativeClient':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','reference','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
