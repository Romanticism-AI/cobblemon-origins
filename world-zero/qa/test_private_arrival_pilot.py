"""Synthetic command-line tests: no authentication or Minecraft process."""
import copy
import hashlib
import hmac
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from check_private_arrival_pilot import ArrivalPilot, COMMAND, POSITION, SCENARIO
from check_private_player_journal import ARCHIVE, WORLD, ZERO, raw

HERE = Path(__file__).resolve().parent
KEY = b'only a synthetic test fixture for the pilot verifier'
SCOPE = {'schema': 'origins/private-arrival-pilot/1', 'mode': 'fixture', 'run': '1'*32,
         'source_revision': '2'*40, 'world_sha256': '3'*64, 'packset_sha256': '4'*64,
         'collector': '5'*32, 'preflight_sha256': '6'*64, 'scenario': SCENARIO}
IDENTITY = {'actor': '7'*32, 'session': '8'*32}
OPERATION = dict(IDENTITY, token='9'*32)


def feet(p):
    return [p[0] + .5, p[1], p[2] + .5]


def records():
    return [
        ('open', 0, {k: v for k, v in SCOPE.items() if k not in ('schema', 'run')} |
         dict(online_mode=True, secure_profiles=True, isolated=True, rcon=False, network_players=True)),
        ('join', 1, dict(IDENTITY, mojang_verified=True, transport='network', operator=False)),
        ('challenge', 2, dict(OPERATION, scenario=SCENARIO)),
        ('intent', 4, dict(OPERATION, ordinal=710, command=COMMAND,
                           before=dict(world=WORLD, feet=feet(ARCHIVE), realm=0, protection=0, arrival_armed=1))),
        ('transfer', 4, dict(OPERATION, ordinal=711, operation='canonical-arrival-transfer')),
        ('result', 5, dict(OPERATION, ordinal=712, observed=dict(world=WORLD, feet=feet(POSITION), realm=1,
                                                               protection=79, arrival_armed=1, class_unchanged=True))),
        ('leave', 6, IDENTITY.copy()),
        ('checkpoint', 7, dict(final=True, scenario=SCENARIO)),
    ]


def signed(rows, console=False):
    previous = ZERO
    output = []
    for seq, (kind, tick, payload) in enumerate(rows, 1):
        source = 'server-console' if console and kind == 'transfer' else ArrivalPilot.sources[kind]
        event = dict(seq=seq, run=SCOPE['run'], prev=previous, tick=tick, type=kind, source=source, payload=payload)
        wrapper = dict(event=event, mac=hmac.new(KEY, raw(event), hashlib.sha256).hexdigest())
        encoded = raw(wrapper)
        output.append(encoded + b'\n')
        previous = hashlib.sha256(encoded).hexdigest()
    return b''.join(output), previous


def test():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        journal, scope, key = (d / n for n in ('journal', 'reviewed', 'key'))
        key.write_bytes(KEY)

        def run(rows=None, review=SCOPE, seal=None, console=False, truncate=False):
            content, expected = signed(records() if rows is None else rows, console=console)
            journal.write_bytes(content[:-1] if truncate else content)
            scope.write_text(json.dumps(review))
            return subprocess.run([sys.executable, '-B', str(HERE/'check_private_arrival_pilot.py'), str(journal),
                                   '--reviewed-launch', str(scope), '--key-file', str(key),
                                   '--expected-seal', expected if seal is None else seal],
                                  text=True, capture_output=True)

        good = run()
        assert good.returncode == 0, good.stderr
        report = json.loads(good.stdout)
        assert report['fixture_arrival_choice_verified'] and report['events_checked'] == 8
        assert all(not report[k] for k in ('authenticated_arrival_choice_verified', 'authenticated_client_verified',
                                           'native_boss_verified', 'reward_verified'))
        rejects = dict(old_revision=run(review=dict(SCOPE, source_revision='a'*40)),
                       old_world=run(review=dict(SCOPE, world_sha256='a'*64)),
                       old_packset=run(review=dict(SCOPE, packset_sha256='a'*64)),
                       bad_preflight=run(review=dict(SCOPE, preflight_sha256='a'*64)),
                       fixture_promoted=run(review=dict(SCOPE, mode='authenticated')),
                       old_run=run(review=dict(SCOPE, run='c'*32)),
                       wrong_seal=run(seal='b'*64), console=run(console=True),
                       prefix=run(rows=records()[:-1]), truncated=run(truncate=True),
                       extra=run(rows=records()+records()[-1:]), missing_dispatch=run(rows=records()[:4]+records()[5:]))
        for name, idx, field, value in (
                ('other_literal', 3, 'command', 'trigger owca_input set 20'), ('wrong_session', 5, 'session', 'a'*32),
                ('wrong_token', 4, 'token', 'a'*32), ('gapped_stream', 4, 'ordinal', 714),
                ('wrong_operation', 4, 'operation', 'class-reselect'), ('operator_login', 1, 'operator', True),
                ('fake_login', 1, 'mojang_verified', False), ('wrong_world', 5, 'observed', dict(world='minecraft:the_nether')),
                ('missing_protection', 5, 'observed', records()[5][2]['observed'] | {'protection': 0})):
            bad = copy.deepcopy(records())
            bad[idx][2][field] = value
            rejects[name] = run(rows=bad)
        for label, elapsed in (('stale_result', 603), ('same_tick_result', 4)):
            bad = records()
            for index, tick in ((5, elapsed), (6, elapsed + 1), (7, elapsed + 2)):
                kind, _, data = bad[index]
                bad[index] = kind, tick, data
            rejects[label] = run(rows=bad)
        for name, result in rejects.items():
            assert result.returncode == 2 and not result.stdout, (name, result)
        print(f'1 sealed synthetic arrival; {len(rejects)} negative CLI controls; no authenticated player evidence')


if __name__ == '__main__':
    test()
