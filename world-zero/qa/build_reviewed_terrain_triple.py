"""Compose an independent private three-realm option from the exact reviewed pair."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from build_reviewed_terrain_pair import (
    ROOT, WORLD, HOSTED, CHANGED_RECEIPTS, digest, need, chunks, parse_chunk, proof_pair,
    compile_runtime, pack_rehearsal, SERVER_SHA256,
)
from build_exploration_save import zip_item
from verify_anvil_with_minecraft import audit

REGION = 'region/r.4.-2.mca'
CANDIDATE = '4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
GALE_ZIP = 'c85a2313e388ae3788a37bfe8189ef6a4251fbc0af35c8ba4f41deb2e1b699a4'
GALE_NATIVE = '2fd2d667e6de77be18b98439e429a98c96a51a97ab38c8a163f9bad98fe2d4fd'
GALE_EVIDENCE = '5f0fbd07864fcb20372442488a1f90041e8c9f21e4c83d2db0d9409fc4e63019'
PAIR_NATIVE = {
    'iceglass_calving_shoulder': ('iceglass_native','621887d7003e15bac650f2221b0b21ffdc00cdade0fb0359ee8b145d3a0845a6'),
    'ashen_crown_collapse': ('ashen_native','1efc93da5b3efb933977f0d9f740acba820773b5e679ba061317d6e17a83a809'),
}
PIN = ROOT/'qa/private_terrain_triple.json'


def json_bytes(value):
    return (json.dumps(value, indent=2) + '\n').encode()


def reviewed_galespine(package, native):
    need(digest(package)==GALE_ZIP and digest(native)==GALE_NATIVE,
         'need the exact independently reviewed Galespine geometry and native contour')
    with ZipFile(package) as z:
        raw=z.read(REGION)
        evidence=z.read('Galespine-Lee-Spall-Evidence.json')
    need(sha256(raw).hexdigest()==CANDIDATE and sha256(evidence).hexdigest()==GALE_EVIDENCE,
         'Galespine region/geometry evidence mismatch')
    geom=json.loads(evidence)
    live=json.loads(native.read_bytes())
    need(live['sourceZipSha256']==geom['hosted_rehearsal_sha256']==HOSTED
         and live['scope']=='galespine-lee-spall-only'
         and live['checks']['galespineLeeSpall']['candidateRegionSha256']==CANDIDATE,
         'Galespine native result not tied to the same hosted world and region')
    return raw,geom


def overlay(pair_geometry, output, raw, evidence):
    with ZipFile(pair_geometry) as src, ZipFile(output,'x') as dst:
        old=src.read(REGION)
        need(sha256(old).hexdigest()==evidence['source_region_sha256'],
             'the reviewed pair changed the original Galespine region')
        original,candidate=(chunks(Path(REGION).name,data) for data in (old,raw))
        target=tuple(evidence['changed_native_chunk'])
        need(original.keys()==candidate.keys() and len(original)==204
             and {p for p in original if original[p]!=candidate[p]}=={target},
             'original chunk membership or unchanged chunk bytes differ')
        before=parse_chunk(original[target],*target)
        # Only this pinned vanilla candidate needs moss outside the normal
        # dry authoring whitelist; do not widen any other parser input.
        after=parse_chunk(candidate[target],*target,extra_dry={'moss_block'})
        added={}
        cx,cz=target
        for (x,y,z),block in after.items():
            if before.get((x,y,z))!=block:
                need((x,y,z) not in before,'original terrain replaced')
                added[16*cx+x,y,16*cz+z]=block.removeprefix('minecraft:')
        need(before.keys()<=after.keys(),'original terrain removed')
        expected={(x,y,z):block for x,y,z,block in evidence['added_blocks']}
        need(len(added)==42 and added==expected,
             'exact Galespine air-to-solid coordinate/material delta not reproduced')
        receipt=json.loads(src.read('geometry-receipt.json'))
        receipt['regions'][REGION]['sha256']=CANDIDATE
        receipt['regions'][REGION]['dry_blocks']+=42
        receipt['dry_blocks']+=42
        for member in src.namelist():
            value=(raw if member==REGION else json_bytes(receipt)
                   if member=='geometry-receipt.json' else src.read(member))
            zip_item(dst,member,value)


def compare(pair_save, geometry, meta, triple):
    with ZipFile(pair_save) as before, ZipFile(triple) as after, ZipFile(geometry) as anvil:
        a,b=before.namelist(),after.namelist()
        need(len(set(a))==len(a)==len(b)==len(set(b)) and set(a)==set(b),
             'unexpected rehearsal member change')
        changed={n for n in a if before.read(n)!=after.read(n)}
        need(changed==CHANGED_RECEIPTS|{f'{WORLD}/{REGION}'},
             'unexpected rehearsal bytes changed: '+str(sorted(changed)))
        packs=[n for n in a if '/datapacks/' in n]
        need(len(packs)==18,'wrong runtime pack family')
        regions=[n for n in a if n.startswith(WORLD+'/region/')]
        need(len(regions)==42 and all(after.read(n)==anvil.read(n.removeprefix(WORLD+'/'))
                                     for n in regions),'save differs from native-parsed Anvil')
        trial=json.loads(after.read('Trial-Verification.json'))
        src=json.loads(after.read('World-Region-SHA256.json'))
        need(trial['verified_native_parser'] is True and trial['all_default_gates_unarmed'] is True
             and trial['region_sha256']==src['source_archive_sha256']==digest(geometry)
             and after.read('Region-Preview-Verification.json')==meta.read_bytes(),
             'official runtime and geometry proof lineage differs')
        return len(packs)


def build(args):
    need(digest(args.server_jar)==SERVER_SHA256,'exact official server digest required')
    pair=proof_pair(args.hosted,args.pair_geometry,args.pair_meta,args.pair_rehearsal)
    for flag,(arg,sha) in PAIR_NATIVE.items():
        need(digest(getattr(args,arg))==sha,'independent native receipt mismatch: '+flag)
        pair['checkedFeatures'][flag]['standaloneNativeContourReceiptSha256']=sha
    raw,gale=reviewed_galespine(args.galespine_geometry,args.galespine_native)
    out=args.output
    out.mkdir(parents=False,exist_ok=False)
    geometry=out/'ORIGINS-Private-Reviewed-Terrain-Triple-Geometry.zip'
    overlay(args.pair_geometry,geometry,raw,gale)
    audit(geometry,args.java,args.server_jar)
    meta=out/'Region-Preview-Verification.json'
    meta_doc=json.loads(args.pair_meta.read_bytes())
    meta_doc['sha256']=digest(geometry)
    meta_doc['dry_blocks']+=42
    # Existing semantic path proofs stay exactly as in the approved pair.
    meta_doc['galespine_lee_spall']=gale
    meta.write_bytes(json_bytes(meta_doc))
    src=args.evidence_root
    runtime=out/'runtime'
    compile_runtime(src/'landmarks',src/'neutral',args.dungeons,args.catalog,runtime,
                    core=args.core,java=args.java,server_jar=args.server_jar,evidence_root=src,region_proof=meta)
    save=out/'ORIGINS-Private-Reviewed-Terrain-Triple-Rehearsal.zip'
    pack_rehearsal(geometry,meta,runtime/'ORIGINS-Private-Canonical-Runtime.zip',save,args.java,args.server_jar,include_lifecycle_note=True)
    pack_count=compare(args.pair_rehearsal,geometry,meta,save)
    reviewed={'geometrySha256':digest(geometry),'rehearsalSha256':digest(save)}
    need(reviewed==json.loads(PIN.read_bytes()),'triple outputs differ from the independently pinned build')
    for flag,(arg,_) in PAIR_NATIVE.items():
        (out/(flag+'-Native-Contour.json')).write_bytes(getattr(args,arg).read_bytes())
    (out/'galespine_lee_spall-Native-Contour.json').write_bytes(args.galespine_native.read_bytes())
    return {'schema':'origins/private-reviewed-terrain-triple/1', **reviewed,
            'sourceZipSha256':HOSTED,'reviewedPairRehearsalSha256':pair['assembledRehearsalSha256'],
            'canonicalRuntimePacksUnchanged':pack_count,'unchangedRegionFilesVsHosted':39,
            'unchangedCanonicalPathWitnesses':True,'airToSolidBlocksVsHosted':4374,
            'removedOrReplacedBlocks':0,'fullOfficialAnvilParser':True,'officialRuntimeParser':True,
            'defaultWorldChanged':False,'gameplayServerStarted':False,'authenticatedClientTested':False,
            'checkedFeatures':{**pair['checkedFeatures'],'galespine_lee_spall':{
                'realm':'zapdos','region':Path(REGION).name,'nativeChangedChunks':1,'addedBlocks':42,
                'sameRegionBytesAsIndividuallyReviewedCandidate':True,'regionSha256':CANDIDATE,
                'standaloneNativeContourReceiptSha256':GALE_NATIVE,
                'standaloneGeometryReceiptSha256':GALE_EVIDENCE}}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('hosted','pair-geometry','pair-meta','pair-rehearsal','galespine-geometry',
                'galespine-native','iceglass-native','ashen-native','evidence-root','dungeons','catalog','core','server-jar','output'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--java',default='java')
    args=parser.parse_args()
    result=build(args)
    (args.output/'Private-Reviewed-Terrain-Triple-Proof.json').write_bytes(json_bytes(result))
    print(json_bytes(result).decode(),end='')


if __name__=='__main__':
    main()
