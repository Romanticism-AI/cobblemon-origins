import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from realm_sanctuary_ambience import GATE,HOMES,NS,PERIOD,content,export


class SanctuaryAmbience(TestCase):
    def setUp(self):
        f=os.getenv('ORIGINS_AMBIENCE_SOURCE')
        if not f:self.skipTest('signed reviewed six-region source required')
        self.source=Path(f)
        self.files=content(self.source)

    def fn(self,key):
        return self.files[f'data/{NS}/function/{key}.mcfunction']

    def test_off_realm_only_loaded_and_mute(self):
        self.assertIn(f'scoreboard players set #armed {GATE} 0',self.fn('load'))
        self.assertIn('origins_canonical_class:eligible/starter_slot_1',self.fn('scope'))
        tick=self.fn('tick')
        self.assertIn(f'unless function {NS}:scope run scoreboard players reset @s owza_sound',tick)
        self.assertIn(f'unless function {NS}:in/moltres run scoreboard players reset @s owza_sound',tick)
        for name,r,_,anchor,particle,sound,_ in HOMES:
            home=self.fn('in/'+name)
            self.assertIn(f'owz_realm matches {r}',home)
            self.assertIn(f'owpa_home matches {r}',home)
            self.assertIn('distance=..13',home)
            self.assertIn(f'loaded {" ".join(map(str,anchor))}',home)
            pulse=self.fn('pulse/'+name)
            self.assertIn(f'{GATE} matches {PERIOD}',pulse)
            self.assertIn('owza_quiet matches 1 run return 0',pulse)
            self.assertIn(f'particle minecraft:{particle}',pulse)
            self.assertIn('normal @s',pulse)
            self.assertIn(f'playsound minecraft:{sound} ambient @s',pulse)
            self.assertNotIn('title @s',pulse)
        combined=''.join(self.files.values())
        for disallowed in ('spawnpokemon','summon ','advancement grant','experience add','give @s','damage @','weather thunder','gamerule ','teleport @'):
            self.assertNotIn(disallowed,combined)

    def test_wrong_source_refuses_before_output_and_exact_repeat(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            bad=p/'wrong.zip';bad.write_bytes(b'not reviewed')
            with self.assertRaises(ValueError):export(bad,p/'would-be.zip')
            self.assertFalse((p/'would-be.zip').exists())
            a,b=p/'one.zip',p/'two.zip'
            export(self.source,a);export(self.source,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                r=json.loads(z.read('origins-private-sanctuary-ambience.json'))
                self.assertTrue(r['defaultOff'])
                self.assertFalse(r['verifiedNativePlayback'] or r['spawnsOrWeatherChanged'])
