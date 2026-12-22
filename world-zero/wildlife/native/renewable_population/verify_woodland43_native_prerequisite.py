"""Read-only distinct Woodland geometry + exact prior43/core review inputs.
Never changes old/Pith scope, installs or enables providers, mounts a world,
or approves native gameplay. Optional temp extraction tests actual Java reader."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,re,subprocess
from verify_full43_native_prerequisite import review as pith_review,h,canon,need
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[2]
def java_maps():
    raw=(HERE/'Woodland43NativeRoster.java').read_text()
    def get(name):
        part=raw.split('Map<String,String> '+name+'=Map.ofEntries(',1)[1].split(' );',1)[0]
        pairs=re.findall(r'Map.entry\("([^"]+)","([0-9a-f]{64})"\)',part);need(len(pairs)==len(dict(pairs)),'duplicate native woodland roster pin');return dict(pairs)
    return re.search(r'REVIEW_STAGE="([0-9a-f]{64})"',raw).group(1),get('PINS'),get('REGIONS')
def review(bundle,core,geometry,evidence,java_cp=None,java='java'):
    prior=pith_review(bundle,core,evidence);stage,pins,regions=java_maps();pp=prior['sourcePins']
    need(stage==h(canon(['ORIGINS-STAGE33-FULL43-WOODLAND-REVIEW-SCOPE-V1',pins])) and stage!=prior['candidateReviewStage'] and len(regions)==84 and pins['geometry']!=pp['geometry'],'wrong distinct woodland scope')
    need(h(canon({'region/'+n:v for n,v in regions.items()}))==pins['geometryRegions'] and pins['providerSourceReview']==pp['composed'] and pins['providerPackset']==pp['providerPackset'] and pins['core']==pp['core'],'wrong shared immutable provider/core source or woodland region census')
    def load(n,k):
        raw=(evidence/n).read_bytes();need(h(raw)==pins[k],'wrong exact woodland proof '+n);return json.loads(raw)
    guard=load('Dec22-Woodland-Provider-Guard-Recheck-OFF.json','providerGuardProof');dung=load('Dec22-Woodland-Dungeon-Retention-OFF.json','dungeonRetentionProof')
    native=load('Macro-Woodland-Dec22-native-OFF.json','woodlandNativeProof');top=load('Macro-Woodland-Dec22-topology-OFF.json','woodlandTopologyProof');codec=load('Macro-Woodland-Dec22-codec-OFF.json','woodlandCodecProof')
    need(guard['archive']==dung['candidateSha256']==native['archive']==top['archive']==codec['archive']==pins['geometry'] and guard['physicalHuntBeds']==72 and guard['nativeProtectedHabitatRawCells']==19141 and guard['nativeProviderRawStatesExact']==276 and dung['uniqueRawCells']==3062 and dung['nativePositiveEggRays']==162 and dung['baselineSha256']==pins['historicalGeometry'],'wrong woodland independent native retention audit')
    need(guard['runtimeActivated'] is guard['stage33AuthorityRepinned'] is guard['visualApproval'] is dung['activation'] is dung['approval'] is dung['actualNativeBattle'] is native['runtimeActivated'] is top['runtimeActivated'] is codec['runtimeActivated'] is codec['nativePlayed'] is False,'unexpected active or played assertion')
    need(top['actualTreeCount']==1060 and top['actualNativeNewTreeVoxels']==168477 and top['allPrior42Habitat144Broad18Macro32Preserved'] is True,'wrong actual woodland topology')
    need(h(geometry.read_bytes())==pins['geometry'],'wrong exact woodland native archive')
    with ZipFile(geometry) as g:
        expected={'geometry-receipt.json','README.txt'}|{'region/'+n for n in regions}
        need(len(g.namelist())==len(expected) and set(g.namelist())==expected,'wrong exact pure woodland geometry roster')
        raw=g.read('geometry-receipt.json');need(h(raw)==pins['geometryReceipt'],'wrong woodland geometry receipt');r=json.loads(raw)['regions'];need({k[7:]:v['sha256'] for k,v in r.items()}==regions,'wrong compiled woodland region pins')
        for n,d in regions.items():need(h(g.read('region/'+n))==d,'changed actual Woodland region '+n)
        actual=None
        if java_cp:
            with TemporaryDirectory(prefix='origins-woodland43-detached-native-') as t, ZipFile(bundle) as z:
                root=Path(t);(root/'datapacks').mkdir(mode=0o700);(root/'region').mkdir(mode=0o700)
                (root/'datapacks'/prior['separateCore']).write_bytes(core.read_bytes())
                for n in z.namelist():
                    if n.startswith('REVIEW_ONLY/Providers/'):(root/'datapacks'/Path(n).name).write_bytes(z.read(n))
                for n in regions:(root/'region'/n).write_bytes(g.read('region/'+n))
                actual=subprocess.check_output([java,'-Xmx512m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',java_cp,'origins.nativeproof.Woodland43NativeInventoryTest',str(root)],text=True,timeout=180).strip()
                need('PASS actual Woodland 84 regions with separate core + 43 exact providers' in actual,'actual native woodland reader refused')
    return dict(schema='origins/woodland43-native-prerequisite-review/1',candidateReviewStage=stage,sourcePins=pins,priorPithReviewStage=prior['candidateReviewStage'],initialRegions=84,providerFiles=43,sourceFileCount=44,separateCore=prior['separateCore'],orderedFilePacks=prior['orderedFilePacks'],coreFunctions=prior['coreFunctions'],providerFunctions=prior['providerFunctions'],officialSyntaxFunctions=prior['officialSyntaxFunctions'],physicalHuntBeds=72,nativeProtectedHabitatRawCells=19141,nativeProviderRawStatesExact=276,dungeonRawCells=3062,nativePositiveEggRays=162,artOverlayIncluded=False,lockbankDormantUnderCoreInertReview=True,detachedNativeReadback=actual,nativeLoadedRegistryObserved=False,nativeHostRegistered=False,stage33AuthorityRepinned=False,serverStarted=False,nativeGameplayProven=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--bundle',required=True,type=Path);p.add_argument('--core',required=True,type=Path);p.add_argument('--geometry',required=True,type=Path);p.add_argument('--evidence',type=Path,default=WORLD/'qa/evidence');p.add_argument('--java-cp');p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(review(a.bundle,a.core,a.geometry,a.evidence,a.java_cp,a.java),indent=2,sort_keys=True))
