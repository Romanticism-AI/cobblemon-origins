"""One external GUI orientation study, preserving every non-GUI model byte."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

EDITOR='06d3348913ca9d66b670b81add6f4f513c19219b99dcb19a8761d612b9177bf1'
MODEL='5d1c05bdd88326120bc8924ba4d551b925ae742c3d42e2e45f1b6f818cbcd461'
ATLAS='8ad0c4dc76c9254fe8234221c48d8a41c65e98aca2b42a032d9bdf0a148eb3ce'
VARIANT='05c69fe9485a7eaef107dac5753ff13ecdc97931ae1e02fb71f990c07d28eaa0'
BASE_NAME='assets/origins_lullaby/'
GUI=rb'("gui"\s*:\s*\{\s*"rotation"\s*:\s*\[\s*)'
BEFORE=(b'12',b'28',b'-31')
AFTER=(b'8',b'8',b'-55')


def numeric_patch(data,old,new):
    pattern=GUI+rb'(,\s*)'.join(old)+rb'(\s*\])'
    value,n=re.subn(pattern,lambda m:m[1]+new[0]+m[2]+new[1]+m[3]+new[2]+m[4],data)
    if n!=1:
        raise ValueError('expected a single exact GUI rotation')
    return value


def candidate(editor,out):
    raw=editor.read_bytes()
    if sha256(raw).hexdigest()!=EDITOR:
        raise ValueError('expected the exact preexisting editable microphone archive')
    with ZipFile(BytesIO(raw)) as z:
        original=z.read(BASE_NAME+'models/item/lullaby_microphone.json')
        atlas=z.read(BASE_NAME+'textures/item/lullaby_microphone.png')
    if sha256(original).hexdigest()!=MODEL or sha256(atlas).hexdigest()!=ATLAS:
        raise ValueError('unexpected preexisting mesh or atlas')
    variant=numeric_patch(original,BEFORE,AFTER)
    before=json.loads(original)
    after=json.loads(variant)
    if (after['display']['gui']['rotation']!=[8,8,-55] or
        before['display']['gui']['rotation']!=[12,28,-31] or
        numeric_patch(variant,AFTER,BEFORE)!=original or sha256(variant).hexdigest()!=VARIANT):
        raise ValueError('unexpected physical or non-GUI difference')
    after['display']['gui']['rotation']=before['display']['gui']['rotation']
    if after!=before:
        raise ValueError('held, ground or mesh bytes differ')
    with out.open('xb') as f:
        f.write(variant)
    return {'schema':'origins/lullaby-gui-review/1','editorArchiveSha256':EDITOR,
            'inputModelSha256':MODEL,'unalteredAtlasSha256':ATLAS,'candidateModelSha256':VARIANT,
            'previousGuiRotation':[12,28,-31],'reviewGuiRotation':[8,8,-55],
            'onlyThreeGuiRotationScalarsChanged':True,'installablePack':False,
            'minecraftClientRendered':False,'issuedItem':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('editor',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    written=candidate(a.editor,a.output)
    print(json.dumps(written,indent=2))
