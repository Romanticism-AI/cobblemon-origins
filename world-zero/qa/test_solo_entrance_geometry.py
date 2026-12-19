from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from audit_solo_entrance_geometry import audit,literals


class SoloEntranceGeometry(TestCase):
    anchor=(-1791,84,-1104)

    def command(self):
        x,y,z=self.anchor
        groups=((x,z),(x+1,z),(x,z+1))
        clauses=[f'if block {a} {b} {c} minecraft:{m}'
                 for a,c in groups for b,m in ((y-1,'andesite'),(y,'air'),(y+1,'air'))]
        return 'execute '+' '.join(clauses)+' run function origins_solo:permit'

    def test_exact_unique_floors_and_headroom(self):
        command=self.command()
        self.assertEqual(len(literals(command,self.anchor)),9)
        with self.assertRaisesRegex(ValueError,'nine distinct'):
            literals(command.replace('-1790 85 -1104','-1791 85 -1104'),self.anchor)
        with self.assertRaisesRegex(ValueError,'adjacent stance'):
            literals(command.replace('-1790','-1789'),self.anchor)
        with self.assertRaisesRegex(ValueError,'adjacent stance'):
            literals(command.replace('84 -1104 minecraft:air','84 -1104 minecraft:water'),self.anchor)
        with self.assertRaisesRegex(ValueError,'one compiled'):
            literals(command+'\n'+command,self.anchor)

    def test_unknown_archive_rejected_before_access(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)/'candidate.zip'
            path.write_bytes(b'not reviewed')
            with self.assertRaisesRegex(ValueError,'not reviewed'):
                audit(path)
