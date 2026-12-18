"""Generate a deterministic, unlabeled 1× inventory review and a separate key."""

from argparse import ArgumentParser
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import json
import random

from PIL import Image, ImageDraw

from inspect_inventory_silhouette_overlap import alpha_mask
from pixel_studio_seed import STOCK_SHA

COLUMNS=4
XSTEP,YSTEP=64,41


def render_slots(drawings,slot,seed):
    if slot.size!=(18,18):
        raise ValueError('Minecraft review slot must be native 18×18')
    if not 2<=len(drawings)<=16:
        raise ValueError('first-read chat boards require 2–16 unique studies')
    queue=sorted(drawings)
    random.Random(seed).shuffle(queue)
    rows=(len(queue)+COLUMNS-1)//COLUMNS
    height=28+YSTEP*rows
    im=Image.new('RGBA',(9+XSTEP*COLUMNS,height),'#202024')
    d=ImageDraw.Draw(im)
    d.text((8,8),'16-pixel inventory. What object do you see first?',fill='#fff0d6')
    for i,key in enumerate(queue):
        sprite=drawings[key]
        if sprite.size!=(16,16):
            raise ValueError('review must use native sprites without resizing')
        x=9+XSTEP*(i%COLUMNS)
        y=25+YSTEP*(i//COLUMNS)
        d.text((x+1,y),str(i+1),fill='#ffffff')
        im.alpha_composite(slot,(x,y+13))
        im.alpha_composite(sprite,(x+1,y+14))
        d.rectangle((x+21,y+13,x+38,y+30),fill='#34323d',outline='#595663')
        im.alpha_composite(sprite,(x+22,y+14))
    out=BytesIO()
    im.convert('RGB').save(out,format='PNG')
    return out.getvalue(),dict(enumerate(queue,1))


def export(studies,reference,output,keys,seed):
    if len(set(keys))!=len(keys) or not 2<=len(keys)<=16:
        raise ValueError('request 2–16 different exact study keys')
    if sha1(reference.read_bytes()).hexdigest()!=STOCK_SHA:
        raise ValueError('expected the pinned Java 1.21.1 reference asset archive')
    with ZipFile(reference) as ref:
        slot=Image.open(BytesIO(ref.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    with ZipFile(studies) as z:
        names=z.namelist()
        if 'pack.mcmeta' in names or len(set(names))!=len(names):
            raise ValueError('only the non-installable source bundle is supported')
        exact=json.loads(z.read('Study-Index.json'))
        if exact.get('installablePack') is not False or exact.get('clientRendered') is not False:
            raise ValueError('unexpected bundle type')
        drawings={}
        for key in keys:
            row=exact['items'][key]
            member=PurePosixPath(row['file'])
            if '..' in member.parts or member.parts[:1]!=('sprites',) or member.name!=key+'_16.png':
                raise ValueError('invalid exact study member')
            if z.getinfo(str(member)).file_size>4096:
                raise ValueError('unexpected size for exact art')
            sprite=z.read(str(member))
            if sha256(sprite).hexdigest()!=row['sha256']:
                raise ValueError('sprite and manifest disagree')
            alpha_mask(sprite)
            drawings[key]=Image.open(BytesIO(sprite)).convert('RGBA')
    board,key=render_slots(drawings,slot,seed)
    output.mkdir()
    (output/'Blind-First-Read.png').write_bytes(board)
    (output/'Private-First-Read-Key.json').write_text(json.dumps({
        'schema':'origins/first-read-blind/1','inputBundleSha256':sha256(studies.read_bytes()).hexdigest(),
        'boardSha256':sha256(board).hexdigest(),'stockSlotLeft':True,'darkSlotRight':True,
        'nativeSpriteWidth':16,'clientRendered':False,'seed':seed,'key':key},indent=2)+'\n')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('studies','reference','output'):
        p.add_argument(arg,type=Path)
    p.add_argument('--seed',type=int,required=True)
    p.add_argument('studies_to_review',nargs='+')
    a=p.parse_args()
    export(a.studies,a.reference,a.output,a.studies_to_review,a.seed)
