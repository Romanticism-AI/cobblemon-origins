"""Separate 02c physical starters + latest Cook alternative, all 29 disabled."""
from argparse import ArgumentParser
from collections import Counter
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,re
import build_staged_v3_regional_world as prior
import atomic_regional_cook_exchange as atomic
from stormfern_usable_repair_reserve import read,bundle,js,need

GEOMETRY='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
REVIEW='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
ORIGINAL='911ec3a8538c33ddd59457353513f263d9326c0d8831822be959afbfa3ec7a63'
GLOBAL='45c97641fe185f591eabac75f35515686494c7505f268f4e47e597ec159fcdde'
REGIONAL='dbdba60d7f38764a94484562f59f12a29a64002b8bb4ee87753b2d9537fae4c2'
CODEC='9a5d32e7cf31b413d3b03a1d7736ed4123191a2ceef977ee15443cb7c6189093'
LEVEL='ab561d780e9418d3e9831d14c5a99115f264c5b4a442d264bf3e42df615970d6'
WORLD='ORIGINS-Staged-Physical-Starters-Cook-OFF/'


def predicate_signature(packs):
    out=Counter();pat=re.compile(r'\b(if|unless) block\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)')
    for name,raw in packs.items():
        f=read(raw,prior.source.current.c.sha(raw))
        for k,v in f.items():
            if not k.endswith('.mcfunction'):continue
            for line in v.decode().splitlines():
                for m in pat.finditer(line):out[name,k,*m.groups()]+=1
    return out

