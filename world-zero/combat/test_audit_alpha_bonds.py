import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from audit_alpha_bonds import audit,ALPHA,REGISTRY


class AlphaBondRosterTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        self.catalog=root/'catalog.json'
        self.pack=root/'class.zip'
        self.docs={'registry':[{'id':f'F{i:03d}','species':f'Design {i}','class':
                    'Guardian' if i==1 else 'Mage','approval':'user_approved' if i==1 else 'agent_reviewed',
                    'realms':['Articuno','Zapdos'] if i==1 else ['Articuno']} for i in range(1,91)]}

    def stage(self,roster):
        self.catalog.write_text(json.dumps(self.docs))
        with ZipFile(self.pack,'w') as z:
            z.writestr('origins-class-capabilities.json',json.dumps(
                {'roleIds':REGISTRY,'selectableRoleIds':roster,'reservedRoleIds':[6],'nativeCombatVerified':False}))

    def test_preserves_user_reviewed_design_while_reporting_it_currently_unavailable(self):
        self.stage(ALPHA)
        record=audit(self.catalog,self.pack)
        self.assertEqual(record['user_approved_reserved_role_species'],['Design 1'])
        self.assertEqual(record['realm_design_counts']['Zapdos']['Guardian']['user_approved_designs'],1)
        self.assertEqual(record['realm_design_counts']['Articuno']['Guardian']['user_approved_designs'],1)
        self.assertFalse(record['realm_design_counts']['Articuno']['Guardian']['player_can_select_role'])
        self.assertEqual(record['working_bonds_certified_by_this_report'],0)
        self.assertFalse(record['class_assignments_changed'])

    def test_does_not_silently_accept_new_player_roster_or_duplicate_family(self):
        self.stage(REGISTRY)
        with self.assertRaisesRegex(ValueError,'roster changed'):
            audit(self.catalog,self.pack)
        self.docs['registry'][0]['id']='F002'
        self.stage(ALPHA)
        with self.assertRaisesRegex(ValueError,'Invalid family'):
            audit(self.catalog,self.pack)
