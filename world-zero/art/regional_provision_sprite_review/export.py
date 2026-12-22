"""Hand-authored native 16px regional Cook/Alchemist identity studies. OFF; no selectors."""
from argparse import ArgumentParser
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[1]
CLIENT_SHA1='30c73b1c5da787909b2f73340419fdf13b9def88'
SOURCE_PINS={
    'rushwater_siltbud_cook.py':'cac3481f4cddf21fb3a40149c513399ba22814bb76dc3a92553062337aa2fdda',
    'ember_scrape_sootcap_cook.py':'9e316b140d7c502ebbb4d65153de93f15ace774331b05638d500af0d8da76620',
    'meltwater_lantern_salve.py':'f51823a70ce9213a742aa8c71c3fe4e4242f88b6fc48a448970d8d142877d448',
    'meltwater_lantern_salve_q2.py':'ccfccf7d42dcb99300bb6033d44fcc2b826780d4bbbf7025e28de4359e18a843',
    'blackglass_survey_chalk.py':'953a1a0763b35fffe9d9273e54b892ffb2597519192108b40bbbe3336b536a2a',
}
# No CustomModelData allocated. The exact item marker, native carrier and allowed grades
# identify artwork for review, not a model dispatch system.
IDENTITIES={
 'rushwater_siltbud':('minecraft:fern','origins_rushwater','siltbud',1,(1,2),'block/fern'),
 'rushwater_trail_ration':('minecraft:bread','origins_rushwater','ration',1,(1,2),'item/bread'),
 'sootcap':('minecraft:nether_sprouts','origins_ember_scrape','sootcap',1,(1,2,3),'item/nether_sprouts'),
 'cinder_cap_crumble':('minecraft:cookie','origins_ember_scrape','crumble',1,(1,2,3),'item/cookie'),
 'meltwater_lantern_salve':('minecraft:paper','origins_alchemy','recipe','meltwater_lantern_salve',(1,2),'item/paper'),
 'blackglass_survey_chalk':('minecraft:paper','origins_alchemy','recipe','blackglass_survey_chalk',(2,),'item/paper'),
}
REFS={
 'rushwater_siltbud':('item/torchflower_seeds','item/wheat'),
 'rushwater_trail_ration':('item/dried_kelp','item/bread'),
 'sootcap':('block/brown_mushroom','block/red_mushroom'),
 'cinder_cap_crumble':('item/cookie','item/bread'),
 'meltwater_lantern_salve':('item/bowl','item/honey_bottle'),
 'blackglass_survey_chalk':('item/brick','item/iron_ingot'),
}
DECISIONS={
 'rushwater_siltbud': 'Prefer candidate: its edible bulb and two leaves read more specifically than an untinted fern sheet.',
 'rushwater_trail_ration': 'Prefer candidate for regional identity: leaf-wrapped seed cake with exposed filling; first-read may still be a folded leaf at 1x.',
 'sootcap': 'Prefer candidate: two mushrooms and their stems read as harvested fungi, unlike the current sprout carrier.',
 'cinder_cap_crumble': 'Prefer candidate shape: baked rectangular cut with toasted crust instead of stock cookie; exact mushroom contents are tooltip-level.',
 'meltwater_lantern_salve': 'Prefer candidate: pale blue salve in squat sealed pot; first-read at 1x can remain a generic container.',
 'blackglass_survey_chalk': 'Prefer candidate: flat pale drawing stick with dark grip; exact Survey Chalk vs generic pencil still ambiguous at slot size.',
}


def require(condition, why):
    if not condition:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()


def png(im):
    out=BytesIO(); im.save(out,format='PNG',compress_level=9); return out.getvalue()


def read_sources(world=WORLD):
    for leaf,expected in SOURCE_PINS.items():
        require(digest((world/'economy'/leaf).read_bytes())==expected,'not exact current recipe source: '+leaf)
    # Independently confirm authored component carriers/qualities by invoking only pure item-string functions.
    # Importing these modules does not build or install packs. Follow the source project's Python paths.
    import sys
    for folder in (world,world/'platform',world/'continental',world/'economy'):
        sys.path.insert(0,str(folder))
    import rushwater_siltbud_cook as r
    import ember_scrape_sootcap_cook as s
    import meltwater_lantern_salve as a
    import blackglass_survey_chalk as b
    require(tuple(r.NUTRITION)==(1,2) and tuple(s.NUTRITION)==(1,2,3),'changed native grades')
    require("replace('quality:1','quality:2').replace(' Q1',' Q2')" in
            (world/'economy/meltwater_lantern_salve_q2.py').read_text(),'changed Q2 identity derivation')
    return {
        'rushwater_siltbud':[r.plant(q) for q in r.NUTRITION],
        'rushwater_trail_ration':[r.food(q) for q in r.NUTRITION],
        'sootcap':[s.plant(q) for q in s.NUTRITION],
        'cinder_cap_crumble':[s.food(q) for q in s.NUTRITION],
        'meltwater_lantern_salve':[a.SALVE,a.SALVE.replace('quality:1','quality:2').replace(' Q1',' Q2')],
        'blackglass_survey_chalk':[b.CHALK],
    }


