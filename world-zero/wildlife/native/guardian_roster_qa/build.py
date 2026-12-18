"""Build reproducible OFF private Guardian proposal readiness JAR. No server or installer."""
from argparse import ArgumentParser
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE=Path(__file__).resolve().parent
WZ=HERE.parents[2]
PINS={
    'encounters/milestones.json':'c3e34b1998a240c10678b541c9b17ee4c5f73a14936c2f19f066ef10e20dc3ce',
    'encounters/starter/placements.json':'3dc5dec7db81588b530b69585263b779b3a7f8075cc039ec596a35d38f2fd5e7',
    'encounters/starter/placements-level6.json':'f1426231d1e467c19e4e7a42c69c95751c8365355b17311f4d7bede93730dff5',
    'encounters/starter/placements-level10.json':'b8b3e3114596c5533ceb6dfa31931bda0ab5dabe866c35020c63d7bded98ef2e',
}
COBBLE='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
DUNGEONS={'moraine','iceglass','whiteout','reedglass','fulgar','thunderhead',
          'cinderline','blackglass','ashencrown'}

def pinned(path,expected):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=expected:
        raise ValueError(f'wrong pinned input: {path.name}')
    return b

def roster(root,cobble):
    docs=[json.loads(pinned(root/path,sha)) for path,sha in PINS.items()]
    if docs[0]['activation'] is not False:
        raise ValueError('registry must remain inactive')
    placements={}
    for data in docs[1:]:
        if placements.keys() & data['rooms'].keys():
            raise ValueError('duplicate physical room')
        placements.update(data['rooms'])
    if set(placements)!=DUNGEONS or {e['id'] for e in docs[0]['dungeons']}!=DUNGEONS or len(docs[0]['dungeons'])!=9:
        raise ValueError('exact nine rooms required')
    pinned(cobble,COBBLE)
    rows=[]
    with ZipFile(cobble) as z:
        for d in docs[0]['dungeons']:
            g=d['guardian']
            species=g['species'].lower()
            if d['activation'] is not False or g['status']!='proposed' or d['rewardPolicy'] is not None:
                raise ValueError('never promote a proposal')
            names=[n for n in z.namelist() if n.startswith('data/cobblemon/species/') and n.endswith('/'+species+'.json')]
            if len(names)!=1:
                raise ValueError('exact stock species asset required')
            s=json.loads(z.read(names[0]))
            if s['name']!=g['species'] or s['implemented'] is not True or not any(m.split(':')[0].isdigit() for m in s['moves']):
                raise ValueError('missing implemented battle data')
            anchor=placements[d['id']]['anchors'].get('guardian')
            rows.append(dict(id=d['id'],name=d['name'],species='cobblemon:'+species,level=d['level'],
                family=g['family'],status='proposed',guardianFeet=anchor,existingCanonicalObserver=d['id']=='reedglass',
                speciesResource=names[0],speciesAssetSHA256=sha256(z.read(names[0])).hexdigest()))
    if {r['id'] for r in rows if r['guardianFeet'] is None}!={'whiteout','iceglass'}:
        raise ValueError('unbound rooms cannot acquire invented coordinates')
    return dict(schema='origins/private-guardian-proposal-readiness/1',nativeRuntimeProven=False,spawned=False,activation=False,
                scope='compiled detached stock-species proposal readiness; no guardian, battle or credit',pins=PINS,cobblemon=COBBLE,
                dungeons=rows)

def build(cache,jdk,out):
    if out.exists():
        raise ValueError('fresh output required')
    spec=importlib.util.spec_from_file_location('npc_cache',HERE.parent/'npc_battle_qa/harness.py')
    reference=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference)
    reference.guard_cache(cache)
    r=roster(WZ,cache/'mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
    cp=':'.join(str(p) for p in reference.files(cache) if p.suffix=='.jar' and
                p.relative_to(cache).parts[0] in ('.fabric','libraries','mods'))
    with tempfile.TemporaryDirectory(prefix='guardian-roster-abi-') as temp:
        subprocess.run([jdk/'bin/javac','--release','21','-proc:none','-cp',cp,'-d',temp,HERE/'GuardianRosterBoot.java'],check=True)
        with ZipFile(out,'x') as z:
            paths={p.relative_to(temp).as_posix():p.read_bytes() for p in Path(temp).rglob('*.class')}
            paths['fabric.mod.json']=(HERE/'fabric.mod.json').read_bytes()
            paths['origins-guardian-proposals.tsv']=''.join(f"{d['id']}\t{d['species'].split(':')[1]}\t{d['level']}\n"
                                                            for d in r['dungeons']).encode()
            paths['origins-guardian-proposal-evidence.json']=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode()
            for name,value in sorted(paths.items()):
                z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),value,compress_type=ZIP_DEFLATED)
    print(sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('cache','jdk','out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    build(a.cache.resolve(),a.jdk.resolve(),a.out)
