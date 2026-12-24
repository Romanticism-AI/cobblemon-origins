"""Explicit private runtime installer candidate. Separate from the default OFF
review artifact. No operator config, signer, native gameplay or account is
included. Loading this module without independently signed local data fails.
"""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import json,re
from corrected_woodland_runtime_packager import inspect,need,put,pins,canon,h,W
CONFIGS=(
 'qa/native/private_lifecycle/offline/origins.stage33-owner-freeze.offline-test.mixins.json',
 'qa/native/private_lifecycle/staging/workshop-executor/origins.workshop-executor.private.mixins.json',
 'qa/native/private_lifecycle/staging/plain-executor/origins.plain-executor.private.mixins.json',
 'wildlife/native/renewable_population/offline/origins.corrected-origin.offline-test.mixins.json',
 'wildlife/native/renewable_population/offline/origins.corrected-mode-coexistence.offline-test.mixins.json',
 'wildlife/native/renewable_population/offline/origins.corrected-population-temperament.offline-test.mixins.json',
 'fishing/native/settlement/offline/origins.corrected-fishing-bite.offline-test.mixins.json',
 'wildlife/native/renewable_population/staging/corrected_guardian_class/origins.corrected-guardian-class.private.mixins.json',
 'wildlife/native/renewable_population/staging/corrected_selected_guardian/origins.corrected-selected-guardian.private.mixins.json',
 'wildlife/native/renewable_population/staging/field/origins.corrected-field.offline-test.mixins.json',
 'wildlife/native/renewable_population/staging/retaliation/origins.corrected-field-retaliation.offline-test.mixins.json',
 'wildlife/bond/root_policy/staging/guard/origins.corrected-class-guard.offline-test.mixins.json',
 'wildlife/bond/root_policy/staging/sturdy/origins.corrected-sturdy.offline-test.mixins.json',
 'economy/native/workshop/offline/origins.capture-stock-production.offline-test.mixins.json',
 'economy/native/workshop/offline/origins.capture-nursery.offline-test.mixins.json',
 'economy/native/workshop/offline/origins.capture-nursery-terrain.offline-test.mixins.json',
 'equipment/native/offline/origins.corrected-equipment-carrier.offline-test.mixins.json',
 'equipment/native/offline/origins.corrected-physical-gear-custody.offline-test.mixins.json',
 'equipment/native/offline/origins.corrected-gear-death.offline-test.mixins.json',
 'equipment/native/offline/origins.corrected-presentation-status.offline-test.mixins.json',
 'equipment/native/offline/origins.corrected-hud-outbound.offline-test.mixins.json',
 'qa/native/gametest/origins.signature-visual-transform-fixture.mixins.json',
)
ENTRY='origins.nativeproof.CorrectedPrivateRuntimeEntrypoint'
def build(world,classes,out,report_path):
 report=inspect(world,classes)
 need(report['compiledRosterComplete'] and not out.exists() and out.name.endswith('-EXPLICIT-OFF.jar') and not any(p.lower() in ('mods','plugins') for p in out.absolute().parts),'new explicit review-only installer path')
 ref=json.loads((classes/'review-class-manifest.json').read_bytes())
 configs={Path(k).name:(world/k).read_bytes() for k in CONFIGS}
 need(len(configs)==len(CONFIGS),'duplicate native transform config')
 configs['origins.guardian-selected-markers.test.mixins.json']=json.dumps({'required':True,'minVersion':'0.8.7','package':'origins.nativeproof.mixin','compatibilityLevel':'JAVA_21','mixins':['GuardianSelectedChallengeGuardMixin','GuardianSelectedDamageGuardMixin'],'injectors':{'defaultRequire':1}},sort_keys=True,separators=(',',':')).encode()
 transforms={}
 for name,raw in configs.items():
  c=json.loads(raw);need(c['required'] is True,'required exact reviewed transform')
  for kind in ('mixins','server'):
   for entry in c.get(kind,[]):
    binary=c['package']+'.'+entry;key=binary.replace('.','/')+'.class'
    source=[p for p in world.rglob(entry+'.java') if ('package '+c['package']+';') in p.read_text()]
    need(binary not in transforms and key in ref['classFiles'] and len(source)==1 and ref['sourceFiles'].get(source[0].relative_to(world).as_posix())==h(source[0].read_bytes()),'missing/unreviewed/duplicate compiled exact transform '+binary)
    transforms[binary]=ref['classFiles'][key]
 need(ENTRY.replace('.','/')+'.class' in ref['classFiles'] and 'origins/nativeproof/CorrectedPrivateRuntimeManifest.class' in ref['classFiles'],'actual data-only explicit entrypoint not compiled')
 stage,sp=pins(world);adapters=report['adapterPins']
 review=canon(['ORIGINS-CORRECTED-NATIVE-ADAPTER-REVIEW-V1',{'profile':'WOODLAND_43_CORE_OFF','reviewStage':stage,'sourcePins':sp,'adapters':adapters,'state':'SOURCE_REVIEW_ONLY','nativeGameplay':'UNPROVEN'}])
 marker=canon(['ORIGINS-CORRECTED-NATIVE-CODE-PROFILE-V1',{'profile':'WOODLAND_43_CORE_OFF','reviewStage':stage,'sourcePins':sp,'adapterReviewSha':h(review),'state':'OFF_CANDIDATE_ONLY'}])
 meta=canon({'schemaVersion':1,'id':'origins-woodland43-private','version':'0.1.0-explicit-off','name':'ORIGINS Woodland explicit candidate','environment':'server','description':'Independently signed private operator data required; absent configuration fails before clients. No automatic activation.','entrypoints':{'server':[ENTRY]},'mixins':sorted(configs),'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','fabric-api':'0.116.19+1.21.1','cobblemon':'1.8.4'}})
 with ZipFile(out,'x')as z:
  put(z,'fabric.mod.json',meta);put(z,'META-INF/origins-corrected-native-profile.json',marker);put(z,'META-INF/origins-adapter-review.json',review)
  for n,r in sorted(configs.items()):put(z,n,r)
  for p in sorted(classes.rglob('*.class')):
   key=p.relative_to(classes).as_posix()
   if not re.search(r'(?:Test|Fixture|Audit|TransformCheck)(?:\$[^/]+)?\.class$',key):put(z,key,p.read_bytes())
 report.update(candidateJarSha256=h(out.read_bytes()),adapterReviewSha256=h(review),markerSha256=h(marker),autoMountMixinsOnExplicitInstall=True,autoActivateGameplay=False,entrypointPresent=True,actualActivePermit=False,explicitSignerDataRequired=True,transformClassDigests=transforms,transformConfigDigests={k:h(v)for k,v in configs.items()})
 out.with_suffix('.adapter-review.json').write_bytes(review);report_path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 return report
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('--world',type=Path,default=W);p.add_argument('--classes',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();r=build(a.world,a.classes,a.out,a.report);print(json.dumps({'nativeMixins':len(r['transformClassDigests']),'candidateJarSha256':r['candidateJarSha256'],'alphaReady':False}))
