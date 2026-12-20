"""Run exact OFF habitat geometry, adversarial local mutations and emission checks."""
import sys
from pathlib import Path
from zipfile import ZipFile

from calving_habitats import (APPROACH, NS, OUTWASH, REGION, SITES, TERRACE, distances,
    floors, icewash_pack, line, read, site_geometry, top, verify)


def main(host,candidate,catalog,mod):
    proofs=verify(host,candidate,catalog,mod)
    p=proofs['icewash']
    pack=icewash_pack(p)
    def k(n):return f'data/{NS}/function/{n}.mcfunction'
    load,eligible,bed=[pack[k(n)] for n in ('load','eligible','bed')]
    assert 'set #pilot owcb_gate 0' in load and 'matches 1' in eligible
    assert 'OnGround:1b' in eligible and 'owzp_lv=6..10' in eligible
    assert 'score #armed owca_gate matches 1' in eligible
    assert 'if entity @a[gamemode=!spectator' in bed and 'Level:6' in bed
    assert bed.index('unless function '+NS+':eligible') < bed.index('set #pilot owcb_spent 1')
    assert bed.index('set #pilot owcb_spent 1') < bed.index(NS+':native_spawn')
    assert pack[k('native_spawn')]=='spawnpokemon bergmite level=6 uncatchable\n'
    assert not any('spawnpokemon snom' in file or 'kill @e' in file for file in pack.values())
    parser=icewash_pack(p,stock=True)
    assert parser[k('native_spawn')]=='return 0\n'
    assert not any('/tags/function/' in path for path in parser)
    try:icewash_pack(proofs['snowcap'])
    except ValueError:pass
    else:raise AssertionError('Proposed Snom role acquired a native provider')
    # Act on the exact loaded source, not synthetic miniature geometry.
    with ZipFile(host) as h,ZipFile(candidate) as c:
        _,old=read(h.read(REGION),(-4,-4));_,new=read(c.read(REGION),(-4,-4))
    trail=set(line(OUTWASH))|set(line(TERRACE))
    feet=floors(new); reachable=distances(new,feet,APPROACH)
    x,y,z=p['bed']
    supports=(x,y-1,z)
    blocker=p['sightRay'][1]
    cover=p['cover'][:3]
    def bad(n, pos, material=None):
        old_mat=new.pop(pos,None)
        if material:new[pos]=material
        try:site_geometry(new,old,SITES['icewash'],trail,reachable,top(new),feet)
        except ValueError:pass
        else:raise AssertionError(f'Accepted modified {n}')
        new.pop(pos,None)
        if old_mat:new[pos]=old_mat
    bad('spawn footing',supports)
    bad('sight ray',blocker,'stone')
    # If there are multiple downstream cover voxels, block removal still
    # must be refused by the compiled exact cover guard.
    x,y,z,m=p['cover']
    assert f'unless block {x} {y} {z} minecraft:{m}' in eligible
    assert cover in new
    assert all(p['retreatEdges']==9 and p['protectMargin']>=5 for p in proofs.values())
    print('Calving habitats: exact pinned geography, fail-closed mutations, OFF provider and parser isolation PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
