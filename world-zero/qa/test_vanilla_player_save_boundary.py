import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from audit_vanilla_player_save_boundary import audit,method,ordered

class NativeSaveBoundary(TestCase):
    def test_reject_other_input_before_invoking_a_tool(self):
        with TemporaryDirectory() as temp:
            f=Path(temp)/'unreviewed.jar'
            f.write_bytes(b'not the exact server')
            with self.assertRaisesRegex(ValueError,'exact official'):
                audit(f,'this-program-does-not-exist')

    def test_method_and_sequence_checks_fail_closed(self):
        sample="class X {\n  public void a();\n    Code:\n      save then return\n  public void b();\n      drop\n}"
        self.assertNotIn('drop',method(sample,'public void a();'))
        for terms in [('return','save'),('anything else',)]:
            with self.assertRaisesRegex(ValueError,'no longer proves'):
                ordered(method(sample,'public void a();'),terms)
        with self.assertRaisesRegex(ValueError,'absent or ambiguous'):
            method(sample,'public void c();')

    def test_exact_native_save_is_not_a_delivery_receipt(self):
        p=os.getenv('ORIGINS_OFFICIAL_SERVER')
        if not p:self.skipTest('exact official Minecraft server not staged')
        report=audit(Path(p),os.getenv('ORIGINS_JAVAP','javap'))
        self.assertTrue(report['saved_payload_is_sync_requested_temp_file'])
        self.assertTrue(report['native_load_can_fall_back_to_previous_save'])
        self.assertFalse(report['accept_stock_save_return_as_redemption_receipt'])
        self.assertFalse(report['transactional_inventory_marker_proven'])
        self.assertFalse(report['player_save_read_or_written'])
