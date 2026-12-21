import unittest,json,io,re
from zipfile import ZipFile
from hashlib import sha256
import stage33_talent_menu as source
class MenuTests(unittest.TestCase):
    def test_exact_menu_roster_and_no_gameplay_mutation(self):
        a=source.build();self.assertEqual(a,source.build());self.assertEqual(sha256(a).hexdigest(),'6305a2aa3cb357c9adedf0b82fc3fb06308b1f401d1f9611859de29618b13da9')
        with ZipFile(io.BytesIO(a)) as z:
            meta=json.loads(z.read('origins-stage33-talent-menu.json'));self.assertEqual(len(meta['choices']),90);self.assertFalse(meta['nativeHostMounted']);self.assertFalse(meta['mutationAuthority']);self.assertTrue(meta['legacyWriterMustBeDisabled'])
            self.assertEqual({r['class'] for r in meta['choices'].values()},set(source.ROLES));self.assertEqual({r['node'] for r in meta['choices'].values()},set(source.NODES))
            for code,r in meta['choices'].items():
                self.assertEqual(r['requires'],source.REQUIRES.get(r['node']));self.assertEqual(int(code),r['classId']*100+r['node']*2+r['branch']-1)
                text=z.read('data/'+source.NS+'/function/stamp/'+code+'.mcfunction').decode();self.assertIn(f'scoreboard players set @s ot33_pending {code}', text);self.assertEqual(text.count('scoreboard players set @s ot33_pending'),1)
            allcmd='\n'.join(z.read(k).decode() for k in z.namelist() if k.endswith('.mcfunction'));self.assertNotRegex(allcmd,r'scoreboard players (?:set|add|operation|reset) @s owzp_(?:pt|xp|lv|t\d+)');self.assertNotIn('scoreboard players set #native_host ot33_host 1',allcmd)
if __name__=='__main__':unittest.main()
