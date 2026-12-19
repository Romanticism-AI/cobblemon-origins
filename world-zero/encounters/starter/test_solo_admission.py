"""Offline negative/security regressions for the solo issuer and reviewed source gates."""
from dataclasses import dataclass,replace
import hashlib
import hmac
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from build_solo_admission import LIMIT,SCHEMA,PLAYER_SCOPE,bind_rooms,build,stable,verify_policy,load_reviewed_rooms
from build_starter import SITES

@dataclass
class Player:
    world:str='minecraft:overworld'
    realm:int=2
    level:int=3
    active:bool=False
    alive:bool=True
    settled:bool=True
    standing:bool=True
    floor:bool=True
    mode:str='adventure'
    seen:int=0

class Ledger:
    def __init__(self,low,high):
        self.high=low-1;self.mirror=low-1;self.limit=high;self.used=set()
    def issue(self,p,site,now,ttl,*,armed,room_ready):
        _,realm,min_lv=SITES[site]
        if (not armed or not room_ready or self.high!=self.mirror or self.high>=self.limit
                or not 0<=now<=LIMIT-ttl or p.world!='minecraft:overworld' or p.realm!=realm
                or not min_lv<=p.level<=10 or p.active or not p.alive or not p.settled
                or not p.standing or not p.floor or p.mode!='adventure'):
            return None
        self.high+=1;self.mirror=self.high
        if self.high in self.used or p.seen>=self.high:return None
        self.used.add(self.high)
        return (self.high,1,1,now+ttl)

def test_state():
    ledger=Ledger(LIMIT-2,LIMIT);p=Player()
    for bad in (replace(p,alive=False),replace(p,realm=1),replace(p,level=2),
                replace(p,active=True),replace(p,mode='creative'),replace(p,settled=False),
                replace(p,standing=False),replace(p,floor=False),replace(p,world='custom:other')):
        assert ledger.issue(bad,'reedglass',12,2,armed=True,room_ready=True) is None
    assert ledger.issue(p,'reedglass',12,2,armed=False,room_ready=True) is None
    assert ledger.issue(p,'reedglass',12,2,armed=True,room_ready=False) is None
    assert ledger.issue(p,'reedglass',LIMIT-1,2,armed=True,room_ready=True) is None
    assert ledger.high==LIMIT-3
    # Collision burns this reservation; a dead/rejoining character cannot reuse it.
    ledger.used.add(LIMIT-2)
    assert ledger.issue(p,'reedglass',12,2,armed=True,room_ready=True) is None
    assert ledger.issue(p,'reedglass',12,2,armed=True,room_ready=True)==(LIMIT-1,1,1,14)
    wait=replace(p,seen=LIMIT-1,active=True)
    assert ledger.issue(wait,'reedglass',13,2,armed=True,room_ready=True) is None
    restart=replace(wait,active=False)
    assert ledger.issue(restart,'reedglass',15,2,armed=True,room_ready=True)==(LIMIT,1,1,17)
    assert ledger.issue(p,'reedglass',16,2,armed=True,room_ready=True) is None
    stale=Ledger(100,120);stale.mirror=98
    assert stale.issue(p,'reedglass',12,2,armed=True,room_ready=True) is None
    assert stale.high==99

def test_policy(placements):
    test_policy_rooms(load_reviewed_rooms(placements))

