"""Dec23 native ecology/progression review. Never mutates signed Woodland policy.
Rechecks actual original and descendant raw native bed/body/ray/canonical root
eligibility; per-seat preferred/static and conditional rotations are proposals.
"""
import csv,json,math,re,sys
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
W=Path(__file__).resolve().parents[2]; E=W/'qa/evidence'
sys.path[:0]=[str(W/p) for p in ('platform','continental','qa','wildlife','economy')]
from verify_signed_population_late_commercial_map import geom
from macro_water_species_candidates import air,wet,body_cells,canray
from rotation_geometry_candidates import env,body,verify_abi
from corrected_woodland_population_policy import MAP,STAGE,PACKSET,PLACEMENT,CAT,MOD
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
DESC='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
WET72='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
def need(c,m):
 if not c:raise ValueError(m)
def h(b):return sha256(b).hexdigest()
def sh(p):
 d=sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):d.update(b)
 return d.hexdigest()
def cj(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def exact(p,pin):
 b=p.read_bytes();need(h(b)==pin,'wrong exact source '+p.name);return json.loads(b)
# Explicit local ecology review, no automated role-driven species relocation.
# Each tuple is canonical family, local required physical cues, explanatory reason.
def C(f,req,why):return (f,tuple(req.split()) if req else (),why)
A={
'frostpine-hollow':[C('F028','snow rock','Existing canonical cold Frostpine low hunt.')],
'east-hollow-calcite':[C('F011','calcite snow','Existing canonical East Hollow calcite bench.')],
'frostpine-echo-ledge':[C('F010','snow rock','Original Echo Ledge; native airborne movement must be held.')],
'frostwillow-run-geodude':[C('F006','rock canopy','Low rock/root forage beneath actual spruce, instead of canonical L5 Geodude.')],
'frostwillow-run-igglybuff':[C('F002','snow canopy','Sheltered soft snow meadow under spruce.')],
'frostwillow-run-pidgey':[C('F004','rock canopy open','Original lower spruce fringe, flying contained review.'),C('F006','rock canopy','Ground forage fallback on same shelterwood fringe; not simultaneous.')],
'frostwillow-run-rattata':[C('F029','snow canopy','Canonical L2 shelterwood roots; actual spruce shelter.')],
'moraine-snowmelt-fan-swinub':[C('F027','rock snow open','Canonical L3 Stillwing–Moraine tuff shoulder, flight hold; do not mislabel Moraine as Shelterwood Swinub.')],
'moraine-snowmelt-fan-paras':[C('F007','rock canopy','Moraine Hushstone-like sheltered rocky root edge; Abra escape/flight still held.'),C('F027','rock canopy open','Moraine shoulder alternate only after flight clearance.')],
'moraine-snowmelt-fan-starly':[C('F027','rock snow open','Canonical L3 exposed Moraine shoulder, flight hold.')],
'hangingwater-dry-receiver':[C('F013','rock snow shelter','Original Kettlecut lee perch, native flight still held.')],
'hangingwater-rimewood-abra':[C('F031','rock canopy','Canonical L5 shadowed conifer margin; no misplaced Moraine Abra.')],
'hangingwater-rimewood-togepi':[C('F087','canopy downed','Canonical L4 Paras needs actual decomposing/downed spruce trunk, not mere upright forest.'),C('F031','canopy snow','Ground shadowed conifer margin fallback; L5, not another L4 Togepi.')],
'hangingwater-rimewood-snom':[C('F031','canopy rock','Canonical Hangingwater conifer margin; Snom belongs to Iceglass Snowcap Terrace.'),C('F087','canopy downed','Only if actual downed spruce niche present; no invented rot.')],
'hangingwater-rimewood-rufflet':[C('F001','rock open','Canonical L5 exposed moraine rubble at open rocky forest fringe; Rufflet belongs to later Iceglass crag.')],
'split-ice-wash':[C('F008','ice rock','Canonical frozen Split-Ice Wash; retained exact existing bed.')],
'iceglass-bergmite-2':[C('F023','ice snow rock','Snowcap-like Iceglass frosted stone terrace, L5 Mage rotation.'),C('F008','ice rock','Canonical L6 Bergmite alternate on same frozen wash.'),C('F019','rock open','Iceglass windward crag candidate; actual flight still held, not ground.')],
'whiteout-frozen-seep':[C('F030','ice snow','Canonical Vanillite seep, non-walking hover hold.'),C('F024','calcite snow','Canonical Snowout calcite lee fallback on actual calcite/snow seep fringe.')],
'needlewind-tarns-sneasel':[C('F022','ice rock snow','Canonical L10 Whiteout exposed broken-ice terrain, high gate even though earlier approach.')],
'needlewind-tarns-zorua':[C('F024','calcite snow','Will not claim calcite lee without actual calcite; no relocated L5 Zorua.')],
'needlewind-sneasel-2':[C('F022','calcite snow rock','Whiteout broken calcite/snow shelter alternate high hunt.')],
'whiteout-snorunt-2':[C('F024','calcite snow','Canonical L8 Whiteout Calcite Lee.')],
'calcite-breach-snorunt':[C('F024','calcite snow','High calcite-snow junction, canonical L8.')],
'calcite-breach-ralts':[C('F022','ice rock snow','Whiteout high exposed broken ice, canonical L10 Sneasel if actual ice shelter exists.'),C('F024','calcite snow','Actual Whiteout calcite fringe, not relocated L7 Iceglass Ralts.')],
}
Z={
'rushwater-flats':[C('F059','clay water rock','Original Rushwater Flats perch; native flight/pursuit hold.')],
'leegrass-moss-seam':[C('F038','moss canopy growth','Canonical L2 drained verdant meadow at Rushwater approach, independent green floor and undergrowth.'),C('F004','moss canopy open','Original Leegrass opening; conditional flying only.'),C('F050','moss canopy growth','Stormlee approach sheltered grass proxy, actual short grass/fern rather than claimed tall-grass block.')],
'reedwind-meadows-geodude':[C('F035','moss flowers','Canonical L1 flowered lee grass; hold absent actual flowers.'),C('F002','moss canopy','Actual soft dry lee meadow fallback; do not falsely call it flowered.')],
'reedwind-meadows-igglybuff':[C('F002','moss canopy','Original soft protected meadow.')],
'reedwind-meadows-pidgey':[C('F004','moss canopy open','Rushwater fringe Pidgey flight hold.'),C('F038','moss canopy open','Dry meadow at Rushwater approach L2 ground fallback.')],
'reedwind-meadows-rattata':[C('F038','moss canopy open','Canonical L2 verdant drained meadow at edge of Rushwater.')],
'reedlock-fen-floodgate':[C('F062','moss clay canopy','Retain original dry bramble-rich Reedlock Fen, actual root/moist floor.')],
'gale-reed-commons-budew':[C('F036','moss clay open','Canonical L4 drained sunny fen edge on actual green clay shoulder; not L1 Budew.')],
'gale-reed-commons-oddish':[C('F049','moss canopy growth','Canonical L4 moist shaded grass with spruce understory.') ,C('F044','moss canopy clay','Rooted clay bank alternate L4 Joltik.')],
'gale-reed-commons-mareep':[C('F055','moss canopy growth','L5 leaf-litter proxy: actual shaded fern/moss understory, not literal leaf-litter block.'),C('F044','moss canopy','Dry root-bank alternate instead of L7 Mareep.')],
'gale-reed-commons-riolu':[C('F033','rock open','Canonical L4 mineral shoulder in Reedglass approach; actual tuff stone ledge.')],
'fulgar-training-terrace':[C('F046','rock open','Original canonical L5 firm stony training flats.')],
'fulgar-riolu-2':[C('F046','rock open','L5 Fulgar rocky training flats at late approach; no L7 Thunderhead Riolu here.')],
'fulgar-leeward-basin-riolu':[C('F061','moss canopy','Canonical L6 shallow rooted firm bank, actual moss and spruce roots.')],
'fulgar-leeward-basin-croagunk':[C('F087','moss downed','Canonical L6 decaying wetland wood, hold without actual downed wood.'),C('F061','moss canopy growth','L6 Turtwig rooted meadow fallback; no L7 Thunderhead Croagunk at Fulgar.')],
'fulgar-leeward-basin-shinx':[C('F061','moss canopy growth','L6 rooted green bank; no L7 Thunderhead Shinx.')],
'fulgar-leeward-basin-mareep':[C('F087','moss downed','Canonical L6 Paras decaying wood; actual log orientation required.'),C('F061','moss canopy','Ground rooted bank alternate; no L7 grazing Mareep this early.')],
'galespine-high-pasture-shinx':[C('F056','moss rock','Canonical L7 dry grass beside basalt, moss/grass and real basalt.')],
'galespine-high-pasture-scyther':[C('F001','rock open','Canonical L8 Thunderhead basalt shoulder grounded alternative; real basalt.') ,C('F054','moss rock growth','Canonical L8 tall-grass fringe; native flight and actual grass required.')],
'galespine-high-pasture-croagunk':[C('F039','moss clay','Canonical L7 mud margin under terrain cover; actual clay/moss.')],
'galespine-croagunk-2':[C('F039','moss clay','Canonical L7 mud margin; alternate bed for Croagunk, not separate root.') ,C('F051','rock open','Firm Thunderhead ridge lookout L7 Riolu alternate.')],
'galespine-shinx-2':[C('F006','moss rock','Canonical L7 Gustbreak Moss Lee Rattata, actual moss/stone; removes duplicate Shinx.')],
'galespine-shinx-3':[C('F001','rock open','Canonical L8 Gustbreak Basalt Shoulder Geodude instead of another L7 Shinx.')],
'thunderhead-scree-rookidee':[C('F052','rock open','Canonical L9 Thunderhead scree perch, flight hold.'),C('F001','rock open','L8 basalt shoulder fallback only; do not pretend L9 ground exists.')],
}
M={
'splitweir-silt-verge':[C('F006','clay rock','Canonical L1 split weir silt verge.')],
'ember-scrape':[C('F078','ash rock','Canonical L2 Ember Scrape Numel.'),C('F081','ash rock open','Scoria Foothills L3 Outwash-style basalt shoulder; native large Rhyhorn body tested separately.')],
'emberthorn-wash-geodude':[C('F006','ash rock roots','Actual dry lower ash/root forage, not L8 Kilnward Geodude.'),C('F090','ash rock','Burrow/substrate would require actual soft ash; no native digging admitted.')],
'emberthorn-wash-igglybuff':[C('F002','moss canopy growth','Canonical sheltered oasis meadow requires actual meadow vegetation; ash/root alone is insufficient.'),C('F006','ash roots rock','Ground ash-root forage fallback, no synthetic oasis claim.')],
'emberthorn-wash-pidgey':[C('F004','ash roots open','Lower scrub verge Pidgey flight hold.'),C('F084','ash roots','L2 Torchic warm lower scrub fallback.')],
'emberthorn-wash-rattata':[C('F084','ash roots','Canonical L2 warm lower scrub Torchic.')],
'cinderline-west-ash-fan-numel':[C('F083','ash rock','Canonical L3 Splitbasalt Run Sandshrew, actual blackstone and basalt.')],
'cinderline-west-ash-fan-ekans':[C('F070','ash rock','Scoria open ash shelf transition to Cinderline; exact warm rocky crevice terrain, L3 only.')],
'cinderline-west-ash-fan-charmander':[C('F083','ash rock','L3 Cinderline quarry blackstone shoulder; no L4 Redwash Charmander.')],
'cinderline-west-ash-fan-torchic':[C('F083','ash rock','L3 quarry splitbasalt run, grounded Guardian candidate; retain no misplaced earlier Torchic.')],
'quarry-warm-lee':[C('F065','ash rock','Original canonical L4 sheltered warm stone ledge.')],
'warmlee-charmander-2':[C('F065','ash rock','Canonical L4 warm quarry ledge.'),C('F071','ash rock open','L4 warm dry basin Fuecoco alternate on same physical bed.')],
'warmlee-ekans-2':[C('F071','ash rock open','Canonical L4 warm dry basin Fuecoco instead of L3 Scoria Ekans.')],
'warmlee-numel-2':[C('F071','ash rock open','L4 warm quarry basin ground candidate; no L2 Numel far in Redwash.')],
'warmlee-charmander-3':[C('F065','ash rock','L4 sheltered warm stone ledge.')],
'blackglass-cinderwood-ekans':[C('F063','ash rock','Canonical L6 broken volcanic ledge Axew, actual rock rise.')],
'blackglass-cinderwood-cyndaquil':[C('F067','ash rock','Canonical L5 Haul Basin ash lee Cyndaquil.')],
'blackglass-cinderwood-nacli':[C('F073','ash rock open','Canonical L5 open warm terrace Growlithe; Nacli belongs to late salt mineral seep.')],
'blackglass-cinderwood-growlithe':[C('F080','ash rock open','Canonical L6 wide connected ash meadow; large Ponyta body and open floor checked, no simultaneous Growlithe.'),C('F073','ash rock open','L5 Growlithe alternate.')],
'embercrust-ravines-gible':[C('F072','ash rock','Canonical L8 dry eroded gully Gible.'),C('F085','ash rock','L8 Trapinch stable ash depression alternative.')],
'embercrust-ravines-houndour':[C('F075','ash rock','Canonical L7 Kilnward rim lee Houndour.'),C('F086','ash canopy','L7 Embercrust dry shelter Vulpix alternative.')],
'embercrust-ravines-larvitar':[C('F001','ash rock','Canonical L8 Kilnward blackstone talus Geodude only with actual basalt/blackstone.'),C('F076','ash rock','L7 Larvitar exposed mineral scree alternate.')],
'kilnward-rise':[C('F064','ash rock','Canonical L9 rocky rise high Kilnward.')],
'ashen-crown-shoulders-rhyhorn':[C('F064','ash rock','Final Kilnward-to-Ashen approach rocky rise, L9 Bagon not L3 Rhyhorn; no L10 cave claim without cave.')],
}
MAPS={'Articuno':A,'Zapdos':Z,'Moltres':M}
# Dry full-solid allowlist based on actual native block names, never any unknown shape.
DRY_FULL={'stone','andesite','tuff','calcite','packed_ice','blue_ice','moss_block','grass_block','clay','basalt','smooth_basalt','blackstone','deepslate','dirt','podzol','snow_block','terracotta','yellow_terracotta','tuff_bricks','polished_tuff','polished_andesite','stone_bricks','cobblestone','cobbled_deepslate','spruce_planks','dark_oak_planks','obsidian','sand','red_sand','coarse_dirt','gravel','spruce_log','stripped_spruce_log'}
def solid(v):return v['Name'].removeprefix('minecraft:') in DRY_FULL and 'waterlogged' not in v.get('Properties',{})
def ray_cells(a,b):
 n=max(1,math.ceil(math.dist(a,b)*40));out=[]
 for i in range(1,n):
  p=tuple(math.floor(x+(y-x)*i/n) for x,y in zip(a,b))
  if not out or p!=out[-1]:out.append(p)
 return out
def local_environment(cell,b):
 e=env(cell,b);c=Counter(e['counts']);x,y,z=b;down=[]
 for xx in range(x-8,x+9):
  for zz in range(z-8,z+9):
   for yy in range(y-2,y+4):
    s=cell((xx,yy,zz))
    if s['Name'] in ('minecraft:spruce_log','minecraft:stripped_spruce_log') and s.get('Properties',{}).get('axis') in ('x','z'):down.append([xx,yy,zz])
 roots=c['spruce_log']+c['stripped_spruce_log'];rock=sum(c[k] for k in ('stone','tuff','andesite','calcite','polished_tuff','tuff_bricks','basalt','blackstone','smooth_basalt','cobblestone','cobbled_deepslate','deepslate'))
 ash=sum(c[k] for k in ('basalt','blackstone','smooth_basalt','terracotta','yellow_terracotta','red_sand'))
 flowers=sum(c[k] for k in ('dandelion','poppy','blue_orchid','allium','azure_bluet','red_tulip','orange_tulip','white_tulip','pink_tulip','oxeye_daisy','cornflower','lily_of_the_valley','flowering_azalea','flowering_azalea_leaves'))
 flags=dict(rock=rock>=100,ash=ash>=100,calcite=c['calcite']>=20,snow=c['snow_block']>=20,ice=c['packed_ice']+c['blue_ice']>=10,moss=c['moss_block']>=20,clay=c['clay']>=20,canopy=c['spruce_leaves']>=25 and roots>=3,roots=roots>=3,growth=c['fern']+c['short_grass']+c['tall_grass']>=5,flowers=flowers>=3,open=e['actualRoofColumnsOver5x5']<=4,shelter=e['actualRoofColumnsOver5x5']>=4 or c['spruce_leaves']>=25,water=c['water']>0,downed=len(down)>=3)
 return {**e,'horizontalSpruceLogs':down,'flags':flags}
def fit(cell,bed,observer,dimensions):
 x,y,z=bed;ox,oy,oz=observer;w=dimensions['conservativeWidth'];ht=dimensions['conservativeHeight'];center=(x+.5,y,z+.5)
 bc=body_cells(*center,w,ht);margin=body_cells(*center,w+.5,ht+.125)
 supports=sorted({(u,y-1,v) for u,_,v in margin});eye=(ox+.5,oy+1.62,oz+.5);target=(center[0],y+ht*.6,center[2]);ray=ray_cells(eye,target);obs=[(ox,oy-1,oz),(ox,oy,oz),(ox,oy+1,oz)]
 body_ok=all(air(cell(p)) for p in bc);floor_ok=all(solid(cell(p)) for p in supports);margin_ok=all(air(cell(p)) for p in margin)
 observer_ok=solid(cell(obs[0])) and all(air(cell(v)) for v in obs[1:])
 ray_ok=all(air(cell(p)) or wet(cell(p)) for p in ray);distance=math.dist(eye,target)
 raw={p:cell(p) for p in set(margin+supports+ray+obs)}
 return dict(bodyCells=len(bc),conservativeMarginCells=len(margin),supportCells=len(supports),rayCells=len(ray),actualBodyAir=body_ok,actualFullSupport=floor_ok,actualMarginAir=margin_ok,actualDryObserver=observer_ok,actualSampledRayClear=ray_ok,eyeDistance=round(distance,3),withinTwelveBlockChallengeRange=distance<=12,fit=body_ok and floor_ok and margin_ok and observer_ok and ray_ok and distance<=12,rawWitnessSha=h(cj([[list(p),s] for p,s in sorted(raw.items())]))),raw
def metadata(jar,paths,reg,place):
 f=reg['id'];name=re.sub('[^a-z0-9]','',reg['species'].lower());raw=jar.read(paths[name]);meta=json.loads(raw);d=body(meta);m=meta['behaviour']['moving'];walk=m.get('walk',{});fly=m.get('fly',{}).get('canFly',False);ground=walk.get('canWalk',True) and not walk.get('avoidsLand',False)
 return dict(family=f,species='cobblemon:'+name,role=reg['class'],canonical=place,level=int(place['level']),milestoneFloor=0 if int(place['level'])<=3 else 3 if int(place['level'])<=6 else 6,canonicalApproval=reg['approval'],nativeSpeciesSha=h(raw),declaredBody=d,declaredGround=ground,declaredFlight=fly,declaredMoving=m)
def read_raw(cell,rows):return all(cell(tuple(p))==s for p,s in rows)
def later_review(cell,book,places,jar,paths):
 result=[];pins={}
 def proof(name):
  raw=(E/name).read_bytes();pins[name]=h(raw);return json.loads(raw)
 def canon(r):
  p=r['canonical'];need(places[p['realm'],r['family']]==p,'canonical later habitat placement changed');return p
 def record(r,source,seat,mode,geometry,raw_ok,ray_ok,reason,extra=None):
  p=canon(r);m=metadata(jar,paths,book[r['family']],p);need(r.get('nativeSpeciesSha256',m['nativeSpeciesSha'])==m['nativeSpeciesSha'],'changed later native species metadata '+r['family'])
  ok=raw_ok and ray_ok
  result.append(dict(**m,source=source,sourceGeometry=geometry,physicalSeat=seat,mode=mode,actualDescendantRawRetained=raw_ok,actualDescendantSampledRay=ray_ok,reviewDisposition=('CONDITIONAL_NEW_GROUND_HABITAT_OFF' if mode=='ground' and m['declaredGround'] and not m['declaredFlight'] else 'CONDITIONAL_SHORE_GROUND_REVIEW_OFF' if mode=='shore' and m['declaredGround'] and not m['declaredFlight'] and ((extra or {}).get('actualSeparateDryLandingRetained') is True or source=='Dec22-Macro-Five-Water-Species-Static-OFF.json') else 'CONDITIONAL_WATER_SHORE_ROTATION_OFF' if mode in ('shore','water') else 'HELD_HOVER_VOLUME_OFF') if ok else 'HELD_CHANGED_NATIVE_ENVELOPE_OFF',nativeActivation=False,oneSeatOneEntity=True,reason=reason,**(extra or {})))
 name='Dec22-Latest-Garden-Cave-Static-OFF.json';p=proof(name)
 for r in p['rows']:
  bed=r['actualBedFeet'];obs=r['actualObserverFeet'];d=body(json.loads(jar.read(paths[re.sub('[^a-z0-9]','',book[r['family']]['species'].lower())])));goal=(bed[0]+.5,bed[1]+d['conservativeHeight']*.6,bed[2]+.5);eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5)
  raw_ok=read_raw(cell,r['actualSupportRaw']) and all(air(cell(tuple(a))) for a in r['actualBodyAir']) and cell((obs[0],obs[1]-1,obs[2]))==r['actualObserverSupportRaw']
  mode='ground' if r['groundModelAllowed'] else 'hover'
  record(r,name,'garden-cave/'+r['family'],mode,p['geometry'],raw_ok,canray(cell,eye,goal),'Retained independent district garden/cave proof, not one of Woodland72.',dict(bed=bed,observer=obs,priorDryReciprocalSteps=r.get('actualReciprocalDrySteps')))
 name='Dec22-Macro-Five-Water-Species-Static-OFF.json';p=proof(name)
 for r in p['rows']:
  b=r['bodyEnvelope'];feet=b['feetCenter'];obs=b['observerFeet'];eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);goal=(feet[0],feet[1]+b['height']*.6,feet[2]);raw_ok=read_raw(cell,b['conservativeEnvelopeCells']) and read_raw(cell,b['nativeExactBodyCells'])
  record(r,name,r['rotationSeat'],'shore' if b['mode']=='shore' else 'water',p['geometry'],raw_ok,canray(cell,eye,goal),'Actual mutually-exclusive pool/shore rotation, not additional simultaneous population.',dict(bed=feet,observer=obs))
 name='Dec22-Late-Cold-Shore-Habitats-Native-OFF.json';p=proof(name)
 for n,s in p['sites'].items():
  for r in s['actualWetHabitat']['speciesStaticRows']:
   b=r['actualWaterBodyFeetModel'];obs=r['actualDryObserverFeet'];d=r['declaredBody'];eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);goal=(b[0]+.5,b[1]+d['conservativeHeight']*.6,b[2]+.5);raw_ok=read_raw(cell,r['actualWaterBodySourceEnvelope'])
   dry_landing=r.get('dryLanding');extra=dict(bed=b,observer=obs)
   if dry_landing:
    db=dry_landing['actualDryBedFeet'];de=dry_landing['actualEntryFeet'];dry_ok=read_raw(cell,dry_landing['actualSolidSupportRaw']) and all(air(cell(tuple(x))) for x in dry_landing['actualDryBodyAir']) and canray(cell,(de[0]+.5,de[1]+1.62,de[2]+.5),(db[0]+.5,db[1]+d['conservativeHeight']*.6,db[2]+.5))
    extra.update(actualSeparateDryLandingRetained=dry_ok,dryLandingBed=db,dryLandingEntry=de)
   record(r,name,'cold-shore/'+n,'shore' if dry_landing else 'water',p['archive'],raw_ok,canray(cell,eye,goal),'Actual coldshore one seat; water/shore movement, capture and independent native admission still held.',extra)
 name='Dec22-Redwash-Dwebble-Static-OFF.json';r=proof(name);b=r['feetCenter'];obs=r['observerFeet'];goal=(b[0],b[1]+r['actualConservativeBodyHeight']*.6,b[2]);raw_ok=read_raw(cell,r['exactBodyAndSupport']) and read_raw(cell,r['roofRaw'])
 record(r,name,'redwash-dwebble-apron','ground',r['geometry'],raw_ok,canray(cell,(obs[0]+.5,obs[1]+1.62,obs[2]+.5),goal),'Retained actual dry cave-apron identity (not watered quarry).',dict(bed=b,observer=obs))
 name='Dec22-Iceglass-Lamp-House-Native-OFF.json';p=proof(name);r=p['site']['actualF014StaticNiche'];canon_lamp=places['Articuno','F014'];need(all(str(r[k]).casefold()==str(canon_lamp[k]).casefold() for k in ('district','family','level','niche','temperament')),'changed actual lamp canonical placement');r=dict(r,canonical=canon_lamp);b=r['actualBedFeet'];obs=r['actualExits'][0]['feet'];d=body(json.loads(jar.read(paths['litwick'])));goal=(b[0]+.5,b[1]+d['conservativeHeight']*.6,b[2]+.5)
 # Roof was deliberately reshaped later. Retain body/support, and inspect a current overhead contact independently.
 raw_ok=read_raw(cell,r['actualSupport']) and all(air(cell(tuple(v))) for v in r['actualThreeBlockAirEnvelope']);overhead=[cell((b[0],yy,b[2])) for yy in range(b[1]+4,b[1]+15)];roof=any(not air(x) for x in overhead)
 record(r,name,'iceglass-lamp-house','ground',p['archive'],raw_ok and roof,canray(cell,(obs[0]+.5,obs[1]+1.62,obs[2]+.5),goal),'Current roof may be reshaped; actual old body/support and current enclosure independently checked.',dict(bed=b,observer=obs,currentOverheadNonAir=roof))
 return result,pins
