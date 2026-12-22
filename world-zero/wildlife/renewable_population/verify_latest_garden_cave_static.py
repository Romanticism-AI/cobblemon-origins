from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction
import json,sys
W=Path(__file__).resolve().parents[2];E=W/'qa/evidence';sys.path.insert(0,str(W/'continental'))
from main_route_rock_relief import local,solids,native_dry_graph,distances
from macro_native_landmass_build import records,raw_states,h
from verify_macro_late_landmarks import ray
D,J=map(Path,sys.argv[1:]);files={'latest':('late-cold-shore-habitats.zip','acc26b5883ab073938966b62e6443ae4d3a773e0bcb2d17293fd9cd6af63bde1'),'garden':('ground-gardens.zip','3b428215d34a536361104fa59670115265d1e26c3139850e605e005e490d1afe'),'gardenPre':('storm-shelters.zip','59715a1d1fe638bf2af42593f31c0b81db568ec163ab7ca78976abd94ca42add'),'cave':('ashen-deep.zip','8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'),'cavePre':('archive-v2.zip','652c834ebd0e8c80368631089c6e2dc2bad5501d9e941ece5b7f95784fa49aee')};assert h(J.read_bytes())=='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978';A={}
for k,(f,pin) in files.items(): assert h((D/f).read_bytes())==pin;A[k]=ZipFile(D/f)
R=json.load(open(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json'));assert h((E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json').read_bytes())=='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0';prior={r['family']:r for r in R['rows']};report=[];ret={}
for key,src,pre,expected in [('macroGroundEcologyGardens','garden','gardenPre',986),('ashenCrownDeepEcology','cave','cavePre',1721)]:
 rec=json.loads(A[src].read('geometry-receipt.json'))['composition'][key];w=[]
 for n,r in sorted(rec['regions'].items()):
  pp,qq,tt=[records(A[k].read(n)) for k in (pre,src,'latest')];rx,rz=map(int,n[9:-4].split('.'))
  for i in sorted(r['packets']):
   p,q,t=[raw_states(k[i]) for k in (pp,qq,tt)];cx,cz=rx*32+i%32,rz*32+i//32
   for x,y,z in sorted(p.keys()|q.keys()):
    k=x,y,z
    if p.get(k)==q.get(k):continue
    assert q.get(k)==t.get(k);w.append([[cx*16+x,y,cz*16+z],q.get(k)])
 assert len(w)==expected;ret[key]={'actualAuthoredNativeWitnessesRetained':len(w),'exactCoordinateStateFingerprint':h(json.dumps(w,sort_keys=True,separators=(',',':')).encode())}
 with ZipFile(J) as j:
  for name,s in sorted(rec['sites'].items()):
   F=s.get('candidateRoot',s.get('root'));r=prior[F];b=tuple(s.get('bedFeet',s.get('bed')));o=tuple(s.get('observerFeet',s.get('observer')));old,new=local(A[src],b[0],b[2]),local(A['latest'],b[0],b[2]);x,y,z=b;rad=2 if F=='F089' else 1;H=5 if F=='F089' else 3;support={(x+i,y-1,z+k) for i in range(-rad,rad+1) for k in range(-rad,rad+1)};air={(x+i,Y,z+k) for i in range(-rad,rad+1) for k in range(-rad,rad+1) for Y in range(y,y+H)};ox,oy,oz=o;guard=support|air|{(ox,oy-1,oz),o,(ox,oy+1,oz)};assert all(old.get(q)==new.get(q) for q in guard) and all(q in solids(new) and solids(new)[q]!='minecraft:water' for q in support) and not air&new.keys()
   native=j.read(r['speciesNativePath']);sp=json.loads(native);body=r['declaredBody'];assert h(native)==r['speciesNativeSha256'] and sp['baseScale']==body['baseScale'] and sp['hitbox']=={'fixed':body['fixed'],'height':body['rawHeight'],'width':body['rawWidth']};g=native_dry_graph(solids(new));d=distances(g,o);assert d[b]==distances(g,b)[o];start=(Fraction(2*ox+1,2),Fraction(oy*100+162,100),Fraction(2*oz+1,2));end=(Fraction(2*x+1,2),Fraction(y)+Fraction(str(body['conservativeHeight']))/2,Fraction(2*z+1,2));assert not ray(solids(new),start,end);ground=r['groundModelAllowed'];assert ground==(F!='F058');realm='Moltres' if src=='cave' else s['realm'].title();canon=[p for p in r['canonicalPlacements'] if p['realm']==realm and int(p['level'])==s['level']];assert len(canon)==1;report.append({'family':F,'species':r['species'],'site':name,'canonical':canon[0],'groundModelAllowed':ground,'disposition':'STATIC_GROUND_GEOMETRY_CANDIDATE_OFF' if ground else 'PHYSICAL_GEOMETRY_ONLY_NATIVE_HOVER_HOLD','releasedSpeciesSha256':h(native),'declaredBody':body,'actualBedFeet':b,'actualObserverFeet':o,'actualSupportRaw':[[p,new[p]] for p in sorted(support)],'actualBodyAir':sorted(air),'actualObserverSupportRaw':new[ox,oy-1,oz],'actualReciprocalDrySteps':d[b],'actualRationalClearEyeRay':True,'actualBboxRecheckRequired':True,'nativeBehaviorApproved':False,'nativeSpawnApproved':False})
assert len(report)==9 and sum(r['groundModelAllowed'] for r in report)==8
print(json.dumps({'schema':'origins/latest-garden-cave-static-envelopes/1','geometry':files['latest'][1],'nativeEcologyRetention':ret,'qualifiedStaticGroundCandidates':8,'physicalOnlyHoverHold':1,'rows':report,'all90NativePlayable':False,'currentWoodlandGameplayScopeChanged':False,'newEntitiesAuthorized':0,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False},sort_keys=True,indent=2))