def assemble(geometry,review,original,expanded,canonical,routes,regional,codec,java,server):
    sha=prior.source.current.c.sha
    need(tuple(sha(x) for x in (geometry,review,original,expanded,canonical,routes,regional,codec))==(GEOMETRY,REVIEW,ORIGINAL,prior.source.EXPANDED,prior.source.current.CURRENT,GLOBAL,REGIONAL,CODEC),'exact physical starter sources/proofs required')
    new=read(review,REVIEW);old=read(original,ORIGINAL);exp=read(expanded,prior.source.EXPANDED);rt=read(canonical,prior.source.current.CURRENT)
    names=prior.ORDERED_PACKS;newp={k:new[prior.source.current.c.REVIEW+k] for k in names};oldp={k:old[prior.source.current.c.REVIEW+k] for k in names};man=prior.source.current.c.manifest(new)
    need(tuple(sorted(man))==names and man==json.loads(new['Compatibility-Proof.json'])['members'],'new exact reviewed pack roster differs')
    need(predicate_signature(newp)==predicate_signature(oldp),'new Cook alternative changed geometry block predicates')
    r,g,c=map(json.loads,(routes,regional,codec));need(r['geometry']==GEOMETRY and r['allSignedDistancesPreserved'] is True and r['preservedSignedDistances']==42,'wrong all-42 signed proof')
    need(g['geometry']==GEOMETRY and g['optionalReview']==ORIGINAL and g['status']=={'exact':1482,'changed':0} and g['fixedOccurrences']==1983,'wrong exact predecessor guard proof')
    need(c['archive']==GEOMETRY and c['decodedChunks']==16739 and c['decodedDryBlocks']==48571526 and c['decodedSections']==35584 and c['officialRegionFileNBTBlockStateCodec'] is True,'wrong official native physical source proof')
    srcpacks={Path(k).name:v for k,v in exp.items() if k.startswith(prior.source.WORLD+'datapacks/') and k.endswith('.zip')};canonpacks={Path(k).name:v for k,v in rt.items() if k.startswith('datapacks/') and k.endswith('.zip')}
    need(srcpacks==canonpacks and len(srcpacks)==18 and exp['Canonical-Source-Verification.json']==rt['Trial-Verification.json'],'existing source 18 pack provenance changed')
    need(newp[prior.source.current.ROOM]==srcpacks[prior.source.current.ROOM],'current room authority lost')
    level,spawn=prior.staged_level(exp[prior.source.WORLD+'level.dat']);need(sha(level)==LEVEL,'prior staged metadata exact bytes lost')
    # The original staged native parser retains its old exact 29-only
    # count gate; same ordered pack IDs/level metadata, independent actual
    # latest standalone pack dependency audit below.
    native=prior.native_parser(level,spawn,oldp,java,server)
    with TemporaryDirectory(prefix='origins-starters-atomic-actual-packs-') as d:
        paths=[]
        for k in names:
            p=Path(d)/k;p.write_bytes(newp[k]);paths.append(p)
        functions,tags,refs=prior.inspect(paths)
    need((functions,tags,refs)==(1396,3,2228),'actual latest standalone pack references changed')
    load=prior.load_gate_audit(newp)
    with ZipFile(BytesIO(geometry)) as z:
        meta=json.loads(z.read('geometry-receipt.json'));regions={k:z.read(k) for k in meta['regions']}
    need(len(regions)==55 and all(sha(v)==meta['regions'][k]['sha256'] for k,v in regions.items()) and meta['terrain_chunks']==16739 and meta['dry_blocks']==48571526,'exact physical combined region inventory mismatch')
    proof={'schema':'origins/staged-physical-starters-atomic-cook-29-disabled/1','geometry':GEOMETRY,'optionalReview':REVIEW,'priorGeometryPredicateReview':ORIGINAL,
       'sourceExpandedV3':prior.source.EXPANDED,'sourceCanonical18':prior.source.current.CURRENT,'sourceLevelDatSha256':prior.SOURCE_LEVEL,'stagedLevelDatSha256':LEVEL,'priorStagedLevelDatBytesExact':True,
       'enabled':['vanilla'],'orderedDisabled':['file/'+k for k in names],'packs':man,'regions':{k:sha(v) for k,v in sorted(regions.items())},'spawn':spawn,'allRuntimeGatesOff':True,
       'identicalAbsoluteAndRelativeBlockPredicateSignatures':True,'priorExactAbsoluteGuardsTransferred':1482,'priorExactAbsoluteOccurrencesTransferred':1983,'preservedSignedDistances':42,
       'nativeGeometryCodec':c,'loadAudit':load,'nativeMetadataOriginalOrderedListWitness':native,'realLatestPackAudit':{'functions':functions,'tags':tags,'references':refs,'fieldSignsSyntaxAdapterInstalled':False},
       'nativeCraftObserved':False,'crossSaveXpCrashAtomic':False,'noScoreboardOrPlayerState':True,'visualApproval':False,'runtimeActivated':False,'eulaAccepted':False,'serverStarted':False,'mountAuthorized':False,'installationPerformed':False,'notAPlayableRelease':True}
    files={WORLD+'region/'+Path(k).name:v for k,v in regions.items()};files.update({WORLD+'datapacks/'+k:v for k,v in newp.items()});files[WORLD+'level.dat']=level
    files['STAGED-Review-Proof.json']=js(proof);files['Canonical-Source-Verification.json']=rt['Trial-Verification.json'];files['PROOFS/Native-Codec.json']=codec;files['PROOFS/Global-Routes.json']=routes;files['PROOFS/Regional-Guards.json']=regional
    files['README.txt']=b'OFF staged physical starters + Cook alternative review. 29 exact providers physically staged but all disabled, only vanilla enabled. No EULA, server, scoreboard, native transaction, install or visual approval.\n'
    raw=bundle(files);out=read(raw,sha(raw));need(set(out)==set(files) and all(out[k]==v for k,v in files.items()),'staged archive native payload changed')
    return raw,proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','review','original','expanded','canonical','routes','regional','codec','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',required=True);a=p.parse_args();raw,proof=assemble(*(getattr(a,k).read_bytes() for k in ('geometry','review','original','expanded','canonical','routes','regional','codec')),a.java,a.server)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':prior.source.current.c.sha(raw),**proof},sort_keys=True))
