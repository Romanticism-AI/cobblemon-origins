"""No-runtime regression for exact parser roster, actual codec receipt separate."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest,sys,importlib.util
from export_review import export
from verify_stock_model_codec import model_roster,MODELS
HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location('context_source_export',HERE.parent/'gathering_timber_context_review/export_review.py')
context=importlib.util.module_from_spec(spec);spec.loader.exec_module(context)
class StockModelCodecRoster(unittest.TestCase):
 def test_reconstructed_exact_models_and_tamper_refusal(self):
  with TemporaryDirectory() as t:
    a=Path(t)/'shells';b=Path(t)/'context';export(HERE/'manual.json',a);context.export(HERE.parent/'gathering_timber_context_review/manual.json',b)
    found=model_roster((a,b));self.assertEqual(len(found),6);self.assertEqual(sum(MODELS[h] for _,h in found),18)
    p=found[0][0];v=json.loads(p.read_text());v['elements'][0]['to'][0]=17;p.write_text(json.dumps(v))
    with self.assertRaises(ValueError):model_roster((a,b))
if __name__=='__main__':unittest.main()
