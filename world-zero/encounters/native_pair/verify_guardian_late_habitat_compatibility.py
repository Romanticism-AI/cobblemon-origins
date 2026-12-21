"""Independent arena geometry comparison after late optional habitat construction.

No runtime admission, activation or boss/species approval is produced.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from verify_guardian_multi_full_map import ROOM, MAPS, REGIONS, need, sha
from verify_guardian_multi_arena import LAYOUT, proof

STARTERS='c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be'
LATE={
    'warm-lee-v3':'9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc',
    'bagon-v3':'02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979',
    'training-terrace-v1':'264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d',
    'commercial-shelf-v1':'31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9',
    'frozen-seep-v2':'9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc',
}

def verify(canonical,prior_path,archive,revision):
    need(revision in LATE and sha(archive.read_bytes())==LATE[revision],'exact separate late geometry required')
    raw=prior_path.read_bytes();need(sha(raw)==STARTERS,'exact prior physical starters proposal required')
    prior=json.loads(raw)
    need(prior['mapGeometrySha256']==MAPS['V3-PHYSICAL-STARTERS'] and prior['priorRoomManifestSha256']==ROOM,'crossed prior proposal scope')
    layout={site:(*row[:5],REGIONS[site]) for site,row in LAYOUT.items()}
    with ZipFile(archive) as z:
        need(len(z.namelist())==len(set(z.namelist())),'ambiguous archive')
        # Independently derive every retreat, ray and voxel from exact native bytes.
        current=json.loads(json.dumps(proof(canonical,None,layout=layout,read_region=lambda f:z.read('region/'+f))))
    old={r['site']:r for r in prior['rows']}
    for r in current['rows']:
        base=old[r['site']]
        for field in ('region','regionSha256','guardian','support','first','second','combine','retreats','rays','witnesses'):
            need(r[field]==base[field],f'{r["site"]} changed reviewed {field}')
    n=sum(len(r['witnesses']) for r in current['rows']);need(n==1038,'incomplete exact witnesses')
    return dict(schema='origins/late-habitat-arena-compatibility/1',geometry=LATE[revision],revision=revision,
        earlierGeometry=MAPS['V3-PHYSICAL-STARTERS'],earlierManifest=STARTERS,exactRegions=len(current['rows']),
        exactWitnesses=n,exactRetreats=sum(len(x['retreats']) for x in current['rows']),
        exactRays=sum(len(x['rays']) for x in current['rows']),actualNativeBattle=False,newMapAuthority=False,
        visualApproval=False,nativeInstallation=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('canonical','prior','archive','out'):p.add_argument(k,type=Path)
    p.add_argument('--revision',choices=LATE,required=True);a=p.parse_args()
    out=verify(a.canonical,a.prior,a.archive,a.revision)
    with a.out.open('x') as f:json.dump(out,f,indent=2);f.write('\n')
    print(a.revision,out['exactRegions'],out['exactWitnesses'])
