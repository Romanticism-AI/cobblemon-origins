"""Offline command topology against the reviewed court proof, not a native cast."""
import os
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from private_priest_cleanse import build, write, NS, CONSENT, COOLDOWN, TARGET_TAG


class Cleanse(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof=Path(os.environ['ORIGINS_ARRIVAL_PROOF'])
        cls.files=build(cls.proof)

    def fn(self,key):
        return self.files[f'data/{NS}/function/{key}.mcfunction']

    def test_exact_source_build_deterministic_and_exclusive(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            a,b,c=(root/p for p in ('a.zip','b.zip','bad.zip'))
            write(self.proof,a)
            write(self.proof,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with self.assertRaises(FileExistsError):
                write(self.proof,a)
            source=root/'changed.json'
            source.write_bytes(self.proof.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'court proof'):
                write(source,c)
            self.assertFalse(c.exists())

    def test_off_and_exact_current_scope(self):
        for name in ('load','operator/disarm'):
            body=self.fn(name)
            self.assertIn('set #armed owpc_gate 0',body)
            for k in ('optleft','optdeath','consent','use','ready','self'):
                self.assertIn(f'reset * owpc_{k}',body)
        self.assertIn('function origins_canonical_arrival:pad/articuno',self.fn('operator/arm'))
        for witness in ('minecraft:overworld','gamemode=adventure','OnGround:1b','DeathTime:0s',
                        'owz_realm=1','owpa_home=1','owz_entry_safe=0','x=-1175.5,y=116,z=-501.5,distance=..2',
                        'eligible/starter_slot_1','origins_canonical_class:court','owca_gate','owpa_gate'):
            self.assertIn(witness,self.fn('scope'))
        self.assertNotIn('owpy_', ''.join(self.files.values()))

    def test_distinct_expiring_consent_invalidated_and_withdrawals_precede_casts(self):
        tick=self.fn('tick')
        self.assertLess(tick.index(':clear'),tick.index(':withdraw'))
        self.assertLess(tick.index(':withdraw'),tick.index(':cast'))
        self.assertIn('remove @a[scores={owpc_consent=1..}] owpc_consent 1',tick)
        self.assertIn(f'set @s owpc_consent {CONSENT}',self.fn('volunteer'))
        self.assertIn('reset @s owpc_consent',self.fn('withdraw'))
        for check in ('owpc_optleft = @s owpc_leave','owpc_optdeath = @s owpc_death','owpc_self matches 1 run return 0',
                      'owpc_consent matches 1..','active_effects[{id:"minecraft:slowness"}]'):
            self.assertIn(check,self.fn('recipient'))

    def test_zero_or_multiple_targets_never_execute_only_scoped_instruction(self):
        cast=self.fn('cast')
        apply=self.fn('apply')
        self.assertIn('as @a[distance=..3] at @s if function '+NS+':recipient',cast)
        self.assertIn('#count owpc_result matches 1 as @a[distance=..3,scores={owpc_ready=1}]',cast)
        self.assertIn('#count owpc_result matches 0 run return run tellraw',cast)
        self.assertIn('#count owpc_result matches 2.. run return run tellraw',cast)
        self.assertLess(apply.index(':recipient'),apply.index('effect clear'))
        self.assertEqual([line.strip() for content in self.files.values() for line in content.splitlines()
                          if 'effect clear ' in line],
                         ['execute store success score #effect owpc_result run effect clear @s minecraft:slowness'])
        self.assertNotIn('effect give ',''.join(self.files.values()))

    def test_no_cooldown_or_consumption_without_command_success(self):
        cast,apply=self.fn('cast'),self.fn('apply')
        self.assertIn('owzp_class matches 5',cast)
        self.assertNotIn('owzp_class',self.fn('volunteer'))
        self.assertNotIn('owzp_class',self.fn('recipient'))
        self.assertLess(cast.index('set @s owpc_self 1'),cast.index(':nominate'))
        self.assertEqual(cast.count('reset @a[scores={owpc_self=1}] owpc_self'),2)
        self.assertLess(cast.index('owpc_cool matches 0'),cast.index(':nominate'))
        self.assertLess(cast.index('unless score #effect owpc_result matches 1'),
                        cast.index(f'owpc_cool {COOLDOWN}'))
        self.assertLess(apply.index('unless score #effect owpc_result matches 1'),apply.index('reset @s owpc_consent'))
        self.assertNotIn('owpc_cool',self.fn('operator/disarm'))
        for forbidden in ('damage ', 'attribute ', 'give @','experience ','advancement grant','owzp_xp',
                          'spawnpokemon','teleport ','owad_','loot '):
            self.assertNotIn(forbidden,''.join(self.files.values()))

    def test_native_gaze_uses_caster_view_and_exact_current_volunteer(self):
        rule=json.loads(self.files[f'data/{NS}/predicate/visible_candidate.json'])
        self.assertEqual(rule,{'condition':'minecraft:entity_properties','entity':'this',
            'predicate':{'type_specific':{'type':'minecraft:player','looking_at':{
                'type':'minecraft:player','nbt':'{Tags:["'+TARGET_TAG+'"]}'}}}})
        aimed=self.fn('aimed').splitlines()
        self.assertEqual(aimed,[
            'scoreboard players set #aimed owpc_result 0',
            f'tag @s add {TARGET_TAG}',
            f'execute as @a[scores={{owpc_self=1}},limit=1] at @s if predicate {NS}:visible_candidate '
            'run scoreboard players set #aimed owpc_result 1',
            f'tag @s remove {TARGET_TAG}',
            'execute unless score #aimed owpc_result matches 1 run return 0',
            'return 1'])
        self.assertEqual(self.fn('nominate').splitlines(),[
            f'execute unless function {NS}:aimed run return 0',f'function {NS}:pick'])
        self.assertLess(self.fn('apply').index(':aimed'),self.fn('apply').index('effect clear'))
        cast=self.fn('cast')
        self.assertIn(f'if function {NS}:recipient run function {NS}:nominate',cast)
        self.assertLess(cast.index(f'tag @a[tag={TARGET_TAG}] remove {TARGET_TAG}'),cast.index(':nominate'))

    def test_lethal_tick_rejected_and_offline_intents_are_flushed(self):
        self.assertIn('execute if entity @s[nbt={Health:0.0f}] run return 0',self.fn('scope'))
        tick=self.fn('tick')
        self.assertLess(tick.index(':cast'),tick.index('scoreboard players reset * owpc_use'))
        self.assertLess(tick.index('scoreboard players reset * owpc_use'),tick.index(':prompt'))

    def test_reviewed_historical_bytes_stay_immutable(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'exact-old.zip'
            write(self.proof,p,historical_replay=True)
            self.assertEqual(sha256(p.read_bytes()).hexdigest(),
                'a28f9f7b29d42c93704c5bcac906e4b17743f7801d33f8a84590705a539c8256')
