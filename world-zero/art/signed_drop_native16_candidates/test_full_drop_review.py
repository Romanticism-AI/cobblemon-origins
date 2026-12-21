"""Stock fallback and all signed raster source regressions; no game launch."""
from hashlib import sha256
from io import BytesIO
import json,os,unittest
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from build_full_drop_review import assemble,selected,signed_images,EXPECTED_BASE,CARRIER_MODEL,FALLBACK
from drop_item_registry import Item


def fixture(label,model,origin='canonical'):
    ident='origins:drop_'+label.lower();return Item(ident,label,'rare_signature',model,'origins_drop:item/'+ident.split(':')[1],origin)


def raster(name,color):
    im=Image.new('RGBA',(16,16));im.putpixel((7,7),color)
    return im,{'name':name,'source':'fixture','study':name,'status':'candidate','rgbaSha256':sha256(im.tobytes()).hexdigest()}


class Preview(unittest.TestCase):
    def setUp(self):
        self.a=fixture('Alpha',100);self.b=fixture('Beta',104);self.p=fixture('Proposal',102,'proposal_only')
        self.art={('Alpha','rare_signature'):raster('Alpha',(100,80,0,255)),('Beta','rare_signature'):raster('Beta',(100,0,100,255))}
        self.base=json.dumps(EXPECTED_BASE).encode()

    def test_exact_integer_selector_and_stock_fallback(self):
        raw=assemble(self.base,[self.b,self.a,self.p],self.art,{})
        self.assertEqual(raw,assemble(self.base,[self.a,self.p,self.b],self.art,{}))
        with ZipFile(BytesIO(raw)) as z:
            carrier=json.loads(z.read(CARRIER_MODEL));o=carrier['overrides']
            self.assertEqual({k:v for k,v in carrier.items() if k!='overrides'},EXPECTED_BASE)
            self.assertEqual(len(o),4)
            self.assertEqual([selected(o,n) for n in (0,99,100,101,102,103,104,105,999)],
               [None,None,self.a.future_model,FALLBACK,FALLBACK,FALLBACK,self.b.future_model,FALLBACK,FALLBACK])
            self.assertNotIn('assets/origins_drop/models/item/drop_proposal.json',z.namelist())
            self.assertFalse(any(k.startswith('data/') for k in z.namelist()))
            p=json.loads(z.read('origins-signed-drop-review.json'))
            self.assertFalse(p['artApproval'] or p['productionMounted'] or p['nativeIssuance'])
            self.assertEqual(z.read('assets/origins_drop/models/item/base_prismarine_crystals.json'),self.base)

    def test_reject_missing_art_duplicate_model_and_stock_drift(self):
        for models,art,base in (([self.a],self.art,self.base),([self.a,fixture('Beta',101)],self.art,self.base),
                                    ([self.a,self.b],{**self.art,('Other','rare_signature'):self.art[('Alpha','rare_signature')]},self.base),
                                    ([self.a,self.b],self.art,b'{}')):
            with self.assertRaises(ValueError):assemble(base,models,art,{})

    @unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact signed catalog required')
    def test_all_signed_rasters_reconstruct_without_fabricated_alias(self):
        coverage,images=signed_images(Path(os.environ['ORIGINS_ART_CATALOG']))
        self.assertEqual(len(images),136)
        self.assertEqual(coverage['candidateSourceLabels'],136)
        for im,p in images.values():self.assertEqual(sha256(im.tobytes()).hexdigest(),p['rgbaSha256'])

if __name__=='__main__':unittest.main()