def check_identities(commands):
    require(set(commands)==set(IDENTITIES),'unexpected item identities')
    for key,(carrier,ns,field,value,grades,_) in IDENTITIES.items():
        variants=commands[key]
        require(len(variants)==len(grades),'wrong grade count: '+key)
        v='1b' if value==1 else f'"{value}"'
        for q,cmd in zip(grades,variants):
            require(cmd.startswith(carrier+'['),'source carrier changed: '+key)
            require(f'custom_data={{{ns}:{{{field}:{v},quality:{q}}}}}' in cmd,'source marker changed: '+key)
            require('custom_model_data' not in cmd,'unexpected CMD: '+key)


def artwork(study):
    pal=study['palette']; require(4<=len(pal)<=9,'palette too busy')
    require(all(re.fullmatch(r'[0-9a-f]{6}',v) for v in pal.values()),'bad palette code')
    require(len(set(pal.values()))==len(pal),'duplicate swatch')
    im=Image.new('RGBA',(16,16)); seen=set()
    for x,y,run in study['runs']:
        require(y not in seen and 0<=x<16 and 0<y<15 and x+len(run)<=15,'shape escaped native margin')
        seen.add(y)
        require(set(run)<=set(pal)|{'.'},'unknown color')
        for dx,c in enumerate(run):
            if c!='.':im.putpixel((x+dx,y),tuple(bytes.fromhex(pal[c]))+(255,))
    opaque={(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]}
    require(30<=len(opaque)<=160 and all(0<x<15 and 0<y<15 for x,y in opaque),'bad opaque extent')
    connected={next(iter(opaque))}; q=list(connected)
    for x,y in q:
        for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if p in opaque and p not in connected:
                connected.add(p); q.append(p)
    require(connected==opaque,'disconnected native shape')
    return im


def stock_art(client):
    require(sha1(client.read_bytes()).hexdigest()==CLIENT_SHA1,'not exact stock Java 1.21.1 asset JAR')
    keys={x[5] for x in IDENTITIES.values()}|{k for rs in REFS.values() for k in rs}
    with ZipFile(client) as z:
        refs={}
        for carrier,_,_,_,_,texture in IDENTITIES.values():
            leaf=carrier.split(':')[1]
            model=json.loads(z.read('assets/minecraft/models/item/'+leaf+'.json'))
            require(model.get('parent')=='minecraft:item/generated' and
                    model.get('textures',{}).get('layer0')=='minecraft:'+texture,
                    'stock model texture route changed: '+carrier)
        for key in sorted(keys):
            raw=z.read('assets/minecraft/textures/'+key+'.png')
            im=Image.open(BytesIO(raw)).convert('RGBA')
            require(im.size==(16,16),'stock reference not native 16px: '+key)
            refs[key]=(im,digest(raw))
        raw=z.read('assets/minecraft/textures/gui/sprites/container/slot.png')
        slot=Image.open(BytesIO(raw)).convert('RGBA')
        require(slot.size==(18,18),'stock GUI slot mismatch')
    return refs,slot,digest(raw)


def alpha_shape(im,color):
    out=Image.new('RGBA',im.size,color);out.putalpha(im.getchannel('A'));return out


def tile(board,im,x,y,bg,*,scale=1):
    size=16*scale
    canvas=Image.new('RGB',(size+8,size+8),bg)
    q=im if scale==1 else im.resize((size,size),Image.Resampling.NEAREST)
    canvas.paste(q,(4,4),q);board.paste(canvas,(x,y))


