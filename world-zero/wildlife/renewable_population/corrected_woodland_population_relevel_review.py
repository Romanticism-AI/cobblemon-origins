"""Deliberate correction of thirty-four historical physical bed proposals.
No species is silently relocated in an already installed scope. Native body,
support and ray are re-read from actual Woodland geometry for every replacement.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import csv,json,math
from corrected_woodland_population_policy import MAP,STAGE,PACKSET,PLACEMENT,CAT,MOD
from macro_water_species_candidates import h,read,need,air,wet,body_cells,canray
PRIOR='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
# Explicit creative choices by actual terrain zone; retiering same family only
# to its canonical realm level, or replacing an implausible early/high-tier root.
REVIEW={
 'frostwillow-run-geodude':('F006','Rock-root lower spruce forage; Geodude belongs to the level5 moraine.'),
 'frostwillow-run-pidgey':('F004','Retain the native canonical starter Pidgey at level1; aerial admission held.'),
 'frostwillow-run-rattata':('F029','Warm spruce root meadow can support Togepi rather than duplicate level1 Rattata.'),
 'emberthorn-wash-geodude':('F006','Starter ash/root forage; Geodude belongs to level8 Kilnward talus.'),
 'emberthorn-wash-rattata':('F084','Warm lower scrub Torchic level2, not another misleveled starter Rattata.'),
 'reedwind-meadows-geodude':('F050','Protected low meadow Pichu level1 rather than level8 ridge Geodude.'),
 'reedwind-meadows-rattata':('F038','Drained verdant meadow Chikorita level2, not level7 ridge Rattata.'),
 'hangingwater-rimewood-abra':('F087','Cold decomposing spruce margin Paras level4, reserve Abra for Moraine level3.'),
 'hangingwater-rimewood-togepi':('F013','Hangingwater sheltered spruce lee Hoothoot level4; actual aerial behavior held.'),
 'hangingwater-rimewood-rufflet':('F019','Retain Rufflet canonical level7 and windward crag; requires milestone6.'),
 'blackglass-cinderwood-ekans':('F065','Warm sheltered stone level4 Charmander; early open-ash Ekans stays level3.'),
 'blackglass-cinderwood-nacli':('F067','Blackglass ash lee level5 Cyndaquil; salt seep Nacli belongs to level7.'),
 'blackglass-cinderwood-growlithe':('F073','Retain canonical Blackglass warm terrace Growlithe level5.'),
 'gale-reed-commons-budew':('F036','Sunny drained fen Bulbasaur level4, Budew remains protected starter lee.'),
 'gale-reed-commons-mareep':('F055','Reedglass leaf litter Sewaddle level5 rather than level7 grazing Mareep.'),
 'gale-reed-commons-riolu':('F061','Fulgar firm green bank Turtwig level6 rather than level7 lookout Riolu.'),
 'ashen-crown-shoulders-rhyhorn':('F064','High rocky rise Bagon level9; Rhyhorn belongs to level3 Outwash shoulder.'),
 'calcite-breach-snorunt':('F024','Retain Whiteout calcite Snorunt canonical level8.'),
 'calcite-breach-ralts':('F018','Retain moss/snow transition Ralts canonical level7.'),
 'embercrust-ravines-gible':('F072','Retain dry eroded gully Gible canonical level8.'),
 'embercrust-ravines-larvitar':('F076','Retain exposed mineral scree Larvitar canonical level7.'),
 'galespine-high-pasture-croagunk':('F039','Retain high pasture mud-edge Croagunk canonical level7.'),
 'needlewind-tarns-sneasel':('F022','Canonical Whiteout level10 Sneasel as late capstone hunt, not level7.'),
 'needlewind-tarns-zorua':('F024','Cold calcite late Snorunt level8 rather than level5 conifer Zorua.'),
 'warmlee-ekans-2':('F065','Redwash sheltered warm stone Charmander level4.'),
 'warmlee-numel-2':('F078','Retain canonical Ember Scrape Numel level2.'),
 'fulgar-riolu-2':('F046','Firm Fulgar stony training flats Machop level5.'),
 'cinderline-west-ash-fan-numel':('F078','Retain early warm ash Numel canonical level2.'),
 'cinderline-west-ash-fan-torchic':('F084','Retain warm lower scrub Torchic canonical level2.'),
 'fulgar-leeward-basin-riolu':('F061','Fulgar shallow rooted green bank Turtwig level6.'),
 'fulgar-leeward-basin-mareep':('F048','Retain dry high grazing Mareep canonical level7; milestone6 required.'),
 'moraine-snowmelt-fan-paras':('F087','Canonical cold decomposing spruce Paras level4, milestone3 required.'),
 'needlewind-sneasel-2':('F022','Canonical level10 late Whiteout Sneasel rotation; milestone6 required.'),
 'whiteout-snorunt-2':('F024','Retain Whiteout calcite Snorunt canonical level8.'),
}
def build(archive,prior,placements,catalog,mod):
 from verify_signed_population_late_commercial_map import geom
 read(archive,MAP);old=json.loads(read(prior,PRIOR));raw=read(placements,PLACEMENT);cat=json.loads(read(catalog,CAT));read(mod,MOD)
 need(old['stage']==STAGE and old['geometry']==MAP and old['physicalBeds']==72 and old['nativeActivation'] is False,'wrong original explicit corrected policy')
 places=list(csv.DictReader(raw.decode().splitlines(),delimiter='\t'));book={r['id']:r for r in cat['registry']};rows=[];changes=[]
 with ZipFile(archive) as a,ZipFile(mod) as b:
  cell,_,_=geom(a);paths={Path(n).stem:n for n in b.namelist() if n.startswith('data/cobblemon/species/generation') and n.endswith('.json')};region_cache={}
  for oldrow in old['rows']:
   r=dict(oldrow);site=r['site'];x,y,z=r['bed'];realm=r['realm'];region=f'region/r.{x//512}.{z//512}.mca'
   if region not in region_cache:region_cache[region]=h(a.read(region))
   r['regionSha']=region_cache[region];r['nativeRegion']=region;r['nativeGuardProof']=old['nativeGuardProof']
   if site not in REVIEW:rows.append(r);continue
   fam,reason=REVIEW[site];choices=[c for c in places if c['realm']==realm and c['family']==fam];need(len(choices)==1,'wrong alternate canonical placement '+site);placement=choices[0];level=int(placement['level']);reg=book[fam]
   # Exact native IDs are registry name normalized in the canonical data.
   species='cobblemon:'+reg['species'].lower().replace(' ','').replace('-','').replace("'",'').replace('.','')
   native=b.read(paths[species.split(':')[1]]);j=json.loads(native);box=j['hitbox'];scale=j['baseScale'];w=max(box['width'],box['width']*scale);ht=max(box['height'],box['height']*scale)
   moving=j['behaviour']['moving'];walk=moving.get('walk',{});fly=moving.get('fly',{}).get('canFly',False);ground=walk.get('canWalk',True) is not False and walk.get('avoidsLand',False) is not True
   center=(x+.5,y,z+.5);cells=body_cells(*center,w,ht);support={(xx,y-1,zz) for xx,yy,zz in cells if yy==y};fit=all(air(cell(v)) for v in cells) and all(not air(cell(v)) and not wet(cell(v)) and cell(v)['Name']!='minecraft:lava' for v in support)
   ox,oy,oz=r['observer'];ray=canray(cell,(ox+.5,oy+1.62,oz+.5),(center[0],y+ht*.6,center[2]))
   # Read actual local material/top cover composition, not a generic claimed biome.
   material=Counter()
   for dx in range(-5,6):
    for dz in range(-5,6):
     for dy in range(-2,5):
      v=cell((x+dx,y+dy,z+dz))
      if not air(v):material[v['Name']]+=1
   # Explicit review status: changing species is not a new approved native mode.
   hold=[]
   if fly:hold.append('native flight or landing containment required')
   if not ground:hold.append('dry ground locomotion not declared')
   if not fit:hold.append('actual conservative body/floor blocked')
   if not ray:hold.append('actual sampled eye ray blocked')
   changed=fam!=oldrow['family']
   if changed:hold.append('creative replacement ecology requires independent native insertion review')
   newtier=0 if level<=3 else 3 if level<=6 else 6
   oldtier=oldrow['regionalMilestoneFloor']
   if newtier!=oldtier:hold.append('retiered route economy and actual admission gate must be independently approved')
   r.update(previousFamily=oldrow['family'],previousLevel=oldrow['level'],family=fam,species=species,role=reg['class'],level=level,canonicalPlacement=placement,canonicalApproval=reg['approval'],reviewReason=reason,proposalOnly=changed or newtier!=oldtier,nativeSpeciesSha256=h(native),conservativeWidth=w,conservativeHeight=ht,actualBodySupportExact=fit,sampledEyeRayClear=ray,declaredFlying=fly,declaredGroundLocomotion=ground,localRawMaterials=dict(material),characterLevelFloor=level,regionalMilestoneFloor=newtier,disposition='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE' if not hold else 'HELD',holds=hold,nativeActivation=False)
   if newtier!=oldtier:r['cooldownMinTicks']=None;r['cooldownMaxTicks']=None;r['rateBasis']='held until revised level economy approval'
   changes.append({'site':site,'oldFamily':oldrow['family'],'oldLevel':oldrow['level'],'newFamily':fam,'newLevel':level,'reason':reason,'staticBodyFit':fit,'sampledRayClear':ray,'groundCandidate':not hold})
   rows.append(r)
 need(len(rows)==72 and len(changes)==34 and Counter(r['realm'] for r in rows)=={'Articuno':24,'Zapdos':24,'Moltres':24},'wrong physical roster parity')
 return {'schema':'origins/corrected-woodland-population-relevel-proposal/2','stage':STAGE,'geometry':MAP,'packset':PACKSET,'priorPolicySha':PRIOR,'nativeGuardProof':old['nativeGuardProof'],'physicalBeds':72,'primaryFamilies':len({r['family'] for r in rows}),'staticGroundCandidates':sum(r['disposition']!='HELD' for r in rows),'heldBeds':sum(r['disposition']=='HELD' for r in rows),'levelDistribution':{realm:dict(Counter(str(r['level']) for r in rows if r['realm']==realm)) for realm in ('Articuno','Zapdos','Moltres')},'nativeActiveBeds':0,'ratesApproved':False,'nativeActivation':False,'exactCreativeChanges':changes,'rows':rows}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('archive','prior','placements','catalog','mod'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
