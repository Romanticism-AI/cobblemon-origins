"""Exact private Rogue V3: clear temporary branch state after every attempted cast."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import json

from private_rogue_sidestep_talent import FLAG, PICK, PREFIX, NS

PIN='a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a'
RESULT='owrs4_out'


def wrapped(name,prepare_branch):
    # A nested mcfunction return only ends that nested function. Record the
    # original boolean after that return, wipe the branch, then unwind the
    # boolean through a second tiny helper that wipes its own temporary score.
    prep=[f'scoreboard players set @s {PICK} 0'] if prepare_branch else []
    return [*prep,
            f'scoreboard players set @s {RESULT} 0',
            f'execute store result score @s {RESULT} run function {NS}:talent4/guarded/{name}',
            f'scoreboard players set @s {PICK} 0',
            f'execute if score @s {RESULT} matches 1.. run return run function {NS}:talent4/finish/success',
            f'return run function {NS}:talent4/finish/failure']


def emit(raw):
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('only the exact private Rogue V2 may be replaced')
    with ZipFile(BytesIO(raw)) as source:
        files={k:source.read(k) for k in source.namelist()}

    def read(name):
        return files[PREFIX+name+'.mcfunction'].decode()

    def fn(name,lines):
        files[PREFIX+name+'.mcfunction']=('\n'.join(lines)+'\n').encode()

    for side in ('left','right'):
        for name,entry in (('cast/'+side,True),('talent4/move/'+side,False)):
            raw_body=read(name)
            # Original inner attempt stays byte-for-byte; only invocations
            # that used to return out of the public function now return
            # within the wrapper instead.
            files[PREFIX+'talent4/guarded/'+name+'.mcfunction']=raw_body.encode()
            fn(name,wrapped(name,entry))

    for value,name in ((1,'success'),(0,'failure')):
        fn('talent4/finish/'+name,[f'scoreboard players set @s {RESULT} 0',f'return {value}'])

    load=read('load').splitlines()
    load.extend([f'scoreboard objectives add {RESULT} dummy',f'scoreboard players reset * {RESULT}'])
    fn('load',load)
    for name in ('talent4/disarm','operator/disarm'):
        original=read(name).splitlines()
        pivot=f'scoreboard players reset * {PICK}'
        if original.count(pivot)!=1:raise ValueError('expected reviewed scratch reset')
        original.insert(original.index(pivot)+1,f'scoreboard players reset * {RESULT}')
        fn(name,original)
    files['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'Private Stillwing Rogue L4 scratch cleanup V3 (OFF replacement)'}}).encode()
    files['origins-private-rogue-sidestep-scratch.json']=json.dumps(
        {'base_exact_sha256':PIN,'default_off':True,'gameplay_boundaries_unchanged':True,
         'scratch':[PICK,RESULT],'gate':FLAG,'native_tested':False,'replaces_original':True},
        sort_keys=True).encode()
    output=BytesIO()
    with ZipFile(output,'w') as z:
        for name,value in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),value,ZIP_DEFLATED,compresslevel=9)
    return output.getvalue()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();b=emit(a.original.read_bytes())
    with a.out.open('xb') as f:f.write(b)
    print(sha256(b).hexdigest())
