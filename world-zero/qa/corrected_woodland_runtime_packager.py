"""Fail-closed whole-runtime source and native class completeness gate.
The OFF candidate contains no entrypoint, no activation key or auto mount.
Actual gameplay acceptance requires separately signed native deployment and
all eleven alpha tests; package readiness must not be called playable."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,re
W=Path(__file__).resolve().parents[1]
ALL=('ORIGIN','CHARACTER_PROFILE','PARTY_DUNGEON','POPULATION','COMBAT_BOND','EQUIPMENT','REWARDS','CAPTURE','PROFESSION_ECONOMY','PRESENTATION')
def h(b):return sha256(b).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def need(v,msg):
    if not v:raise ValueError(msg)
def roster(w):
    result={};ambiguous={};files=sorted(w.rglob('*.java'))
    for p in files:
        s=p.read_text(encoding='utf-8')
        if 'implements CorrectedWoodlandRuntimeComposition.Unit' not in s:continue
        package=re.search(r'\bpackage\s+([\w.]+)\s*;',s);cl=re.search(r'\b(?:public\s+)?(?:final\s+)?class\s+(\w+)\s+implements\s+CorrectedWoodlandRuntimeComposition\.Unit',s)
        kinds=set(re.findall(r'CorrectedWoodlandRuntimeComposition\.Kind\.([A-Z_]+)',s))&set(ALL)
        if not package or not cl or len(kinds)!=1 or not re.search(r'boolean\s+activated\s*\(',s):continue
        k=next(iter(kinds));row={'class':package.group(1)+'.'+cl.group(1),'source':p.relative_to(w).as_posix(),'sourceSha256':h(p.read_bytes()),'compiled':False}
        if k in result:ambiguous.setdefault(k,[result[k]]).append(row)
        else:result[k]=row
    return result,ambiguous
def pins(w):
    p=w/'wildlife/native/renewable_population/Woodland43NativeRoster.java';s=p.read_text()
    head=s.split('public static final Map<String,String> REGIONS=',1)[0];stage=re.search(r'REVIEW_STAGE="([0-9a-f]{64})"',head).group(1)
    entries=dict(re.findall(r'Map\.entry\("([^"]+)","([0-9a-f]{64})"\)',head));need(len(entries)==21,'unexpected exact Woodland scope pins');return stage,entries
def inspect(w,classes=None):
    units,ambiguous=roster(w);stage,sourcepins=pins(w);missing=[k for k in ALL if k not in units];report={'schema':'origins/corrected-woodland-native-package-gate/1','stage':stage,'geometry':sourcepins['geometry'],'scopePackset':sourcepins['providerPackset'],'requiredUnits':list(ALL),'units':units,'missingUnits':missing,'ambiguousUnits':ambiguous,'sourceRosterComplete':not missing and not ambiguous,'compiledRosterComplete':False,'runtimeActivated':False,'nativeClientObserved':False,'alphaReady':False}
    if classes is None:return report
    manifest_path=classes/'review-class-manifest.json';manifest=json.loads(manifest_path.read_bytes());need(manifest['schema']=='origins/detached-native-compiled-class-review/1' and manifest['runtimeActivated'] is False and manifest['nativeClientObserved'] is False and manifest['freshOfficialRemap'] is True,'actual fresh detached compilation required')
    all_classes=manifest['classFiles'];actual={p.relative_to(classes).as_posix():h(p.read_bytes()) for p in sorted(classes.rglob('*.class'))}
    need(actual==all_classes and all(k.startswith('origins/') and '..' not in Path(k).parts for k in actual),'compiled bytes/roster changed')
    adapters={};uncompiled=[]
    for k,row in units.items():
        name=row['class'].replace('.','/');classfile=name+'.class';inner={p:sha for p,sha in actual.items() if p==classfile or p.startswith(name+'$')}
        if classfile not in inner or manifest['sourceFiles'].get(row['source'])!=row['sourceSha256']:
            uncompiled.append(k);continue
        row['compiled']=True;row['classFiles']=inner;row['adapterSha256']=h(canon({'source':row['source'],'sourceSha256':row['sourceSha256'],'classFiles':inner}));adapters[k]=row['adapterSha256']
    report['uncompiledUnits']=uncompiled;report['compiledRosterComplete']=not missing and not ambiguous and not uncompiled and len(set(adapters.values()))==len(ALL);report['classManifestSha256']=h(manifest_path.read_bytes());report['adapterPins']=adapters
    return report
def put(z,name,data):
    info=ZipInfo(name,(2026,12,22,0,0,0));info.compress_type=ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,data,compresslevel=9)
def build(w,classes,out,report):
    need(report['compiledRosterComplete'],'all ten exact compiled native composition units required')
    need(classes and not out.exists() and not any(p.lower() in ('mods','plugins') for p in out.absolute().parts) and out.name.endswith('-OFF.jar'),'new OFF-only reviewer jar path required')
    stage,sp=pins(w);adapters=report['adapterPins']
    review=canon(['ORIGINS-CORRECTED-NATIVE-ADAPTER-REVIEW-V1',{'profile':'WOODLAND_43_CORE_OFF','reviewStage':stage,'sourcePins':sp,'adapters':adapters,'state':'SOURCE_REVIEW_ONLY','nativeGameplay':'UNPROVEN'}])
    marker=canon(['ORIGINS-CORRECTED-NATIVE-CODE-PROFILE-V1',{'profile':'WOODLAND_43_CORE_OFF','reviewStage':stage,'sourcePins':sp,'adapterReviewSha':h(review),'state':'OFF_CANDIDATE_ONLY'}])
    meta=canon({'schemaVersion':1,'id':'origins-woodland43-private','version':'0.1.0-off','name':'ORIGINS Woodland OFF Native Review','environment':'server','description':'OFF candidate. No entrypoint, no registered host, no approval or active deployment.','depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','cobblemon':'1.8.4'}})
    # No auto-mounting mixins, entrypoints or production authority. Native
    # runtime install must later be explicitly assembled with verified hooks.
    with ZipFile(out,'x') as z:
        put(z,'fabric.mod.json',meta);put(z,'META-INF/origins-corrected-native-profile.json',marker);put(z,'META-INF/origins-adapter-review.json',review)
        for p in sorted(classes.rglob('*.class')):
            key=p.relative_to(classes).as_posix()
            if re.search(r'(?:Test|Fixture|Audit|TransformCheck)(?:\$[^/]+)?\.class$',key):continue
            put(z,key,p.read_bytes())
    report.update(candidateJarSha256=h(out.read_bytes()),adapterReviewSha256=h(review),markerSha256=h(marker),autoMount=False,entrypointPresent=False,actualActivePermit=False)
    out.with_suffix('.adapter-review.json').write_bytes(review)
    return report
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--world',type=Path,default=W);p.add_argument('--classes',type=Path);p.add_argument('--out',type=Path);p.add_argument('--report',type=Path)
    a=p.parse_args();r=inspect(a.world,a.classes)
    if a.out:r=build(a.world,a.classes,a.out,r)
    body=json.dumps(r,indent=2,sort_keys=True)+'\n'
    if a.report:a.report.write_text(body)
    print(body,end='')
