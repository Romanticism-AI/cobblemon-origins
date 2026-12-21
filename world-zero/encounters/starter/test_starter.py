"""Offline model assertions, exact artifact references and serialized Minecraft hooks."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from build_starter import SITES,build,fixture_rooms,load_manifest
from test_earned_level import check as check_earned_level

@dataclass
class Seat:
    person:str
    site:int
    realm:int
    group:int
    nonce:int
    role:int
    size:int=1
    level:int=3
    stage:int=0
    near:bool=True
    health:float=20
    death_time:int=0
    adventure:bool=True
    grounded:bool=True

    def physically_present(self):
        return self.near and self.alive() and self.adventure and self.grounded

    def alive(self):
        return self.health>0 and self.death_time==0

class Trial:
    def __init__(self):self.closed=set();self.retired={};self.stamped=set();self.detached=set()
    def advance(self,actor,peers,stage):
        by_code={code:(realm,min_level) for code,realm,min_level in SITES.values()}
        realm,min_level=by_code[actor.site]
        if (actor.nonce in self.closed or not actor.physically_present() or actor.realm!=realm
                or actor.level<min_level or actor.stage!=stage or stage>=4):
            return False
        if actor.size==2:
            if actor.role!=(2 if stage==2 else 1):return False
            other=[p for p in peers if p.physically_present() and p.person!=actor.person and
                   (p.site,p.realm,p.group,p.nonce,p.stage,p.role)==
                   (actor.site,actor.realm,actor.group,actor.nonce,stage,3-actor.role) and p.level>=min_level and p.size==2]
            if len(other)!=1:return False
            other[0].stage+=1
        elif actor.size!=1 or actor.role!=1:return False
        actor.stage+=1
        return True
    def stamp(self,p):
        seat=(p.nonce,p.role,p.person)
        if p.stage!=4 or not p.physically_present() or p.nonce in self.closed or seat in self.detached:
            return False
        self.stamped.add(seat)
        return True
    def leave(self,p):
        seat=(p.nonce,p.role,p.person)
        if p.nonce in self.closed or seat in self.detached:return 'inactive'
        if p.size==2 and p.stage==4:
            if seat not in self.stamped or not p.alive():return 'stamp-first'
            self.detached.add(seat)
            roles=self.retired.setdefault(p.nonce,set())
            roles.add(p.role)
            if roles!={1,2}:return 'seat-only'
        self.closed.add(p.nonce)
        return 'unblocked'

def test_paired_returns():
    for first, second in ((1,2),(2,1)):
        tr=Trial()
        a=Seat('A',1,1,21,57,first,size=2,stage=4)
        b=Seat('B',1,1,21,57,second,size=2,stage=4,near=False)
        assert not tr.stamp(b)
        assert tr.leave(a)=='stamp-first' and not tr.closed
        assert tr.stamp(a) and tr.leave(a)=='seat-only'
        assert not tr.closed and tr.leave(a)=='inactive'
        assert tr.leave(b)=='stamp-first'
        b.near=True
        assert tr.stamp(b) and tr.leave(b)=='unblocked' and tr.closed=={57}
        assert tr.stamped=={(57,first,'A'),(57,second,'B')}
        nxt=Seat('B',1,1,22,58,1,size=2,stage=4)
        assert tr.leave(nxt)=='stamp-first'

def test_roles():
    tr=Trial()
    a=Seat('A',1,1,21,11,1,size=2);b=Seat('B',1,1,21,11,2,size=2)
    z=Seat('Z',2,2,21,11,2,size=2);m=Seat('M',3,3,42,22,1)
    assert not tr.advance(a,[z],0) and not tr.advance(a,[],0)
    assert not tr.advance(a,[a],0)
    assert tr.advance(a,[b],0)
    assert not tr.advance(a,[b],2)
    assert tr.advance(a,[b],1)
    assert not tr.advance(a,[b],2)
    assert tr.advance(b,[a],2)
    assert tr.advance(a,[b],3)
    assert not tr.advance(a,[b],4)
    assert tr.leave(a)=='stamp-first' and not tr.advance(b,[a],3)
    assert tr.advance(m,[],0)  # other realm/site unaffected by cancelled Articuno ticket
    m2=Seat('M2',2,2,42,25,1)
    assert tr.advance(m2,[],0)
    recovery=Seat('A',1,1,21,30,1)
    assert tr.advance(recovery,[],0)
    low=Seat('low',4,1,45,34,1,level=5)
    other=Seat('adjacent-realm',4,2,45,35,1,level=6)
    assert not tr.advance(low,[],0) and not tr.advance(other,[],0)
    lead=Seat('lead',5,2,51,36,1,level=6,size=2)
    under=Seat('under',5,2,51,36,2,level=5,size=2)
    same=Seat('partner',5,2,51,36,2,level=6,size=2)
    other_site=Seat('starter',2,2,51,36,2,level=6,size=2)
    assert not tr.advance(lead,[under],0) and not tr.advance(lead,[other_site],0)
    assert tr.advance(lead,[same],0)
    late=Seat('late',7,1,52,40,1,level=9)
    assert not tr.advance(late,[],0)
    late.level=10
    assert tr.advance(late,[],0)
    wrong_late=Seat('cross',8,3,52,41,1,level=10)
    assert not tr.advance(wrong_late,[],0)
    late_lead=Seat('lead-10',9,3,58,50,1,level=10,size=2)
    older=Seat('older-realm-ticket',6,3,58,50,2,level=10,size=2)
    underskilled=Seat('under-10',9,3,58,50,2,level=9,size=2)
    late_peer=Seat('peer',9,3,58,50,2,level=10,size=2)
    assert not tr.advance(late_lead,[older],0) and not tr.advance(late_lead,[underskilled],0)
    assert tr.advance(late_lead,[late_peer],0)

def test_lethal_tick():
    tr=Trial()
    solo=Seat('solo',3,3,100,100,1,health=0,death_time=0)
    assert not tr.advance(solo,[],0) and solo.stage==0
    solo.health=20
    assert tr.advance(solo,[],0) and solo.stage==1

    for stage in range(4):
        role=2 if stage==2 else 1
        lead=Seat('lead',7,1,41,42,role,size=2,level=10,stage=stage)
        peer=Seat('peer',7,1,41,42,3-role,size=2,level=10,stage=stage)
        for down in (lead,peer):
            down.health=0  # same-tick zero, before the scoreboard and DeathTime advance
            assert not tr.advance(lead,[peer],stage)
            assert (lead.stage,peer.stage)==(stage,stage)
            down.health=20
            down.death_time=1  # disallow an incomplete revival as well
            assert not tr.advance(lead,[peer],stage)
            assert (lead.stage,peer.stage)==(stage,stage)
            down.death_time=0
        assert tr.advance(lead,[peer],stage)
        assert (lead.stage,peer.stage)==(stage+1,stage+1)

def test_physical_presence():
    for site,(code,realm,min_level) in SITES.items():
        for stage in range(4):
            role=2 if stage==2 else 1
            for size in (1,2):
                lead=Seat('lead',code,realm,4,51,role if size==2 else 1,size=size,level=min_level,stage=stage)
                peer=Seat('peer',code,realm,4,51,3-role,size=2,level=min_level,stage=stage)
                trial=Trial()
                for seat in ((lead,peer) if size==2 else (lead,)):
                    for field in ('grounded','adventure','near'):
                        setattr(seat,field,False)
                        assert not trial.advance(lead,[peer] if size==2 else [],stage),(site,stage,size,field)
                        assert (lead.stage,peer.stage)==(stage,stage)
                        setattr(seat,field,True)
                assert trial.advance(lead,[peer] if size==2 else [],stage)
        finisher=Seat('finish',code,realm,4,52,1,level=min_level,stage=4,grounded=False)
        assert not Trial().stamp(finisher)
        finisher.grounded=True
        assert Trial().stamp(finisher)

def test_pack(actual=None):
    with TemporaryDirectory() as path:
        d=Path(path)
        build(d,fixture_rooms())
        for n in ('load','tick'):
            assert json.loads((d/f'data/minecraft/tags/function/{n}.json').read_text())=={'values':[]}
        try:build(d,fixture_rooms(),hooks=True)
        except ValueError:pass
        else:raise AssertionError('fixture hooks armed')
        root=d/'data/origins_starter/function'
        assert (root/'macro/cancel.mcfunction').read_text().splitlines()[0]=='$scoreboard players set #r$(nonce) ocs_live 0'
        t=(root/'load.mcfunction').read_text()
        assert '#armed ocs_ctl 0' in t and '#geometry ocs_ctl 0' in t and 'deathCount' in t
        a=(root/'authority/admit.mcfunction').read_text()
        for site,(code,realm,level) in SITES.items():
            assert f'owz_realm={realm},ocs_site={code},ocs_level={level}..' in a
            bind=(root/f'authority/bind/{site}.mcfunction').read_text()
            assert f'ocs_bw {realm}' in bind and f'ocs_min {level}' in bind
        checks=(root/'check.mcfunction').read_text()
        assert 'iceglass_lens' not in checks and 'iceglass_lens' not in a
        assert all('#armed owca_gate matches 1' in f and '#build owz_state' not in f for f in (a,checks))
        assert 'owz_realm=1,ocs_site=4' in checks and 'ocs_level=6..' in checks
        assert 'owz_realm=1,ocs_site=7' in checks and 'ocs_level=10..' in checks
        assert not any('origins_crosswind:' in f.read_text() or 'origins_roost:' in f.read_text()
                       or 'origins_ashencrown:' in f.read_text() or 'origins_thunderhead:' in f.read_text()
                       for f in root.rglob('*.mcfunction'))
        assert all('ocs_group =' in f.read_text() and 'ocs_nonce =' in f.read_text() for f in (root/'pair').rglob('*.mcfunction'))
        life='if entity @s[nbt={DeathTime:0s}] unless entity @s[nbt={Health:0.0f}]'
        reject=('execute unless entity @s[nbt={DeathTime:0s}] run return 0',
                'execute if entity @s[nbt={Health:0.0f}] run return 0')
        assert tuple(a.splitlines()[:2])==reject
        assert tuple(checks.splitlines()[:2])==reject
        # Every generated control for the active player and subsequent peer
        # is bound independently, including opposite role at the third step.
        def click_routes(commands):
            return [item['clickEvent']['value'] for line in commands.splitlines()
                    if 'tellraw @s [' in line
                    for item in json.loads(line.split('tellraw @s ',1)[1]) if 'clickEvent' in item]
        status=(root/'status.mcfunction').read_text()
        assert tuple(status.splitlines()[:2])==reject and 'ocs_nonce = @s ocs_seen' in status
        for i in range(4):
            prompt=(root/f'prompt/{i}.mcfunction').read_text()
            assert f'unless score @s ocs_role matches {2 if i==2 else 1}' in prompt
            assert click_routes(prompt)==[f'/trigger ocs_request set {1 if i==0 else 2}']
        p4=(root/'prompt/4.mcfunction').read_text()
        assert p4.splitlines()[0].startswith('execute if score @s ocs_exit = @s ocs_nonce run return run tellraw @s')
        assert click_routes(p4)==['/trigger ocs_request set 3','/trigger ocs_request set 5']
        assert click_routes((root/'record_return.mcfunction').read_text())==['/trigger ocs_journal set 1']
        assert 'Ponte de pie junto al control' in checks
        for f in (root/'step').rglob('*.mcfunction'):
            assert f.read_text().splitlines()[-1]=='function origins_starter:prompt/current'
        for f in (root/'accept').rglob('*.mcfunction'):
            assert f.read_text().splitlines()[-1]=='execute as @a[tag=ocs_peer,limit=1] run function origins_starter:prompt/current'
        controls=[line for line in checks.splitlines() if 'origins_starter:step/' in line or 'origins_starter:pair/' in line]
        assert len(controls)==len(fixture_rooms())*4*2 and all(life in p for p in controls)
        physical='gamemode=adventure,nbt={OnGround:1b},scores='
        admissions=[line for line in a.splitlines() if ':authority/admit_verified/' in line]
        assert len(admissions)==len(fixture_rooms()) and all(physical in line for line in admissions)
        assert all(physical in line for line in controls)
        for f in (root/'pair').rglob('*.mcfunction'):
            peer_commands=[c for c in f.read_text().splitlines() if c.startswith('execute at @s as @a[')]
            assert len(peer_commands)==1 and life in peer_commands[0] and physical in peer_commands[0]
        cancel=(root/'reconcile.mcfunction').read_text()
        assert all(c.replace('return 0','return run function origins_starter:close') in cancel for c in reject)
        assert 'scoreboard players set #journal ocs_ctl 0' in (root/'load.mcfunction').read_text()
        dispatch=(root/'request.mcfunction').read_text()
        assert 'ocs_request matches 5 if score @s ocs_stage matches 4' in dispatch
        returns=(root/'verify_return.mcfunction').read_text()
        assert tuple(returns.splitlines()[:2])==reject
        assert 'unless score #alive ocs_ctl matches 1 run return 0' in returns
        routes=[c for c in returns.splitlines() if c.endswith(':record_return')]
        assert len(routes)==len(fixture_rooms())
        for line in routes:
            assert all(x in line for x in (life, 'distance=..2', 'ocs_stage=4',
                '#geometry ocs_ctl matches 1','if dimension minecraft:overworld','ocs_nonce = @s ocs_seen',
                'gamemode=adventure','nbt={OnGround:1b}'))
            assert line.count('if block ')==3
        rec=(root/'record_return.mcfunction').read_text()
        assert rec.splitlines()[0]=='execute if score @s ocs_exit = @s ocs_nonce run return 0'
        assert 'operation @s ocs_exit = @s ocs_nonce' in rec
        assert 'close' not in rec and '@a' not in rec and 'macro/cancel' not in rec
        for site,(code,realm,_) in SITES.items():
            objective='ocj_'+site
            writers=[f.name for f in root.rglob('*.mcfunction')
                     if f'scoreboard players set @s {objective} ' in f.read_text()]
            assert writers==['record_return.mcfunction'],(site,writers)
            assert f'ocs_site matches {code} run scoreboard players set @s {objective} 1' in rec
            for other in (1,2,3):
                visible=(root/f'journal/{other}.mcfunction').read_text()
                assert (objective in visible)==(other==realm)
        tick=(root/'tick.mcfunction').read_text()
        assert 'if score @s owpa_home = @s owz_realm run function origins_starter:journal/request' in tick
        assert 'owzp_class=1..6' in tick and 'owz_entry_safe=..0' in tick
        assert 'ocs_nonce' not in (root/'journal/read.mcfunction').read_text()
        assert 'ocj_' not in (root/'drop.mcfunction').read_text()
        assert 'ocj_' not in (root/'authority/bind.mcfunction').read_text()
        close=(root/'close.mcfunction').read_text()
        assert 'Health' not in close and 'DeathTime' not in close
        assert 'function origins_starter:macro/cancel ' in close
        cancelled=(root/'macro/cancel.mcfunction').read_text().splitlines()
        assert cancelled[0]=='$scoreboard players set #r$(nonce) ocs_live 0'
        assert cancelled[-2:]==['$scoreboard players reset #r$(nonce)_1 ocs_ret',
                                  '$scoreboard players reset #r$(nonce)_2 ocs_ret']
        assert 'return run function origins_starter:leave' in dispatch
        leave=(root/'leave.mcfunction').read_text()
        assert all(x in leave for x in ('ocs_stage matches 4','ocs_size matches 2',
             'ocs_exit = @s ocs_nonce','ocs_nonce = @s ocs_seen',life,'ocs_deaths = @s ocs_dm',
             'return run function origins_starter:release_pair_seat'))
        assert leave.endswith('function origins_starter:close\n')
        release=(root/'release_pair_seat.mcfunction').read_text()
        assert 'function origins_starter:authority/read' in release
        assert 'execute if score #retired ocs_ctl matches 1 run return run function origins_starter:close' in release
        assert 'function origins_starter:clear_seat' in release
        macro=(root/'macro/retire_pair_seat.mcfunction').read_text()
        assert '#r$(nonce)_1 ocs_ret matches 1 if score #r$(nonce)_2 ocs_ret matches 1 run return 1' in macro
        assert 'ocs_live' not in macro and 'ocs_exit' not in release
        assert 'ocj_' not in (root/'clear_seat.mcfunction').read_text()

        assert not any(any(bad in f.read_text() for bad in ('experience add','native-victory','setblock','fill ~','tp @')) for f in root.rglob('*.mcfunction'))
        assert not json.loads((d/'room-contract.json').read_text())['liveAuthority']
    if actual:
        specs=load_manifest(actual)
        assert specs and all(r['reviewedGeometry'] is True and not r['publicActivation'] for r in specs.values())
        with TemporaryDirectory() as path:
            d=Path(path);build(d,specs,verified=True)
            data=json.loads((d/'room-contract.json').read_text())
            assert data['verifiedGeometry']
            if 'iceglass' in data['rooms']:
                room=data['rooms']['iceglass']
                assert room['minimumLevel']==6 and room['realmCode']==1 and room['siteCode']==4
                assert room['guardianStatus']=='unassigned' and 'guardian' not in room['anchors']
            if 'whiteout' in data['rooms']:
                room=data['rooms']['whiteout']
                assert room['minimumLevel']==10 and room['realmCode']==1 and room['siteCode']==7
                assert room['guardianStatus']=='unassigned' and 'guardian' not in room['anchors']
            for key in ('whiteout','thunderhead','ashencrown'):
                if key in data['rooms']:
                    room=data['rooms'][key]
                    assert room['minimumLevel']==10 and room['entryBlockedDryRetreat']
                    assert not room['nativeVictory'] and not room['eggRitual']
        with TemporaryDirectory() as hooked:
            d=Path(hooked); build(d,specs,verified=True,hooks=True)
            assert 'scoreboard players set #journal ocs_ctl 1' in (d/'data/origins_starter/function/load.mcfunction').read_text()
        with TemporaryDirectory() as path:
            bad=Path(path)/'mismatch.json';obj=json.loads(actual.read_text())
            for r in obj['rooms'].values():
                r['proof']=str(actual.resolve().parent/r['proof'])
                r['job']=[str(actual.resolve().parent/p) for p in (r['job'] if isinstance(r['job'],list) else [r['job']])]
            name=next(iter(obj['rooms']))
            obj['rooms'][name]['anchors']['combine'][0]+=1
            bad.write_text(json.dumps(obj),encoding='utf8')
            try:load_manifest(bad)
            except ValueError:pass
            else:raise AssertionError('guessed location compiled')

def test_archive_presentation():
    # Independent member fingerprint from 6efe08bd, not an approval to start a server.
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        build(root,fixture_rooms(),verified=True,hooks=True,archive_presentation=True)
        members={f.relative_to(root).as_posix():sha256(f.read_bytes()).hexdigest()
                 for f in root.rglob('*') if f.is_file()}
        serialized=json.dumps(members,sort_keys=True,separators=(',',':')).encode()
        assert len(members)==157
        assert sha256(serialized).hexdigest()=='45fee8785feb815a1766bdbe264631215745d0d534d2b211812777ebcb7aeb11'


if __name__=='__main__':
    test_roles();test_paired_returns();test_lethal_tick();test_physical_presence();test_archive_presentation();test_pack(Path(sys.argv[1]) if len(sys.argv)>1 else None)
    check_earned_level(load_manifest(Path(sys.argv[1])) if len(sys.argv)>1 else None)
    print('Starter solo and dual-realm roster, stale cancellation, no grief, dormant hooks, and reviewed geometry PASS')
