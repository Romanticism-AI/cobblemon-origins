from dataclasses import replace
import json
import os
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4
from zipfile import ZipFile

import lockbank_miner_authority as a


def uid():return str(uuid4())


class Host:
    """Controlled test double; no native authority implementation ships."""
    def __init__(self,owner,world):
        self.p=a.Profile(owner,uid(),world,517,True,'minecraft:overworld',2,2,0,3,3,3,True,True,True,a.COURT,True)
        self.s=a.Stage(world,517,a.GEOMETRY,a.SEAM,2,1,uid(),a.PRACTICAL,a.FACE_BLOCKS)
        self.closed=None
        self.hand=None
        self.hits=None
        self.supply=((a.FIBER,4),(a.WRAP,2))

    def current_profile(self,owner):return self.p
    def current_stage(self,world):return self.s
    def current_hand(self,owner):return self.hand
    def supervised_hits(self,owner):return self.hits
    def inspect_purchase(self,owner,session,slot,before):return self.supply
    def receipt(self,order):return self.closed

    def finish(self,order):
        t=a.Tool(a.PICK,order.owner,order.serial,2,1,None,'minecraft:wooden_pickaxe','inventory',12)
        self.closed=a.PurchaseReceipt(order,a.RECIPE,a.PAY,order.before+1,
              ((a.WRAP,order.stock[1][1]-1),),t,True)
        return t


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'lockbank.sqlite'
        self.owner,self.other,self.world=uid(),uid(),uid()
        self.host=Host(self.owner,self.world)
        self.j=a.Journal(self.path,self.world,create=True)
        self.addCleanup(lambda:self.j.close())

    def start(self):
        return self.j.begin_purchase(self.host,self.owner,uid(),100,5)

    def restart(self):
        self.j.close();self.j=a.Journal(self.path,self.world)

    def paid(self):
        order=self.start()
        t=self.host.finish(order)
        self.assertEqual(self.j.observe_purchase(self.host,self.owner),order.serial)
        self.host.p=replace(self.host.p,position=a.STANCE)
        self.host.hand=replace(t,hand='mainhand')
        p,s=self.host.p,self.host.s
        self.host.hits=tuple(a.Hit(self.owner,p.session,self.world,t.serial,s.marker,uid(),tick,a.STANCE,True,True)
                             for tick in (497,507,517))
        return order

    def test_native_reserve_cost_capacity_and_grounded_court(self):
        p=self.host.p
        for bad in (dict(position=a.STANCE),dict(grounded=False),dict(level=2,survey_xp=1),
                    dict(level=3,survey_xp=1),dict(realm=3),dict(home=3),dict(survey_receipt=False),
                    dict(authenticated=False),dict(adventure=False),dict(living=False),dict(avatar_class=6)):
            self.host.p=replace(p,**bad)
            with self.assertRaises(a.Refused):self.start()
        self.host.p=p
        for bag in (((a.FIBER,4),(a.WRAP,1)),None,((a.FIBER,1),(a.WRAP,3))):
            self.host.supply=bag
            with self.assertRaisesRegex(a.Refused,'repair-safe'):self.start()
        self.host.supply=((a.FIBER,2),(a.WRAP,2))
        self.start()

    def test_paid_purchase_reserved_after_restart_and_bob_independent(self):
        order=self.start()
        self.restart()
        with self.assertRaises(a.Refused):self.start()
        with self.assertRaises(a.Refused):self.j.observe_purchase(self.host,self.owner)
        other=Host(self.other,self.world)
        self.j.begin_purchase(other,self.other,uid(),0,1)
        self.host.finish(order)
        self.assertEqual(self.j.observe_purchase(self.host,self.owner),order.serial)
        self.restart()
        with self.assertRaises(a.Refused):self.j.observe_purchase(self.host,self.owner)
        with self.assertRaises(a.Refused):self.start()
        with self.assertRaises(a.Refused):a.Journal(self.path,uid())

    def test_wrong_payment_partial_cost_receipt_and_fake_tools_do_not_settle(self):
        order=self.start()
        t=self.host.finish(order)
        r=self.host.closed
        for invalid in (dict(order=replace(order,owner=self.other)),dict(paid=((a.FIBER,2),)),dict(reserve=((a.WRAP,0),)),
                        dict(inventory_atomic=False),dict(after=100),dict(recipe='custom_pick'),
                        dict(tool=replace(t,carrier='minecraft:shears',model=423230)),
                        dict(tool=replace(t,realm=3,model=423232)),dict(tool=replace(t,serial=uid()))):
            self.host.closed=replace(r,**invalid)
            with self.assertRaises(a.Refused):self.j.observe_purchase(self.host,self.owner)
        self.assertIsNone(self.j.order(self.owner)[1])

    def test_paid_tool_is_not_miner_rank_or_stage(self):
        order=self.paid()
        host=self.host
        p,s,t,hits=host.p,host.s,host.hand,host.hits
        with self.assertRaises(a.Refused):self.j.qualifies(host,self.owner)
        for bad in (None,(hits[0],hits[0],hits[2]),
                    (hits[0],replace(hits[1],tick=501),hits[2]),
                    (hits[0],hits[1],replace(hits[2],marker=uid())),
                    (hits[0],hits[1],replace(hits[2],native_attested=False)),
                    (hits[0],hits[1],replace(hits[2],tick=516))):
            host.hits=bad
            with self.assertRaises(a.Refused):self.j.certify(host,self.owner)
        host.hits=hits
        self.assertEqual(self.j.certify(host,self.owner),hits[-1].nonce)
        self.restart()
        with self.assertRaises(a.Refused):self.j.qualifies(host,self.owner)
        with self.assertRaises(a.Refused):self.j.certify(host,self.owner)
        host.s=replace(s,marker=uid(),marker_scope=a.HARVEST)
        s=host.s
        self.assertEqual(self.j.qualifies(host,self.owner),(p.game_tick,order.serial,hits[-1].nonce))
        for k,bad in (
            ('s',replace(s,installed_native_stage=1)),('s',replace(s,marker_count=2)),
            ('s',replace(s,game_tick=s.game_tick-1)),('s',replace(s,blocks=())),('s',replace(s,geometry='unverified')),
            ('hand',replace(t,condition=0)),('hand',replace(t,owner=self.other)),
            ('hand',replace(t,identity='origins_realm_harvest',carrier='minecraft:shears',model=423230)),
            ('hand',replace(t,identity='origins_forge_training',carrier='minecraft:stone_pickaxe',model=423215)),
            ('hand',replace(t,hand='offhand')),
        ):
            restore=getattr(host,k)
            setattr(host,k,bad)
            with self.assertRaises(a.Refused):self.j.qualifies(host,self.owner)
            setattr(host,k,restore)

    def test_actual_v5_sources_match_canonical_progression_and_exclude_wrong_tools(self):
        file=os.getenv('ORIGINS_LOCKBANK_CANDIDATE')
        if not file:raise unittest.SkipTest('exact integrated V5 inputs required')
        with ZipFile(file) as z:
            def pack(k):return ZipFile(BytesIO(z.read('REVIEW_ONLY/'+k+'.zip')))
            with pack('ORIGINS-Canonical-Expedition-XP-OFF') as e:
                m=json.loads(e.read('origins-survey-progression.json'))
                self.assertEqual(list(a.CURVE),m['canonical_xp_curve'])
                src=e.read('data/origins_canonical_survey/function/waypoint/2/1.mcfunction')
                for wanted in (b'owzp_lv matches 3',b'owzp_xp matches 3',b'owpa_home matches 2'):
                    self.assertIn(wanted,src)
            with pack('ORIGINS-Canonical-Discovery-OFF') as d:
                src=d.read('data/origins_canonical_discovery/function/found/reedglass_sluice.mcfunction')
                self.assertIn(b'tag @s add owdsc.reedglass_sluice',src)
            with pack('ORIGINS-Canonical-Tools-OFF') as t:
                src=t.read('data/origins_canonical_tool_issue/function/issue/zapdos.mcfunction')
                self.assertIn(b'minecraft:shears[custom_model_data=423230',src)
                self.assertNotIn(b'minecraft:wooden_pickaxe',src)
            with pack('ORIGINS-Canonical-Workshops-OFF') as w:
                src=w.read('data/origins_professions/function/conservation/deliver/craft/stormfern_wrap/1.mcfunction')
                self.assertIn(b'minecraft:paper[custom_model_data=423241,custom_data={origins_craft:{key:"stormfern_wrap",quality:1}',src)


if __name__=='__main__':
    unittest.main()
