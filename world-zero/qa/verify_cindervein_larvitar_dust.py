"""Offline exact native terrain and released Larvitar warning for the optional Cindervein dust footprint."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from cindervein_scree import read,records,eye,walking,WATCH,RETREAT

ARCHIVE='f0d45d30351411f4fc07d7cab3261c2954eeb69ba343b80eca8bb48be0eaf66f'
MEMBER='region/r.-3.4.mca'
REGION='ee3ac4ef0364a0db7ba004bd3b7e13fa8ffcb3a4aa612c64a82047b4e635283a'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
BED=(-1111,137,2327)
INNER=((-1111,137,2328),(-1110,137,2328))
EXIT=(-1111,138,2329)
def digest(b):return sha256(b).hexdigest()

def verify(geometry,cobblemon):
    if digest(geometry.read_bytes())!=ARCHIVE or digest(cobblemon.read_bytes())!=MOD:
        raise ValueError('Wrong exact Cindervein terrain or Cobblemon release')
    with ZipFile(geometry) as z:r=z.read(MEMBER)
    if digest(r)!=REGION:raise ValueError('Unexpected Cindervein Anvil')
    b=read(records(r))
    for p,floor in ((BED,'granite'),*((p,'calcite') for p in (*INNER,EXIT))):
        x,y,z=p
        if b.get((x,y-1,z))!='minecraft:'+floor or any((x,y+i,z) in b for i in range(2)):
            raise ValueError('Exact Cindervein footing or headroom changed')
    first=walking(b,INNER[0],EXIT)
    retreat=walking(b,EXIT,RETREAT)
    if len(first)!=2 or abs(first[1][1]-first[0][1])!=1 or any(p in retreat for p in (BED,*INNER)):
        raise ValueError('Cindervein immediate dry step or public retreat changed')
    x,y,z=BED
    for p in INNER:
        for height in (.35,.45,.55,.65):
            aim=(x+.5,y+height,z+.5)
            if eye(b,p,aim) is not None or eye(b,RETREAT,aim) is None:
                raise ValueError('Expected both short exposed eyes and screened upper retreat')
    with ZipFile(cobblemon) as j:
        mon=j.read('data/cobblemon/species/generation2/larvitar.json')
        resolver=j.read('assets/cobblemon/bedrock/pokemon/resolvers/0246_larvitar/0_larvitar_base.json')
        audio=j.read('assets/cobblemon/sounds/pokemon/larvitar/larvitar_cry.ogg')
        sound_registry=json.loads(j.read('assets/cobblemon/sounds.json'))['pokemon.larvitar.cry']
        sound=j.read('assets/cobblemon/bedrock/pokemon/animations/0246_larvitar/larvitar.animation.json')
    larvitar=json.loads(mon);cue=json.loads(sound)['animations']['animation.larvitar.cry']
    if (larvitar['baseScale']!=.8 or json.loads(resolver)['variations'][0]['poser']!='cobblemon:larvitar'
        or not audio.startswith(b'OggS') or sound_registry['sounds'][0]['name']!='cobblemon:pokemon/larvitar/larvitar_cry'
        or cue['animation_length']!=1.2 or cue['sound_effects']['0.04']['effect']!='pokemon.larvitar.cry'):
        raise ValueError('Exact released Larvitar model or telegraph changed')
    return {'archive':ARCHIVE,'region':REGION,'bed':BED,'innerContactTreads':INNER,'dryExit':EXIT,
            'exitEdges':len(first)-1,'exitUp':1,'walkFromExitToRetreatEdges':len(retreat)-1,'watch':WATCH,'retreat':RETREAT,
            'exactSupports':4,'exactClearanceCells':8,'eyeTests':16,
            'nativeSpeciesSha256':digest(mon),'nativeResolverSha256':digest(resolver),'nativeCryAnimationSha256':digest(sound),'nativeCryOggSha256':digest(audio),
            'nativeClientLaunched':False,'terrainChanged':False,'visualHoldStillApplies':True}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path);p.add_argument('cobblemon',type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