BANDS={'early':(1,3),'mid':(4,6),'late':(7,10)}
BUDGET={'early':6,'mid':6,'late':5}
def balanced_review(rows):
 # Equal concurrent review capacity, never a rate or active spawn grant. Choose
 # only already proven physical alternatives; favor distinct level/root/role.
 result=[];reserve=[]
 for realm in MAPS:
  selected=set();roles=set();roots=set()
  for band,(lo,hi) in BANDS.items():
   band_roles=set();band_levels=set()
   for _ in range(BUDGET[band]):
    viable=[]
    for row in rows:
     if row['realm']!=realm or row['site'] in selected:continue
     for c in row['proposedAlternates']:
      if c['disposition']!='GROUND_STATIC_REVIEW_OFF' or not lo<=c['level']<=hi:continue
      original=c['family']==row['originalPolicyFamily'] and c['level']==row['originalPolicyLevel'] and row['originalPolicyDisposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE'
      score=8*(c['level'] not in band_levels)+7*(c['role'] not in roles)+6*(c['family'] not in roots)+3*(c['role'] not in band_roles)+2*original
      viable.append((-score,row['priorWoodlandRouteHomeSteps'],row['site'],c['family'],row,c))
    need(viable,'cannot honestly fill equal reviewed grounded capacity '+realm+'/'+band)
    _,_,_,_,row,c=min(viable,key=lambda x:x[:4]);selected.add(row['site']);roles.add(c['role']);roots.add(c['family']);band_roles.add(c['role']);band_levels.add(c['level'])
    result.append(dict(realm=realm,band=band,site=row['site'],slot=row['slot'],family=c['family'],role=c['role'],level=c['level'],milestoneFloor=c['milestoneFloor'],canonicalDistrict=c['canonical']['district'],reviewedRouteHomeSteps=row['priorWoodlandRouteHomeSteps'],reviewedRawWitness=c['descendantGeometry']['rawWitnessSha'],nativeActivation=False,requiresIndependentNewRateAndAdmission=True))
  for row in rows:
   if row['realm']==realm and row['site'] not in selected and any(c['disposition']=='GROUND_STATIC_REVIEW_OFF' for c in row['proposedAlternates']):
    reserve.append(dict(realm=realm,site=row['site'],slot=row['slot'],groundAlternates=[dict(family=c['family'],role=c['role'],level=c['level'],milestoneFloor=c['milestoneFloor']) for c in row['proposedAlternates'] if c['disposition']=='GROUND_STATIC_REVIEW_OFF'],nativeActivation=False,rotateOnlyWithEquivalentBandCapacityReleased=True))
 return dict(capacityPerRealm=BUDGET,totalReviewedBudgetPerRealm=sum(BUDGET.values()),selectedSites=result,reserveSites=reserve,allSelectionsActualGroundStatic=True,noSimultaneousExtras=True,budgetIsReviewOnly=True)
def future_balanced_review(rows,later):
 # Same 6/6/5 seat budget across realms. Separate later habitat rows may
 # replace (never add to) the Woodland dry review allocation only after
 # independent map/runtime mode review. Shared pool ID is the exclusivity key.
 candidates=[]
 for r in rows:
  for c in r['proposedAlternates']:
   if c['disposition']=='GROUND_STATIC_REVIEW_OFF':
    candidates.append(dict(realm=r['realm'],physicalSeat=r['slot'],site=r['site'],family=c['family'],role=c['role'],level=c['level'],milestoneFloor=c['milestoneFloor'],canonicalDistrict=c['canonical']['district'],kind='WOODLAND_GROUND_REVIEW_OFF',rawWitnessSha=c['descendantGeometry']['rawWitnessSha'],baselineHomeSteps=r['priorWoodlandRouteHomeSteps']))
 for c in later:
  if c['reviewDisposition'] in ('CONDITIONAL_NEW_GROUND_HABITAT_OFF','CONDITIONAL_SHORE_GROUND_REVIEW_OFF'):
   candidates.append(dict(realm=c['canonical']['realm'],physicalSeat=c['physicalSeat'],site=c['physicalSeat'],family=c['family'],role=c['role'],level=c['level'],milestoneFloor=c['milestoneFloor'],canonicalDistrict=c['canonical']['district'],kind=c['reviewDisposition'],source=c['source'],baselineHomeSteps=None))
 selected=[]
 for realm in MAPS:
  used=set();roles=set();roots=set()
  for band,(lo,hi) in BANDS.items():
   band_roles=set();band_levels=set()
   for _ in range(BUDGET[band]):
    usable=[c for c in candidates if c['realm']==realm and c['physicalSeat'] not in used and lo<=c['level']<=hi]
    need(usable,'missing honest future conditional balanced capacity '+realm+'/'+band)
    def order(c):
     score=12*(c['level'] not in band_levels)+10*(c['role'] not in roles)+6*(c['family'] not in roots)+3*(c['role'] not in band_roles)+2*(c['kind']=='WOODLAND_GROUND_REVIEW_OFF')
     return (-score,c['baselineHomeSteps'] if c['baselineHomeSteps'] is not None else 2**31,c['physicalSeat'],c['family'])
    c=min(usable,key=order);used.add(c['physicalSeat']);roles.add(c['role']);roots.add(c['family']);band_roles.add(c['role']);band_levels.add(c['level'])
    selected.append(dict(c,band=band,nativeActivation=False,requiresIndependentNativeAdmission=True))
 return dict(totalReviewCapacityPerRealm=sum(BUDGET.values()),capacityByBand=BUDGET,selectedSeats=selected,rolesByRealm={r:sorted({x['role'] for x in selected if x['realm']==r}) for r in MAPS},levelsByRealm={r:sorted({x['level'] for x in selected if x['realm']==r}) for r in MAPS},oneSeatOneEntity=True,replacesNotAddsToWoodlandBudget=True,notRuntimeApproval=True)
def coverage_matrix(rows,later,balance,places,book):
 matrix={}
 for realm in MAPS:
  levels={}
  chosen=[r for r in balance['selectedSites'] if r['realm']==realm]
  for lv in range(1,11):
   canon=[dict(family=f,role=book[f]['class'],species=book[f]['species'],district=p['district'],niche=p['niche']) for (rr,f),p in places.items() if rr==realm and int(p['level'])==lv]
   static=[dict(site=r['site'],family=c['family'],role=c['role']) for r in rows if r['realm']==realm for c in r['proposedAlternates'] if c['level']==lv and c['disposition']=='GROUND_STATIC_REVIEW_OFF']
   flight=[dict(site=r['site'],family=c['family'],role=c['role']) for r in rows if r['realm']==realm for c in r['proposedAlternates'] if c['level']==lv and c['disposition']=='GROUND_LANDING_FLIGHT_CONDITIONAL_OFF']
   extra=[dict(site=r['physicalSeat'],family=r['family'],role=r['role'],status=r['reviewDisposition']) for r in later if r['canonical']['realm']==realm and r['level']==lv]
   reviewed={v['family'] for v in static+flight+extra if not v.get('status','').startswith('HELD')}
   levels[str(lv)]=dict(canonicalRoots=canon,selectedGroundSites=[r['site'] for r in chosen if r['level']==lv],otherStaticGroundAlternatives=static,conditionalFlight=flight,conditionalLaterHabitats=extra,missingExactStaticOrConditionalRoots=[r for r in canon if r['family'] not in reviewed],hasGroundStaticReview=bool(static),runtimeActive=0)
  matrix[realm]=levels
 return matrix
def counts(rows,key):return {realm:dict(sorted(Counter(str(r[key]) for r in rows if r['canonical']['realm']==realm).items())) for realm in MAPS}
def build(woodland,desc,placement,catalog,mod):
 need(sh(woodland)==MAP and sh(desc)==DESC and sh(placement)==PLACEMENT and sh(catalog)==CAT and sh(mod)==MOD,'wrong exact native scope/assets')
 old=exact(E/'Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json',POLICY)
 wetproof=exact(E/'Renewable-Seventy-Two-Wet-Geometry-Compatibility-OFF.json',WET72)
 route={r['site']:r for r in wetproof['rows']};book={r['id']:r for r in json.loads(catalog.read_text())['registry']};places={(r['realm'],r['family']):r for r in csv.DictReader(placement.open(),delimiter='\t')}
 need(len(book)==90 and len(old['rows'])==72 and all(len(x)==24 for x in MAPS.values()),'exact canonical 90 and 72 physical seats')
 need({(r['realm'],r['site']) for r in old['rows']}=={(realm,s) for realm,d in MAPS.items() for s in d},'explicit allocation omitted or added old physical seat')
 abi=verify_abi(mod);rows=[];static=[];conditional=[]
 with ZipFile(woodland) as z,ZipFile(desc) as y,ZipFile(mod) as jar:
  w,wp,_=geom(z);d,dp,_=geom(y);paths={Path(n).stem:n for n in jar.namelist() if n.startswith('data/cobblemon/species/generation') and n.endswith('.json')};rhash={}
  for r in old['rows']:
   realm,site=r['realm'],r['site'];bed,obs=r['bed'],r['observer'];p=route[site];need(p['bed']==bed and p['observer']==obs and p['insertionEnvelopeComplete'] and p['compatible'],'changed prior dry role proof')
   x,_,zz=bed;chunks=[(a,b) for a in range((x-8)//16,(x+8)//16+1) for b in range((zz-8)//16,(zz+8)//16+1)];need(all(wp(a,b) and dp(a,b) for a,b in chunks),'missing actual insertion chunks')
   envw=local_environment(w,bed);envd=local_environment(d,bed);choices=[]
   region=f'region/r.{x//512}.{zz//512}.mca'
   if region not in rhash:rhash[region]=[h(z.read(region)),h(y.read(region))]
   for f,req,reason in MAPS[realm][site]:
    canon=places[realm,f];m=metadata(jar,paths,book[f],canon);need(realm in book[f]['realms'],'canonical root realm mismatch')
    before,braw=fit(w,bed,obs,m['declaredBody']);after,araw=fit(d,bed,obs,m['declaredBody']);checks={k:envw['flags'][k] and envd['flags'][k] for k in req};ret=braw==araw
    # A soft body check does not prove stock flight/swimming/digging or level admission.
    if f=='F090':checks['independentActualSoftBurrow']=False
    geom_ok=before['fit'] and after['fit'] and ret and all(checks.values())
    status='GROUND_STATIC_REVIEW_OFF' if geom_ok and m['declaredGround'] and not m['declaredFlight'] else 'GROUND_LANDING_FLIGHT_CONDITIONAL_OFF' if geom_ok and m['declaredGround'] and m['declaredFlight'] else 'HELD_HOVER_OR_WATER_MODE_OFF' if geom_ok else 'HELD_BODY_RAY_OR_DISTINCT_ECOLOGY_OFF'
    choices.append(dict(**m,disposition=status,reason=reason,requiredLocalCues=checks,woodlandGeometry=before,descendantGeometry=after,rawBodyMarginFloorObserverRayRetained=ret,roleRootRegistryExact=True,nativeActivation=False))
   preferred=next((c for c in choices if c['disposition']=='GROUND_STATIC_REVIEW_OFF'),None)
   if preferred is not None:static.append(preferred)
   else:conditional.extend(c for c in choices if c['disposition']=='GROUND_LANDING_FLIGHT_CONDITIONAL_OFF')
   rows.append(dict(site=site,slot=r['slot'],realm=realm,bed=bed,observer=obs,originalPolicyFamily=r['family'],originalPolicyLevel=r['level'],originalPolicyRole=r['role'],originalPolicyDisposition=r['disposition'],priorWoodlandRouteHomeSteps=p['homeToBed'],priorWoodlandRouteObserverSteps=p['homeToObserver'],region=region,woodlandRegionSha=rhash[region][0],descendantRegionSha=rhash[region][1],priorProtectedWitness=r['cellWitness'],reviewedInsertionChunkCount=len(chunks),woodlandLocalEnvironment=envw,descendantLocalEnvironment=envd,preferredGroundFamily=preferred['family'] if preferred else None,proposedAlternates=choices,onePhysicalBedOneEntity=True,rateAuthority=None,nativeActivation=False))
  later,pins=later_review(d,book,places,jar,paths)
 all_coverage=json.loads((E/'Dec22-Static-Root-Coverage-V2-OFF.json').read_text())
 # Dedup exact habitat records by canonical realm/root; seats are not independent extra concurrent population.
 later_ok=[r for r in later if r['reviewDisposition'] in ('CONDITIONAL_NEW_GROUND_HABITAT_OFF','CONDITIONAL_WATER_SHORE_ROTATION_OFF','CONDITIONAL_SHORE_GROUND_REVIEW_OFF')]
 balance=balanced_review(rows);future=future_balanced_review(rows,later);matrix=coverage_matrix(rows,later,balance,places,book)
 old_static=[dict(canonical=r['canonicalPlacement'],role=r['role'],family=r['family'],level=r['level']) for r in old['rows'] if r['disposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE']
 def table(a):return {realm:dict(preferredGroundBeds=sum(r['canonical']['realm']==realm for r in a),roles=counts(a,'role')[realm],levels=counts(a,'level')[realm],distinctRoots=len({r['family'] for r in a if r['canonical']['realm']==realm})) for realm in MAPS}
 return dict(schema='origins/corrected-ecology-balance-review/1',woodlandArchive=MAP,descendantArchive=DESC,signedPopulationPolicySha=POLICY,signedPopulationPolicyChanged=False,stage33AuthorityRepinned=False,nativeActivation=False,nativeActiveBeds=0,newRuntimeEntitiesAuthorized=0,ratesApproved=False,exactPlacementSha=PLACEMENT,exactRegistrySha=CAT,exactReleasedCobblemonSha=MOD,stockNativeScaleABI=abi,prior82RootCoverage=dict(sha=sh(E/'Dec22-Static-Root-Coverage-V2-OFF.json'),count=all_coverage['distinctRootsWithPhysicalOrStaticProposal'],notRuntime=True,held=all_coverage['heldRootScopes']),physicalBedCount=72,physicalBedCountByRealm={k:24 for k in MAPS},oldStaticGroundPolicy=table(old_static),revisedPreferredGroundReview=table(static),conditionalFlightOnlySeatCount=len({r['site'] for r in rows if r['preferredGroundFamily'] is None and any(c['disposition']=='GROUND_LANDING_FLIGHT_CONDITIONAL_OFF' for c in r['proposedAlternates'])}),laterHabitatSources=pins,laterHabitatReview=later,laterReviewedDistinctRealmRoots=len({(r['canonical']['realm'],r['family']) for r in later_ok}),laterReviewedDistinctPhysicalSeats=len({r['physicalSeat'] for r in later_ok}),all90NativePlayable=False,balancedReviewCapacity=balance,futureConditionalBalancedReview=future,canonicalLevelCoverageMatrix=matrix,explicitRemainingBlockers={'Articuno':['No independent dry Woodland Warrior; Poliwag L2/Oshawott L3 dry shore retention conditional; Buizel L5 pool rotation conditional.','L4 Paras needs actual decomposing/downed spruce, not upright roots; Squirtle/Piplup shore modes conditional.','L7 Litwick actual sheltered lamp bed conditional new ground; Ralts requires actual moss/snow transition, Rufflet flying held.','Moraine dry ground missing canonical root except water/shore Oshawott; Abra/Starly conditional flight.'],'Zapdos':['L2 Hunter Pidgey/Spearow are stock flyers and need actual movement/flight admission; Caterpie ground L4 has retained broadleaf habitat.','L3 Guardian Psyduck/Warrior Poliwag require canonical Reedlock Sedge Backswale wetland; new habitat work requested, not present in this exact descendant.','L9 Rookidee flight; L10 Beldum and Dreepy non-walking hover. Cannot replace with wrong level/family.','L6 Turtwig static on rooted green bank, Paras needs actual downed wetland wood.'],'Moltres':['L1 Happiny, L2 Cherubi actual later oasis garden conditional; no fabricated lush starter meadow.','L3 Sandshrew and alternate Rhyhorn actual ground candidates, L8 Geodude static; L10 Deino/Onix actual separate deep caves conditional.','L7 Nacli requires actual mineral seep, not generic calcite or ash.']},rows=rows)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for name in ('woodland','desc','placement','catalog','mod'):p.add_argument(name,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
