"""No arbitrary pack input can join the opt-in multi-realm laboratory."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_multirealm_playtest import read_lab, CORE, COMPOSE, REQUIRED_GEOMETRY


class CandidateSource(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.lab=Path(directory.name)
        self.report={'geometry_file':REQUIRED_GEOMETRY,'realms_activated_by_composer':[],
                     'pack_files':{p:hashlib.sha256(p.encode()).hexdigest() for p in (CORE,COMPOSE)}}
        for p in self.report['pack_files']:
            (self.lab/p).write_bytes(p.encode())

    def manifest(self):
        (self.lab/'world-lab-manifest.json').write_text(json.dumps(self.report))

    def test_dormant_exact_inputs_only(self):
        self.manifest()
        self.assertEqual(self.report,read_lab(self.lab))
        (self.lab/CORE).write_bytes(b'substitution')
        with self.assertRaisesRegex(ValueError,'Unexpected lab pack'):
            read_lab(self.lab)

    def test_reject_active_or_ambiguous_sources(self):
        self.report['realms_activated_by_composer']=['zapdos']
        self.manifest()
        with self.assertRaisesRegex(ValueError,'unactivated'):
            read_lab(self.lab)
        self.report['realms_activated_by_composer']=[]
        self.report['pack_files']['../separate-world.zip']='00'
        self.manifest()
        with self.assertRaisesRegex(ValueError,'Unexpected lab pack'):
            read_lab(self.lab)
