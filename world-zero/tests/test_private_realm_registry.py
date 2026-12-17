import hashlib
import io
import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_private_realm_registry as reg
from compose_districts import District,compile_districts,placement_token
from export_minecraft import read_plan

BASE={'width':8,'depth':8,'base_y':48,'terrain':[[[50,'stone',None] for _ in range(8)] for _ in range(8)],
      'spawn':[4,4],'spawn_y':51}
DOC={'schema':reg.SCHEMA,'private_test':True,'sanctuaries':[
    {'status':'built_verified','realm':'zapdos','district':'stormlee','sanctuary':'Stormlee Sanctuary',
     'local_anchor':[4,51,4],'absolute_anchor':[-1020,51,772],'yaw':-79,'pitch':-3}]}


def core():
    a=io.BytesIO()
    with ZipFile(a,'w') as z:
        for k,v in {
            'load':'original_load\n','tick':'original_tick\n','realm/menu':'original_menu\n',
            'realm/articuno/safe':'original_articuno\n','realm/articuno/travel':'original_articuno_travel\n',
            'realm/moltres/pick':'original_dormant\n'}.items():
            z.writestr(reg.PREFIX+k+'.mcfunction',v)
    return a.getvalue()


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.storm=District('stormlee','zapdos','preview',(-1024,768),(8,8),read_plan(BASE),'geometry-sha',False,('Stormlee Sanctuary',[4,51,4],-79,-3))
        self.registry=reg.check_registry(DOC,[self.storm])
        self.core=core()
        with patch.object(reg,'CORE_SHA',frozenset((hashlib.sha256(self.core).hexdigest(),))):
            self.files=reg.build_core(self.core,self.registry)

    def fn(self,path):return self.files[reg.PREFIX+path+'.mcfunction'].decode()

    def doc(self,**kw):
        return {**DOC,'sanctuaries':[{**DOC['sanctuaries'][0],**kw}]}

    def test_opt_in_duplicate_dormant_and_translation(self):
        self.assertEqual(self.registry['zapdos'][1].anchor,(-1020,51,772))
        for bad in (self.doc(absolute_anchor=[4,51,4]),self.doc(status='planned'),
                    self.doc(realm='articuno'),{**DOC,'private_test':False},
                    {**DOC,'sanctuaries':DOC['sanctuaries']*2}):
            with self.assertRaises(ValueError):reg.check_registry(bad,[self.storm])
        with self.assertRaises(ValueError):reg.check_registry(DOC,[replace(self.storm,status='planned')])

    def test_two_realm_paths_independent_and_persistent(self):
        hot=District('emberwell','moltres','preview',(1024,768),(8,8),read_plan(BASE),'second-sha',True,
                     ('Emberwell Sanctuary',[4,51,4],-43,0))
        second={'status':'built_verified','realm':'moltres','district':'emberwell','sanctuary':'Emberwell Sanctuary',
                'local_anchor':[4,51,4],'absolute_anchor':[1028,51,772],'yaw':-43,'pitch':0}
        both=reg.check_registry({**DOC,'sanctuaries':DOC['sanctuaries']+[second]},[self.storm,hot])
        with patch.object(reg,'CORE_SHA',frozenset((hashlib.sha256(self.core).hexdigest(),))):
            all_files=reg.build_core(self.core,both)
        for realm,other,code,x,district in (('moltres','zapdos',3,'1028.5','emberwell'),
                                            ('zapdos','moltres',2,'-1019.5','stormlee')):
            def read(suffix):
                return all_files[f'{reg.PREFIX}realm/{realm}/{suffix}.mcfunction'].decode()
            self.assertIn(f'#{district} owzm_stage matches 2',read('available'))
            self.assertNotIn(other,read('available')+read('pick')+read('respawn')+read('travel'))
            self.assertIn('owz_realm matches 0',read('pick'))
            self.assertIn(f'owz_realm matches {code}',read('respawn'))
            self.assertNotIn('set @s owz_realm ',read('respawn'))
            self.assertIn(f'teleport @s {x} 51 772.5',read('travel'))
            self.assertNotIn(f'scoreboard players set #{realm}',all_files[f'{reg.PREFIX}load.mcfunction'].decode())

    def test_source_declaration_must_match_facing_and_name(self):
        for wrong in (self.doc(yaw=0),self.doc(sanctuary='Invented')):
            with self.assertRaisesRegex(ValueError,'source sanctuary'):
                reg.check_registry(wrong,[self.storm])

    def test_pad_5x5_clear_four_missing_block(self):
        geom=read_plan({**BASE,'blocks':[[2,54,2,'stone']]})
        with self.assertRaisesRegex(ValueError,'5×5 authored pad'):
            reg.check_registry(DOC,[replace(self.storm,geometry=geom)])

    def test_exact_core_and_unchanged_existing(self):
        with self.assertRaises(ValueError):reg.build_core(self.core,self.registry)
        with ZipFile(io.BytesIO(self.core)) as a:
            for n in a.namelist():
                if any(k in n for k in ['articuno','moltres']):
                    self.assertEqual(a.read(n),self.files[n])
        self.assertIn('original_menu',self.fn('realm/menu'))
        self.assertIn('execute if function origins_zero:realm/zapdos/available',self.fn('realm/menu'))

    def test_verification_order_and_no_auto_enable(self):
        enable=self.fn('realm/zapdos/enable')
        ordered=['if entity @a','owz_state matches 2','owzm_stage matches 2','owzm_proof matches',
                 'forceload query','unless function origins_zero:realm/zapdos/safe','scoreboard players set #zapdos']
        self.assertEqual(sorted(enable.index(x) for x in ordered),[enable.index(x) for x in ordered])
        self.assertNotIn('/enable',self.fn('tick')+self.fn('load'))
        self.assertNotIn('#zapdos owzr_ready',self.fn('load'))
        self.assertIn('owzr_ready matches',self.fn('realm/zapdos/available'))

    def test_selection_and_death_never_cross_and_fail_closed(self):
        pick=self.fn('realm/zapdos/pick')
        travel=self.fn('realm/zapdos/travel')
        respawn=self.fn('realm/zapdos/respawn')
        self.assertLess(pick.index('owz_realm matches 0'),pick.index('/travel'))
        self.assertLess(pick.index('/failed_pick'),pick.index('owz_realm 2'))
        self.assertLess(travel.index('/available'),travel.index('spawnpoint'))
        self.assertIn('teleport @s -1019.5 51 772.5 -79 -3',travel)
        self.assertIn('owz_realm matches 2',respawn)
        self.assertLess(respawn.index('/blocked_respawn'),respawn.index('owz_realm_death 0'))
        self.assertNotIn('set @s owz_realm ',respawn)
        self.assertNotIn('/articuno/',pick+travel+respawn)

    def test_runtime_stage_gate_simulated_from_generated_enable_lines(self):
        # Interpret the guard subset in emitted order; this is not a Minecraft server.
        import re
        rows=self.fn('realm/zapdos/enable').splitlines()
        def simulate(stage=2, proof=None, pinned=True, safe=True, online=False, built=2):
            scores={('#build','owz_state'):built,('#stormlee','owzm_stage'):stage,('#stormlee','owzm_proof'):proof}
            for line in rows:
                if line=='execute if entity @a run return 0':
                    if online:return False
                elif m:=re.fullmatch(r'execute unless score (#[a-z]+) (\w+) matches (-?\d+) run return 0',line):
                    if scores.get(m.group(1,2))!=int(m[3]):return False
                elif 'forceload query' in line:scores[('#pin','owzr_ready')]=int(pinned)
                elif 'unless function' in line:
                    if not safe:return False
                elif line.startswith('scoreboard players set #zapdos'):
                    self.assertIsNotNone(scores.get(('#stormlee','owzm_proof')))
                elif line=='return 1':return True
                else:self.fail(f'Unexpected generated command: {line}')
            return False
        p=placement_token(self.storm)
        self.assertTrue(simulate(proof=p))
        self.assertFalse(simulate(proof=None))
        for opt in ({'stage':1},{'stage':3},{'pinned':False},{'safe':False},{'online':True},{'built':1}):
            with self.subTest(opt=opt):self.assertFalse(simulate(proof=p,**opt))

    def test_composer_evidence_needs_no_probe_error(self):
        outputs=compile_districts([self.storm])
        done=outputs['data/origins_compose/function/district/stormlee/done.mcfunction']
        self.assertLess(done.index('if score #errors owzm_stage matches 1.. run return 0'),done.index('owzm_proof'))
        self.assertIn(f'#stormlee owzm_proof {placement_token(self.storm)}',done)
        self.assertNotEqual(placement_token(replace(self.storm,origin=(1024,768))),placement_token(self.storm))


if __name__=='__main__':unittest.main()
