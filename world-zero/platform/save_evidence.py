"""Read-only evidence from a stopped disposable World Zero Minecraft 1.21.1 save."""
from __future__ import annotations
import argparse
import gzip
from io import BytesIO
import json
from pathlib import Path
import struct
import sys

from instance import file_safely, inspect_instance, Invalid

MAX_NBT=24_000_000
VERSION=3955
STILLWING=(158,112,116)

class NBT:
    """Bounded, gzip-compatible Minecraft binary NBT decoder (strings surfaced only when needed)."""
    def __init__(self,data): self.s=BytesIO(data)
    def get(self,n):
        if not 0<=n<=MAX_NBT:raise Invalid('Unbounded NBT record')
        b=self.s.read(n)
        if len(b)!=n:raise Invalid('Truncated NBT')
        return b
    def num(self,fmt):return struct.unpack('>'+fmt,self.get(struct.calcsize('>'+fmt)))[0]
    def string(self):return self.get(self.num('H')).decode('utf-8','replace')
    def value(self,t,depth=0):
        if depth>64:raise Invalid('NBT nesting too deep')
        nums={1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}
        if t in nums:return self.num(nums[t])
        if t in (7,11,12): return self.get(self.num('i')*{7:1,11:4,12:8}[t])
        if t==8:return self.string()
        if t==9:
            sub,n=self.num('B'),self.num('i')
            if not 0<=n<=1_000_000 or (sub==0 and n):raise Invalid('Invalid NBT list')
            return [self.value(sub,depth+1) for _ in range(n)]
        if t==10:
            out={}
            while (inner:=self.num('B')):
                key=self.string()
                if key in out:raise Invalid('Duplicate NBT field')
                out[key]=self.value(inner,depth+1)
            return out
        raise Invalid(f'Unknown NBT tag {t}')
    def root(self):
        if self.num('B')!=10:raise Invalid('NBT root is not a compound')
        self.string()
        return self.value(10)

def read_nbt(path):
    if path.stat().st_size>MAX_NBT:raise Invalid('Oversized NBT')
    with gzip.open(path,'rb') as f: data=f.read(MAX_NBT+1)
    if len(data)>MAX_NBT:raise Invalid('Oversized expanded NBT')
    return NBT(data).root()

def load_evidence(root):
    inspect_instance(root)
    level=read_nbt(file_safely(root,'world-zero/level.dat')).get('Data',{})
    score=read_nbt(file_safely(root,'world-zero/data/scoreboard.dat')).get('data',{})
    if level.get('DataVersion')!=VERSION:
        raise Invalid(f'Expected Java 1.21.1 DataVersion {VERSION}')
    records=score.get('PlayerScores',[])
    build=[x.get('Score') for x in records if x.get('Name')=='#build' and x.get('Objective')=='owz_state']
    if len(build)!=1 or build[0] not in (0,1,2,3):
        raise Invalid('No unambiguous persisted World Zero build status')
    realm_scores=[x.get('Score') for x in records if x.get('Objective')=='owz_realm' and not x.get('Name','').startswith('#')]
    choices={str(i):realm_scores.count(i) for i in range(4)}
    profiles=0
    stillwing=0
    evidence_dir=file_safely(root,'world-zero/playerdata')
    if evidence_dir.exists():
        for file in sorted(evidence_dir.glob('*.dat')):
            if file.is_symlink():raise Invalid('Refusing symbolic link in playerdata')
            profile=read_nbt(file)
            profiles+=1
            loc=tuple(profile.get('Spawn'+axis) for axis in 'XYZ')
            if loc==STILLWING and profile.get('SpawnDimension')=='minecraft:overworld':stillwing+=1
    return {
        'minecraft_data_version':VERSION,
        'saved_build_state':build[0],
        'realm_score_counts':choices,
        'saved_unavailable_realm_selections':sum(i not in (0,1) for i in realm_scores),
        'saved_player_profiles':profiles,
        'saved_stillwing_spawnpoints':stillwing,
        'persistence_evidence_only':True,'proven_live_client_respawn':False,
    }

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--instance',required=True,type=Path)
    p.add_argument('--server-stopped',action='store_true',required=True,
                   help='Declare the local test server is stopped; this script does not inspect a live server')
    args=p.parse_args()
    try: print(json.dumps(load_evidence(args.instance),indent=2,sort_keys=True))
    except (OSError,ValueError) as e:p.exit(2,f'ORIGINS save evidence: {e}\n')
