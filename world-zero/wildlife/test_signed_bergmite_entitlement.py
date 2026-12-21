"""Pure protocol fixture and real SQLite recovery; never a fabricated game event or issuer."""
from dataclasses import replace
from hashlib import sha256
import hmac
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import UUID

from canonical_drop_evidence_gate import End, RetainedWildEnd, Start
from canonical_drop_outbox import Conflict, Plan
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import claim_identity, compile_tables
from signed_bergmite_entitlement import (_CONSUMED_NAME, _Scope, _VerifiedReceipt, _record_held_recipient,
                                         _sealed_row, _verified, HOLD, open_signed_bergmite_entitlement,
                                         _RECEIPT_NAME, _record_spooled_recipient, _LATE_MAP, _CURRENT_MAP, _COMMERCIAL_MAP)

KEY = bytes(range(32))
WORLD = 'private-proof:articuno/native'
DEPLOY, SAVE, ENTITY, POKEMON, PLAYER, BATTLE = [UUID(int=i) for i in range(21, 27)]


def _sign(fields):
    # Synthetic protocol producer in this file only; no authority or actual event.
    body = '\t'.join(map(str, fields)).encode('ascii')
    return body + b'\t' + hmac.digest(KEY, body, 'sha256').hex().encode('ascii') + b'\n'


class ReceiptPolicy(unittest.TestCase):
    def test_exact_java_v2_consumption_golden(self):
        x = lambda i: UUID(int=(1 << 64) | i)
        shape = _VerifiedReceipt(x(1),x(2),'fixture',x(3),x(4),50,x(5),x(6),x(7),'','',True)
        self.assertEqual(sha256(_sealed_row(shape)).hexdigest(),
                         '309593bcbc38801cc47352c0245551e8f34ea84ecc0f341398ab512debe62030')

    def test_exact_java_v4_consumption_golden(self):
        x = lambda i: UUID(int=(1 << 64) | i)
        shape = _VerifiedReceipt(x(1),x(2),'fixture',x(3),x(4),50,x(5),x(6),x(7),'','',False,True)
        self.assertEqual(sha256(_sealed_row(shape)).hexdigest(),
                         '658593a14fbad58bd036ae9dcbc7922b043b3212090332329e5f5bcd5c1a4133')

    def test_exact_java_v5_consumption_golden(self):
        x = lambda i: UUID(int=(1 << 64) | i)
        shape = _VerifiedReceipt(x(1),x(2),'fixture',x(3),x(4),50,x(5),x(6),x(7),'','',False,False,True)
        self.assertEqual(sha256(_sealed_row(shape)).hexdigest(),
                         '5c1ae319a50709995113f122bb47bd4d8efe7a0bc47396eb374574d5f946483b')

    def test_off_and_nonreceipt(self):
        with self.assertRaises(PermissionError):
            open_signed_bergmite_entitlement('file-that-must-not-be-opened')
        with self.assertRaises(ValueError):
            _verified(b'{}\n', KEY, _Scope(DEPLOY, SAVE, WORLD, Path('/tmp')))


