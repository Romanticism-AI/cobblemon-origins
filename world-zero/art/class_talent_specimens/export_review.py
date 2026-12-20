"""Art-only Minecraft 1.21.1 review font; never replaces any gameplay assets."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image
FONT='origins_talent_review:specimen'
KEYS=('braced_guard','piercing_aim','shelter_aftercare')
CODES=tuple(chr(0xe810+i) for i in range(3))
def require(ok,message):
    if not ok: raise ValueError(message)
def build(src):
    require(set(src)==set(KEYS),'Unexpected talent review scope')
    atlas=Image.new('RGBA',(48,16))
    samples=[]
    for n,key in enumerate(KEYS):
        spec=src[key];im=Image.new('RGBA',(16,16))
        require(len(spec['rows'])==16,'Bad row count')
        for y,row in enumerate(spec['rows']):
            require(len(row)==16,'Clipped glyph')
            for x,c in enumerate(row):
                if c!='.':
                    require(x not in (0,15) and y not in (0,15),'Missing outer margin')
                    im.putpixel((x,y),tuple(bytes.fromhex(spec['palette'][c]))+(255,))
        require(sha256(im.tobytes()).hexdigest()==spec['rgbaSha256'],'RGBA witness mismatch '+key)
        atlas.paste(im,(n*16,0))
        label=spec['role']+' / '+spec['name']
        samples.append({'glyph':CODES[n],'label':label,'previewComponents':[{'text':CODES[n],'font':FONT},{'text':'  '+label}],
                        'source':spec['source'],'runtimeBinding':False,'rawRGBA':spec['rgbaSha256']})
    q=BytesIO()
    atlas.save(q,'PNG')
    def enc(v):return (json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
    assets={
        'pack.mcmeta':enc({'pack':{'pack_format':34,'description':'ORIGINS Class Talent Specimen Font (REVIEW ONLY)'}}),
        'assets/origins_talent_review/font/specimen.json':enc({'providers':[{'type':'bitmap','file':'origins_talent_review:font/specimen.png',
         'height':16,'ascent':13,'chars':[''.join(CODES)]}]}),
        'assets/origins_talent_review/textures/font/specimen.png':q.getvalue(),
        'origins-talent-specimens.json':enc({'sourceStatus':'optional_trial_branch_names_only','sampleUse':'Single-line private review only; do not bind to canonical A/B.',
          'runtimeBinding':False,'artApproval':False,'nativeClientVerified':False,'samples':samples})
    }
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for key,raw in sorted(assets.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),raw,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    raw=build(json.loads(a.source.read_text()))
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest())
