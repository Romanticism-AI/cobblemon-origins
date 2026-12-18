"""Prepare an exact Gustbreak focus fixture; stage only, never start a server."""
import argparse
from pathlib import Path
from shutil import copytree
from zipfile import ZipFile

from compose_gustbreak_geometry import candidate,delta,read_cells,records,sha,dump,need,REGION,OLD,NEW,CANDIDATE
from verify_with_minecraft import SERVER_SHA256

SOURCE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
WORLD='ORIGINS-Private-Rehearsal'
OMITTED=WORLD+'/datapacks/ORIGINS-Field-Signs-OFF.zip'
CONTACTS=((2166,146,-919),(2239,142,-711))
GAUGE=(2332,169,-839)
TARGETS=(((2323,172,-843),'calcite'),((2324,171,-836),'calcite'),((2323,169,-840),'copper_block'))
TREAD='Gustbreak-Moor-Tread.json'


def material(cells,x,y,z):
    chunk=cells.get((x//16,z//16),{})
    val=chunk.get((x%16,y,z%16))
    return val.removeprefix('minecraft:') if val is not None else None


def terrain(raw):
    return {(128+i%32,-64+i//32):read_cells(p,128+i%32,-64+i//32) for i,p in records(raw).items()}


def tread(raw,proof):
    c=terrain(raw)
    north,south,upper,lower=[list(map(tuple,p)) for p in proof['routePoints']]
    need(tuple(map(tuple,proof['exactContacts']))==CONTACTS and
         [len(x) for x in (north,south,upper,lower)]==[35,16,457,359] and
         north[-1]==upper[0]==lower[0] and south[-1]==upper[-1]==lower[-1]
         and GAUGE in upper and GAUGE not in lower,'Wrong surveyed trail inventory')
    outward=north[:-1]+upper[:-1]+south[::-1]
    back=south[:-1]+lower[::-1][:-1]+north[::-1]
    def verify(path):
        need(len(path)==len(set(path)),'Repeated foot point in a native leg')
        rows=[]
        for i,(x,y,z) in enumerate(path):
            floor=material(c,x,y-1,z)
            need(floor is not None and all(material(c,x,y+k,z) is None for k in (0,1,2)),
                 'Signed native floor or clearance changed')
            if i:
                a,h,b=path[i-1]
                need(abs(a-x)+abs(b-z)==1 and abs(h-y)<=1 and
                     all(material(c,u,min(h,y)+2,v) is None for u,v in ((x,z),(a,b))),
                     'Not an ordinary reciprocal step')
            rows.append([x,y,z,floor])
        return rows
    a,b=verify(outward),verify(back)
    need((len(a),len(b))==(506,408) and (tuple(a[0][:3]),tuple(a[-1][:3]))==CONTACTS,
         'Unexpected Gustbreak route lengths or contacts')
    targets=tuple((tuple(p),m) for p,_,m in proof['surveyFirstHitWitnesses'])
    need(targets==TARGETS and all(material(c,*p)==m for p,m in targets),'The Split Gauge rocks/copper are missing')
    return {'realm':'zapdos','out':a,'back':b,'gauge':GAUGE,'targets':TARGETS,
            'nativeWalkVerified':False,'sourceRehearsal':SOURCE,'candidate':CANDIDATE,'region':NEW}


def manifest(root,world_only=False):
    base=root/WORLD if world_only else root
    return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in sorted(base.rglob('*'))
            if p.is_file()}


def stage(dry,rehearsal,gustbreak,out):
    need(not out.exists() and dry.is_dir() and not dry.is_symlink() and not any(p.is_symlink() for p in dry.rglob('*')),
         'Dry stage must be unplayed and destination must be new')
    need((dry/'source.sha256').read_text().strip()==SOURCE and sha(rehearsal.read_bytes())==SOURCE,
         'Not the exact Reviewed Six rehearsal')
    need(not any((dry/p).exists() for p in ('eula.txt','logs',WORLD+'/playerdata',WORLD+'/session.lock',WORLD+'/stats')),
         'Refusing an already walked/booted source world')
    need(sha((dry/'server.jar').read_bytes())==SERVER_SHA256,'Pinned server bundle bytes differ')
    with ZipFile(rehearsal) as z:
        expected={n:sha(z.read(n)) for n in z.namelist() if n.startswith(WORLD+'/') and not n.endswith('/') and n!=OMITTED}
    need(manifest(dry,world_only=True)==expected,'Native fixture regions or configured packs drifted')
    cur=(dry/WORLD/REGION).read_bytes()
    need(sha(cur)==OLD,'Native old Gustbreak region mismatch')
    raw,proof=candidate(gustbreak)
    d=delta(cur,raw)
    plan=tread(raw,proof);plan_bytes=dump(plan)
    original=manifest(dry)
    copytree(dry,out)
    (out/WORLD/REGION).write_bytes(raw)
    (out/TREAD).write_bytes(plan_bytes)
    result=manifest(out)
    need(set(result)-set(original)=={TREAD} and set(original)<=set(result) and
         [n for n in original if original[n]!=result[n]]==[WORLD+'/'+REGION] and manifest(dry)==original,
         'Touched a non-target world or runtime file')
    report={'schema':'origins/gustbreak-native-preflight/1','source':SOURCE,'targetRegion':NEW,
            'unchangedWorldRegions':41,'unchangedInstalledPacks':sum(n.endswith('.zip') for n in expected),
            'preservedExistingFixtureOmission':'ORIGINS-Field-Signs-OFF.zip',
            'literalPriorPackets':d['literalOldChunkPackets'],'geometryTrailEdges':[505,407],
            'planSHA256':sha(plan_bytes),'dryPreflight':True,'serverStarted':False,'nativeWalkVerified':False}
    print(json_dumps(report))


def json_dumps(x):
    return dump(x).decode().rstrip()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('dry','rehearsal','gustbreak','out'):
        p.add_argument('--'+name,type=Path,required=True)
    stage(**vars(p.parse_args()))
