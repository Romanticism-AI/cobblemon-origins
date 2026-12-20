"""Check the actual generated co-witness command and anchored distances."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from build_starter import SITES, STAGES, build, load_manifest


def station_ranges(command):
    nearby=re.search(r'^execute (at @s )?as @a\[distance=\.\.([0-9.]+),',command)
    if nearby is None:raise AssertionError(command)
    station=re.search(r' positioned (-?[0-9.]+) (-?[0-9.]+) (-?[0-9.]+) '
                      r'if entity @s\[distance=\.\.([0-9.]+)\]',command)
    return bool(nearby[1]),float(nearby[2]),((tuple(float(station[i]) for i in range(1,4)),float(station[4])) if station else None)


def relative_test(actor_origin,nearby,station):
    """Apply only the generated position predicates; authority is tested separately."""
    def within(start,end,r):
        return sum((a-b)**2 for a,b in zip(start,end))<=r*r
    # Use offsets relative to the inspected control so the exact same
    # witness cases apply to every realm and all four phase stations.
    return lambda actor,witness:(within(actor if actor_origin else (0,0,0),witness,nearby) and
                               (station is None or within((0,0,0),witness,station[1])))


def inventory(root):
    return {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}


def main(manifest):
    rooms=load_manifest(manifest)
    assert set(rooms)==set(SITES)
    with TemporaryDirectory() as d:
        root=Path(d)
        for label,opts in [('current-standard',{}),('current-optional',{'blackglass_balance':True}),
                           ('archived-pair-origin',{'archive_pair_origin':True}),('archived',{'archive_presentation':True})]:
            out=root/label
            build(out,rooms,verified=True,hooks=True,**opts)
            pack=out/'data/origins_starter/function'
            dispatcher=(pack/'check.mcfunction').read_text()
            for site in rooms:
                for phase in STAGES:
                    raw=(pack/f'pair/{site}/{phase}.mcfunction').read_text()
                    pick,= [line for line in raw.splitlines() if re.match(r'^execute (at @s )?as @a\[',line)]
                    actor_origin,near,station=station_ranges(pick)
                    permits=relative_test(actor_origin,near,station)
                    # Match the actual call site: positioned is downstream of
                    # at @s, so the callees inherit the station, not the actor.
                    dispatch,=[line for line in dispatcher.splitlines() if line.endswith(f'run return run function origins_starter:pair/{site}/{phase}')]
                    assert re.search(r'^execute at @s if dimension minecraft:overworld positioned ',dispatch)
                    assert near==3.3,(label,site,phase)
                    assert permits((1.1,0,0),(-1.1,0,0)),(label,site,phase)
                    assert actor_origin==label.startswith('current'),('inherited checkpoint origin',label,site,phase,pick)
                    assert permits((2.6,0,0),(-2.6,0,0)) is (not actor_origin),(label,site,phase)
                    if actor_origin:
                        assert permits((-1.5,0,0),(1.8,0,0)),(label,site,phase)
                        assert not permits((-1.5,0,0),(1.8001,0,0)),(label,site,phase)
                    remote=permits((2.6,0,0),(5.7,0,0))
                    if label=='archived':
                        assert station is None and permits((2.6,0,0),(-3.2,0,0)) and not remote,(label,site,phase)
                        continue
                    assert not remote,('accepted remote co-witness',label,site,phase)
                    x,y,z=rooms[site]['anchors'][phase]
                    assert station==((x+.5,y,z+.5),2.7),(label,site,phase,station)
                    assert permits((1,0,0),(2.7,0,0)) and not permits((1,0,0),(2.7001,0,0)),(label,site,phase)
                    assert permits((0,1,0),(0,2.7,0)) and not permits((0,1,0),(0,2.7001,0)),(label,site,phase)
                    assert 'gamemode=adventure,nbt={OnGround:1b}' in pick
                    assert 'at @s if dimension minecraft:overworld positioned' in pick
                    assert 'Health:0.0f' in pick and 'ocs_nonce = @s ocs_seen' in pick
                    assert ('obhb_done' in pick)==(label=='current-optional' and site=='blackglass' and phase=='combine')
                    assert raw.index('run function origins_starter:mark')<raw.index('run function origins_starter:accept')
            print(label, len(rooms)*len(STAGES),
                  sha256(repr(sorted(inventory(out).items())).encode()).hexdigest())


if __name__=='__main__':
    main(Path(sys.argv[1]))
