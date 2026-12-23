"""Deterministic inert library packaging from already-verified native Java classes."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
PACKAGE='origins/nativeproof/'
MIXIN_PACKAGE=PACKAGE+'guardianmixins/'
MIXINS={'GuardianMultiDamageMixin','GuardianMultiHealMixin','GuardianMultiInstructionMixin','GuardianMultiSetterMixin','GuardianMultiFaintMixin'}
ROSTERS={'Full43NativeRoster','Woodland43NativeRoster'}
def class_path(name):return (MIXIN_PACKAGE if name in MIXINS else PACKAGE)+name+'.class'
PROOF='origins-review/BUILD-PROOF.json'
MANIFEST='META-INF/MANIFEST.MF'
HEADER=b'Manifest-Version: 1.0\r\nImplementation-Title: ORIGINS Guardian Symmetric Review Library (OFF)\r\n\r\n'
# Deliberate production-source allowlist. Never include test classes, offline
# transform runner, real FabricGuardianMod entrypoint or generated test config.
CLASSES={
 'GuardianEvidence','ReceiptAuthority','GuardianProposalStartGate','GuardianTactics','GuardianChoiceAI',
 'GuardianLoadoutObservation','GuardianLoadoutSpec',
 'GuardianMultiEvidence','GuardianMultiDamageMixin','GuardianMultiHealMixin','GuardianMultiHpBoundary','GuardianSoloDamageEvidence',
 'GuardianMultiInstructionMixin','GuardianMultiSetterMixin','GuardianMultiRoster','GuardianMultiSession',
 'GuardianMultiArena','GuardianMultiSeatAuthority','GuardianMultiSignedDraft','GuardianMultiReviewReceipt',
 'GuardianMultiChoiceAI','GuardianMultiNativeBridge','GuardianMultiReviewSpool','GuardianMultiPrivateHost',
 'GuardianMultiApprovalProvider','GuardianMultiInstalledWorldTrust','GuardianMultiLateInstalledWorldTrust','Stage33NativeEventSpool','GuardianStage33BalanceDraft','Stage33SoloGuardianEventExporter','Stage33PairGuardianEventExporter','Stage33ReturnPathWitness','Stage33ReturnEventExporter','Stage33EggContactWitness','Stage33EggEventExporter','Stage33SurveyProgressWitness','GuardianReedglassCurrentPairReview','GuardianStage33LowerRealmPairReview',
}
CLASSES |= ROSTERS | MIXINS
GEOMETRY={
 'moraine-stage33-rime-watch-profile-review.json':'c61e2b2bd527a75de1f69818c0a40f4fac3d435bdc5f9a4e916f94746250c308',
 'cinderline-stage33-warm-ash-profile-review.json':'a8d15020b1a15d0037e629ce0363b7e38fab8a320351575032c25b7276323abd',
 'reedglass-stage33-reed-current-profile-review.json':'1ae6190e737c56d6135de77685550759c3fb5004dbfb7aa3ef36ad18534a38f8',
 'stage33-survey-anchor-review.json':'f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e',
 'guardian_multi_arenas-full-v3-physical-commercial-stage33.json':'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d',
 'reedglass-optional-pair-31db-stage33.json':'bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b',
 'stage33-capstone-contact-geometry.json':'a2e97224d0861abff06e3484732defa088ed88f5e6dcb815185d1ec9fbc1522c',
 'stage33-native-return-geometry.json':'0fd512cc052e3d2961a01a84dd9c51080e6cb60d4319b3739157c1d6c28b45ed',
 'guardian_multi_arenas.json':'12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a',
 'guardian_multi_arenas-full-v1.json':'203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003',
 'guardian_multi_arenas-full-v3.json':'e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416',
 'guardian_multi_arenas-full-v3-physical.json':'4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e',
 'guardian_multi_arenas-full-v3-physical-starters.json':'c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be',
 'guardian_multi_arenas-full-v3-physical-commercial.json':'b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b',
}
STAGE_PACKSET={
 '31db-stage31-packset-preflight.json':'37f1216218834065caac7540c9370413df6ddbf91f6acbd0a1d9d487591016f3',
 '31db-stage32-packset-preflight.json':'b339064d260ac8c82e20cc78676d0cd14c1e145114230ab2429959208abaa6d3',
}
def sha(b):return sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def cls_base(p):return p.stem.split('$',1)[0]

def candidate_entries(classes,generated,catalog,inputs,kotlin,compiler):
    native=ROOT/'wildlife/native';out={}
    for name in sorted(CLASSES):
        need((classes/class_path(name)).is_file(),'missing exact production class '+name)
    for p in sorted([*(classes/PACKAGE).glob('*.class'),*(classes/MIXIN_PACKAGE).glob('*.class')]):
        if cls_base(p) not in CLASSES:continue
        raw=p.read_bytes()
        need(raw[:4]==b'\xca\xfe\xba\xbe' and int.from_bytes(raw[6:8],'big')==65,'not Java 21 class '+p.name)
        member=p.relative_to(classes).as_posix()
        need(member==class_path(cls_base(p)).removesuffix('.class')+p.name[len(cls_base(p)):],'unexpected duplicate or wrong package '+member)
        out[member]=raw
    # Check internal symbolic class references, not merely top-level allowlist.
    for name,raw in out.items():
        for ref in set(re.findall(rb'origins/nativeproof/(?:guardianmixins/)?[A-Za-z0-9_$]+',raw)):
            need(ref.decode()+'.class' in out,name+' missing internal '+ref.decode())
    class_pins={name:sha(raw) for name,raw in out.items()}
    source_paths=[(native/'renewable_population' if name in ROSTERS else native)/(name+'.java') for name in sorted(CLASSES-{'GuardianLoadoutSpec'})]
    source_pins={str(path.relative_to(ROOT)):sha(path.read_bytes()) for path in source_paths}
    for script in ('simulate_guardian_multi.py','simulate_guardian_multi.cjs'):
        source_pins['encounters/'+script]=sha((ROOT/'encounters'/script).read_bytes())
    source_pins['encounters/guardian_loadouts.py']=sha((ROOT/'encounters/guardian_loadouts.py').read_bytes())
    source_pins['encounters/verify_guardian_loadout_abi.py']=sha((ROOT/'encounters/verify_guardian_loadout_abi.py').read_bytes())
    source_pins['encounters/build_guardian_multi_review_library.py']=sha(Path(__file__).read_bytes())
    source_pins['fishing/native/settlement/compile_rebuilt_reference.py']=sha((ROOT/'fishing/native/settlement/compile_rebuilt_reference.py').read_bytes())
    source_pins['generated:GuardianLoadoutSpec.java']=sha(generated.read_bytes())
    source_pins['wildlife/native/late_guardian_stage_review_reader.py']=sha((ROOT/'wildlife/native/late_guardian_stage_review_reader.py').read_bytes())
    for script in ('native_stage33_scheduler.py','native_stage33_event_spool.py','stage33_guardian_evidence.py','stage33_return_routes.py','stage33_egg_contacts.py','build_stage33_linked_root_identity.py','stage33-linked-root-identity.json'):
        source_pins['encounters/'+script]=sha((ROOT/'encounters'/script).read_bytes())
    for name in ('build_31db_separate_guardian_scope.py','check_31db_existing_scenario_witnesses.py','verify_31db_stage_packset_installation.py','verify_stage33_return_geometry.py','verify_stage33_egg_geometry.py','study_stage33_reedglass_pair_balance.py','audit_stage33_survey_station_anchors.py','study_stage33_reedglass_root_coverage.py','study_stage33_realm_l3_pair_root_coverage.py','study_stage33_l3_limited_root_pair_access.py'):
        source_pins['encounters/native_pair/'+name]=sha((ROOT/'encounters/native_pair'/name).read_bytes())

    coverage='qa/evidence/Dec22-Stage33-Reedglass-Broad-Root-Coverage-Offline.json'
    source_pins[coverage]=sha((ROOT/coverage).read_bytes())
    realm_coverage='qa/evidence/Dec22-Stage33-L3-Realm-Pair-Breadth-And-Limited-Access-Offline.json'
    source_pins[realm_coverage]=sha((ROOT/realm_coverage).read_bytes())
    geometry_pins={}
    for file,expected in sorted(GEOMETRY.items()):
        p=ROOT/'encounters/native_pair'/file;raw=p.read_bytes()
        need(sha(raw)==expected,'wrong independent geometry manifest '+file)
        name='origins-review/geometry/'+file;out[name]=raw;geometry_pins[name]=expected
    stage_pins={}
    for name,expected in sorted(STAGE_PACKSET.items()):
        raw=(ROOT/'encounters/native_pair'/name).read_bytes();need(sha(raw)==expected,'wrong separate stage packset manifest')
        member='origins-review/stage-packset/'+name;out[member]=raw;stage_pins[member]=expected
    proof=dict(schema='origins/guardian-multi-dormant-native-library/1',java=21,
        sourceRoot='world-zero',sourceSha256=source_pins,classesSha256=class_pins,geometrySha256=geometry_pins,stagePacksetSha256=stage_pins,
        canonicalCatalogSha256=sha(catalog.read_bytes()),nativeInputsSha256={k:inputs[k] for k in ('mojang','cobblemon','loader','intermediary')},
        kotlinStdlibSha256=kotlin,compiledWith=dict(compiler=compiler,source=21,target=21,options=['-proc:none','-Werror','-Xlint:all,-classfile']),
        reviewLibraryOnly=True,nativeRegistered=False,mixinRegistered=False,defaultKeys=False,
        actualNativeBattle=False,actualClientAuthentication=False,productionApproval=False)
    out[PROOF]=canonical(proof);out[MANIFEST]=HEADER
    return out,proof

def encode(entries,path):
    need(not path.exists(),'no overwrite of existing candidate file')
    with path.open('xb') as f,ZipFile(f,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(entries.items()):
            info=ZipInfo(name,(1980,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,raw,compress_type=ZIP_DEFLATED,compresslevel=9)

def verify_archive(path):
    with ZipFile(path) as z:
        names=z.namelist()
        need(len(names)==len(set(names)),'duplicate archive member')
        need(z.read(MANIFEST)==HEADER,'unexpected Java entrypoint metadata')
        proof=json.loads(z.read(PROOF))
        for flag in ('nativeRegistered','mixinRegistered','defaultKeys','actualNativeBattle','actualClientAuthentication','productionApproval'):
            need(proof[flag] is False,'non-dormant archive flag')
        need(proof['reviewLibraryOnly'] is True,'review-only scope')
        class_names=set(proof['classesSha256']);geometry=set(proof['geometrySha256']);stages=set(proof['stagePacksetSha256'])
        need(set(names)==class_names|geometry|stages|{PROOF,MANIFEST},'unlisted archive member')
        need({Path(n).name.split('$',1)[0].removesuffix('.class') for n in class_names} in (CLASSES,CLASSES-ROSTERS,CLASSES-ROSTERS-{"GuardianMultiFaintMixin"},CLASSES-{"GuardianMultiFaintMixin"}),
             'wrong production class allowlist')
        moved=[name for name in MIXINS if class_path(name) in class_names]
        need(len(moved) in (0,len(MIXINS)-1,len(MIXINS)) and all(n==((MIXIN_PACKAGE if moved and Path(n).stem.split('$')[0] in MIXINS else PACKAGE)+Path(n).name) for n in class_names),'wrong mixin package or alias')
        need(all(n.startswith(PACKAGE) and n.endswith('.class') and
                 not any(s in n for s in ('Test','TransformCheck','FabricGuardianMod')) for n in class_names),'test or entrypoint class included')
        need(proof['geometrySha256']=={'origins-review/geometry/'+k:v for k,v in GEOMETRY.items()},'wrong map review pins')
        need(proof['stagePacksetSha256']=={'origins-review/stage-packset/'+k:v for k,v in STAGE_PACKSET.items()},'wrong late stage packset pins')
        for n,digest in {**proof['classesSha256'],**proof['geometrySha256'],**proof['stagePacksetSha256']}.items():need(sha(z.read(n))==digest,'changed entry '+n)
        need(all(info.date_time==(1980,1,1,0,0,0) and info.compress_type==ZIP_DEFLATED for info in z.infolist()),'nondeterministic archive metadata')
    return proof

def build(classes,generated,catalog,inputs,kotlin,compiler,path,proof_path=None):
    entries,proof=candidate_entries(classes,generated,catalog,inputs,kotlin,compiler)
    encode(entries,path)
    need(verify_archive(path)==proof,'archive proof roundtrip failed')
    outer=dict(schema='origins/guardian-multi-dormant-library-build-receipt/1',jarSha256=sha(path.read_bytes()),
               jarBytes=path.stat().st_size,embeddedProofSha256=sha(entries[PROOF]),entries=len(entries),
               productionClasses=len(proof['classesSha256']),geometryFiles=len(GEOMETRY),
               runtimeLoaded=False,activation=False)
    if proof_path:
        with proof_path.open('xb') as f:f.write(canonical(outer))
    return outer