@unittest.skipUnless(os.environ.get('ORIGINS_CANONICAL_CATALOG'), 'requires exact pinned Stage II bytes')
class DurableEntitlement(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)
        self.path = self.root/'drop.sqlite'
        self.catalog = Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        self.profile = compile_tables(self.catalog)['cobblemon:bergmite']
        self.ledger = _SpawnLedger(self.path)
        self.addCleanup(lambda: self.ledger.close())
        self.binding = self.ledger.assign(POKEMON, WORLD, 'Articuno', self.profile, base_wild_original=True)
        self.start = Start(BATTLE, PLAYER, self.binding, True)
        self.ledger.reserve(self.start)
        self.scope = _Scope(DEPLOY, SAVE, WORLD, self.root)
        shape = _VerifiedReceipt(DEPLOY,SAVE,WORLD,ENTITY,POKEMON,60,self.binding.encounter,PLAYER,BATTLE,'','')
        proof_raw = _sealed_row(shape)
        self.consumed = self.root/_CONSUMED_NAME
        self.consumed.touch(mode=0o600)
        self.consumed.write_bytes(proof_raw)
        self.fields = ['ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V1',DEPLOY,SAVE,WORLD,'split-ice-wash-f008','F008',
                       'cobblemon:bergmite','Articuno','6',ENTITY,POKEMON,60,self.binding.encounter,PLAYER,BATTLE,
                       sha256(proof_raw).hexdigest(),'NATIVE_PVW_VICTORY']

    def stage(self, raw=None, scope=None, key=KEY, catalog=None):
        return _record_held_recipient(self.ledger, raw if raw is not None else _sign(self.fields),
                                      scope or self.scope, key, self.catalog if catalog is None else catalog)

    def counts(self):
        return tuple(self.ledger.db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
                     for table in ('signed_bergmite_held_entitlements','claims','retired_unpaid_drop_battles'))

    def test_composed_map_cutover_hold_only_and_cross_version_denial(self):
        late_scope = replace(self.scope, independently_reviewed_later_map=True)
        shape = _VerifiedReceipt(DEPLOY,SAVE,WORLD,ENTITY,POKEMON,60,self.binding.encounter,PLAYER,BATTLE,'','',True)
        v2_consumed = _sealed_row(shape)
        late_fields = list(self.fields)
        late_fields[0] = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V2'
        late_fields[15] = sha256(v2_consumed).hexdigest()
        late_fields.extend(_LATE_MAP)
        raw = _sign(late_fields)
        with self.assertRaises(ValueError):
            self.stage(raw)
        with self.assertRaises(ValueError):
            self.stage(raw, late_scope)  # V1 consumed file still occupies shared name
        self.consumed.write_bytes(v2_consumed)
        with self.assertRaises(ValueError):
            self.stage(_sign(self.fields), late_scope)
        for i in (17,18,19):
            changed = list(late_fields)
            changed[i] = '0'*64
            with self.assertRaises(ValueError):
                self.stage(_sign(changed), late_scope)
        self.assertEqual(self.counts(), (0,0,0))
        self.assertEqual(self.stage(raw,late_scope), HOLD)
        self.assertEqual(self.stage(raw,late_scope), HOLD)
        self.assertEqual(self.counts(), (1,0,0))
        self.assertIsNone(self.ledger.lease(100))
        self.consumed.write_bytes(_sealed_row(replace(shape,later_map=False)))
        with self.assertRaises(Conflict):
            self.stage()  # V1 signed otherwise exact proof cannot replace V2 row
        self.assertEqual(self.counts(), (1,0,0))

    def test_current_v4_hold_only_wrong_scope_and_cross_version_refusal(self):
        current_scope = replace(self.scope, independently_reviewed_current_map=True)
        late_scope = replace(self.scope, independently_reviewed_later_map=True)
        shape = _VerifiedReceipt(DEPLOY,SAVE,WORLD,ENTITY,POKEMON,60,self.binding.encounter,PLAYER,BATTLE,'','',False,True)
        current = _sealed_row(shape)
        fields = list(self.fields)
        fields[0] = 'ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V4'
        fields[15] = sha256(current).hexdigest()
        fields.extend(_CURRENT_MAP)
        raw = _sign(fields)
        for scope in (self.scope, late_scope, replace(current_scope,independently_reviewed_later_map=True)):
            with self.assertRaises(ValueError):
                self.stage(raw, scope)
        with self.assertRaises(ValueError):
            self.stage(raw,current_scope)  # old consumed marker still fixed
        self.consumed.write_bytes(current)
        for i in (17,18,19):
            changed=list(fields);changed[i]='0'*64
            with self.assertRaises(ValueError):
                self.stage(_sign(changed),current_scope)
        self.assertEqual(self.counts(),(0,0,0))
        self.assertEqual(self.stage(raw,current_scope),HOLD)
        self.assertEqual(self.stage(raw,current_scope),HOLD)
        self.assertEqual(self.counts(),(1,0,0))
        self.assertIsNone(self.ledger.lease(100))
        # V4 receipt publication is fixed; old canonical event cannot
        # overwrite or rebind the durable held recipient.
        self.consumed.write_bytes(_sealed_row(replace(shape,current_map=False)))
        with self.assertRaises(Conflict):
            self.stage()
        self.assertEqual(self.counts(),(1,0,0))

    def test_commercial_v5_hold_only_wrong_scope_and_cross_version_refusal(self):
        v5 = replace(self.scope, independently_reviewed_commercial_map=True)
        v4 = replace(self.scope, independently_reviewed_current_map=True)
        shape = _VerifiedReceipt(DEPLOY,SAVE,WORLD,ENTITY,POKEMON,60,self.binding.encounter,PLAYER,BATTLE,'','',False,False,True)
        proof = _sealed_row(shape)
        fields=list(self.fields)
        fields[0]='ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V5'
        fields[15]=sha256(proof).hexdigest()
        fields.extend(_COMMERCIAL_MAP)
        raw=_sign(fields)
        for scope in (self.scope,v4,replace(v5,independently_reviewed_current_map=True),replace(v5,independently_reviewed_later_map=True)):
            with self.assertRaises(ValueError): self.stage(raw,scope)
        with self.assertRaises(ValueError): self.stage(raw,v5)
        self.consumed.write_bytes(proof)
        for i in (17,18,19):
            changed=list(fields);changed[i]='0'*64
            with self.assertRaises(ValueError): self.stage(_sign(changed),v5)
        self.assertEqual(self.counts(),(0,0,0))
        self.assertEqual(self.stage(raw,v5),HOLD)
        self.assertEqual(self.stage(raw,v5),HOLD)
        self.assertEqual(self.counts(),(1,0,0))
        self.assertIsNone(self.ledger.lease(100))
        v4proof=_sealed_row(replace(shape,commercial_map=False,current_map=True))
        v4fields=list(fields);v4fields[0]='ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V4'
        v4fields[15]=sha256(v4proof).hexdigest();v4fields[17:]=_CURRENT_MAP
        self.consumed.write_bytes(v4proof)
        with self.assertRaises(Conflict): self.stage(_sign(v4fields),v4)
        self.assertEqual(self.counts(),(1,0,0))

    def test_recovery_in_new_process_and_no_dispatch(self):
        self.assertEqual(self.profile.drops, ())
        self.assertEqual(self.stage(), HOLD)
        self.assertEqual(self.counts(), (1,0,0))
        self.assertIsNone(self.ledger.lease(100))
        raw = self.root/'fixture.receipt'
        raw.write_bytes(_sign(self.fields))
        self.ledger.close()
        code = """
from pathlib import Path
from signed_bergmite_entitlement import _Scope, _record_held_recipient, HOLD
from canonical_drop_spawn_ledger import _SpawnLedger
from test_signed_bergmite_entitlement import KEY, DEPLOY, SAVE, WORLD
import os,sys
d=Path(sys.argv[1])
ledger=_SpawnLedger(d/'drop.sqlite')
assert _record_held_recipient(ledger,(d/'fixture.receipt').read_bytes(),_Scope(DEPLOY,SAVE,WORLD,d),
    KEY,Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())==HOLD
assert ledger.db.execute('SELECT count(*) FROM signed_bergmite_held_entitlements').fetchone()==(1,)
assert ledger.lease(101) is None
ledger.close()
"""
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
        subprocess.run([sys.executable, '-B', '-c', code, str(self.root)], env=env, check=True, timeout=10)
        self.ledger = _SpawnLedger(self.path)
        self.assertEqual(self.counts(), (1,0,0))
        self.assertEqual(self.ledger.db.execute("""
            SELECT entity,recipient,realm,state FROM signed_bergmite_held_entitlements
        """).fetchone(), (ENTITY.hex,PLAYER.hex,'Articuno',HOLD))

    def test_spool_only_exact_final_after_restart(self):
        raw = _sign(self.fields)
        final = self.root/_RECEIPT_NAME
        partial = self.root/'.origins-receipt-work-before-link.tmp'
        partial.touch(mode=0o600)
        partial.write_bytes(raw)
        with self.assertRaises(FileNotFoundError):
            _record_spooled_recipient(self.ledger, self.scope, KEY, self.catalog)
        self.assertEqual(self.counts(), (0,0,0))
        final.symlink_to(partial)
        with self.assertRaises(OSError):
            _record_spooled_recipient(self.ledger, self.scope, KEY, self.catalog)
        final.unlink()
        java_cp = os.environ.get('ORIGINS_SIGNED_SPOOL_TEST_CP')
        if java_cp:
            subprocess.run(['java','-cp',java_cp,'origins.nativeproof.SignedBergmiteReceiptSpoolTest',
                            'fixture-only',str(self.root),str(partial)],check=True,timeout=15)
        else:
            # Synthetic test-only transport fixture; still validates the production reader.
            os.link(partial, final)
        self.assertEqual(_record_spooled_recipient(self.ledger,self.scope,KEY,self.catalog),HOLD)
        self.ledger.close()
        self.ledger = _SpawnLedger(self.path)
        self.assertEqual(_record_spooled_recipient(self.ledger,self.scope,KEY,self.catalog),HOLD)
        self.assertEqual(self.counts(), (1,0,0))
        self.assertIsNone(self.ledger.lease(100))
        self.consumed.unlink()
        with self.assertRaises(FileNotFoundError):
            _record_spooled_recipient(self.ledger,self.scope,KEY,self.catalog)
        self.assertEqual(self.counts(), (1,0,0))

    def test_wrong_envelope_and_signed_field_mutations(self):
        permitted = _sign(self.fields)
        for raw in (b'{}\n', permitted.replace(b'Articuno', b'Moltres'), permitted + b'\n'):
            with self.subTest(raw=raw[:30]), self.assertRaises(ValueError):
                self.stage(raw)
        for i,v in ((0,'OLD'),(2,UUID(int=400)),(4,'frostpine'),(5,'F028'),(6,'cobblemon:swinub'),
                    (7,'Zapdos'),(8,'7'),(9,UUID(int=401)),(10,UUID(int=402)),(11,'060'),
                    (12,UUID(int=403)),(13,UUID(int=404)),(14,UUID(int=405)),(15,'f'*64),(16,'CAPTURE')):
            mutation = list(self.fields)
            mutation[i] = v
            with self.subTest(field=i), self.assertRaises(ValueError):
                self.stage(_sign(mutation))
        with self.assertRaises(ValueError):
            self.stage(key=b'z'*32)
        with self.assertRaises(ValueError):
            self.stage(scope=replace(self.scope, retained_world=UUID(int=90)))
        self.assertEqual(self.counts(), (0,0,0))

    def test_independent_ledger_identities_cannot_alias(self):
        # Mirror the Java pre-consumption guard for every pair of independent IDs.
        # Native entity UUID vs Pokémon UUID is deliberately not covered by this rule.
        indices = (10, 12, 13, 14)
        for offset, left in enumerate(indices):
            for right in indices[offset + 1:]:
                fields = list(self.fields)
                fields[right] = fields[left]
                with self.subTest(left=left, right=right), self.assertRaises(ValueError):
                    _verified(_sign(fields), KEY, self.scope)
        self.assertEqual(self.counts(), (0, 0, 0))
        self.assertEqual(self.stage(), HOLD)
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_missing_replaced_tampered_or_insecure_consumption_fails_closed(self):
        data = self.consumed.read_bytes()
        self.consumed.unlink()
        with self.assertRaises(OSError):
            self.stage()
        scratch = self.root/'existing'
        scratch.write_bytes(data)
        self.consumed.symlink_to(scratch)
        with self.assertRaises(OSError):
            self.stage()
        self.consumed.unlink()
        self.consumed.write_bytes(data + b'wrong')
        self.consumed.chmod(0o600)
        with self.assertRaises(ValueError):
            self.stage()
        self.consumed.write_bytes(data)
        self.consumed.chmod(0o644)
        with self.assertRaises(ValueError):
            self.stage()
        self.assertEqual(self.counts(), (0,0,0))

    def test_retained_reservation_account_and_realm_must_match(self):
        for column,v in (('participant',UUID(int=88).hex),('realm','Moltres'),('world','wrong'),('battle',UUID(int=89).hex)):
            old, = self.ledger.db.execute(f'SELECT {column} FROM drop_spawns').fetchone()
            self.ledger.db.execute(f'UPDATE drop_spawns SET {column}=?',(v,))
            with self.subTest(column=column), self.assertRaises(Conflict):
                self.stage()
            self.ledger.db.execute(f'UPDATE drop_spawns SET {column}=?',(old,))
        with self.assertRaises(ValueError):
            self.stage(catalog=b'{"archived": "Glacial Shard"}')
        self.assertEqual(self.counts(), (0,0,0))

    def test_cannot_promote_ordinary_claim_or_release_from_held(self):
        end = End(BATTLE, PLAYER, POKEMON, 1, 1, 'VICTORY', True, True, True, True)
        claim = Plan(claim_identity(BATTLE,POKEMON), PLAYER, 'f'*64, (('origins:glacial_shard',1),))
        self.assertEqual(self.stage(), HOLD)
        with self.assertRaisesRegex(Conflict, 'not an ordinary drop claim'):
            self.ledger.consume(self.start,end,self.profile,claim,won_in_current_instance=True)
        loss = RetainedWildEnd(BATTLE,PLAYER,POKEMON,WORLD,'PLAYER_DEFEATED',True,True,True,True)
        with self.assertRaisesRegex(Conflict,'not a releasable ordinary battle'):
            self.ledger.release_unpaid(self.start,loss)
        self.assertEqual(self.counts(), (1,0,0))
