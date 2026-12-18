import unittest
from forge_training_pick import build,PICK,SLOTS,RECEIPT


class ForgeTraining(unittest.TestCase):
    def test_scoped_off_and_fresh(self):
        f=build()
        self.assertIn('set #armed owxmp_gate 0',f['load'])
        self.assertIn('score #armed owxmf_gate matches 1',f['eligible'])
        self.assertIn('function '+RECEIPT,f['eligible'])
        self.assertIn('owze_id matches 1..',f['eligible'])
        self.assertIn('owxmp_age matches 0..1',f['fresh'])
        self.assertIn('function origins_private_forge_training:eligible',f['request'])

    def test_no_duplication_or_full_slot_debit(self):
        f=build()
        text=f['request']
        self.assertEqual(36,len(SLOTS))
        for slot in SLOTS:
            self.assertIn(f'if score @s owxmp_slot matches 0 unless items entity @s {slot} * store success',text)
            self.assertIn(f'item replace entity @s {slot} with {PICK} 1',text)
        first=text.index('item replace')
        self.assertLess(text.index('owxmp_given matches 1..'),first)
        self.assertLess(text.index('tag=owxmp.issued'),first)
        paid=text.index('unless score @s owxmp_slot matches 1')
        self.assertGreater(text.index('operation @s owxmp_given = @s owze_id'),paid)
        self.assertGreater(text.index('tag @s add owxmp.issued'),paid)
        for key in ('owxmf_west','owxmf_lee','owxmf_upper'):
            self.assertNotIn(key,text)

    def test_training_model_does_not_match_commercial_identifiers(self):
        f='\n'.join(build().values())
        self.assertIn('custom_model_data=423215',PICK)
        for key in ('origins_forge:', 'owzf.qualified','owzf_mining','experience add','give @s ','CanBreak'):
            self.assertNotIn(key,f)


if __name__=='__main__':
    unittest.main()
