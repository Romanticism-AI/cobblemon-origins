"""An optional review ZIP: replace only Timber's proven flat texture."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from bind_canonical_workshop_art import archive, carrier, model, select, tex
from pixel_studio_seed import glyph
from pixel_studio_workshop_revision import ALTERNATIVES

BASE = '285ceb764db1bdbe7b2e4c2bf263a2a65b1a81462f5d4efd7eff56e1f8778bd4'
CMD = 423211
REF = 'origins_stillwing:item/frostpine_timber'
PATH = tex(REF)


def build(previous, output):
    raw=previous.read_bytes()
    if sha256(raw).hexdigest()!=BASE:
        raise ValueError('exact previous optional Rootweave workshop pack required')
    with ZipFile(BytesIO(raw)) as z:
        before={n:z.read(n) for n in z.namelist()}
        if len(before)!=len(z.namelist()) or z.testzip() is not None:
            raise ValueError('invalid exact optional pack')
    handler = json.loads(before[carrier('stick')])
    link = json.loads(before[model(REF)])
    if (select(handler,CMD)!=REF or any(select(handler,n)==REF for n in (None,0,CMD-1,CMD+1,500000)) or
        link!={'gui_light':'front','parent':'minecraft:item/generated','textures':{'layer0':REF}}):
        raise ValueError('not the exact Timber inventory route')
    mentions=[]
    for n,b in before.items():
        if n.startswith('assets/') and n.endswith('.json') and REF in json.loads(b).get('textures',{}).values():
            mentions.append(n)
    if mentions!=[model(REF)]:
        raise ValueError('Timber texture is shared by another model')
    grid,palette=next((g,p) for key,_,g,p in ALTERNATIVES if key=='frostpine_timber')
    sprite=glyph(tuple((0,y,r) for y,r in enumerate(grid) if r!='.'*16),palette)
    png=BytesIO()
    sprite.save(png,format='PNG')
    revised={**before, PATH:png.getvalue()}
    if {p for p in revised if revised[p]!=before[p]}!={PATH}:
        raise ValueError('only Timber PNG may change')
    data=archive(revised)
    with output.open('xb') as stream:
        stream.write(data)
    return {'previousPackSHA256':BASE,'packSHA256':sha256(data).hexdigest(),'changedFiles':[PATH],
            'existingCarrier':'minecraft:stick','existingCustomModelData':CMD,
            'allModelsAndRoutingUnchanged':True,'mounted':False,'clientRendered':False,
            'notes':'Substitute for, never stack with, the previous optional workshop pack.'}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('previous',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.previous,a.output),indent=2))
