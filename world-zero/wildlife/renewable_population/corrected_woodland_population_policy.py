"""Distinct corrected Woodland physical population policy and actual body audit.
No old generation/claim is imported. All modes require new independent native
scope, release and durable entity absence, and stock movement/body evidence.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import csv,json,math
from macro_water_species_candidates import h,read,need,air,wet,body_cells,canray,MOD
MAP='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
STAGE='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65'
PACKSET='ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390'
SLOTS='f26ca26833cf6191089c6258ec166e6fd78d90f3147c6d339099fcb74a9f8347'
PROOF='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
GUARD='08fc483cfecf12aedb0920a4622daee2ba4f426dc69942fccc781b955969c8ad'
PLACEMENT='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
def build(archive,slots,proof,guard,placements,catalog,mod):
 from verify_signed_population_late_commercial_map import geom
 read(archive,MAP);s=json.loads(read(slots,SLOTS));p=json.loads(read(proof,PROOF));g=json.loads(read(guard,GUARD));raw=read(placements,PLACEMENT);cat=json.loads(read(catalog,CAT));read(mod,MOD)
 need(g['archive']==MAP and g['nativeProtectedHabitatRawCells']==19141 and g['physicalHuntBeds']==72 and g['runtimeActivated'] is False and s['ratesApproved'] is False,'exact Woodland body/role guard input')
 prior={r['site']:r for r in p['rows']};book={r['id']:r for r in cat['registry']};places=list(csv.DictReader(raw.decode().splitlines(),delimiter='\t'))
 rows=[]
 with ZipFile(archive) as a,ZipFile(mod) as b:
  cell,_,_=geom(a);paths={Path(n).stem:n for n in b.namelist() if n.startswith('data/cobblemon/species/generation') and n.endswith('.json')}
  for slot in s['slots']:
   fam=slot['family'];species=slot['species'];realm=slot['realm'];level=slot['level'];base=prior[slot['site']]
   need((base['family'],base['species'],base['realm'],base['level'],base['bed'],base['observer'],base['cellWitness'])==(fam,species,realm,level,slot['bed'],slot['observer'],slot['witness']),'changed historical physical bed')
   r=book[fam];need(realm in r['realms'],'wrong root realm');matches=[e for e in places if e['family']==fam and e['realm']==realm and int(e['level'])==level]
   # A rare historical slot may have a proposed level distinct from canonical
   # ecological row. Explicitly hold any such case; no invented temperament.
   unique={(e['temperament'],e['district'],e['niche']) for e in matches}
   native=b.read(paths[species.split(':')[1]]);j=json.loads(native);box=j['hitbox'];scale=j['baseScale'];width=max(box['width'],box['width']*scale);height=max(box['height'],box['height']*scale)
   moving=j['behaviour']['moving'];walk=moving.get('walk',{});fly=moving.get('fly',{}).get('canFly',False);ground=walk.get('canWalk',True) is not False and walk.get('avoidsLand',False) is not True
   x,y,z=slot['bed'];center=(x+.5,y,z+.5);body=body_cells(*center,width,height);support={(xx,y-1,zz) for xx,yy,zz in body if yy==y};exact=all(air(cell(v)) for v in body) and all(not air(cell(v)) and not wet(cell(v)) and cell(v)['Name']!='minecraft:lava' for v in support)
   ox,oy,oz=slot['observer'];eye=(ox+.5,oy+1.62,oz+.5);aim=(center[0],y+height*.6,center[2]);ray=canray(cell,eye,aim)
   disposition='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE' if ground and not fly and exact and ray and len(unique)==1 else 'HELD'
   if disposition=='HELD':
    reasons=[]
    if fly:reasons.append('actual flying/landing containment required')
    if not ground:reasons.append('dry ground locomotion not declared')
    if not exact:reasons.append('actual conservative body or support missing')
    if not ray:reasons.append('sampled body eye ray blocked')
    if len(unique)!=1:reasons.append('canonical temperament/placement not uniquely matched')
   else:reasons=[]
   rows.append({'slot':slot['slot'],'site':slot['site'],'family':fam,'species':species,'realm':realm,'level':level,'role':r['class'],'canonicalPlacement':matches[0] if len(unique)==1 else None,'canonicalApproval':r['approval'],'bed':slot['bed'],'observer':slot['observer'],'cellWitness':slot['witness'],'nativeSpeciesSha256':h(native),'conservativeWidth':width,'conservativeHeight':height,'actualBodySupportExact':exact,'sampledEyeRayClear':ray,'declaredFlying':fly,'declaredGroundLocomotion':ground,'disposition':disposition,'holds':reasons,'cooldownMinTicks':slot['cooldownMinTicks'],'cooldownMaxTicks':slot['cooldownMaxTicks'],'dayWindow':slot['dayWindow'],'characterLevelFloor':slot['requiredIndividualCharacterLevel'],'regionalMilestoneFloor':slot['requiredRegionalMilestoneLevel'],'nativeActivation':False})
 need(len(rows)==72 and Counter(r['realm'] for r in rows)=={'Articuno':24,'Zapdos':24,'Moltres':24},'exact 72 physical beds')
 return {'schema':'origins/corrected-woodland-population-policy/1','stage':STAGE,'geometry':MAP,'packset':PACKSET,'priorPolicySha':SLOTS,'nativeGuardProof':GUARD,'physicalBeds':72,'primaryFamilies':len({r['family'] for r in rows}),'staticGroundCandidates':sum(r['disposition']!='HELD' for r in rows),'heldBeds':sum(r['disposition']=='HELD' for r in rows),'activeBeds':0,'ratesApproved':False,'nativeActivation':False,'rows':rows}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('archive','slots','proof','guard','placements','catalog','mod'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
