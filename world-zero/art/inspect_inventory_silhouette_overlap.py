"""Find near-duplicate inventory cutouts for human review; never approves art."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from itertools import combinations, product
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from PIL import Image

SHIFTS=tuple(product(range(-2,3),repeat=2))


def alpha_mask(data):
    with Image.open(BytesIO(data)) as im:
        if (im.format,im.mode,im.size)!=('PNG','RGBA',(16,16)):
            raise ValueError('expected exact native inventory PNG')
        alpha=im.getchannel('A')
        if set(alpha.tobytes())!={0,255}:
            raise ValueError('expected an opaque cutout with transparent canvas')
        return {(x,y) for x,y in product(range(16),repeat=2) if alpha.getpixel((x,y))==255}


def near_overlap(a,b):
    """Allow a ±2-pixel translation, without cropping, flipping, or scaling."""
    if not a or not b:
        raise ValueError('empty silhouettes')
    ranked=[]
    for dx,dy in SHIFTS:
        shifted={(x+dx,y+dy) for x,y in b}
        hit=len(a&shifted)
        ranked.append((hit/(len(a)+len(b)-hit),-abs(dx)-abs(dy),dx,dy))
    ratio,_,dx,dy=max(ranked)
    return ratio,(dx,dy)


def inspect(bundle, shortlist=40, minimum=.85):
    if not 1<=shortlist<=100 or not 0<=minimum<=1:
        raise ValueError('invalid human-review filter')
    raw=bundle.read_bytes()
    with ZipFile(BytesIO(raw)) as z:
        if len(z.namelist())!=len(set(z.namelist())) or 'pack.mcmeta' in z.namelist():
            raise ValueError('expected a standalone non-installable study export')
        manifest=json.loads(z.read('Study-Index.json'))
        if manifest.get('installablePack') is not False or manifest.get('clientRendered') is not False:
            raise ValueError('expected an offline literal inventory study')
        items=manifest['items']
        if not 1<=len(items)<=400 or manifest.get('nativeStudyCount')!=len(items):
            raise ValueError('inconsistent study census')
        masks={}
        for key,row in sorted(items.items()):
            ref=PurePosixPath(row['file'])
            if (not key or not ref.parts or ref.parts[0]!='sprites' or '..' in ref.parts or
                ref.name!=key+'_16.png' or row.get('nativeSize')!=[16,16]):
                raise ValueError('unexpected study member')
            info=z.getinfo(str(ref))
            if info.file_size>4096:
                raise ValueError('not a bounded 16-pixel export')
            png=z.read(info)
            if sha256(png).hexdigest()!=row['sha256']:
                raise ValueError('study did not match its exact source index')
            masks[key]=alpha_mask(png)
    pairs=[]
    for left,right in combinations(masks,2):
        score,offset=near_overlap(masks[left],masks[right])
        if score>=minimum:
            pairs.append({'a':left,'b':right,'shiftForB':list(offset),'alphaJaccard':round(score,4)})
    pairs.sort(key=lambda p:(-p['alphaJaccard'],p['a'],p['b']))
    return {'schema':'origins/inventory-alpha-overlap/1','studyBundleSha256':sha256(raw).hexdigest(),
            'comparedStudies':len(masks),'candidatePairCount':len(pairs),'shortlist':pairs[:shortlist],
            'measuresTransparentCutoutOnly':True,'kindOrArtApprovalInferred':False,
            'notes':'Baked grayscale value, materials, context and recognition require separate first-read review.'}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('studies',type=Path)
    cli.add_argument('--minimum',type=float,default=.85)
    cli.add_argument('--shortlist',type=int,default=40)
    opts=cli.parse_args()
    print(json.dumps(inspect(opts.studies,opts.shortlist,opts.minimum),indent=2))
