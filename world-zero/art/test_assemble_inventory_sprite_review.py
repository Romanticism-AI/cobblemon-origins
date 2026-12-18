from io import BytesIO
from pathlib import Path
from unittest import TestCase

from PIL import Image

from assemble_inventory_sprite_review import BATCHES, NEW_WITHOUT_FLAT, assemble, pixel, splits


class ExactCurrentSpriteReview(TestCase):
    def test_no_missing_or_duplicate_semantic_sprite_states(self):
        all_states=[state for _,items in BATCHES.values() for state in items]
        self.assertEqual(len(all_states),31)
        self.assertEqual(len(set(all_states)),31)
        self.assertEqual(len(set(all_states)-NEW_WITHOUT_FLAT),26)
        self.assertTrue(NEW_WITHOUT_FLAT<=set(all_states))
        with self.assertRaises(ValueError):
            assemble({}, {}, Path("unused-incomplete-review.zip"))
        with self.assertRaises(ValueError):
            splits(["harvest=/a","harvest=/b"])

    def test_only_actual_native_alpha_inventory_assets(self):
        def png(size,mode,opaque):
            im=Image.new(mode,size,opaque)
            if mode=="RGBA":
                im.putpixel((0,0),(1,2,3,255))
            buf=BytesIO();im.save(buf,format="PNG")
            return buf.getvalue()
        self.assertEqual(pixel(png((16,16),"RGBA",(0,0,0,0))).size,(16,16))
        for data in (png((15,32),"RGBA",(0,0,0,0)),png((16,16),"RGB",(18,22,26)),
                     png((32,32),"RGBA",(0,0,0,255))):
            with self.assertRaises(ValueError):pixel(data)
