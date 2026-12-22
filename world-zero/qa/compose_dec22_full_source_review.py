"""Complete source-material review (OFF), including separate canonical core.
No level.dat, native activation, art title migration or signed deployment.
Gameplay provider digest excludes the optional visual data registry explicitly.
"""
from argparse import ArgumentParser
from zipfile import ZipFile,ZIP_STORED
from pathlib import Path
from compose_dec22_off_alpha_review import h,js,need,read,members,put,HIST33,OVERLAY,PACKSET,ROOM
import json
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
MAP='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
GUARDS='08fc483cfecf12aedb0920a4622daee2ba4f426dc69942fccc781b955969c8ad'
DUNGEONS='3e14603d667f377f3b437f43e0fb2970d016f3217ab56c65ff4031e989bd68a3'
TOPO='fa6d2db43f56aadd17639a15f3d13636844a41d763093eaf8d60f51bbf5fb782'
ART='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
TRIMS='211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1'
ART_PROOF='7d21b0cbce6041d9c52a52954c0a354c76e78f9f6589eea7361f2a5b1d227951'
CORE_NAME='ORIGINS-World-Zero-1.21.1.zip'
def build(historical,overlay,core,geometry,guards,dungeons,topology,art,trims,art_proof,out):
    orig,old=members(historical,HIST33,'Review-Proof.json');q,new=members(overlay,OVERLAY,'Compatibility-Proof.json')
    need(len(old)==33 and len(new)==11 and set(old)&set(new)=={ROOM} and q['full43CompositionAudited'] is True,'wrong gameplay review')
    packs={**old,**new};pins={k:h(v) for k,v in sorted(packs.items())}
    need(pins==q['expectedCandidate43Members'] and h(js(pins))==PACKSET,'wrong exact 43 packset')
    core_raw=read(core,CORE);terrain=read(geometry,MAP);visual=read(art,ART);registry=read(trims,TRIMS);v=json.loads(read(art_proof,ART_PROOF))
    g=json.loads(read(guards,GUARDS));d=json.loads(read(dungeons,DUNGEONS));t=json.loads(read(topology,TOPO))
    need(g['archive']==d['candidateSha256']==t['archive']==MAP and g['nativeProtectedHabitatRawCells']==19141 and g['nativeProviderRawStatesExact']==276 and d['uniqueRawCells']==3062 and d['nativePositiveEggRays']==162,'actual old guard witness not exact')
    need(g['runtimeActivated'] is False and d['activation'] is False and t['runtimeActivated'] is False,'unexpected activation')
    with ZipFile(core) as z:
        core_functions=sum(n.endswith('.mcfunction') for n in z.namelist())
        need(core_functions==4139,'unexpected exact core')
        tick=z.read('data/origins_zero/function/tick.mcfunction')
        need(tick.splitlines()[0]==b'execute unless score #build owz_state matches 2 run return 0','core importer boundary changed')
    with ZipFile(geometry) as z:
        rec=json.loads(z.read('geometry-receipt.json'));regions=rec['regions']
        need(len(regions)==84,'unexpected exact native region roster')
        for name,p in regions.items():need(h(z.read(name))==p['sha256'],'wrong region bytes '+name)
    files={CORE_NAME:CORE,**pins}
    ordered=[CORE_NAME,*sorted(pins)]
    # This is a source review manifest, NOT the native signed deployment permit.
    # The trim registry is intentionally outside the 44-file gameplay/core roster.
    manifest={'schema':'origins/dec22-full-source-review/1','geometry':MAP,'gameplayProviderPackset':PACKSET,'historical33':HIST33,'full43Overlay':OVERLAY,'core':CORE,'sourceGameplayFiles':files,'candidateFileOrder':ordered,'regionHashes':{n:p['sha256'] for n,p in sorted(regions.items())},'visualResourcePack':ART,'optionalVisualRegistryDatapack':TRIMS,'resourceRegistryProof':ART_PROOF,'oldHabitatProviderGuardProof':GUARDS,'dungeonRawProof':DUNGEONS,'woodlandTopologyProof':TOPO,'officialParser':q['officialOfflineParser'],'nativeSelectedDeploymentPermit':False,'lockbankLegacyProviderHeldBecauseCoreBuildMustRemainZero':True,'optionalTrimRegistryNotIncludedInGameplayPackset':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'nativeClientObserved':False,'visualApproval':False}
    with ZipFile(out,'x') as z:
        put(z,'REVIEW_ONLY/Geometry-Native-OFF.zip',terrain,ZIP_STORED)
        put(z,'REVIEW_ONLY/Core/'+CORE_NAME,core_raw,ZIP_STORED)
        for name,raw in sorted(packs.items()):put(z,'REVIEW_ONLY/Providers/'+name,raw,ZIP_STORED)
        put(z,'REVIEW_ONLY/Art/ORIGINS-376-Complete-Visual-Review-OFF.zip',visual,ZIP_STORED)
        put(z,'REVIEW_ONLY/Art/ORIGINS-11-Trim-Registry-Review-OFF.zip',registry,ZIP_STORED)
        put(z,'REVIEW_ONLY/Source-Review-Manifest.json',js(manifest)+b'\n')
        put(z,'README.txt',b'SOURCE REVIEW ONLY. Do not install this archive as a world. Includes exact core, 43 provider ZIPs, native geometry, separately optional art and trim registry. No level.dat, no signed active runtime or key. Keep old core #build unarmed; Lockbank legacy provider must remain dormant pending independent new native provider review. Optional trim registry changes actual loaded file roster and must be separately approved. Vanilla parser substitutions were syntax-only; actual Cobblemon entity selectors are unchanged.\n')
    return {'archive':h(out.read_bytes()),'manifestSha256':h(js(manifest)),**manifest}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('historical','overlay','core','geometry','guards','dungeons','topology','art','trims','art_proof','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
