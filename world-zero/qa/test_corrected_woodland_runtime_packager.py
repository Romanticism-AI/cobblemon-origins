import tempfile,unittest
from pathlib import Path
from corrected_woodland_runtime_packager import inspect,build,ALL,W
class Test(unittest.TestCase):
 def test_real_current_source_is_not_alpha_and_synthetic_missing_classes_refused(self):
  a=inspect(W);self.assertFalse(a['alphaReady']);self.assertFalse(a['runtimeActivated']);self.assertEqual(set(a['requiredUnits']),set(ALL));self.assertTrue({'ORIGIN','CHARACTER_PROFILE','CAPTURE','EQUIPMENT'}<=set(a['units']))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'world';p.mkdir();r=p/'wildlife/native/renewable_population';r.mkdir(parents=True);(r/'Woodland43NativeRoster.java').write_bytes((W/'wildlife/native/renewable_population/Woodland43NativeRoster.java').read_bytes())
   for kind in ALL:
    name=kind.title().replace('_','')+'Unit';(r/(name+'.java')).write_text('package origins.test; public final class '+name+' implements CorrectedWoodlandRuntimeComposition.Unit { public boolean activated(Token t){return false;} Object x=CorrectedWoodlandRuntimeComposition.Kind.'+kind+'; }')
   rep=inspect(p);self.assertTrue(rep['sourceRosterComplete']);self.assertFalse(rep['compiledRosterComplete']);out=root/'test-OFF.jar'
   with self.assertRaises(ValueError):build(p,None,out,rep)
   self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
