"""Offline missing-root ecological rotations on exact wet 72-site geometry; no runtime."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from hashlib import sha256
from math import floor,ceil,dist
import csv,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/p) for p in ('platform','continental','qa','wildlife','economy')]
from verify_signed_population_late_commercial_map import geom
FINAL='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
COVERAGE='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
PLACEMENT='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
LEGACY_BEDS='003c5edfb2b6863a0f1275b1d572bc71d7e55af83bd69c1c72f36c4ea6dd35e5'
# Canonical level is NOT the historical primary's level. Replace neither
# its stage33 scope nor the roster. These are possible later rotations
# at separate Native admission only after durable old absence.
MAP={
 'F033':('gale-reed-commons-riolu',('rock','dry'),'firm mineral shoulder in drained Reedglass/Fulgar progression; current tuff-brick rock footing'),
 'F036':('gale-reed-commons-budew',('moss','clay','dry'),'actual dry moss and clay fan edge with open sky; water is not required by this species'),
 'F038':('leegrass-moss-seam',('moss','canopy','dry'),'actual verdant Leegrass drained meadow in Rushwater approach'),
 'F042':('gale-reed-commons-mareep',('moss','canopy','growth','dry'),'open green fringe on Fulgar progression; vegetation is spruce/fern, not an asserted literal reed patch'),
 'F044':('gale-reed-commons-oddish',('root','clay','dry'),'actual dry spruce-root and clay bank in a seasonally dry basin; no aquatic spawning claim'),
 'F050':('leegrass-moss-seam',('moss','growth','canopy','dry'),'early Stormlee lee approach includes actual fern/short-grass and shelter; not a tall-grass block claim'),
 'F053':('gale-reed-commons-oddish',('canopy','moss','dry'),'actual sheltered lower conifer canopy and moss ground; ground landing only, flight separately held'),
 'F055':('gale-reed-commons-oddish',('canopy','growth','moss','dry'),'actual fern/moss understory under conifer roots, plausible dry litter-floor proxy but no literal leaf-litter block'),
 'F060':('gale-reed-commons-mareep',('canopy','growth','rock','dry'),'actual open raised grassy/stone fringe at Reedglass-to-Fulgar; ground landing only, wing boundary not proved'),
 'F061':('fulgar-leeward-basin-mareep',('moss','root','dry'),'actual firm moss bank sheltered by spruce roots and dry basin'),
 'F063':('blackglass-cinderwood-growlithe',('ash','rock','dry'),'actual broken volcanic rock rise on Blackglass progression'),
 'F069':('quarry-warm-lee',('ash','rock','cave','dry'),'native existing sheltered warm stone alcove; dry Redwash quarry cave-apron candidate'),
 'F071':('warmlee-charmander-2',('ash','rock','dry'),'actual dry warm quarry stone basin, not lava spawning'),
 'F080':('blackglass-cinderwood-growlithe',('ash','rock','dry'),'wide rooted dry volcanic meadow/ledge; larger body independently checked'),
 'F083':('cinderline-west-ash-fan-ekans',('ash','rock','dry'),'native Cinderline ash fan with actual blackstone basalt ledge'),
 'F085':('embercrust-ravines-gible',('ash','rock','dry'),'actual eroded ash gully depression in Kilnward progression'),
 'F086':('embercrust-ravines-houndour',('ash','rock','canopy','dry'),'actual Embercrust dry blackstone lee with sparse surviving cover'),
 'F090':('emberthorn-wash-rattata',('ash','root','dry'),'Moltres Scoria dry ash-root burrow proxy; rejected Zapdos recess remains rejected; no digging behavior admitted'),
}
WATER={'F003','F005','F009','F012','F016','F017','F020','F021','F025','F026','F045','F088'}
AIR={'F015','F032','F034','F040','F041','F043','F047','F058'}
HOLD={
 'F014':('old sheltered lamp niche','Need safe actual L7 Iceglass ruin/cavity with lamp-like ecological identity; open snow shelves do not fit.'),
 'F037':('low broadleaf canopy','Actual candidate grove contains spruce only; build a dry broadleaf/leafy understory before Caterpie rotation.'),
 'F057':('decomposing wetland logs','Actual spruce trunks do not prove decay/downed moist log niche; create rooted fallen logs on true marsh edge.'),
 'F066':('oasis fruit shrub fringe','Dry Emberthorn scrub lacks fruit-shrub/oasis ecology; author native oasis fringe vegetation.'),
 'F068':('late shaded fissure','Canonical L10 Ashen Crown deep shaded dry fissure; no current L10 bed or actual cave proof.'),
 'F074':('protected cool cistern garden','Existing ash meadow is not an irrigated protected garden; author sheltered dry garden outside safe sanctuary.'),
 'F079':('protected irrigation soil','Current Cinderline/Redwash dry quarry not actual irrigated soil; dedicated garden/shore context needed.'),
 'F082':('sandy dry drainage bank','Current ash/terracotta gully has no actual sand/red_sand substrate; author a dry sandy sediment bank rather than call ash sand.'),
 'F089':('large late rocky tunnel','Model height 4 blocks before actual variable modifiers; no reviewed L10 deep tunnel or body margin; author oversized dry tunnel/retreat.'),
}
def sha(p):
 with p.open('rb') as f:return sha256(f.read()).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def bytecode(jar,cls,method):
 out=subprocess.run(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-classpath',str(jar),'-p','-c',cls],capture_output=True,text=True,check=True).stdout
 a=out.index(method);b=out.find('\n  public ',a+10)
 return out[a:b if b>=0 else len(out)]
def verify_abi(jar):
 a=bytecode(jar,'com.cobblemon.mod.common.entity.pokemon.PokemonEntity','public net.minecraft.class_4048 method_18377(')
 need(all(s in a for s in ('getBaseScale','getEffectiveScale','fmul','getHitbox','method_18383','method_55693')),'changed entity native dimensions ABI')
 b=bytecode(jar,'com.cobblemon.mod.common.pokemon.Pokemon','public final float getEffectiveScale()')
 need(all(s in b for s in ('getBabyPokemonSizeMultiplier','getBabyPokemonLevelDuration','isAlpha','scaleModifier','fmul')),'changed effective scale ABI')
 # Native unmodified fresh constructor sets scale modifier 1. Actual
 # scale modifiers/attribute/aspects still require live body containment.
 c=subprocess.run(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-classpath',str(jar),'-p','-c','com.cobblemon.mod.common.pokemon.Pokemon'],capture_output=True,text=True,check=True).stdout
 need(re.search(r'fconst_1\s+\d+: putfield\s+#[0-9]+\s+// Field scaleModifier:F',c) is not None,'changed fresh default scale')
 return {'entityDimensionsMethodSha256':sha256(a.encode()).hexdigest(),'effectiveScaleMethodSha256':sha256(b.encode()).hexdigest(),'freshScaleModifierDefault':1.0,'model':'non-alpha standard adult unshrunk, scale modifier 1 and entity scale 1, conservative max(raw hitbox, raw*baseScale) for static fit only; real entity bbox mandatory, not upper bound'}
def env(cell,b):
 x,y,z=b;counts=Counter();missing=0
 for X in range(x-12,x+13):
  for Z in range(z-12,z+13):
   for Y in range(y-3,y+7):
    try:m=cell((X,Y,Z))['Name']
    except (ValueError,KeyError):missing+=1;continue
    if m!='minecraft:air':counts[m.removeprefix('minecraft:')]+=1
 cave=0
 for X in range(x-2,x+3):
  for Z in range(z-2,z+3):
   if any(cell((X,Y,Z))['Name'] not in ('minecraft:air','minecraft:fern','minecraft:short_grass') for Y in range(y+4,y+10)):cave+=1
 return dict(counts=dict(counts),outsideLoadedSampleCells=missing,actualRoofColumnsOver5x5=cave)
def ecocheck(v,requirements):
 c=Counter(v['counts']);rock=sum(c[k] for k in ('tuff','polished_tuff','andesite','basalt','smooth_basalt','blackstone','stone','tuff_bricks','calcite','cobblestone'))
 ash=sum(c[k] for k in ('terracotta','basalt','smooth_basalt','blackstone','yellow_terracotta'))
 return {key:({'rock':rock>=100,'ash':ash>=100,'moss':c['moss_block']>=30,'clay':c['clay']>=20,'canopy':c['spruce_leaves']>=25 and c['spruce_log']>=3,'root':c['spruce_log']>=3,'growth':c['fern']+c['short_grass']>=5,'dry':c['water']==0 and c['lava']==0,'cave':v['actualRoofColumnsOver5x5']>=4}[key]) for key in requirements}
def body(meta):
 hb=meta['hitbox'];scale=float(meta.get('baseScale',1));w,h=float(hb['width']),float(hb['height'])
 return {'rawWidth':w,'rawHeight':h,'baseScale':scale,'fixed':bool(hb.get('fixed',False)),'modelWidth':w*scale,'modelHeight':h*scale,'conservativeWidth':max(w,w*scale),'conservativeHeight':max(h,h*scale)}
def fit(cell,r,dimensions,legacy):
 b,o=r['bed'],r['observer'];rad=r.get('bedRadius',legacy[r['site']][0] if r['site'] in legacy else None);clear=r.get('bedClearance',legacy[r['site']][1] if r['site'] in legacy else None)
 need(rad is not None and clear is not None,'missing exact physical bed size')
 x,y,z=b;w=dimensions['conservativeWidth'];h=dimensions['conservativeHeight']
 bound=w+.5<=2*rad+1 and h+.125<=clear
 bodycells=[];support=[]
 if bound:
  for X in range(floor(x+.5-w/2),ceil(x+.5+w/2)):
   for Z in range(floor(z+.5-w/2),ceil(z+.5+w/2)):
    support.append((X,y-1,Z))
    for Y in range(y,ceil(y+h)):bodycells.append((X,Y,Z))
 free=bound and all(cell(p)['Name']=='minecraft:air' for p in bodycells) and all(cell(p)['Name'] not in ('minecraft:air','minecraft:water','minecraft:lava','minecraft:powder_snow') for p in support)
 eye=(o[0]+.5,o[1]+1.62,o[2]+.5);goal=(x+.5,y+h/2,z+.5);n=max(1,ceil(dist(eye,goal)*40));ray=[]
 for i in range(n+1):
  t=i/n;p=tuple(floor(a+(b0-a)*t) for a,b0 in zip(eye,goal))
  if not ray or p!=ray[-1]:ray.append(p)
 blockers=[(p,cell(p)['Name']) for p in ray if cell(p)['Name']!='minecraft:air']
 return {'radius':rad,'clearance':clear,'bodyEnvelopeWithMargin':bound,'actualBodyAirAndSupport':free,'bodyCells':len(bodycells),'supportCells':len(support),'bodyCenterRayCells':len(ray),'bodyCenterRayClear':not blockers,'rayBlockers':blockers,'fitStatic':bool(bound and free and not blockers)}
def audit(geometry,coverage,catalog,placement,jar,legacy_file):
 for p,h in ((geometry,FINAL),(coverage,COVERAGE),(catalog,CAT),(placement,PLACEMENT),(jar,MOD),(legacy_file,LEGACY_BEDS)):need(sha(p)==h,'wrong exact source '+p.name)
 abi=verify_abi(jar);sites=json.loads(coverage.read_text())['rows'];by={r['site']:r for r in sites};have={r['family'] for r in sites};reg=json.loads(catalog.read_text())['registry'];proposals=list(csv.DictReader(placement.open(),delimiter='\t'))
 legacy={k:(int(r),int(h)) for k,r,h in re.findall(r'Map.entry\("([^"]+)/bed-01",new Bed\((\d+),(\d+),',legacy_file.read_text())}
 need(len(have)==43 and len(sites)==72,'wrong reviewed physical roster');results=[];environment={}
 with ZipFile(jar) as j,ZipFile(geometry) as g:
  paths={p.split('/')[-1][:-5]:p for p in j.namelist() if p.startswith('data/cobblemon/species/') and p.endswith('.json')};cell,_,_=geom(g)
  for r in reg:
   family,sp=r['id'],r['species']
   if family in have:continue
   name=re.sub(r"[^a-z0-9]",'',sp.lower());raw=j.read(paths[name]);meta=json.loads(raw)
   declared=body(meta);moving=meta.get('behaviour',{}).get('moving',{});walk=moving.get('walk',{});fly=moving.get('fly',{}).get('canFly',False);avoid=walk.get('avoidsLand',False);canwalk=walk.get('canWalk',True) and not avoid
   choices=[v for v in proposals if v['family']==family];need(choices,'canonical placement absent')
   base={'family':family,'species':sp,'canonicalApproval':r['approval'],'speciesNativePath':paths[name],'speciesNativeSha256':sha256(raw).hexdigest(),'declaredBody':declared,'nativeDeclaredMoving':moving,'groundModelAllowed':canwalk,'flyCapableDeclared':fly,'canonicalPlacements':choices,'runtimeApproved':False,'nativeBehaviorApproved':False}
   if family in MAP:
    site,requirements,reason=MAP[family];s=by[site];p=next(v for v in choices if v['realm']==s['realm'])
    need(canwalk,'mapped ground-incompatible root');e=environment.setdefault(site,env(cell,s['bed']));hab=ecocheck(e,requirements);model=fit(cell,s,declared,legacy);lv=int(p['level'])
    ok=all(hab.values()) and model['fitStatic']
    status=('GROUND_LANDING_ONLY_FLIGHT_REVIEW_OFF' if fly else 'STATIC_GROUND_ROTATION_CANDIDATE_OFF') if ok else 'HELD_STATIC_BODY_RAY_OR_ECOLOGY'
    base.update(disposition=status,proposedSite=site,physicalSlotPrimaryFamily=s['family'],physicalSlotPrimaryLevel=s['level'],proposedAlternateLevel=lv,proposedRealm=s['realm'],nativeBed=s['bed'],nativeObserver=s['observer'],currentHomeEdges=s['homeToBed'],canonicalPlacement=p,requiredCharacterLevel=lv,requiredRegionalMilestoneLevel=0 if lv<=3 else 3 if lv<=6 else 6,actualEnvironment=e,ecologyChecks=hab,bodyAndRay=model,ecologicalReason=reason,holds=['actual standard-form entity bbox/scale at insertion','separate native movement, aggression and capture authority','durable old slot absence before rotation','individual level/realm/milestone proof']+(['native flight containment'] if fly else []),oneSlotOneEntity=True,stage33Repinned=False)
   else:
    if family in WATER:status='HELD_NATIVE_WATER_OR_SHORE_ECOLOGY';reason='Canonical wet/shore/fishing niche: reviewed 72 sites are dry physical beds. Five separate wet source cells are a fishing preview, not body-safe native water habitat or independent ground rotation.'
    elif family in AIR:status='HELD_NATIVE_AERIAL_OR_HOVER_CONTAINMENT';reason='Stock species cannot ordinarily walk or its niche depends on flight/hover; dry ground bed is not native flight volume, target/retreat or landing authority.'
    else:need(family in HOLD,'missing ecological disposition '+family);status='HELD_DISTINCT_ECOLOGICAL_HABITAT';reason=HOLD[family][1]
    base.update(disposition=status,ecologicalReason=reason,proposedSite=None,nextHabitat=HOLD[family][0] if family in HOLD else '; '.join(v['niche'] for v in choices),stage33Repinned=False)
   results.append(base)
 need(len(results)==47 and len({r['family'] for r in results})==47,'incomplete missing-root roster')
 status=dict(Counter(r['disposition'] for r in results));potential=43+sum(n for k,n in status.items() if k in ('STATIC_GROUND_ROTATION_CANDIDATE_OFF','GROUND_LANDING_ONLY_FLIGHT_REVIEW_OFF'))
 return {'schema':'origins/rotation-geometry-proposal/1','geometry':FINAL,'physicalSites':72,'primaryRoots':43,'missingRootsReviewed':47,'dispositions':status,'primaryPlusStaticRotationPotentialRoots':potential,'all90NativePlayable':False,'noSimultaneousExtraEntities':True,'nativeScaleABI':abi,'rows':results,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('geometry','coverage','catalog','placement','jar','legacy_file'):p.add_argument(k,type=Path)
 print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
