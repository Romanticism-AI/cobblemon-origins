"""Separate combined dormant native review library (eight pair + original solo)."""
from pathlib import Path
import json,re
from zipfile import ZipFile,ZIP_DEFLATED
from build_guardian_multi_review_library import (
    ROOT,CLASSES,GEOMETRY,STAGE_PACKSET,PACKAGE,MANIFEST,PROOF,sha,canonical,need,cls_base,candidate_entries,encode
)
EXTRA={'GuardianReedglassOptionalPairObservation','GuardianReedglassSoloRoster','GuardianReedglassSoloDispatch','GuardianMagikarpScenarioAffordance','GuardianLimitedRootScenarioAffordance','GuardianLimitedScenarioPairRoster','GuardianLimitedScenarioPairDispatch','GuardianReedglassLimitedScenarioDispatch','GuardianReedglassSoloSeatAuthority','GuardianStage33FixedDamageDraft','Stage33LimitedRootScenarioReview'}
EXTRA_GEOMETRY={
    'stage33-l3-limited-root-scenario-policy-review.json':'4d8f8e34d432666c30be489679543ab017ea8185d7ce51e4bb92c24d188dcfa9',
    'reedglass-optional-pair-02c.json':'0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907',
    'reedglass-canonical-solo-02c.json':'9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8',
    'reedglass-optional-pair-31db.json':'a135fc16d306d50a358bfb48384215357d5d4148de05c6d592d3d7817fa2fb78',
    'reedglass-canonical-solo-31db.json':'7f328a93d56c186a7149e34cbd1acaa2f75dd57520d50f464c2bd23d2bd098f4',
}
HEADER=b'Manifest-Version: 1.0\r\nImplementation-Title: ORIGINS Guardian and Reedglass Solo Review Library (OFF)\r\n\r\n'
def build(classes,generated,catalog,inputs,kotlin,compiler,path,proof_path=None):
    entries,proof=candidate_entries(classes,generated,catalog,inputs,kotlin,compiler)
    for name in EXTRA:need((classes/PACKAGE/(name+'.class')).is_file(),'missing separate solo class '+name)
    for p in sorted((classes/PACKAGE).glob('*.class')):
        if cls_base(p) not in EXTRA:continue
        raw=p.read_bytes();need(raw[:4]==b'\xca\xfe\xba\xbe' and int.from_bytes(raw[6:8],'big')==65,'not exact Java21')
        name=PACKAGE+p.name;need(name not in entries,'duplicate class');entries[name]=raw;proof['classesSha256'][name]=sha(raw)
    for name in EXTRA:
        relative='wildlife/native/'+name+'.java';proof['sourceSha256'][relative]=sha((ROOT/relative).read_bytes())
    for file in ('encounters/native_pair/verify_reedglass_optional_pair.py','encounters/native_pair/build_reedglass_solo_scope.py',
                 'encounters/build_guardian_solo_review_library.py','encounters/native_pair/simulate_reedglass_optional_pair.py',
                 'encounters/native_pair/simulate_reedglass_canonical_solo.py','encounters/native_pair/simulate_reedglass_canonical_solo.cjs',
                 'encounters/native_pair/study_reedglass_solo_stock_counterplay.py','encounters/native_pair/simulate_magikarp_scenario_affordance.py',
                 'encounters/audit_root_native_scenario_access.py','encounters/audit_root_native_scenario_access.cjs',
                 'encounters/native_pair/simulate_root_scenario_multi.py','encounters/native_pair/simulate_root_scenario_multi.cjs',
                 'wildlife/native/limited_solo_review_reader.py','wildlife/native/reedglass_solo_fixture_promotion.py'):
        proof['sourceSha256'][file]=sha((ROOT/file).read_bytes())
    for file in ('study_fulgar_stock_counterplay.py','study_fulgar_stock_counterplay.cjs','study_reedglass_poliwag_stage33.py','study_reedglass_poliwag_stage33.cjs',
                 'study_stage33_guardian_admission_levels.py','study_stage33_level36_solo_counterplay.py','study_fulgar_f003_environmental_action.py',
                 'study_stage33_guardian_identity_candidates.py','summarize_stage33_stock_balance.py','stage33-stock-guardian-balance-evidence.json'):
        relative='encounters/native_pair/'+file;proof['sourceSha256'][relative]=sha((ROOT/relative).read_bytes())
    for name,digest in EXTRA_GEOMETRY.items():
        raw=(ROOT/'encounters/native_pair'/name).read_bytes();need(sha(raw)==digest,'wrong separate Reedglass manifest')
        file='origins-review/geometry/'+name;entries[file]=raw;proof['geometrySha256'][file]=digest
    audit=(ROOT/'encounters/native_pair/limited-root-scenario-allowlist.json').read_bytes()
    need(sha(audit)=='9384c862602846a6cd4e507241654ba938317e657eaad8e4fd8a3c72164e9d3a','wrong exact all90 compact audit')
    audit_name='origins-review/audit/limited-root-scenario-allowlist.json'
    entries[audit_name]=audit;proof['auditSha256']={audit_name:sha(audit)}
    for name,raw in entries.items():
        if not name.endswith('.class'):continue
        for ref in set(re.findall(rb'origins/nativeproof/[A-Za-z0-9_$]+',raw)):
            need(ref.decode()+'.class' in entries,name+' missing internal '+ref.decode())
    proof.update(schema='origins/guardian-multi-and-reedglass-solo-dormant-library/1',
                 canonicalReedglassSoloSeparate=True,optionalReedglassPairUnapproved=True,magikarpScenarioAdapterUnapproved=True,finiteBlockedRootScenarioUnapproved=True)
    entries[MANIFEST]=HEADER;entries[PROOF]=canonical(proof)
    encode(entries,path)
    with ZipFile(path) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate archive member')
        need(set(names)==set(entries) and z.read(MANIFEST)==HEADER,'unexpected archive content')
        need(json.loads(z.read(PROOF))==proof,'wrong resulting proof')
        need({n.removeprefix(PACKAGE).split('$',1)[0].removesuffix('.class') for n in proof['classesSha256']}==CLASSES|EXTRA,'wrong class allowlist')
        need(all(n.startswith(PACKAGE) and n.endswith('.class') and not any(s in n for s in ('Test','TransformCheck','FabricGuardianMod')) for n in proof['classesSha256']),'test or entrypoint included')
        need(proof['auditSha256']=={audit_name:sha(audit)},'wrong exact root audit')
        need(proof['stagePacksetSha256']=={'origins-review/stage-packset/'+k:v for k,v in STAGE_PACKSET.items()},'wrong late stage packset pins')
        need(proof['geometrySha256']=={'origins-review/geometry/'+k:v for k,v in (GEOMETRY|EXTRA_GEOMETRY).items()},'wrong exact manifest allowlist')
        for n,raw in entries.items():need(z.read(n)==raw,'changed entry '+n)
        for k in ('nativeRegistered','mixinRegistered','defaultKeys','actualNativeBattle','actualClientAuthentication','productionApproval'):
            need(proof[k] is False,'non-dormant flag')
        need(all(i.date_time==(1980,1,1,0,0,0) and i.compress_type==ZIP_DEFLATED for i in z.infolist()),'nondeterministic ZIP metadata')
    receipt=dict(schema='origins/guardian-multi-and-reedglass-solo-dormant-library-build/1',jarSha256=sha(path.read_bytes()),
                 jarBytes=path.stat().st_size,embeddedProofSha256=sha(entries[PROOF]),entries=len(entries),
                 productionClasses=len(proof['classesSha256']),geometryFiles=len(proof['geometrySha256']),stagePacksetFiles=len(proof['stagePacksetSha256']),
                 runtimeLoaded=False,activation=False,realApproval=False)
    if proof_path:
        with proof_path.open('xb') as f:f.write(canonical(receipt))
    return receipt