def board(studies,images,refs,slot):
    out=Image.new('RGB',(1156,704),'#20272d');draw=ImageDraw.Draw(out)
    font=lambda n,bold=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',n)
    draw.text((24,15),'ORIGINS / REGIONAL PROVISIONS',font=font(22,True),fill='#f7edd5')
    draw.text((24,47),'Hand-authored 16 × 16 pixels | candidate only | no installation | stock pixels shown for comparison only',
              font=font(13),fill='#bbc9c7')
    draw.text((24,67),'1× = original 16-pixel inventory image, not a resized icon. The 6× columns explain pixel clusters.',
              font=font(12),fill='#9eb3b4')
    for i,s in enumerate(studies):
        key=s['key']; image_=images[key]; carrier=IDENTITIES[key][-1]; old=refs[carrier][0]
        x=24+(i%3)*376;y=96+(i//3)*300
        draw.rectangle((x,y,x+354,y+282),fill='#303841',outline='#495866')
        draw.text((x+12,y+10),s['name'],font=font(15,True),fill='#f9f3df')
        draw.text((x+12,y+31),s['realm']+'  /  grades '+', '.join('Q'+str(g) for g in IDENTITIES[key][4]),font=font(11),fill='#bdced1')
        draw.text((x+12,y+56),'Current stock carrier',font=font(10),fill='#c1c9c4')
        draw.text((x+132,y+56),'Candidate',font=font(10,True),fill='#f4e5b6')
        tile(out,old,x+12,y+72,'#55545a',scale=6)
        tile(out,image_,x+132,y+72,'#55545a',scale=6)
        draw.text((x+248,y+56),'stock refs',font=font(10),fill='#c1c9c4')
        for j,r in enumerate(REFS[key]):
            tile(out,refs[r][0],x+255,y+74+j*49,'#55545a',scale=2)
        draw.text((x+12,y+186),'Native 1×:',font=font(11,True),fill='#f6eedb')
        draw.text((x+94,y+186),'old',font=font(10),fill='#c2ccd0')
        draw.text((x+160,y+186),'candidate',font=font(10),fill='#c2ccd0')
        for j,im in enumerate((old,image_)):
            for k,bg in enumerate(('#272b33','#ddddcf')):
                tile(out,im,x+88+j*64+k*26,y+202,bg)
        out.paste(slot,(x+222,y+205),slot);out.paste(image_,(x+223,y+206),image_)
        draw.text((x+246,y+186),'shape',font=font(10),fill='#c2ccd0')
        tile(out,alpha_shape(image_,'#f6e9c2'),x+246,y+202,'#28292f')
        tile(out,alpha_shape(image_,'#3b4548'),x+272,y+202,'#dfded4')
        note='Stock foliage PNG is untinted.' if carrier.startswith('block/') else 'Carrier PNG remains untouched.'
        draw.text((x+12,y+241),note,font=font(10),fill='#b6c8c5')
        draw.text((x+12,y+257),'Not a live-client screenshot or issued item.',font=font(10),fill='#b6c8c5')
    return out


def export(client,dest,board_path,world=WORLD):
    require(not dest.exists() and not board_path.exists(),'refuse overwrite')
    commands=read_sources(world);check_identities(commands)
    studies=json.loads((HERE/'manual.json').read_text())['studies']
    require(len(studies)==len(IDENTITIES) and {s['key'] for s in studies}==set(IDENTITIES),'study catalog mismatch')
    refs,slot,slot_sha=stock_art(client)
    images={s['key']:artwork(s) for s in studies}
    proof={'schema':'origins/regional-provision-native-art-review/1','scope':'OFF sprite studies only, no runtime model selector/CMD or gameplay changes',
           'stockClientSHA1':CLIENT_SHA1,'sourceSHA256':SOURCE_PINS,'stockGuiSlotSHA256':slot_sha,
           'manualSHA256':digest((HERE/'manual.json').read_bytes()),
           'nativeSpritePx':16,'manuallyAuthored':True,'issuedOrMounted':False,'nativeClientVerified':False,
           'independentVisualApproval':False,'customModelDataAllocated':False,'nativeMarkerVariants':sum(len(x) for x in commands.values()),'items':{}}
    with ZipFile(dest,'x') as z:
        def add(n,raw):
            entry=ZipInfo(n,date_time=(2020,1,1,0,0,0));entry.compress_type=ZIP_DEFLATED;entry.external_attr=0o644<<16
            z.writestr(entry,raw)
        for s in studies:
            key=s['key']; im=images[key];raw=png(im);carrier=IDENTITIES[key][-1]
            add('Sprites16/'+key+'.png',raw)
            proof['items'][key]={'name':s['name'],'realm':s['realm'],'componentVariants':commands[key],
                'sourceCarrier':IDENTITIES[key][0],'customModelData':None,'artSharedAcrossGrades':True,
                'candidateSHA256':digest(raw),'opaquePixels':im.getchannel('A').histogram()[255],
                'bounds':im.getbbox(),'stockCarrierSource':'assets/minecraft/textures/'+carrier+'.png',
                'stockCarrierSHA256':refs[carrier][1],'stockReferenceSHA256':{r:refs[r][1] for r in REFS[key]},
                'editorialDecision':DECISIONS[key],'description':s['form']}
        add('Review-Only.json',canonical(proof))
        add('Editable-Pixel-Rows.json',(HERE/'manual.json').read_bytes())
    board(studies,images,refs,slot).save(board_path)
    return proof


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('client',type=Path);parser.add_argument('dest',type=Path);parser.add_argument('board',type=Path)
    args=parser.parse_args(); export(args.client,args.dest,args.board)
