"""Exact deterministic optional unified resource and unchanged selectors."""
import json,os,tempfile,unittest
from pathlib import Path
from build import build,unpack,h,PINS,SUCC,DROPR,SIGR,FULL,BASIC,BASE
class Test(unittest.TestCase):
 def test_deterministic_exact_successor(self):
  root=Path(os.environ['ORIGINS_UNIFIED_ART_INPUTS']);original={k:h((root/p).read_bytes())for k,(p,_)in PINS.items()}
  with tempfile.TemporaryDirectory()as d:
   a,b=Path(d)/'a',Path(d)/'b';p=build(root,a);build(root,b)
   raw=(a/'ORIGINS-Unified-Visual-V1-OFF.zip').read_bytes();self.assertEqual(raw,(b/'ORIGINS-Unified-Visual-V1-OFF.zip').read_bytes());self.assertEqual(p['resourcePackSHA256'],h(raw));self.assertEqual(original,{k:h((root/v[0]).read_bytes())for k,v in PINS.items()})
   f=unpack(raw);m=json.loads(f[SUCC]);old=unpack((root/PINS['base'][0]).read_bytes());self.assertEqual(h((root/PINS['base'][0]).read_bytes()),BASE)
   self.assertEqual(len(m['changes']),43);self.assertEqual(len(m['rejected']),6);self.assertEqual(len(m['held']),9);self.assertEqual(len(m['unallocatedNames']),4);self.assertEqual(len(m['existingSelectorFiles']),7)
   self.assertTrue(all(f[n]==old[n]for n in m['existingSelectorFiles']));self.assertEqual(old[BASIC],f[BASIC]);self.assertFalse(m['mounted']);self.assertFalse(m['visualApproved']);self.assertFalse(m['existingVisualProfileHashCompatible'])
   changed={x['path']for r in m['changes']for x in r['assets']};self.assertEqual({n for n in old if n.startswith('assets/')and f[n]!=old[n]},changed-set(m['newAssetFiles']));self.assertEqual({n for n in f if n.startswith('assets/')and n not in old},set(m['newAssetFiles']))
   drop={r['identity']:r for r in json.loads(f[DROPR])['items']};sig={r['identity']:r for r in json.loads(f[SIGR])['items']};self.assertEqual(len(drop),153);self.assertEqual(len(sig),106);self.assertEqual(sum(r['selected']for r in sig.values()),97);self.assertEqual(json.loads(f[FULL])['selectedInventoryRoutes'],376)
   for r in m['rejected']:
    i=r['identity'];n=('assets/'+drop[i]['modelPath'].replace(':','/textures/')+'.png')if r['kind']=='drop'else sig[i]['iconFile'];self.assertEqual(f[n],old[n]);self.assertEqual(h(f[n]),r['priorSHA256']);self.assertNotEqual(h(f[n]),r['rejectedSHA256'])
   for r in m['held']:
    self.assertFalse(sig[r['identity']]['selected']);self.assertEqual(sig[r['identity']]['code'],r['code'])
if __name__=='__main__':unittest.main()
