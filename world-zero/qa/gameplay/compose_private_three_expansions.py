"""Exact combined original Rimefold, Splitreed and Kilnward; NO launch path."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_two_banks import (PINS, GEOMETRY, RIME_REGION, SPLIT_REGION,
    NATIVE_PROOFS, differential, need, sha, dump, zip_item, audit)
from stage_splitreed_native import SOURCE, WORLD, prepare

KILN_REGION='region/r.-3.4.mca'
KILN_ARCHIVE='bfbccb13f94b0ab462b0e1385d962322d8c306263d9c450fb7b67bcf5f0cf731'
KILN_BEFORE='f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'
KILN_AFTER='31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2'
KILN_PROOF='e2da074ca8293a7a5c72e3c98735b7ea521ee380f29f0ece33ba5da49a6f88b0'
KILN_NATIVE='dac9fa5add2f3562439bd1c8ce53151b8332df3d4a4e8aeb61bae92c41f8b290'
DUAL_NATIVE='b5713108a0f0e739054b59c78cfa4cb482cf7398621b5446033c71a15a6f7c9b'
SIGN='ORIGINS-Field-Signs-OFF.zip'
MANIFEST='Three-Expansion-Offline-Proof.json'
GUARD='Three-Expansion-Offline-Only.json'
LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
OPTIONS={**PINS,KILN_REGION:(KILN_ARCHIVE,KILN_BEFORE,KILN_AFTER,KILN_PROOF,
                           'Kilnward-Fumarole-Proof.json',8653,43885,46)}
ISOLATED_NATIVE={**NATIVE_PROOFS,KILN_REGION:KILN_NATIVE}

def staged(a,heights,stage_dir,server_jar):
    """Confirm actual staged bytes: do not start server or supply EULA."""
    hashes=json.loads(a.read('World-Region-SHA256.json'))
    trial=json.loads(a.read('Trial-Verification.json'))
    need(hashes['source_archive_sha256']==GEOMETRY and set(hashes['regions'])==set(heights),'geometry/source receipt drift')
    manifest=trial['pack_sha256']
    true_manifest={n.rsplit('/',1)[-1]:sha(a.read(n)) for n in a.namelist() if n.startswith(WORLD+'/datapacks/')}
    need(manifest==true_manifest and len(manifest)==18 and SIGN in manifest,'original pack manifest drift')
    level=a.read(WORLD+'/level.dat')
    need(sha(level)==LEVEL,'unexpected original level metadata')
    prepare(Path(a.filename),stage_dir,server_jar)
    folder=stage_dir/WORLD
    for name,raw in heights.items():
        expected=hashes['regions'][name]
        old=a.read(WORLD+'/'+name)
        target=folder/name
        need(sha(old)==sha(target.read_bytes())==expected,'staged canonical region differs')
        if name in OPTIONS:
            need(expected==OPTIONS[name][1] and sha(raw)==OPTIONS[name][2],'unreviewed staged replacement')
            target.write_bytes(raw)
        else:
            need(sha(raw)==expected,'unexpected fourth changed region')
    actual={str(p.relative_to(folder)):sha(p.read_bytes()) for p in (folder/'region').iterdir()}
    need(actual=={n:sha(b) for n,b in heights.items()},'staged region set does not match exact offline geometry')
    unchanged=sum(actual[n]==v for n,v in hashes['regions'].items())
    need(unchanged==39,'expected 39 untouched original regions')
    drypacks={p.name:sha(p.read_bytes()) for p in (folder/'datapacks').iterdir()}
    need(drypacks=={k:v for k,v in manifest.items() if k!=SIGN},'17 canonical Vanilla packs must be exact')
    need((folder/'level.dat').read_bytes()==level and (stage_dir/'source.sha256').read_text().strip()==SOURCE,
         'changed world metadata or staged source pin')
    need(not any(p.exists() for p in (stage_dir/'eula.txt',stage_dir/'logs',folder/'session.lock',folder/'playerdata')),
         'refusing to package a started or played server')
    # Keep the staged compare physically inert, even if a folder is misidentified.
    (stage_dir/'server.jar').unlink()
    summary=dict(originalRegionCount=42,literalUnchangedRegions=unchanged,stagedRegionHashes=actual,
        stagedVanillaCanonicalPacks=drypacks,retainedRuntimePackCount=17,sourceCobblemonPackExcluded=SIGN,
        originalLevelDatSha256=LEVEL,unchangedLevelDat=True,noStagedServerJar=True,eulaAccepted=False,
        newLaunchAuthority=False,serverStarted=False,noRuntimeAuthority=True)
    with (stage_dir/GUARD).open('xb') as f:f.write(dump(summary))
    return summary

def compose(geometry,archive,rimefold,splitreed,kilnward,java,server_jar,out_geometry,out_overlay,out_receipt,dry_stage):
    need(sha(geometry.read_bytes())==GEOMETRY and sha(archive.read_bytes())==SOURCE,'not the immutable reviewed-six originals')
    replacements={}; evidence={}
    with ZipFile(geometry) as o, ZipFile(archive) as a:
        meta=json.loads(o.read('geometry-receipt.json'))
        receipt=json.loads(a.read('World-Region-SHA256.json'))
        need(len(meta['regions'])==42 and set(meta['regions'])==set(receipt['regions']) and
             receipt['source_archive_sha256']==GEOMETRY,'old world lineage or region set changed')
        regions={name:o.read(name) for name in meta['regions']}
        for n,raw in regions.items():
            need(sha(raw)==meta['regions'][n]['sha256']==receipt['regions'][n]
                 and raw==a.read(WORLD+'/'+n),'source Anvil is inconsistent across exact inputs')
        for name,file in ((RIME_REGION,rimefold),(SPLIT_REGION,splitreed),(KILN_REGION,kilnward)):
            package,before,after,local_proof,label,*count=OPTIONS[name]
            need(sha(file.read_bytes())==package,'nonexact original expansion '+name)
            with ZipFile(file) as z:
                need(len(z.namelist())==2 and set(z.namelist())=={name,label},'unexpected artifact members')
                raw=z.read(name)
                need((sha(regions[name]),sha(raw),sha(z.read(label)))==(before,after,local_proof),'unexpected expansion ancestry')
            diff=differential(name,regions[name],raw,expected=tuple(count))
            evidence[name]=dict(**diff,sourceRegion=before,candidateRegion=after,isolatedOverlay=package,
                                isolatedProof=local_proof,isolatedNativeReceipt=ISOLATED_NATIVE[name])
            row=meta['regions'][name]
            row.update(sha256=after,chunks=row['chunks']+diff['added_chunks'],
                       dry_blocks=row['dry_blocks']+diff['added_blocks'])
            meta['terrain_chunks']+=diff['added_chunks']
            meta['dry_columns']+=diff['new_columns']
            meta['dry_blocks']+=diff['added_blocks']
            replacements[name]=raw
        heights={**regions,**replacements}
        need({k for k in heights if heights[k]!=regions[k]}==set(OPTIONS),'added or missing replacement')
        with ZipFile(out_geometry,'x') as out:
            for name,raw in sorted(heights.items()):zip_item(out,name,raw)
            zip_item(out,'geometry-receipt.json',dump(meta))
            zip_item(out,'README.txt',b'Private geometry-only three expansion review. No live save, pack, or launcher.\n')
        audit(out_geometry,java,server_jar)
        dry=staged(a,heights,dry_stage,server_jar)
    proof=dump(dict(schema='origins/private-three-expansion-offline/1',sourceGeometry=GEOMETRY,
        sourceRehearsal=SOURCE,geometrySha256=sha(out_geometry.read_bytes()),officialMojangOfflineDecode=True,
        combinedNativePlayVerified=False,originalRimefoldNoTalus=True,dualOnlyNativeReceipt=DUAL_NATIVE,
        changedRegions=evidence,disposableCompare=dry))
    with ZipFile(out_overlay,'x') as out:
        for name,raw in sorted(replacements.items()):zip_item(out,name,raw)
        zip_item(out,MANIFEST,proof)
    with out_receipt.open('xb') as f:f.write(proof)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('geometry','archive','rimefold','splitreed','kilnward','server-jar','out-geometry','out-overlay','out-receipt','dry-stage'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',required=True)
    compose(**vars(p.parse_args()))
