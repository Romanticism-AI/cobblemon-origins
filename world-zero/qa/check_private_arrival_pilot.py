"""Verify one independently scoped Arrival choice, not the full player journal.

This does not produce observations, install a collector or validate credentials.
The exact build scope and final digest are obtained out of band from the
reviewed launch and trusted collector, never derived from the input journal.
"""
import argparse
import json
from pathlib import Path

from check_private_player_journal import (
    ARCHIVE, COURTS, HEX32, HEX64, SOURCES, WORLD, Verification, hexnum, int_range,
    near, need, read_json, within_expected,
)

STEPS = ('open', 'join', 'challenge', 'intent', 'transfer', 'result', 'leave', 'checkpoint')
BUILD = ('source_revision', 'world_sha256', 'packset_sha256', 'collector', 'mode')
ADDITIONAL = ('preflight_sha256', 'scenario')
SCENARIO = 'arrival-choice/articuno'
POSITION = COURTS['articuno'][1]
COMMAND = 'trigger owca_input set 10'


class ArrivalPilot(Verification):
    sources = dict(SOURCES, transfer='server-canonical-arrival-dispatch')

    def __init__(self, scope, key, expected_final):
        need(isinstance(scope, dict) and scope.get('schema') == 'origins/private-arrival-pilot/1'
             and set(scope) == {'schema', 'run', *BUILD, *ADDITIONAL}
             and scope['scenario'] == SCENARIO and hexnum(scope['preflight_sha256'], HEX64)
             and hexnum(expected_final, HEX64), 'invalid reviewed launch and seal scope')
        super().__init__(dict({k: scope[k] for k in ('run', *BUILD)},
                              schema='origins/private-client-trust/1'), key, {})
        self.scope = scope.copy()
        self.expected_final = expected_final
        self.seat = None
        self.token = None
        self.issued_tick = self.intent_tick = self.transfer_tick = None
        self.ordinal = None

    def submit(self, record):
        need(self.seq < len(STEPS) and isinstance(record, dict)
             and isinstance(record.get('event'), dict)
             and record['event'].get('type') == STEPS[self.seq], 'unexpected pilot sequence')
        super().submit(record)

    def on_open(self, p):
        need(all(k in p and p[k] == self.scope[k] for k in ADDITIONAL),
             'not the independently reviewed launch')
        super().on_open({k: v for k, v in p.items() if k not in ADDITIONAL})

    def on_join(self, p):
        super().on_join(p)
        self.seat = self.identity(p)

    def on_challenge(self, p):
        need(set(p) == {'actor', 'session', 'token', 'scenario'} and self.still(p) == self.seat
             and p['scenario'] == SCENARIO, 'invalid pilot challenge')
        need(hexnum(p['token'], HEX32), 'invalid pilot token')
        self.token = p['token']
        self.issued_tick = self.tick

    def bound(self, p, extras):
        need(set(p) == {'actor', 'session', 'token', 'ordinal', *extras}
             and self.still(p) == self.seat and p['token'] == self.token
             and int_range(p['ordinal'], 1, 2**53-1)
             and self.issued_tick <= self.tick <= self.issued_tick + 600,
             'pilot observation outside the same bounded actor/operation')

    def on_intent(self, p):
        self.bound(p, ('command', 'before'))
        s = p['before']
        need(p['command'] == COMMAND and isinstance(s, dict)
             and set(s) == {'world', 'feet', 'realm', 'protection', 'arrival_armed'}
             and s['world'] == WORLD and near(s['feet'], ARCHIVE, 6.1)
             and within_expected(s['realm'], 0) and within_expected(s['protection'], 0)
             and within_expected(s['arrival_armed'], 1), 'invalid packet-bound Archive intent')
        self.ordinal = p['ordinal']
        self.intent_tick = self.tick

    def on_transfer(self, p):
        self.bound(p, ('operation',))
        need(p['ordinal'] == self.ordinal + 1 and p['operation'] == 'canonical-arrival-transfer',
             'missing actual same-operation transfer dispatch')
        self.transfer_tick = self.tick

    def on_result(self, p):
        self.bound(p, ('observed',))
        s = p['observed']
        need(p['ordinal'] == self.ordinal + 2 and self.tick > self.intent_tick
             and self.tick >= self.transfer_tick and isinstance(s, dict)
             and set(s) == {'world', 'feet', 'realm', 'protection', 'arrival_armed', 'class_unchanged'}
             and s['world'] == WORLD and near(s['feet'], POSITION, 1.65)
             and within_expected(s['realm'], 1) and int_range(s['protection'], 1, 80)
             and within_expected(s['arrival_armed'], 1) and s['class_unchanged'] is True,
             'missing later read-only Stillwing outcome')

    def on_checkpoint(self, p):
        need(p == {'final': True, 'scenario': SCENARIO} and p['final'] is True
             and not self.online and self.prev == self.expected_final,
             'pilot seal missing or does not match independently retained digest')
        self.sealed = True

    def report(self):
        need(self.sealed, 'unsealed pilot')
        return {'valid_chain': True, 'scope': self.scope['mode'], 'scenario': SCENARIO,
                'source_revision': self.scope['source_revision'], 'events_checked': self.seq,
                'authenticated_arrival_choice_verified': self.scope['mode'] == 'authenticated',
                'fixture_arrival_choice_verified': self.scope['mode'] == 'fixture',
                'authenticated_client_verified': False, 'native_boss_verified': False,
                'reward_verified': False}


def check(path, scope, key, expected_final):
    v = ArrivalPilot(scope, key, expected_final)
    need(path.stat().st_size <= 32768, 'oversize pilot journal')
    with path.open('rb') as f:
        for line in f:
            need(0 < len(line) <= 4096 and line.endswith(b'\n'), 'malformed pilot journal line')
            v.submit(read_json(line))
    return v.report()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('journal', type=Path)
    p.add_argument('--reviewed-launch', type=Path, required=True)
    p.add_argument('--key-file', type=Path, required=True)
    p.add_argument('--expected-seal', required=True)
    args = p.parse_args()
    try:
        print(json.dumps(check(args.journal, read_json(args.reviewed_launch.read_bytes()),
                               args.key_file.read_bytes(), args.expected_seal), indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        p.exit(2, 'Rejected pilot: no player action credited.\n')
