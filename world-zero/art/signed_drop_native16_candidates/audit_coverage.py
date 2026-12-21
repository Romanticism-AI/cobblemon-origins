"""Exact signed drop-art source completeness; not native visual or runtime approval.

The 127 new candidate rows and nine already-authored sources have separate provenance.
Only the explicitly named previous sources count, never aliases or prose references.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ART=HERE.parent
sys.path.insert(0,str(ART/'canonical_inventory_alternatives'))
sys.path.insert(1,str(ART))
from export_review import render,require
from pixel_studio_drops import DROP_STUDIES
from pixel_studio_seed import glyph,connected

CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
MATERIAL={'Dusk Soot','Glacial Shard','Hollow Hornstone','Ironstone Chip','Magnetite Scale','Scentstone Nodule'}
PIXEL={'Amber Plumage','Shell Flake','Soot Thread'}


def exact_labels(catalog):
    raw=catalog.read_bytes()
    require(sha256(raw).hexdigest()==CATALOG,'exact signed catalog required')
    labels=defaultdict(set)
    for family in json.loads(raw)['batch']:
        for item in family['drops']:
            labels[(item['name'],item['category'])].add(family['id'])
    return labels


def audit(catalog,manual=HERE/'manual.json',material=ART/'material_native_alternatives/manual.json'):
    labels=exact_labels(catalog)
    rows={}
    def record(key,im,source,study,scope):
        require(key in labels,'unsigned name/category: '+repr(key))
        require(key not in rows,'duplicate signed material identity: '+repr(key))
        require(im.size==(16,16) and im.mode=='RGBA' and connected(im),'not connected native RGBA: '+repr(key))
        bbox=im.getbbox()
        require(bbox and min(bbox[:2])>0 and max(bbox[2:])<16,'missing transparent border: '+repr(key))
        rows[key]={'name':key[0],'category':key[1],'families':sorted(labels[key]),
                   'source':source,'study':study,'rgbaSha256':sha256(im.tobytes()).hexdigest(),
                   'opaquePixels':im.getchannel('A').tobytes().count(255),
                   'bbox':list(bbox),'status':scope,'mountAuthorized':False,'nativeClientObserved':False}
    v=json.loads(manual.read_text())
    require(v['catalogSHA256']==CATALOG and v['unbound'] is True,'not exact unbound candidate art')
    for row in v['studies']:
        m=row['manual'];key=(m['name'],m['category'])
        require(key in labels and m['family'] in labels[key],'wrong source family')
        record(key,render(row), 'signed_drop_native16_candidates/manual.json',row['study'],'candidate')
    unique=lambda name: [k for k in labels if k[0]==name]
    materials={row['manual']['name']:row for row in json.loads(material.read_text())['studies'] if row['manual']['name'] in MATERIAL}
    require(set(materials)==MATERIAL,'missing exact prior material source')
    for name,row in materials.items():
        candidates=unique(name);require(len(candidates)==1,'ambiguous signed name')
        record(candidates[0],render(row),'material_native_alternatives/manual.json',row['study'],'retained alternative')
    previous={name:(study,rs,pal) for study,name,rs,pal,_ in DROP_STUDIES if name in PIXEL}
    require(set(previous)==PIXEL,'missing exact prior pixel source')
    for name,(study,rs,pal) in previous.items():
        candidates=unique(name);require(len(candidates)==1,'ambiguous signed name')
        record(candidates[0],glyph(rs,pal),'pixel_studio_drops.py',study,'retained candidate')
    missing=sorted(set(labels)-rows.keys())
    require(not missing,'missing exact signed visual source: '+repr(missing))
    return {'schema':'origins/signed-drop-art-source-coverage/1',
        'catalogSHA256':CATALOG,'signedUniqueLabels':len(labels),'candidateSourceLabels':len(rows),
        'signedFamilyCount':len({f for k in labels.values() for f in k}),
        'categoryCounts':{cat:sum(k[1]==cat for k in rows) for cat in sorted({k[1] for k in rows})},
        'newCandidateSourceCount':sum(r['status']=='candidate' for r in rows.values()),
        'retainedPriorSourceCount':sum(r['status']!='candidate' for r in rows.values()),
        'scope':'Source coverage only. Human visual approval, real graphical native client, item IDs, loot odds, recipes and runtime issuing are not verified or changed.',
        'missing':missing,'items':[rows[k] for k in sorted(rows)]}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();a.out.write_text(json.dumps(audit(a.catalog),indent=2)+'\n')
