"""Independent exact corrected43 source/geometry/provider review and optional
real detached Java native-volume verifier. Reads the review container, never
mounts a world/mod or changes historical Stage33 scope. The optional test
extracts only into a fresh disposable private directory."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,re,subprocess
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[2]
def h(x):return sha256(x).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
def need(v,msg):
    if not v:raise ValueError(msg)
def java_maps():
    source=(HERE/'Full43NativeRoster.java').read_text()
    def read(name):
        part=source.split('Map<String,String> '+name+'=Map.ofEntries(',1)[1].split(' );',1)[0]
        pairs=re.findall(r'Map.entry\("([^"]+)","([0-9a-f]{64})"\)',part)
        need(len(pairs)==len(dict(pairs)),'duplicate compiled native roster pin')
        return dict(pairs)
    return re.search(r'REVIEW_STAGE="([0-9a-f]{64})"',source).group(1),read('PINS'),read('PROVIDERS'),read('REGIONS')
def review(bundle,core,evidence,java_cp=None,java='java'):
    stage,pins,providers,regions=java_maps()
    need(stage==h(canon(['ORIGINS-STAGE33-FULL43-PITH-REVIEW-SCOPE-V1',pins])) and len(providers)==43 and len(regions)==84,'wrong compiled corrected43 scope census')
    need(h(canon(providers))==pins['providerPackset'] and h(canon({'region/'+n:v for n,v in regions.items()}))==pins['geometryRegions'],'wrong native compiled pack/region set digest')
    need(pins['historicalPackset']!=pins['providerPackset'] and pins['historicalStage']!=stage and pins['historicalGeometry']!=pins['geometry'],'historical scope must not be repinned')
    def load(n,k):
        raw=(evidence/n).read_bytes();need(h(raw)==pins[k],'wrong exact source proof '+n);return json.loads(raw)
    overlay=load('Dec22-Stage33-Full43-Official-Parser-OFF.json','parserEvidence');composed=load('Dec22-Composed-Continental-43-OFF.json','composedEvidence')
    pith=load('Dec22-Pith-Physical-Successor-OFF.json','physicalPithProof');native=load('Dec22-Pith-Native-Successor-OFF.json','nativePithProof');routes=load('Dec22-Pith-Global-Successor-OFF.json','routeGuardProof')
    need(overlay['expectedCandidate43Members']==composed['members']==providers and overlay['expectedCandidate43PacksetSha256']==composed['providerPackset']==pins['providerPackset'] and overlay['archive']==composed['full43Overlay']==pins['full43Overlay'],'wrong exact corrected43 proof roster')
    need(composed['archive']==pins['composed'] and pith['archive']==native['archive']==routes['archive']==composed['geometry']==pins['geometry'] and overlay['stageArchiveSha256']==pins['historicalStage'] and overlay['mapGeometrySha256']==pins['historicalGeometry'] and overlay['priorPacksetSha256']==pins['historicalPackset'] and overlay['oldRoomProvider']==pins['oldRoom'] and overlay['replacementRoomProvider']==pins['replacementRoom']==providers['ORIGINS-Canonical-Room-Authority-OFF.zip'],'wrong exact selected Pith and provider provenance')
    need(overlay['full43CompositionAudited'] is True and overlay['active'] is overlay['installed'] is overlay['stage33Repinned'] is False and composed['runtimeActivated'] is composed['nativeHostRegistered'] is composed['nativeGameplayValidated'] is composed['stage33AuthorityRepinned'] is False,'unexpected active deployment assertion')
    parser=overlay['officialOfflineParser'];need(parser==composed['officialOfflineParser'] and parser['functions']==6091 and parser['lines']==320940 and parser['rejected']==0 and parser['nativeCobblemonEntitySelectorValidated'] is False and parser['launched'] is False,'source syntax-only proof not actual native gameplay')
    need(h(bundle.read_bytes())==pins['composed'],'wrong actual corrected43 composed source container')
    core_bytes=core.read_bytes();need(h(core_bytes)==pins['core'],'wrong exact separately reviewed parser core')
    core_name='ORIGINS-World-Zero-1.21.1.zip'
    with ZipFile(bundle) as z:
        expected={'REVIEW_ONLY/Geometry-Native-OFF.zip','REVIEW_ONLY/Provider-Review-Proof.json','README.txt'}|{'REVIEW_ONLY/Providers/'+n for n in providers}
        need(len(z.namelist())==len(expected) and set(z.namelist())==expected,'wrong exact composed archive member roster')
        raw=z.read('REVIEW_ONLY/Provider-Review-Proof.json');need(h(raw)==pins['providerProof'],'wrong actual composed inner proof bytes');inner=json.loads(raw);need(inner=={k:v for k,v in composed.items() if k!='archive'},'inner/outer composed review differs')
        geometry=z.read('REVIEW_ONLY/Geometry-Native-OFF.zip');need(h(geometry)==pins['geometry'],'wrong actual selected Pith geometry ZIP')
        with ZipFile(BytesIO(geometry)) as g:
            expected_g={'geometry-receipt.json','README.txt'}|{'region/'+n for n in regions}
            need(len(g.namelist())==len(expected_g) and set(g.namelist())==expected_g,'wrong pure native region member roster; no level.dat or other live state')
            raw=g.read('geometry-receipt.json');need(h(raw)==pins['geometryReceipt'],'wrong exact geometry receipt');gr=json.loads(raw)['regions'];need({n[7:]:v['sha256'] for n,v in gr.items()}==regions,'wrong compiled initial region pins')
            for n,d in regions.items():need(h(g.read('region/'+n))==d,'wrong actual region bytes '+n)
            files=defaultdict(list);function_count=0;core_count=0;legacy=[]
            with ZipFile(BytesIO(core_bytes)) as c:
                need(len(c.namelist())==len(set(c.namelist())) and 'pack.mcmeta' in c.namelist(),'wrong exact raw core datapack')
                tick=c.read('data/origins_zero/function/tick.mcfunction').decode().splitlines()
                load=c.read('data/origins_zero/function/load.mcfunction').decode().splitlines()
                need(tick[0]=='execute unless score #build owz_state matches 2 run return 0' and 'scoreboard players add #build owz_state 0' in load,'core old importer must remain dormant')
                for n in c.namelist():
                    if n.startswith('data/') and not n.endswith('/'):
                        if n.endswith('.mcfunction'):core_count+=1
                        files[n].append((core_name,c.read(n)))
            for n,d in providers.items():
                raw=z.read('REVIEW_ONLY/Providers/'+n);need(h(raw)==d,'wrong actual corrected provider '+n)
                with ZipFile(BytesIO(raw)) as p:
                    names=p.namelist();need(len(names)==len(set(names)),'duplicate provider internal member')
                    for key in names:
                        if key.startswith('data/') and not key.endswith('/'):
                            if key.endswith('.mcfunction'):
                                function_count+=1
                                for line in p.read(key).decode().splitlines():
                                    if '#build owz_state' in line or 'function origins_zero:' in line:legacy.append((n,key,line))
                            files[key].append((n,p.read(key)))
            duplicates={k:v for k,v in files.items() if len(v)>1};need(function_count==1952 and core_count==4139 and function_count+core_count==6091 and set(duplicates)=={'data/minecraft/tags/function/load.json','data/minecraft/tags/function/tick.json','data/origins_canonical_class/tags/function/profile_details.json'},'unexpected same-path data override')
            # Exact current lexical file order retained as an explicitly
            # signed choice. Additive duplicate tags do not override one
            # another, but actual loader order still affects execution order.
            for key,v in duplicates.items():
                for name,raw in v:
                    tag=json.loads(raw);need(tag.get('replace',False) is False and type(tag.get('values')) is list,'replacing duplicated function tag '+name+' '+key)
            need(len(legacy)==4 and all(x[0]=='ORIGINS-Lockbank-Clay-Shared-OFF.zip' and 'if score #build owz_state matches 2' in x[2] for x in legacy),'unexpected historical core reference or build mutation')
            native_test=None
            if java_cp:
                with TemporaryDirectory(prefix='origins-full43-detached-native-') as t:
                    root=Path(t);(root/'datapacks').mkdir(mode=0o700);(root/'region').mkdir(mode=0o700)
                    (root/'datapacks'/core_name).write_bytes(core_bytes)
                    for n in providers:(root/'datapacks'/n).write_bytes(z.read('REVIEW_ONLY/Providers/'+n))
                    for n in regions:(root/'region'/n).write_bytes(g.read('region/'+n))
                    native_test=subprocess.check_output([java,'-Xmx512m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',java_cp,'origins.nativeproof.Full43NativeInventoryTest',str(root)],text=True,timeout=180).strip()
                    need('PASS actual separate core, 43 provider files and 84 Pith regions' in native_test,'actual detached full43 Java test refused')
    return dict(schema='origins/full43-native-prerequisite-review/1',candidateReviewStage=stage,sourcePins=pins,providers=len(providers),initialRegions=len(regions),separateCore=core_name,sourceFileCount=44,orderedFilePacks=['file/'+core_name]+['file/'+n for n in sorted(providers)],samePathAdditiveFunctionTags={k:len(v) for k,v in duplicates.items()},providerFunctions=function_count,coreFunctions=core_count,officialSyntaxFunctions=function_count+core_count,legacyBuildGateReferences=len(legacy),lockbankDormantUnderCoreInertReview=True,detachedNativeReadback=native_test,nativeLoadedRegistryObserved=False,stage33AuthorityRepinned=False,nativeHostRegistered=False,serverStarted=False,nativeGameplayProven=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('bundle',type=Path);p.add_argument('--core',required=True,type=Path);p.add_argument('--evidence',type=Path,default=WORLD/'qa/evidence');p.add_argument('--java-cp');p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(review(a.bundle,a.core,a.evidence,a.java_cp,a.java),indent=2,sort_keys=True))
