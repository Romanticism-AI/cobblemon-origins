"""Offline art + exact texture-only replacement of a pinned optional pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from PIL import Image,ImageDraw,ImageColor
from stormfern_wrap_study import ROWS,PALETTE

P=Path(__file__).resolve().parent
BASE_PIN='6d0de5f4d0b6086f5d962797baedceb96e0dd4c0ca2db4becf538b45e730c34c'
ISSUER_PIN='ebffb9cda8d0965e0ad9d9d3458161375a242ddf03a137570e6c2625b2d8e258'
PAPER='assets/minecraft/models/item/paper.json'
ID='origins_issued_materials:item/stormfern_wrap'
MODEL='assets/origins_issued_materials/models/item/stormfern_wrap.json'
TEX='assets/origins_issued_materials/textures/item/stormfern_wrap.png'
CMD=423241
def digest(b):return sha256(b).hexdigest()
def pinned(path,expected):
    raw=path.read_bytes()
    if digest(raw)!=expected:raise ValueError('wrong pinned archive: '+path.name)
    return raw
def load(raw):
    with ZipFile(BytesIO(raw)) as z:
        names=z.namelist()
        if len(set(names))!=len(names): raise ValueError('duplicate archive paths')
        return {n:z.read(n) for n in names if not n.endswith('/')}
def select(model,code):
    ref=None
    if code is None:return ref
    for row in model['overrides']:
        if code>=row['predicate']['custom_model_data']:ref=row['model']
    return ref
def pixels():
    im=Image.new('RGBA',(16,16)); used=set()
    for y,runs in ROWS.items():
        for x,s in runs:
            for col,k in enumerate(s,x):
                if k=='.':continue
                assert 0<col<15 and 0<y<15 and (col,y) not in used
                used.add((col,y))
                im.putpixel((col,y),(*ImageColor.getrgb(PALETTE[k]),255))
    seen=set(); todo=[min(used)]
    while todo:
        x,y=todo.pop()
        if (x,y) in seen:continue
        seen.add((x,y))
        todo.extend((x+i,y+j) for i,j in ((-1,0),(0,-1),(1,0),(0,1)) if (x+i,y+j) in used and (x+i,y+j) not in seen)
    assert seen==used
    return im
def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()
def pack(members):
    b=BytesIO()
    with ZipFile(b,'w') as z:
        for name,data in sorted(members.items()):
            e=ZipInfo(name,date_time=(1980,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;e.external_attr=0o100644<<16;z.writestr(e,data)
    return b.getvalue()
def run(base,issuer,out):
    prior=load(pinned(base,BASE_PIN)); issue=load(pinned(issuer,ISSUER_PIN))
    meta=json.loads(prior['pack.mcmeta']);assert meta['pack']['pack_format']==34
    issued={}
    for q in (1,2,3):
        k=f'data/origins_professions/function/craft/stormfern_wrap/{q}.mcfunction'
        text=issue[k].decode()
        assert text.count(f'give @s minecraft:paper[custom_model_data={CMD},custom_data={{origins_craft:{{key:"stormfern_wrap",quality:{q}}}}}')==1
        issued[str(q)]={'path':k,'sha256':digest(issue[k])}
    paper=json.loads(prior[PAPER])
    assert select(paper,CMD)==ID and all(select(paper,n)!=ID for n in (None,423212,423240,423242,423243,423244,2**31-1))
    model=json.loads(prior[MODEL])
    assert model=={'parent':'minecraft:item/generated','textures':{'layer0':ID}}
    old=Image.open(BytesIO(prior[TEX])).convert('RGBA');new=pixels()
    assert old.size==new.size==(16,16)
    edited={**prior,TEX:png(new)}
    result=pack(edited); reread=load(result)
    assert reread==edited and [n for n in prior if prior[n]!=reread[n]]==[TEX] and pack(edited)==result
    assert len(prior)==len(reread) and all(reread[n]==prior[n] for n in (PAPER,MODEL,'pack.mcmeta'))
    controls=(None,423211,423212,423213,423236,423239,423240,423241,423242,423243,423244,2**31-1)
    probes={str(n):select(paper,n) for n in controls}
    out.mkdir()
    (out/'ORIGINS-Optional-Workshop-Wrap-Study.zip').write_bytes(result)
    (out/'stormfern_wrap_16.png').write_bytes(edited[TEX])
    compare=Image.new('RGB',(650,165),'#243138');d=ImageDraw.Draw(compare)
    d.text((18,12),'Stormfern Wrap | exact reviewed route, literal 16px',fill='#f5e2c5')
    for i,(label,src) in enumerate((('Prior reviewed Wrap',old),('New wrap study',new),('Neighbor: Reedlock Poultice',Image.open(BytesIO(prior[TEX.replace('stormfern_wrap','reedlock_poultice')])).convert('RGBA')))):
        x=18+i*213;d.text((x,46),label,fill='#e7e4d9')
        shape=Image.new('RGBA',(16,16),'#e0dacc');shape.putalpha(src.getchannel('A'))
        for j,(base,candidate) in enumerate((('#a09b94',src),('#383842',src),('#383842',shape))):
            tile=Image.new('RGBA',(18,18),base);tile.alpha_composite(candidate,(1,1));compare.paste(tile.convert('RGB'),(x+j*31,68))
    d.text((18,112),'Literal 16px / neutral light and dark swatches (not a Minecraft screenshot) / silhouette.',fill='#bdd0d0')
    d.text((18,136),'Only the Wrap texture changes. Models, other CMDs and recipe bytes are unaffected.',fill='#bdd0d0')
    compare.save(out/'Native-Comparison.png')
    (out/'Evidence.json').write_text(json.dumps({'repoBaseline':'16ec28a7b5b515336d013dd1ab25124c8d9407f5',
        'basePackageSHA256':BASE_PIN,'nativeIssuerSHA256':ISSUER_PIN,'q1q2q3Issuance':issued,
        'outZipSHA256':digest(result),'onlyChangedMember':TEX,'oldPNG':digest(prior[TEX]),'newPNG':digest(edited[TEX]),
        'oldAndNewDimensions':[16,16],'paperSelectorUnchanged':digest(prior[PAPER]),
        'generatedModelUnchanged':digest(prior[MODEL]),'absoluteSelectionControls':probes,
        'modelUsedInAllContexts':True,'mounted':False,'clientTest':False},indent=2)+'\n')
if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for n in ('base','issuer','out'):parser.add_argument(n,type=Path)
    a=parser.parse_args();run(a.base,a.issuer,a.out)
