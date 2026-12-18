"""Flag native sprite edges for review; never assign a quality pass."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from PIL import Image

from pixel_studio_seed import STOCK_SHA

# Approximate the two UI swatches on the reference sheets. Contrast ratios
# are an optional inspection cue: these are not text compliance thresholds.
BACKGROUNDS={'stock_center':(139,139,139),'dark_swatch':(47,53,54)}
REFERENCE_ITEMS=('bread','coal','copper_ingot','feather','iron_ingot','paper','raw_copper','shears')
STEPS=((0,1),(0,-1),(1,0),(-1,0))


def linear(c):
    v=c/255
    return v / 12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4


def luma(rgb):
    return sum(k*linear(c) for k,c in zip((.2126,.7152,.0722),rgb,strict=True))


def inspect(image):
    if image.size!=(16,16):raise ValueError('expected native 16px art')
    im=image.convert('RGBA')
    opaque={}
    for y in range(16):
        for x in range(16):
            c=im.getpixel((x,y))
            if c[3] not in (0,255):raise ValueError('this native review accepts hard alpha only')
            if c[3]:opaque[x,y]=c[:3]
    if not opaque:raise ValueError('empty native sprite')
    boundary=[rgb for (x,y),rgb in opaque.items() if any((x+a,y+b) not in opaque for a,b in STEPS)]
    by_bg={}
    for name,rgb in BACKGROUNDS.items():
        lv=luma(rgb)
        cs=[(max(luma(c),lv)+.05)/(min(luma(c),lv)+.05) for c in boundary]
        by_bg[name]={'medianEdgeContrast':round(median(cs),3),
                     'edgePixelsNearToneUnder1_5':sum(x<1.5 for x in cs),
                     'totalEdgePixels':len(cs)}
    return by_bg


def audit(studies,vanilla):
    if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:
        raise ValueError('expected exact Java 1.21.1 stock assets')
    with ZipFile(vanilla) as z:
        refs={t:inspect(Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{t}.png'))))
              for t in REFERENCE_ITEMS}
    with ZipFile(studies) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or any(p.startswith(('assets/','data/')) for p in names):
            raise ValueError('expected a source-study ZIP, not a resource pack')
        d=json.loads(z.read('Study-Index.json'))
        items=[]
        for label,m in sorted(d['items'].items()):
            where=m['file']
            if (not where.startswith('sprites/') or not where.endswith('_16.png') or '..' in Path(where).parts):
                raise ValueError('unsafe sprite reference in study index')
            b=z.read(where)
            if sha256(b).hexdigest()!=m['sha256']:raise ValueError('sprite and index disagree')
            dims=inspect(Image.open(BytesIO(b)))
            items.append({'study':label,'metrics':dims})
    if len(items)!=d['nativeStudyCount']:raise ValueError('sprite corpus differs from index')
    items.sort(key=lambda m:(m['metrics']['dark_swatch']['medianEdgeContrast'],m['study']))
    return {'schema':'origins/native-pixel-edge-visibility/1','declaredStudies':len(items),
            'diagnosticOnly':True,'automatedVisualApproval':False,'stockExamples':refs,'orderedForInspection':items}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('study_zip',type=Path);p.add_argument('vanilla',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.study_zip,a.vanilla),indent=2))
