"""Separate exact Woodland OFF nursery install review after real GameTests.
Preserves stable vanilla-safe archive; no Cobblemon Anvil writes, no auto-repin,
no crop/resource credit or runtime activation.
"""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree
from hashlib import sha256
import json,re,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','economy','platform','continental','qa')]
from capture_ball_economy_review import Actual,REALMS,SURVEY,SURVEY_SHA,PASSABLE,APR,RAW,COBBLEMON
from capture_nursery_native_design import release,add
BASE='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
PALETTE='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
GROUND='ce3a76341728f36e51ba210b7c971fae1d8ccda7bd0b631513673617cd6a7e83'
GAME='e1f490b31ee11026be2d3922b28edd0e2bc83af49b458c90619edeaf1b4532fb'
TESTS={'originscapturenurserygametest.nativeapricornpaletteandattachment','originscapturenurserygametest.nativeapricornlootandregrowth','originscapturenurserygametest.nativeapricornsupportrupture'}
def h(x):return sha256(x).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def review(archive,jar,receipt,xml):
 e=W/'qa/evidence';p=(e/'Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json').read_bytes();g=(e/'Dec22-Capture-Nursery-Groundworks-OFF.json').read_bytes();sur=SURVEY.read_bytes();r=json.loads(receipt)
 source=(W/'qa/native/gametest/OriginsCaptureNurseryGameTest.java').read_bytes()
 need((h(archive),h(jar),h(p),h(g),h(sur))==(BASE,COBBLEMON,PALETTE,GROUND,SURVEY_SHA),'wrong exact selected Woodland source basis')
 need(r['actualGameTestServerExecuted'] is True and r['nativeCropPaletteAndSupportObserved'] is True and r['nativeCropMaturityLootAndGenericHarvestObserved'] is True and r['nativeCropSupportRuptureObserved'] is True and r['productionRuntimeMounted'] is False and r['nativeAuthenticationObserved'] is False and r['alphaReady'] is False and r['gametestJarSha256']==GAME and r['officialSourcePins']['cobblemon']==COBBLEMON and r['sourceSha256']==h(source) and r['reportSha256']==h(xml),'wrong real isolated native crop GameTest evidence')
 cases=ElementTree.fromstring(xml).findall('.//testcase');need(len(cases)==len(TESTS) and {c.get('name') for c in cases}==TESTS and set(r['tests'])==TESTS and all(c.find('failure') is None and c.find('error') is None and c.find('skipped') is None for c in cases),'missing actual crop GameTest success')
 asset=release(jar)
 p=json.loads(p);g=json.loads(g);sur=json.loads(sur)
 ground={d['id']:d['changes'] for d in g['details']}
 layout={q['id']:q for q in p['nodes']};need(len(layout)==15 and layout.keys()==ground.keys(),'native nursery census changed')
 native=W/'economy/native/workshop';placement=(native/'CorrectedCaptureNurseryPlacement.java').read_text();guard=(native/'NativeCaptureNurseryProtection.java').read_text()
 # Parse exact existing Java static plan and guard coordinates; no rewrite.
 java={}
 for x,y,z,name,props in re.findall(r'new NativeCaptureNurserySite\.Cell\((-?\d+),(-?\d+),(-?\d+),new NativeCaptureNurseryPalette\.State\("([^"]+)",Map\.of\(([^)]*)\)\)\)',placement):
  at=tuple(map(int,(x,y,z)));vals=re.findall(r'"([^"]+)"',props);need(len(vals)%2==0 and at not in java,'ambiguous native Java placement cell')
  java[at]=dict(Name=name,**({'Properties':dict(zip(vals[::2],vals[1::2]))} if vals else {}))
 reserved={tuple(map(int,x)) for x in re.findall(r'new Pos\((-?\d+),(-?\d+),(-?\d+)\)',guard)}
 expected={tuple(v['at']):v['state'] for n in layout.values() for v in n['states']};need(expected==java and len(expected)==64,'Java/native planned palette changed')
 a=Actual(archive);route_envelope=set();ray=set();planned={};guards={};nodes=[];routes={};counts=Counter();hosts=Counter();missing=set();passable=set(PASSABLE)|{'minecraft:brown_mushroom','minecraft:air'}
 def check(pt,m):
  q=a.get(*pt);need(q==m,'actual exact selected native guard changed '+str((pt,m,q)))
  if pt in guards:need(guards[pt]==m,'ambiguous guard')
  guards[pt]=m
 try:
  for realm in REALMS:
   d=sur['realms'][realm];route=[tuple(q) for q in d['route']];need(len(route)==121,'nursery path census')
   for q in route:
    for dy in (-1,0,1,2):route_envelope.add(add(q,(0,dy,0)))
    need(a.get(q[0],q[1]-1,q[2]) not in passable|{'minecraft:water'} and a.get(*q) in passable and a.get(q[0],q[1]+1,q[2]) in passable,'actual nursery dry route obstructed')
   up=0
   for q,z in zip(route,route[1:]):
    need(abs(q[0]-z[0])+abs(q[2]-z[2])==1 and abs(q[1]-z[1])<=1 and (q[1]>=z[1] or a.get(q[0],q[1]+2,q[2]) in passable) and (q[1]<=z[1] or a.get(z[0],z[1]+1,z[2]) in passable),'native path ascent/return obstruction')
    up+=q[1]!=z[1]
   need(up==d['roundTripUpSteps']==d['roundTripDownSteps'],'native nursery vertical parity changed')
   routes[realm]={'dryRoundTripEdges':2*(len(route)-1),'ascents':up,'descents':up,'oldStances':len(route)}
   for sn in d['nodes']:
    n=layout[sn['id']];need(n['realm']==realm and n['materialOutput']==sn['resource'],'cross realm plan')
    target=tuple(n['target']);host=tuple(n['surveyHost']);stance=tuple(n['stance']);need(route[sn['routeStep']]==stance and host==tuple(sn['host']),'changed exact survey native host')
    check(add(host,(0,-1,0)),sn['hostSupport']);check(add(stance,(0,-1,0)),sn['stanceSupport']);check(stance,'minecraft:air');check(add(stance,(0,1,0)),'minecraft:air')
    for b in ground[n['id']]:check(tuple(b['at']),b['after'])
    for b in n['rayAirCells']:q=tuple(b);check(q,'minecraft:air');ray.add(q)
    if n['materialOutput']==APR:
     check(host,'minecraft:air');hosts['airApricornSurveyHosts']+=1
     root=tuple(n['rootGround']['at']);soil=next(b['after'] for b in ground[n['id']] if b['kind']=='rooted_soil_pocket' and tuple(b['at'])==root);check(root,soil)
     edits=[]
     for v in n['states']:
      pos=tuple(v['at']);check(pos,'minecraft:air');need(pos not in planned,'overlapping actual placement')
      planned[pos]=v['state'];counts[v['state']['Name']]+=1
      edits.append(dict(at=list(pos),before={'Name':'minecraft:air'},after=v['state']))
     order=lambda q:(0 if q['after']['Name']=='cobblemon:apricorn_log' else int(q['after']['Properties']['distance']) if q['after']['Name']=='cobblemon:apricorn_leaves' else 4,*q['at'])
     edits.sort(key=order);support=tuple(n['support']);need(edits[0]['at']==list(add(support,(0,-1,0))) and edits[-1]['at']==list(target),'invalid native trunk/leaves/fruit order')
     nodes.append(dict(id=n['id'],realm=realm,stance=n['stance'],target=n['target'],support=n['support'],rootGround={'at':list(root),'state':soil},place=edits,actualRayAir=n['rayAirCells'],modelAim=n['modelAim']))
    else:
     check(target,'minecraft:copper_ore');hosts['alreadyAuthoredCopper']+=1;nodes.append(dict(id=n['id'],realm=realm,stance=n['stance'],target=n['target'],support=None,place=[],actualRayAir=n['rayAirCells'],modelAim=n['modelAim']))
  need(counts=={'cobblemon:red_apricorn':12,'cobblemon:apricorn_log':12,'cobblemon:apricorn_leaves':37} and hosts=={'airApricornSurveyHosts':12,'alreadyAuthoredCopper':3},'native addition/retention census')
  need(not (planned.keys()&route_envelope) and not (planned.keys()&ray),'proposed native state obstructs retained route or ray')
  required=set(guards)|set(planned);missing=required-reserved
  # Protection must actually cover every reserved state used for a managed
  # crop/harvest. Global whole-route preservation belongs to broader world guard.
  need(not (set(planned)-reserved),'unprotected future native crop state')
  need(not missing,'native nursery local source guard coverage incomplete')
 finally:a.z.close()
 return dict(schema='origins/dec23-corrected-woodland-native-capture-nursery-install-review/1',base=BASE,priorPalette=PALETTE,priorGroundworks=GROUND,survey=SURVEY_SHA,actualGameTestReceiptSha256=h(receipt),actualGameTestXmlSha256=h(xml),gameTestSourceSha256=h(source),releasedCobblemon=asset['releasedJar'],sourceJavaPlacementSha256=h(placement.encode()),sourceJavaProtectionSha256=h(guard.encode()),nodes=nodes,reviewedModStateAdditions=dict(counts),currentNativeHosts=dict(hosts),noSurrogateReplacementNeededOnPinnedBase=True,oldOccupiedChanges=0,dryRoutes=routes,routeEnvelopeCells=len(route_envelope),guardStates=len(guards),routeOrAimOverlap=0,existingProtectedCoordinates=len(reserved),missingLocalSourceGuardCoordinates=[list(x) for x in sorted(missing)],actualCropRegistryAndOutlineValidated=True,ordinaryStockHarvestAndSupportRuptureObserved=True,guardFeasibility='DENIAL_HOOK_POINTS_REVIEW_ONLY; no protected-world GameTest or installed protection',physicalArchiveWritten=False,actualNativePlacementAtTheseCoordinates=False,runtimeActivated=False,resourceCreditsAuthorized=False,stage33AuthorityRepinned=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for name in ('archive','jar','receipt','xml','output'):p.add_argument(name,type=Path)
 a=p.parse_args();result=review(a.archive.read_bytes(),a.jar.read_bytes(),a.receipt.read_bytes(),a.xml.read_bytes());a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='nodes'},sort_keys=True,indent=2))
