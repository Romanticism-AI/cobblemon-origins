"""Check prior private art binding, actual OFF issuer, exact 16px study. Never write a pack."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
import json
from PIL import Image,ImageDraw,ImageColor
from rivet_pixels import ROWS,PALETTE

BASE='6d0de5f4d0b6086f5d962797baedceb96e0dd4c0ca2db4becf538b45e730c34c'
ISSUE='ebffb9cda8d0965e0ad9d9d3458161375a242ddf03a137570e6c2625b2d8e258'
ITEM='origins_issued_materials:item/blackglass_rivet'
SELECTOR='assets/minecraft/models/item/copper_ingot.json'
MODEL='assets/origins_issued_materials/models/item/blackglass_rivet.json'
TEX='assets/origins_issued_materials/textures/item/blackglass_rivet.png'
digest=lambda b:sha256(b).hexdigest()

def src(path, expected):
    raw=path.read_bytes()
    if digest(raw)!=expected:raise ValueError('wrong pinned archive '+path.name)
    return ZipFile(BytesIO(raw))
def read_image(z,name):
    return Image.open(BytesIO(z.read(name))).convert('RGBA')
def select(model, n):
    return next((line['model'] for line in reversed(model['overrides'])
        if n is not None and n>=line['predicate']['custom_model_data']),None)
def draw():
    img=Image.new('RGBA',(16,16)); coords=set()
    for y,rows in ROWS.items():
        for start,run in rows:
            for x,char in enumerate(run,start):
                assert 1<=x<=14 and 1<=y<=14 and (x,y) not in coords
                coords.add((x,y));img.putpixel((x,y),(*ImageColor.getrgb(PALETTE[char]),255))
    queue=[min(coords)];seen=set()
    while queue:
        x,y=queue.pop()
        if (x,y) in seen:continue
        seen.add((x,y))
        queue.extend((x+i,y+j) for (i,j) in ((0,1),(0,-1),(1,0),(-1,0)) if (x+i,y+j) in coords and (x+i,y+j) not in seen)
    assert seen==coords
    return img

def review(base, issuer, out):
    candidate=draw()
    with src(base,BASE) as z,src(issuer,ISSUE) as issued:
        assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==34
        selector=z.read(SELECTOR);binding=json.loads(selector)
        target=z.read(MODEL)
        assert json.loads(target)=={'parent':'minecraft:item/generated','textures':{'layer0':ITEM}}
        probes={str(n):select(binding,n) for n in (None,423242,423243,423244,423245,2147483647)}
        assert [k for k,v in probes.items() if v==ITEM]==['423243']
        assert probes['423244']=='origins_cistern_fitting:item/cistern_fitting'
        assert probes['423245']=='origins_cistern_fitting:item/copper_ingot_fallback'
        actual=[]
        for q in (1,2,3):
            path=f'data/origins_professions/function/craft/blackglass_rivet/{q}.mcfunction'
            raw=issued.read(path)
            assert raw.decode().count(f'give @s minecraft:copper_ingot[custom_model_data=423243,custom_data={{origins_craft:{{key:"blackglass_rivet",quality:{q}}}}}')==1
            actual.append({'grade':q,'path':path,'sha256':digest(raw)})
        original=z.read(TEX)
        old=read_image(z,TEX)
        ore=read_image(z,'assets/origins_regional/textures/item/blackglass_copper.png')
        ore=ore.resize((16,16),Image.Resampling.NEAREST)
    assert old.size==candidate.size==(16,16) and old.tobytes()!=candidate.tobytes()
    board=Image.new('RGB',(647,158),'#25323a');d=ImageDraw.Draw(board)
    d.text((16,15),'Blackglass Rivet | solid cap, short blunt shank',fill='#f6e1bf')
    for i,(label,img) in enumerate((('Exact previous Rivet',old),('Candidate Rivet',candidate),('Blackglass Copper (ingredient)',ore))):
        x=16+i*212
        d.text((x,52),label,fill='#e1e3da')
        alpha=Image.new('RGBA',(16,16),'#dfd5c1');alpha.putalpha(img.getchannel('A'))
        for j,(bg,shown) in enumerate((('#a49e94',img),('#343641',img),('#343641',alpha))):
            tile=Image.new('RGBA',(18,18),bg)
            tile.alpha_composite(shown,(1,1))
            board.paste(tile.convert('RGB'),(x+j*32,74))
    d.text((16,114),'Equal 18px light / dark mock slots, then silhouette. Only ingredient is nearest-reduced.',fill='#bfcecc')
    d.text((16,133),'Three exact OFF workshop writers retain the same carrier, model and CMD. Source only.',fill='#bfcecc')
    out.mkdir()
    pp=out/'blackglass_rivet_16.png';candidate.save(pp);board.save(out/'Native-Comparison.png')
    (out/'Evidence.json').write_text(json.dumps({'baseline':'16ec28a7b5b515336d013dd1ab25124c8d9407f5','privateVisualBaseSHA256':BASE,
        'issuerSHA256':ISSUE,'sourcePriorPNG':digest(original),'candidatePNG':digest(pp.read_bytes()),'iconDimensions':[16,16],
        'route':{'carrier':'minecraft:copper_ingot','cmd':423243,'selectorSHA256':digest(selector),
        'modelSHA256':digest(target),'unchangedTexturePath':TEX,'probes':probes,'gradeIssuers':actual},
        'changesAnyModel':False,'createsPack':False,'clientCapture':False},indent=2)+'\n')

if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for k in ('base','issuer','out'):a.add_argument(k,type=Path)
    args=a.parse_args();review(args.base,args.issuer,args.out)