def test_policy_rooms(rooms):
    assert all(len(r['entranceWitness'])==3 for r in rooms.values())
    sites=[k for k in ('iceglass','reedglass','whiteout') if k in rooms]
    if not sites:sites=[sorted(rooms)[0]]
    pol={'schema':SCHEMA,'scope':'isolated_private_solo_only','policy_id':'syntax_fixture',
         'sites':sorted(sites),'bindingSha256':bind_rooms(rooms,sites),
         'nonce_low':100,'nonce_high':101,'lease_ticks':40}
    key=b'only-a-synthetic-test-key-not-for-operation'
    sig=hmac.new(key,stable(pol),hashlib.sha256).hexdigest()
    assert verify_policy(pol,sig,key,rooms)==pol
    for bad in (dict(pol,lease_ticks=41),dict(pol,scope='public'),dict(pol,nonce_high=LIMIT+1),
                dict(pol,nonce_low=True),dict(pol,bindingSha256='0'*64),dict(pol,sites=['unknown'])):
        try:verify_policy(bad,sig,key,rooms)
        except (ValueError,PermissionError):pass
        else:raise AssertionError('tampered policy')
    try:verify_policy(pol,'0'*64,key,rooms)
    except PermissionError:pass
    else:raise AssertionError('forged HMAC')
    with TemporaryDirectory() as d:
        out=Path(d);build(out,rooms,pol)
        path=out/'data/origins_solo/function'
        assert all(f.read_text().startswith('return 0\n') for f in path.rglob('*.mcfunction'))
        assert json.loads((out/'data/minecraft/tags/function/tick.json').read_text())=={'values':[]}
        assert json.loads((out/'data/minecraft/tags/function/load.json').read_text())=={'values':[]}
        assert not any('trigger' in f.read_text() or 'native-victory' in f.read_text()
                       or 'experience add' in f.read_text() for f in path.rglob('*.mcfunction'))
        for site in sites:
            fn=(path/f'issue/{site}.mcfunction').read_text()
            _,realm,lv=SITES[site]
            assert f'owz_realm={realm},owzp_lv={lv}..10' in fn and 'minecraft:overworld' in fn
            assert fn.count('if block ')>=9 and '#mirror osa_state' in fn
            assert '#armed owca_gate matches 1' in fn and '#build owz_state' not in fn
            assert 'scoreboard players set @s ocs_size 1' in fn and 'scoreboard players set @s ocs_role 1' in fn
            assert 'function origins_starter:authority/admit' in fn
            assert 'cts_party' not in fn
        try:build(out,rooms,pol,operator_hooks=True)
        except PermissionError:pass
        else:raise AssertionError('hooks without signed policy')
        # A temporary compiler test only, not authorization or a mounted pack.
        build(out,rooms,pol,signature=sig,key=key,operator_hooks=True)
        assert 'scoreboard players set #armed osa_state 0' in (path/'load.mcfunction').read_text()
        assert json.loads((out/'scope.json').read_text())['armedOnLoad'] is False
        assert not json.loads((out/'scope.json').read_text())['public']
        assert not json.loads((out/'scope.json').read_text())['playerRequestHook']
        assert not (path/'player').exists()
    with TemporaryDirectory() as d:
        out=Path(d)
        player_policy=dict(pol,scope=PLAYER_SCOPE)
        try:build(out,rooms,player_policy,signature=sig,key=key,operator_hooks=True)
        except PermissionError:pass
        else:raise AssertionError('operator-only signature cannot enable player requests')
        psig=hmac.new(key,stable(player_policy),hashlib.sha256).hexdigest()
        build(out,rooms,player_policy,signature=psig,key=key,operator_hooks=True)
        assert json.loads((out/'scope.json').read_text())['playerRequestHook']
        assert json.loads((out/'data/minecraft/tags/function/tick.json').read_text())=={'values':['origins_solo:player/tick']}
        path=out/'data/origins_solo/function'
        tick=(path/'player/tick.mcfunction').read_text()
        request=(path/'player/request.mcfunction').read_text()
        assert tick.splitlines()[0]=='execute unless score #armed osa_state matches 1 run return 0'
        assert 'as @a[scores={osa_enter=1}]' in tick
        assert request.index('reset @s osa_enter') < request.index('if function origins_solo:operator/admit')
        assert 'if function origins_solo:player/eligible' in request
        assert 'if function origins_solo:operator/admit run return run function origins_solo:player/admitted' in request
        assert (path/'player/admitted.mcfunction').read_text().splitlines()[-1]=='function origins_starter:prompt/current'
        eligible=(path/'player/eligible.mcfunction').read_text()
        assert 'unless score #armed owpa_gate matches 1' in eligible
        assert 'unless score @s owpa_home = @s owz_realm' in eligible
        assert 'origins_canonical_class:eligible/starter_slot_1' in eligible
        hints=(path/'player/hint.mcfunction').read_text()
        assert hints.count('if block ')==len(sites)*9
        assert hints.count('unless entity @s[tag=osa.hint.')==len(sites)
        for site in sites:
            hint=(path/f'player/hint/{site}.mcfunction').read_text()
            assert '/trigger osa_enter set 1' in hint
            assert 'No boss credit' in hint
            assert 'operator/admit' not in hint and 'scoreboard ' not in hint
        assert 'owzp_class=1..6' in eligible
        assert '#previous osa_state = #now ocs_clock' in (path/f'issue/{sites[0]}.mcfunction').read_text()
        for name in ('load','operator/disarm'):
            assert 'scoreboard players reset * osa_enter' in (path/(name+'.mcfunction')).read_text()
        assert not any(x in request for x in ('ocs_stage','ocs_live','native-victory','experience','loot'))

if __name__=='__main__':
    test_state();test_policy(Path(sys.argv[1]))
    print('Solo nonce exhaustion/collision/drift, death/rejoin, level/realm, sealed policy and private unarmed hooks PASS')
