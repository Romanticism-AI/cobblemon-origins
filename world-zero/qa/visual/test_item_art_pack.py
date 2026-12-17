"""Pure model/ZIP checks with no game or client launch."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from PIL import Image

from item_art_pack import ASSETS, FALLBACK, PACK_NAME, PAPER, build, files, json_bytes, package, stage_review
from stage_visual_save import SCOPE


def normalize(number):
    return struct.unpack('f',struct.pack('f',number))[0]


def resolve(item, model_data):
    # Model property, not a claim that rendering was observed.
    if item != 'paper':
        return None
    carrier = json.loads(files()['assets/minecraft/models/item/paper.json'])
    value = normalize(0 if model_data is None else model_data)
    for candidate in reversed(carrier['overrides']):
        if value >= normalize(candidate['predicate']['custom_model_data']):
            return candidate['model']
    return FALLBACK


class ItemArtPack(TestCase):
    def test_exact_and_deterministic_package_has_no_gameplay_content(self):
        self.assertEqual(package(),package())
        with ZipFile(BytesIO(package())) as z:
            self.assertEqual(z.namelist(),sorted(files()))
            self.assertEqual(len(z.namelist()),15)
            for p in z.namelist():
                self.assertNotIn('..',Path(p).parts)
                self.assertTrue(p=='pack.mcmeta' or p.startswith('assets/'))
                self.assertNotIn('/items/',p) # no 1.21.4 model schema
            self.assertEqual(json.loads(z.read('pack.mcmeta'))['pack']['pack_format'],34)
            self.assertEqual([p for p in z.namelist() if p.startswith('assets/minecraft/')],
                             ['assets/minecraft/models/item/paper.json'])

    def test_exact_ids_isolated_after_float_projection_and_each_threshold_resets(self):
        expected={
            12012001:'origins_geodude:item/boulder_mace',
            12012003:'origins_art_qa:item/boulder_mace_sprite',
            12012005:'origins_hoothoot:item/nightglass_visor',
            12012007:'origins_art_qa:item/nightglass_visor_sprite',
            12012009:'origins_frillish:item/wraithsilk_mantle',
            12012011:'origins_art_qa:item/wraithsilk_mantle_sprite',
        }
        self.assertEqual({number for number,_,_ in ASSETS},set(expected))
        for number,target in expected.items():
            self.assertEqual(resolve('paper',number),target)
            self.assertEqual(resolve('paper',number-1),FALLBACK)
            self.assertEqual(resolve('paper',number+1),FALLBACK)
            self.assertIsNone(resolve('stick',number))
        for ordinary in (None,0,-1,-2147483648,423202,423214,423233,12011999,12012000,12012012,12012013,2147483647):
            self.assertEqual(resolve('paper',ordinary),FALLBACK)
        members=files()
        carrier=json.loads(members['assets/minecraft/models/item/paper.json'])
        carrier.pop('overrides')
        self.assertEqual(carrier,PAPER)
        self.assertEqual(json.loads(members['assets/origins_art_qa/models/item/plain_paper.json']),PAPER)

    def test_all_refs_native_asset_bytes_and_review_pose_boundaries(self):
        members = files()
        def path(ref, folder, ext):
            ns, sub = ref.split(':')
            return f'assets/{ns}/{folder}/{sub}.{ext}'
        for number,module,kind in ASSETS:
            asset_path = path(resolve('paper',number),'models','json')
            value = json.loads(members[asset_path])
            _,model,atlas,sprite=module.build()
            for ref in value['textures'].values():
                texture=members[path(ref,'textures','png')]
                self.assertEqual(texture,atlas if kind=='model' else sprite)
                with Image.open(BytesIO(texture)) as img:
                    self.assertEqual(img.size,(64,64) if kind=='model' else (32,32))
            if kind=='model':
                self.assertEqual(members[asset_path],json_bytes(model))
                self.assertTrue(value['elements'])
                self.assertTrue({'gui','ground','fixed'}<=value['display'].keys())
                self.assertNotIn('head',value['display'])
                if module.ID in {'nightglass_visor','wraithsilk_mantle'}:
                    self.assertEqual(set(value['display']),{'gui','ground','fixed'})
                for element in value['elements']:
                    for face in element['faces'].values():
                        self.assertIn(face['texture'].removeprefix('#'), value['textures'])
            else:
                self.assertEqual(value['parent'],'minecraft:item/generated')
                self.assertNotIn('elements',value)

    def test_exclusive_build_and_no_automatic_enable_or_screenshot(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            out=root/'art.zip'
            build(out)
            with self.assertRaises(FileExistsError):
                build(out)
            archive=root/'creative.zip'
            with ZipFile(archive,'w') as z:
                z.writestr(SCOPE+'level.dat',b'synthetic fixture only')
                z.writestr(SCOPE+'region/r.-2.1.mca',b'synthetic fixture only')
            digest=sha256(archive.read_bytes()).hexdigest()
            review=root/'fresh'
            pack=stage_review(archive,review,'a'*40,digest)
            run=review/'project'/'run'
            self.assertEqual(pack,run/'resourcepacks'/PACK_NAME)
            self.assertEqual(pack.read_bytes(),out.read_bytes())
            self.assertFalse((run/'options.txt').exists())
            self.assertFalse((run/'capture-results').exists())
            receipt=json.loads((run/'item-art-qa-prepared.json').read_bytes())
            self.assertFalse(receipt['nativeClientLaunched'])
            self.assertFalse(receipt['resourcePackEnabled'])
            self.assertFalse(receipt['visualVerificationPerformed'])
            with self.assertRaises(FileExistsError):
                stage_review(archive,review,'a'*40,digest)
            rejected=root/'wrong_digest'
            with self.assertRaises(ValueError):
                stage_review(archive,rejected,'a'*40,'0'*64)
            self.assertFalse((rejected/'project'/'run'/'resourcepacks').exists())
