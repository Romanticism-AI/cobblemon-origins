"""Synthetic producer inputs only. No native battle, surveys, credit or file mutation."""
from dataclasses import asdict, replace
import hmac
from unittest import TestCase
from uuid import UUID
from party_composition import Binding, Envelope, FIGHT_SCHEMA, Opponent, ROLES, ROLE_SCHEMA, Seat, canonical, compose


def u(n):
    return str(UUID(int=n))


class Party(TestCase):
    def setUp(self):
        self.role_key=b'a'*32
        self.fight_key=b'b'*32
        self.plan=Binding(u(1),u(2),u(3),'e'*64,'f'*64,100,300,
            Seat(u(4),u(5),u(6)),Seat(u(7),u(8),u(9)),Opponent(u(10),u(11)),Opponent(u(12),u(13)))
        self.role_rows=[dict(schema=ROLE_SCHEMA,binding=self.plan.identity(),role=role,seat=asdict(seat),
            event=u(20+i),observed=110+i,room_proof=self.plan.room_proof,comparison=u(22))
            for i,(role,seat) in enumerate(zip(ROLES,(self.plan.wall_reader,self.plan.vault_reader)))]
        self.fight=dict(schema=FIGHT_SCHEMA,binding=self.plan.identity(),battle=u(23),start=112,end=130,
            format='gen9multi',slots=self.plan.slots(),registration=u(24),victors=['p1','p3'],
            wild_roster_proof=self.plan.wild_roster_proof)

    def signed(self,row,key):
        body=canonical(row)
        return Envelope(body,hmac.digest(key,body,'sha256').hex())

    def review(self, *, now=140, plan=None, seen=frozenset(), roles=None, battle=None, producer=None):
        plan=self.plan if plan is None else plan
        roles=tuple(self.signed(r,self.role_key) for r in self.role_rows) if roles is None else roles
        battle=self.signed(self.fight,self.fight_key) if battle is None else battle
        return compose(plan,roles,battle,world_role_key=self.role_key,
                       native_battle_key=self.fight_key if producer is None else producer,now=now,seen=seen)

    def test_review_references_only_and_atomic_sink_not_supplied(self):
        proposed=self.review()
        self.assertIsNotNone(proposed)
        self.assertEqual(len(proposed.replay_claims),8)
        self.assertEqual(len(proposed.role_digests),2)
        self.assertFalse(hasattr(proposed,'reward'))
        for key in proposed.replay_claims:
            self.assertIsNone(self.review(seen=frozenset({key})))

    def test_distinct_role_same_world_same_pair(self):
        wall,vault=self.role_rows
        for altered in ({**vault,'role':'wall_reader'}, {**vault,'seat':wall['seat']},
                        {**vault,'comparison':u(40)}, {**vault,'event':wall['event']},
                        {**vault,'observed':116},{**vault,'observed':112},
                        {**vault,'room_proof':'d'*64},
                        {**vault,'seat':{**vault['seat'],'session':u(44)}},
                        {**vault,'contribution':True}):
            with self.subTest(altered=altered):
                self.assertIsNone(self.review(roles=(self.signed(wall,self.role_key),self.signed(altered,self.role_key))))
        self.assertIsNone(self.review(roles=(self.signed(wall,self.role_key),)))
        self.assertIsNone(self.review(plan=replace(self.plan,realm='zapdos')))
        self.assertIsNone(self.review(plan=replace(self.plan,world_instance=u(41))))
        self.assertIsNone(self.review(plan=replace(self.plan,escort=self.plan.guardian)))

    def test_battle_rejects_time_format_slot_aliases_losses_and_wrong_authority(self):
        orig=self.fight
        for change in ({'start':111},{'end':141},{'format':'gen9doubles'},{'victors':['p1']},
                       {'wild_roster_proof':'c'*64},{'slots':{**orig['slots'],'p4':orig['slots']['p2']}},
                       {'slots':{**orig['slots'],'p1':orig['slots']['p3']}}, {'registration':u(23)},
                       {'slots':{**orig['slots'],'p3':{**orig['slots']['p3'],'session':u(44)}}}):
            with self.subTest(change=change):
                self.assertIsNone(self.review(battle=self.signed({**orig,**change},self.fight_key)))
        self.assertIsNone(self.review(now=300))
        self.assertIsNone(self.review(battle=self.signed(orig,self.role_key)))
        self.assertIsNone(self.review(producer=self.role_key))
        self.assertIsNone(self.review(battle=Envelope(b'ORIGINS-GUARDIAN-1','b'*64)))

    def test_signed_malformed_duplicate_json_is_refused(self):
        body=canonical(self.fight).replace(b'"battle":',b'"battle":"ignored","battle":',1)
        self.assertIsNone(self.review(battle=Envelope(body,hmac.digest(self.fight_key,body,'sha256').hex())))
