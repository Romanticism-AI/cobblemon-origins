"""Render six hand-authored node illustrations and a static guide, never a resource pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image, ImageDraw, ImageFont

IDS=('frostpine_timber','stormfern_fiber','blackglass_copper')
STATES=('available','recovering')
CARD_NAMES=('Articuno · Lumberjack','Zapdos · Herbalist','Moltres · Miner')
EXPECTED={
 ('frostpine_timber','available'):'89f210499a54494a78db02b92d824d3a8799f9a6288588f09b6dc4856fbc0c57',
 ('frostpine_timber','recovering'):'bff4a95a161a63b00a131b63fa3f868c756191dd2c8e8ca5a8e727496aea64a3',
 ('stormfern_fiber','available'):'b64bcf955f171b0ec10fe7bc96e0b6ff873f2a0c1f88a2a2baf55e28937e4828',
 ('stormfern_fiber','recovering'):'234f86f64ac0c8f9ad4d91b6772370c76cc8e3560669daca477f9c2cb3d470f2',
 ('blackglass_copper','available'):'61c07474c3c59891f47f4bb72251c743110ef521017082e6fe1201534d353b05',
 ('blackglass_copper','recovering'):'9224585955054c1b1416760c703537411ed80a2ec3eaa5416862051e646d8c8f',
}
def expect(ok,msg):
    if not ok:raise ValueError(msg)
def png(pic):
    out=BytesIO();pic.save(out,'PNG');return out.getvalue()
def rgba(s,palette,key):
    im=Image.new('RGBA',(16,16));points=set()
    expect(len(s['rows'])==16,'Bad height')
    for y,row in enumerate(s['rows']):
        expect(len(row)==16,'Bad width')
        for x,c in enumerate(row):
            if c!='.':
                vals=bytes.fromhex(palette[c])
                expect(len(vals)==3 and x not in (0,15) and y not in (0,15),'Invalid source pixel')
                im.putpixel((x,y),tuple(vals)+(255,));points.add((x,y))
    expect(len(points)==s['opaquePixels'] and list(im.getbbox())==s['bbox'],'Shape witness mismatch')
    seen=set();todo=[next(iter(points))]
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p);x,y=p
        todo.extend(q for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if q in points-seen)
    expect(points==seen,'Disconnected guide art')
    expect(sha256(im.tobytes()).hexdigest()==s['rawRGBA']==EXPECTED[key],'Original RGBA witness mismatch')
    return im
def sheet(src,img):
    pic=Image.new('RGB',(726,407),'#171c24');draw=ImageDraw.Draw(pic)
    def font(size):return ImageFont.load_default(size=size)
    ink='#f0eee7';muted='#b8c7ce';edge='#45505d'
    draw.text((23,20),'ORIGINS  /  GATHERING',font=font(23),fill=ink)
    draw.text((24,55),'Field reference  /  Static illustrations, not live status',font=font(14),fill=muted)
    shades=(('#687d8b','#3e4b55'),('#6c7b65','#454d3d'),('#827264','#4d4641'))
    for n,key in enumerate(IDS):
        ox=22+n*230;oy=89; spec=src['entries'][key]
        draw.rounded_rectangle((ox,oy,ox+219,oy+216),radius=9,fill='#262f39',outline=edge)
        draw.rectangle((ox+1,oy+14,ox+3,oy+50),fill=shades[n][0])
        draw.text((ox+11,oy+10),spec['name'],fill=ink,font=font(17))
        draw.text((ox+11,oy+35),CARD_NAMES[n],fill=muted,font=font(12))
        draw.line((ox+11,oy+60,ox+207,oy+60),fill=edge)
        for i,state in enumerate(STATES):
            x=ox+18+i*100
            draw.rounded_rectangle((x,oy+72,x+81,oy+153),radius=4,fill=shades[n][1],outline=edge)
            draw.text((x+5,oy+77),'4x',font=font(10),fill=muted)
            im=img[(key,state)]
            big=im.resize((64,64),Image.Resampling.NEAREST)
            pic.paste(big,(x+9,oy+83),big)
            draw.rounded_rectangle((x+5,oy+161,x+30,oy+186),radius=3,fill=shades[n][0],outline=edge)
            pic.paste(im,(x+10,oy+166),im)
            draw.text((x+36,oy+166),'1x',font=font(11),fill=muted)
            draw.text((x,oy+193),('Ready','Recovering')[i],font=font(11),fill=ink)
    draw.rounded_rectangle((22,322,703,382),radius=8,outline=edge,fill='#202934')
    draw.text((33,333),'Reserved or unknown: neither icon is shown.',font=font(14),fill=ink)
    draw.text((33,356),'Minecraft blocks and gathering mechanics are unchanged.',font=font(12),fill=muted)
    return pic
def build(src):
    expect(src['schema']=='origins/gathering-state-guide/1' and set(src['entries'])==set(IDS),'Wrong guide scope')
    expect(set(src['semantics'])=={'available','recovering','leased','unknown'},'Missing state distinction')
    imgs={};files={}
    for key in IDS:
        s=src['entries'][key]
        expect(set(s['states'])==set(STATES) and len(s['anchors'])==3,'Wrong nodes or illustrations')
        for state in STATES:
            q=rgba(s['states'][state],s['palette'],(key,state));imgs[key,state]=q
            files['node_icons/'+key+'__'+state+'.png']=png(q)
    sheet_raw=png(sheet(src,imgs))
    digest_of=lambda b:sha256(b).hexdigest()
    def clean(v):
        return {**{k:x for k,x in v.items() if k not in ('states','palette')},
                'states':{k:{i:x for i,x in s.items() if i!='rows'} for k,s in v['states'].items()}}
    manifest={'schema':src['schema'],'presentation':src['presentation'],'semantics':src['semantics'],
       'entries':{k:clean(v) for k,v in src['entries'].items()},'projection':'Artwork only; no live feed',
       'mountable':False,'usesVanillaTextureFiles':False,'newRuntimeSelectors':False,
       'textureRoles':'Standalone map or guide PNGs; do not reuse harvested item carrier or CMD.',
       'assets':{k:digest_of(v) for k,v in files.items()},'guideSheetSha256':digest_of(sheet_raw)}
    files['ORIGINS-Nodos-Guia.png']=sheet_raw
    files['manifest.json']=(json.dumps(manifest,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    bundle=BytesIO()
    with ZipFile(bundle,'w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return sheet_raw,bundle.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('source','sheet','zip'):p.add_argument(k,type=Path)
    a=p.parse_args()
    guide,bundle=build(json.loads(a.source.read_text()))
    for path,raw in ((a.sheet,guide),(a.zip,bundle)):
        with path.open('xb') as f:f.write(raw)
        print(sha256(raw).hexdigest(),path)
