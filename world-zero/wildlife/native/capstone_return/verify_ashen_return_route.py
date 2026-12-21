"""Verify the existing Ashen observatory return spur and rim road in exact bytes."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'continental'))
from rimecross_valley import read,floors,neighbors

PROOF='14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca'
JOB='f5fc6643384b52db4c73a3fdca46068ef43262f1faf9d970df6f892678af8718'
NATIVE='8ff2b133cddda3ec0241ea38c271b75afc7320c0c41ea5baa17d98dddf851126'
PADS=(((195,161,2141),'smooth_basalt'),((195,163,2175),'tuff'),
      ((171,164,2173),'tuff'),((147,164,2174),'tuff'),((126,164,2170),'tuff'),
      ((105,165,2160),'tuff'),((104,165,2160),'obsidian'))

def need(ok,msg):
    if not ok:raise ValueError(msg)

def pinned(path,digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest,'wrong exact Ashen return source')
    return raw

def verify_path(blocks,points):
    for (x,y,z),material in PADS:
        need(blocks.get((x,y-1,z))==material and all((x,y+h,z) not in blocks for h in (0,1)),
             'signed return pad obstructed or changed')
    f=floors(blocks)
    need(all(b in neighbors(blocks,f,a) and a in neighbors(blocks,f,b) for a,b in zip(points,points[1:])),
         'existing Ashen return is not reciprocal and dry')

def verify(proof,job,region):
    plan=json.loads(pinned(proof,PROOF))
    raw=json.loads(pinned(job,JOB))
    blocks=read(pinned(region,NATIVE),(0,4))[1]
    spur=plan['room_return_spurs'][2]
    rim=plan['return_route']
    need(spur[0]==plan['anchors']['combine'] and spur[-1]==rim[0] and
         plan['anchors']['return']==[105,165,2160] and plan['source_road_joins'][1]==[104,165,2160],
         'wrong original separate return spur')
    points=tuple(map(tuple,spur+rim[1:rim.index(plan['source_road_joins'][1])+1]))
    indices=[points.index(p) for p,_ in PADS]
    need(indices==sorted(set(indices)) and indices[0]==0 and indices[-1]==len(points)-1,
         'checkpoints not in exact authored path order')
    # All authored signed stances except the original road join must also
    # match the source sparse job, not only the native save.
    source={}
    wanted={(x,y+h,z) for (x,y,z),_ in PADS[:-1] for h in (-1,0,1)}
    for c in raw['chunks']:
        for x,z,lo,hi,m in c['columns']:
            px,pz=c['cx']*16+x,c['cz']*16+z
            for y in range(lo,hi+1):
                if (px,y,pz) in wanted:source[px,y,pz]=m
    for (x,y,z),m in PADS[:-1]:
        need(source.get((x,y-1,z))==m and all((x,y+h,z) not in source for h in (0,1)),
             'source job disagrees with authored route pad')
    verify_path(blocks,points)
    # Cutting the primary entry has no effect on the separate rim route.
    cut=blocks|{tuple(plan['entry']):'basalt'}
    verify_path(cut,points)
    broken=blocks|{PADS[-1][0]:'basalt'}
    try:verify_path(broken,points)
    except ValueError as e:need('pad obstructed' in str(e),'wrong obstruction refusal')
    else:raise ValueError('blocked original road join accepted')
    return points,indices

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('proof','job','region'):p.add_argument(key,type=Path)
    a=p.parse_args();points,indices=verify(a.proof,a.job,a.region)
    print(f'Ashen Crown: {len(points)-1} reciprocal authored edges; checkpoints {indices}; blocked primary entry and original return obstruction checked.')
