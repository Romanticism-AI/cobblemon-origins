"""Replace five actual flat textures only in the exact optional workshop review."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from bind_canonical_workshop_art import archive, carrier, model, select, tex
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_seed import STUDIES, glyph

BASE='7965abf34bcda0834aafb35cfbb5839e98acfa4d8b5eb131062c5e988a3497e9'
ROUTES=(
 ('frostpine_timber','stick',423211,'origins_stillwing:item/frostpine_timber'),
 ('trail_cake','bread',423245,'origins_moraine_art:item/meltwater_cake'),
 ('stormfern_fiber','string',423231,'origins_regional:item/stormfern_fiber'),
 ('blackglass_copper','raw_copper',423233,'origins_regional:item/blackglass_copper'),
 ('frostiron_ingot','iron_ingot',423214,'origins_issued_materials:item/frostiron_ingot'),
)
EXTRA_ROUTES=(
 ('blackglass_rivet','copper_ingot',423243,'origins_issued_materials:item/blackglass_rivet'),
 ('stormfern_wrap','paper',423241,'origins_issued_materials:item/stormfern_wrap'),
 ('reedlock_poultice','paper',423242,'origins_issued_materials:item/reedlock_poultice'),
)


def bake(previous,out,*,components=False):
    raw=previous.read_bytes()
    if sha256(raw).hexdigest()!=BASE:raise ValueError('exact prior optional workshop pack required')
    with ZipFile(BytesIO(raw)) as z:
        files={file:z.read(file) for file in z.namelist()}
        if len(files)!=len(z.namelist()) or z.testzip() is not None:
            raise ValueError('malformed exact workshop archive')
    before=dict(files)
    art={ident:(pattern,palette) for ident,_,pattern,palette,_ in (*STUDIES,*MATERIAL_STUDIES,*COMPONENT_STUDIES)}
    routes=ROUTES+EXTRA_ROUTES if components else ROUTES
    proof=[]
    for ident,base,cmd,ref in routes:
        handler=json.loads(files[carrier(base)])
        link=json.loads(files[model(ref)])
        path=tex(ref)
        if (select(handler,cmd)!=ref or select(handler,None) is not None or
                any(select(handler,n)==ref for n in (0,cmd-1,cmd+1,2_000_000)) or
                link.get('parent')!='minecraft:item/generated' or link.get('textures')!={'layer0':ref}):
            raise ValueError('not a single exact flat inventory route: '+ident)
        other=[p for p,b in before.items() if p.endswith('.json') and p.startswith('assets/')
               and ref in json.loads(b).get('textures',{}).values() and p!=model(ref)]
        if other:
            raise ValueError('new texture would also change unrelated art: '+str(other))
        was=files[path]
        im=glyph(*art[ident])
        buf=BytesIO();im.save(buf,format='PNG')
        files[path]=buf.getvalue()
        if files[path]==was or im.size!=(16,16):
            raise ValueError('old export or nonnative dimensions reused')
        proof.append({'item':ident,'base':'minecraft:'+base,'existingCustomModelData':cmd,
                      'oldTextureSHA256':sha256(was).hexdigest(),
                      'newRGBA256':sha256(im.tobytes()).hexdigest(),'texturePath':path})
    metadata=json.loads(files['pack.mcmeta'])
    metadata['pack']['description']='ORIGINS: native pixel studies (optional workshop sprite review)'
    if components:metadata['pack']['description']+=' / includes components'
    files['pack.mcmeta']=(json.dumps(metadata,indent=2,sort_keys=True)+'\n').encode()
    changes={n for n in files if files[n]!=before[n]}
    if set(files)!=set(before) or changes!={tex(ref) for _,_,_,ref in routes}|{'pack.mcmeta'}:
        raise ValueError('would change non-study art or runtime assets')
    result=archive(files)
    out.mkdir()
    name=('ORIGINS-Optional-Native-Pixel-Workshop-Components-1.21.1.zip' if components else
          'ORIGINS-Optional-Native-Pixel-Workshop-1.21.1.zip')
    (out/name).write_bytes(result)
    report={'schema':'origins/workshop-native-pixel-swap/1','previousSHA256':BASE,
            'packSHA256':sha256(result).hexdigest(),'flatTextureOnlyRoutes':proof,
            'canonicalSelectorsChanged':False,'heldModelFilesChanged':False,'mounted':False,
            'clientRendered':False,'catalogueWideApproval':False}
    (out/'Native-Pixel-Workshop-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('previous',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--components',action='store_true',help='include the three proven flat component routes')
    a=p.parse_args(); print(json.dumps(bake(a.previous,a.output,components=a.components),indent=2))
