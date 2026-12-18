"""Validate the staged five-field Fabric evidence and console contract; no Java."""
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from stage_private_five_fields_fabric import WORLD, MARKER, REGIONS
from run_private_five_fields_fabric import compare_stage, check_loaded, witness_commands, BORDER, EXPECTED_BORDER, closed_gate_matrix

STAGE=os.environ.get('ORIGINS_FIVE_FIELDS_DRY_STAGE')
CACHE=os.environ.get('ORIGINS_FIVE_FIELDS_FABRIC_CACHE')


class GroundMock:
    """Exercise ticket ownership and cleanup, never a runtime substitute."""
    def __init__(self,fail=False):self.tickets=set();self.calls=[];self.fail=fail
    def send(self,line):
        self.calls.append(line)
        _,op,x,z=line.rsplit(' ',3)
        q=int(x)//16,int(z)//16
        if op=='add':self.tickets.add(q)
        if op=='remove':self.tickets.remove(q)
    def forced(self):return set(self.tickets)
    def assert_when(self,clause,**kwargs):
        self.calls.append(clause)
        if self.fail:raise ValueError('mock lost geometry')


class FiveFieldsFabric(unittest.TestCase):
    def test_skinning_off_representation_may_be_seeded_but_never_armed(self):
        class Gates:
            skin=None
            def score(self,who,obj):
                if who=='#skinning':return self.skin
                return None if obj=='osa_state' else 0
        c=Gates()
        self.assertIsNone(closed_gate_matrix(c)['#skinning/owrp_gate'])
        c.skin=0
        self.assertEqual(closed_gate_matrix(c)['#skinning/owrp_gate'],0)
        c.skin=1
        with self.assertRaisesRegex(ValueError,'Skinning gate unexpectedly armed'):
            closed_gate_matrix(c)


    def test_verbatim_native_border_message(self):
        native='[Server thread/INFO]: The world border is currently 59999968 block(s) wide'
        self.assertEqual(int(BORDER.search(native)[1]),EXPECTED_BORDER)
        self.assertNotEqual(int(BORDER.search(native.replace('59999968','60000000'))[1]),EXPECTED_BORDER)

    def test_witness_checks_require_native_loaded_block_and_release_ticket(self):
        marks={'trail':{'anchor':[18,70,-14],'chunk':[1,-1],'blocks':[[18,69,-14,'minecraft:tuff']]}}
        self.assertEqual(witness_commands(marks)['trail'][1],'if loaded 18 70 -14 if block 18 69 -14 minecraft:tuff')
        c=GroundMock()
        self.assertTrue(check_loaded(c,marks)['trail']['loadedAndExact'])
        self.assertEqual(c.tickets,set())
        self.assertEqual(c.calls[0],'execute in minecraft:overworld run forceload add 16 -16')
        self.assertEqual(c.calls[-1],'execute in minecraft:overworld run forceload remove 16 -16')
        failing=GroundMock(fail=True)
        with self.assertRaisesRegex(ValueError,'lost geometry'):
            check_loaded(failing,marks)
        self.assertEqual(failing.tickets,set())

    @unittest.skipUnless(STAGE and CACHE,'exact local dry stage and runtime cache required')
    def test_exact_dry_root_and_mutated_region_pack_or_auth_denied(self):
        source=Path(STAGE).resolve();cache=Path(CACHE).resolve()
        r=compare_stage(source,cache)
        self.assertEqual((r['regionCount'],r['unchangedRegions'],len(r['canonicalPacks']),len(r['signedWitnesses'])),(42,38,18,16))
        self.assertEqual(set(r['changedRegions']),set(REGIONS))
        self.assertEqual(len({v[0] for v in witness_commands(r['signedWitnesses']).values()}),14)
        self.assertTrue(r['fieldSignsIncludedAndGateMustStayOff'])
        self.assertFalse(r['serverStarted'])
        self.assertFalse(r['eulaAccepted'])
        with tempfile.TemporaryDirectory() as t:
            root=Path(t).resolve()/'stage'
            shutil.copytree(source,root)
            for name, replacement, expected in (
                (WORLD+'/region/r.-4.-2.mca',b'substituted same-coordinate terrain','region digest'),
                (WORLD+'/datapacks/ORIGINS-Field-Signs-OFF.zip',b'altered Field Signs','unexpected pack'),
                ('server.properties',(root/'server.properties').read_bytes().replace(b'online-mode=true',b'online-mode=false'),'network or policy'),
                ('config/cobblemon/main.json',b'{"enableSpawning":true}','source digest'),
                (MARKER,b'{}','source digest'),
            ):
                target=root/name;old=target.read_bytes();target.write_bytes(replacement)
                try:
                    with self.assertRaisesRegex(ValueError,expected):
                        compare_stage(root,cache)
                finally:target.write_bytes(old)
            (root/'eula.txt').write_text('eula=true\n')
            with self.assertRaisesRegex(ValueError,'previously booted'):
                compare_stage(root,cache)


if __name__=='__main__':
    unittest.main()
