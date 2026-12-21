"""Independent full V1/V3 arena proposal review; old room manifest remains immutable."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from verify_guardian_multi_arena import LAYOUT,MANIFEST,proof

ROOM='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
MAPS={
 'V1':'860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06',
 'V3':'f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a',
 'V3-PHYSICAL':'9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b',
 'V3-PHYSICAL-STARTERS':'02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7',
 'V3-PHYSICAL-COMMERCIAL':'31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9',
}
REGIONS={
 'moraine':'fd8e057b7fd263388bf6aaa2219399c16a00963518d0616178e14cd7e916e0e3',
 'cinderline':'6046a0d849605e49bac89797b9c9ce9c2d447be618778b950e79041bdfb2e644',
 'iceglass':'81bd588e0e73ece89676d51583045db8c8a8e06ebd961ab6c4e9234f8b0f2327',
 'fulgar':'f770800543b19641c8e2794917d7c65ee5b615d78e592daba32e65161a3d751c',
 'blackglass':'c66d1b8c55e55fff2ec2eeeb23c320c799ec8178cfebf1e6989114dc6977e5e1',
 'whiteout':'835727c587ec3aa3c11d60c06b94e48c7219d3cb5e74e2f7e673a0e7ac74b457',
 'thunderhead':'cd40dff1a6e5ec62fcc113590fc6c85cfe0f89a5d13a3a4a27b9150c4a18a2ed',
 'ashencrown':'234e521a1434ecf7e11a0e1da168f5684ad7e55edc591b72081035849c87e1fc',
}
CHANGED={
 (-1694,94,1242):('minecraft:blackstone','minecraft:tuff_bricks'),
 (-1694,94,1243):('minecraft:blackstone','minecraft:polished_tuff'),
 (-1694,94,1244):('minecraft:blackstone','minecraft:tuff_bricks'),
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return sha256(raw).hexdigest()

def full_review(manifest,archive,old_path,version):
    need(version in MAPS and sha(archive.read_bytes())==MAPS[version],'incorrect explicitly selected full-map archive')
    old_raw=old_path.read_bytes();need(sha(old_raw)==ROOM,'wrong historical room proposal, no repin')
    old=json.loads(old_raw);old_rows={x['site']:x for x in old['rows']}
    layout={site:(*row[:5],REGIONS[site]) for site,row in LAYOUT.items()}
    with ZipFile(archive) as z:
        need(len(z.namelist())==len(set(z.namelist())),'ambiguous full-map archive members')
        result=proof(manifest,None,layout=layout,read_region=lambda f:z.read('region/'+f))
    result=json.loads(json.dumps(result))
    edits=0
    for r in result['rows']:
        site=r['site'];before=old_rows[site]
        need(r['regionSha256']!=before['regionSha256'],site+' expected map-specific region successor')
        need(all(r[key]==before[key] for key in ('guardian','support','first','second','combine','retreats','rays')),
             site+' changed geometry conclusions')
        old_w={tuple(x[:3]):x[3] for x in before['witnesses']}
        new_w={tuple(x[:3]):x[3] for x in r['witnesses']}
        need(old_w.keys()==new_w.keys(),site+' changed exact witness positions')
        changed={p:(v,new_w[p]) for p,v in old_w.items() if new_w[p]!=v}
        need(changed==(CHANGED if site=='cinderline' else {}),site+' unexpected full terrain witness changes')
        r['priorRegionSha256']=before['regionSha256']
        r['changedWitnesses']=[dict(at=p,prior=v[0],candidate=v[1]) for p,v in sorted(changed.items())]
        edits+=len(changed)
    need(edits==3,'expected precisely three Cinderline floor material replacements')
    result.update(schema='origins/symmetric-guardian-full-map-arena-proposal/1',mapVersion=version,
        mapGeometrySha256=MAPS[version],priorRoomManifestSha256=ROOM,changedWitnesses=edits,
        explicitMapScopeRequired=True)
    if version=='V3-PHYSICAL-COMMERCIAL':
        result.update(priorFullMapManifestSha256='c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be',
                      separateWitnessComparisonSha256='6843965103732e6bb01e979489cb5345a9fbd9d3bb176f8fc7a08577d81c2ee6',
                      regionInventorySha256='77177fdfaa328f435cf3805b90e2fa963db4b556864ccdd44cb6750a746b41e2',
                      operatorPacksetAuthority=False,explicitSeparatePacksetApprovalRequired=True)
    return result

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('version',choices=MAPS)
    for k in ('manifest','archive','historical','out'):p.add_argument(k,type=Path)
    a=p.parse_args();result=full_review(a.manifest,a.archive,a.historical,a.version)
    raw=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(a.version,sha(raw),sum(len(row['witnesses']) for row in result['rows']),
          'witnesses',result['changedWitnesses'],'explicit solid floor replacements')
