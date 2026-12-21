"""Regression against emitted vanilla level guards, not a gameplay launch."""
from hashlib import sha256
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from build_starter import SITES, STAGES, build, fixture_rooms, load_manifest

NS='origins_starter:'
LIVE='if score @s owzp_lv matches 1..10 if score @s owzp_lv >= @s ocs_min'
ALL_CHALLENGES=dict.fromkeys(('blackglass_balance','iceglass_cross_lens','cinderline_tram_detour',
                             'thunderhead_shunt','moraine_clarifier','ashen_vows','fulgar_loop',
                             'whiteout_compass','reedglass_load'), True)


def one(lines,suffix):
    result=[line for line in lines if line.endswith(suffix)]
    assert len(result)==1,(suffix,result)
    return result[0]


def matches(score,bounds):
    if score is None:return False
    a,sep,b=bounds.partition('..')
    if not sep:return score==int(a)
    return (not a or score>=int(a)) and (not b or score<=int(b))


def allows_level(command,earned,floor):
    # Interpret only the emitted live-level predicates. Assume all other
    # identity/geometry/lifetime predicates passed. Missing score never matches.
    selector=re.search(r'\bowzp_lv=(\d+\.\.\d+)',command)
    if selector and not matches(earned,selector[1]):return False
    tested=re.search(r'if score @s owzp_lv matches (\d+\.\.\d+)',command)
    if tested and not matches(earned,tested[1]):return False
    if 'if score @s owzp_lv >= @s ocs_min' in command and (earned is None or earned<floor):return False
    return True


def fingerprint(out):
    members={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}
    return len(members),sha256(json.dumps(members,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def check(rooms=None):
    if rooms is None:rooms=fixture_rooms()
    with TemporaryDirectory() as d:
        root=Path(d)
        for label,opts in [('current',{}),('challenge',ALL_CHALLENGES),
                           ('old-level',{'archive_earned_level':True}),
                           ('nine-archive',{**ALL_CHALLENGES,'archive_pair_origin':True,
                                            'archive_challenge_feedback':True,'archive_earned_level':True})]:
            out=root/label;build(out,rooms,verified=True,hooks=True,**opts)
            pack=out/'data/origins_starter/function'
            archived=label in ('old-level','nine-archive')
            admissions=(pack/'authority/admit.mcfunction').read_text().splitlines()
            controls=(pack/'check.mcfunction').read_text().splitlines()
            returns=(pack/'verify_return.mcfunction').read_text().splitlines()
            reconcile=(pack/'reconcile.mcfunction').read_text().splitlines()
            leave=(pack/'leave.mcfunction').read_text().splitlines()[0]
            invalidates=[line for line in reconcile if line.startswith('execute unless score @s owzp_lv ')]
            if archived:
                assert not invalidates and LIVE not in leave
            else:
                assert LIVE in leave
                assert invalidates==[
                    'execute unless score @s owzp_lv matches 1..10 run return run function '+NS+'close',
                    'execute unless score @s owzp_lv >= @s ocs_min run return run function '+NS+'close',
                ]
            for name in rooms:
                code,_,level=SITES[name]
                admission=one(admissions,NS+'authority/admit_verified/'+name)
                bind=(pack/f'authority/bind/{name}.mcfunction').read_text()
                assert f'scoreboard players set @s ocs_min {level}\n' in bind
                back,=[line for line in returns if f'ocs_site={code},ocs_stage=4,' in line]
                gates=[admission,back,leave]
                for phase in STAGES:
                    gates.extend(one(controls,NS+f'{action}/{name}/{phase}') for action in ('step','pair'))
                    # This @s is the peer, not the acting player at dispatcher.
                    pick,=[l for l in (pack/f'pair/{name}/{phase}.mcfunction').read_text().splitlines()
                           if l.endswith(NS+'mark')]
                    gates.append(pick)
                # Old output allowed a still-valid issued ticket to sign below
                # its minimum after actual earned level is reset or absent.
                for gate in gates:
                    for bad in (None,0,-1,level-1,11):
                        assert allows_level(gate,bad,level)==archived, (name,label,bad,gate)
                    for earned in range(level,11):
                        assert allows_level(gate,earned,level),(name,label,earned,gate)
                assert ('owzp_lv='+str(level)+'..10' in admission)==(not archived)
                assert all((LIVE in c)==(not archived) for c in gates[1:])
            # No new XP, direct writes to earned level, or activation.
            assert not any('scoreboard players set @s owzp_lv' in p.read_text() or
                           'experience add' in p.read_text() for p in pack.rglob('*.mcfunction'))
            if rooms==fixture_rooms() and label=='nine-archive':
                assert fingerprint(out)==(163,'b5fe24d4e904d0f73bf19315f566252bfa61724ee3358edf20376cb89b32a73b')
            if rooms==fixture_rooms() and label=='old-level':
                assert fingerprint(out)==(163,'5b3fe2bfb1be83f1511cf658cd1fc760122df988233d3800d5eb3df77db767cd')
    print('Earned-level floor: all room admissions, 36 actors + 36 peers, 9 returns and stale-score reconciliation fail closed. Archived bytes unchanged.')

if __name__=='__main__':
    import sys
    check(load_manifest(Path(sys.argv[1])) if len(sys.argv)>1 else None)
