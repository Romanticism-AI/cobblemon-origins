"""Regression for the actual hosted workflow's current-versus-archived build order."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class RuntimeProducerOrder(unittest.TestCase):
    def test_current_producer_before_first_file_consumer(self):
        raw = (ROOT/'.github/workflows/world-zero-ci.yml').read_text()
        articuno = raw.split('\n  articuno:\n', 1)[1].split('\n  cooperative:', 1)[0]
        producer = articuno.index('--out world-zero/build/canonical-runtime --core')
        first = articuno.index('ORIGINS_CURRENT_HARVEST_PACKS=world-zero/build/canonical-runtime')
        self.assertLess(producer, first)
        for lane in ('Frostpine', 'Stormfern', 'Blackglass-Copper'):
            check = f'test -s world-zero/build/canonical-runtime/ORIGINS-Canonical-{lane}-OFF.zip'
            self.assertLess(articuno.index(check), first)
        self.assertEqual(articuno.count('--out world-zero/build/canonical-runtime --core'), 1)
        self.assertLess(articuno.index('build_region_preview.py'), producer)

    def test_strict_registry_uses_independent_exact_input(self):
        raw = (ROOT/'.github/workflows/world-zero-ci.yml').read_text()
        build = raw.index('rebuild_registry_runtime_c398.sh')
        bind = raw.index('runtime="$RUNNER_TEMP/c398-registry-input/runtime/ORIGINS-Private-Canonical-Runtime.zip"')
        require = raw.index('ORIGINS_CURRENT_RUNTIME_ZIP="$runtime" python3 -B world-zero/wildlife/test_drop_item_registry.py')
        self.assertLess(build, bind)
        self.assertLess(bind, require)
        producer=raw.index('--out world-zero/build/canonical-runtime --core')
        self.assertLess(producer, build)
        self.assertNotIn('runtime=world-zero/build/canonical-runtime/ORIGINS-Private-Canonical-Runtime.zip', raw)
        recipe=(ROOT/'world-zero/qa/history/rebuild_registry_runtime_c398.sh').read_text()
        self.assertIn('c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275',recipe)
        self.assertIn('7d15f876c3ca7def170b2006c03aad190f8af456',recipe)


if __name__ == '__main__':
    unittest.main()
