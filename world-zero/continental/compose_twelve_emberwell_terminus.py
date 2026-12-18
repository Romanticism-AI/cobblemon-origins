"""Construct a separate geometry-only Twelve+45-cell plinth review ZIP."""
import argparse
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
import json,re
from zipfile import ZipFile

from emberwell_firecrest_terminus import TWELVE,SOURCE,REGION,ROUTE,EXPECTED,EXACT,read,exact_walk,sculpture,OBSERVERS,VIEWS,first_hit,zip_item
PLINTH='f08289fd61f169fc9a90ef430947ea6555b8ab01e103ae3f807a141bbd20dd3f'
NATIVE='f1c3190c9b24f3411672ec506fc255029216cf454427535011a048a2f8f5f6db'
EXPECTED_NAMES={'README.txt','geometry-receipt.json'}
REGEX=re.compile(r'region/r\.-?\d+\.-?\d+\.mca')
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pinned(path,expected):
    need(path.is_file() and not path.is_symlink() and h(path.read_bytes())==expected,'Unreviewed exact input: '+path.name)
def verify_pad_and_rays(old,new):
    need(sculpture().items()<=old.items()<=new.items(),'Original relief or terrain modified')
    need(all(new.get((x,103,z))=='polished_tuff' and all((x,y,z) not in new for y in range(104,108))
             for x in range(-898,-893) for z in range(671,676)),'Protected pad or overhead changed')
    for x,y,z in OBSERVERS:
        eye=(x+.5,y+1.62,z+.5);ahead=(x+.5,y+1.62,712.5)
        need(first_hit(old,eye,ahead) is None and first_hit(new,eye,ahead)==(-896,105,692),'Wrong reviewed terminus')
        for t in VIEWS.values():
            aim=tuple(v+.5 for v in t)
            need(first_hit(old,eye,aim)==first_hit(new,eye,aim)==t,'Old relief ray changed')
def build(base,plinth,out):
    pinned(base,TWELVE);pinned(plinth,PLINTH)
    with ZipFile(base) as src,ZipFile(plinth) as overlay:
        standard=json.loads(src.read('geometry-receipt.json'))
        members=standard['regions']
        need(len(members)==42 and set(src.namelist())==EXPECTED_NAMES|set(members) and
             len(src.namelist())==44 and all(REGEX.fullmatch(n) for n in members),'Unexpected member scope')
        need(overlay.namelist()==[REGION,'Emberwell-Terminus-Proof.json'],'Not the narrow plinth overlay')
        need((standard['terrain_chunks'],standard['dry_blocks'],standard['dry_columns'],standard['has_world_metadata'])==
             (5109,5786765,835406,False),'Wrong reviewed parent totals')
        old=src.read(REGION);new=overlay.read(REGION)
        reviewed=json.loads(overlay.read('Emberwell-Terminus-Proof.json'))
        need((reviewed['sourceGeometry'],reviewed['candidateRegion'],h(old),h(new))==
             (TWELVE,NATIVE,SOURCE,NATIVE),'Wrong source, narrow overlay or replacement')
        a,b=read(old);c,d=read(new)
        need(len(b)==283540 and len(d)==283585 and d==b|EXACT and b.keys().isdisjoint(EXACT),'Diff must be exact +45 only')
        need({p[::2] for p in d}=={p[::2] for p in b},'Original horizontal footprint changed')
        need(a.keys()==c.keys() and {i for i in a if a[i]!=c[i]}=={359,360},'Unexpected chunk packet additions or replacements')
        need(old[4096:8192]==new[4096:8192],'Anvil timestamp sector changed')
        verify_pad_and_rays(b,d)
        way_a=exact_walk(b);way_b=exact_walk(d)
        need(way_a==way_b and len(way_a)==37202 and tuple(way_a[p] for p in ROUTE.values())==EXPECTED,
             'Old well/gate/first approach changed')
        report=deepcopy(standard)
        report['dry_blocks']+=45
        report['import_policy']='private_geometry_only_review_no_installation'
        report['regions'][REGION]={'chunks':len(c),'dry_blocks':len(d),'sha256':NATIVE}
        report['private_emberwell_plinth_composition']={
          'parentGeometrySha256':TWELVE,'priorNarrowOverlaySha256':PLINTH,'changedRegion':REGION,
          'beforeRegionSha256':SOURCE,'afterRegionSha256':NATIVE,'regionsUnchanged':41,'touchedPackets':[359,360],
          'oldStatesPreserved':len(b),'addedFullBlocks':len(EXACT),'newHorizontalColumns':0,
          'exactOldPadWalkingDistanceMapCount':len(way_a),'oldRouteDistances':dict(zip(ROUTE,EXPECTED)),
          'firecrestSightlinesPreserved':True,'originalPadAnd100AirUnchanged':True,
          'northExitNewlyRevealed':False,'backdropIncluded':False,'gameLaunched':False,
          'copyOrDatapacksMounted':False,'textArrivalRehearsalModified':False}
        out.mkdir()
        final=out/'ORIGINS-Twelve-Fields-Emberwell-Plinth-OFF.zip'
        with ZipFile(final,'x') as z:
            for p,k in members.items():
                data=src.read(p)
                need(h(data)==k['sha256'],'Original published region digest drift: '+p)
                zip_item(z,p,new if p==REGION else data)
            zip_item(z,'geometry-receipt.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
            zip_item(z,'README.txt',b'Private geometry-only OFF review, exact Twelve plus the 45-block Emberwell plinth. No world metadata, packs or installation.\n')
        with ZipFile(final) as opened:
            need(len(opened.namelist())==44 and len(set(opened.namelist()))==44,'Archive readback scope changed')
            new_receipt=json.loads(opened.read('geometry-receipt.json'))
            diffs=[p for p in members if opened.read(p)!=src.read(p)]
            need(diffs==[REGION] and opened.read(REGION)==new and new_receipt==report,'Region readback differs from verified native states')
        public=report['private_emberwell_plinth_composition']|dict(candidateSha256=h(final.read_bytes()),
                       geometryOnly=True,regionsTotal=42,nativeChunks=5109,dryBlocks=5786810,nativeColumns=835406)
        (out/'Independent-Composition.json').write_text(json.dumps(public,indent=2)+'\n')
        print(json.dumps(public,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','plinth','out'):p.add_argument(n,type=Path)
    build(**vars(p.parse_args()))
