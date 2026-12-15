"""Check compiled assets against the catalogue, including drawn and charged states."""
from base64 import b64decode
import csv
import json
from io import StringIO
from zipfile import ZipFile

from cosmetics import ARMOR, BUILD, NS, designs
from models import FACES, template, variants


def count_parts(elements):
    groups=[]
    for piece in elements:
        part=[piece]
        for old in groups.copy():
            if any(all(piece['from'][i]<=other['to'][i]+.0001 and other['from'][i]<=piece['to'][i]+.0001
                       for i in range(3)) for other in old):
                groups.remove(old)
                part.extend(old)
        groups.append(part)
    return len(groups)


def select(rules,values):
    return next((r['model'] for r in reversed(rules)
                 if all(values.get(k,-1)>=v for k,v in r['predicate'].items())),None)


def check():
    count=0
    solids=ZipFile(BUILD/'ORIGINS-Volumen.zip')
    assert solids.testzip() is None
    solidpack=ZipFile(BUILD/'ORIGINS-3D.zip')
    assert solidpack.testzip() is None
    with ZipFile(BUILD/'ORIGINS-Models.zip') as z, ZipFile(BUILD/'ORIGINS-Blockbench.zip') as bb, \
            ZipFile(BUILD/'ORIGINS-Data.zip') as data:
        for archive in (z,bb,data):
            assert archive.testzip() is None and len(archive.namelist())==len(set(archive.namelist()))
        assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==34
        files=set(z.namelist())
        root='assets/'+NS+'/textures/item/equip/'
        from PIL import Image
        from io import BytesIO
        icons=[z.read(path) for path in files if path.startswith((root,root.replace('/equip/','/sprite/')))]
        assert len(icons)==len(set(icons))==298
        assert all(Image.open(BytesIO(i)).size==(32,32) and i[24]==4 and i[25]==3 for i in icons)
        for data_icon in icons:
            with Image.open(BytesIO(data_icon)) as picture:
                rgba=picture.convert('RGBA')
                assert rgba.getpixel((0,0))[3]==0 and 0<len(rgba.getcolors(16))<=16
                assert rgba.getextrema()[3]==(0,255)
        print('PASS: 298 distinct 32px 4-bit inventory icons')
        sprites={s['resource'] for s in json.loads(z.read('assets/minecraft/atlases/armor_trims.json'))['sources']}
        models={d['id']:d['model'] for d in designs()}
        assert len(bb.namelist())==len(models)==len(set(models.values()))==12
        for d in designs():
            k,id=template(d),d['id']
            cmd=models[id]
            rules=json.loads(z.read('assets/minecraft/models/item/'+k+'.json'))['overrides']
            assert cmd==d['model']
            assert select(rules,{}) is None
            assert select(rules,{'custom_model_data':424000})==NS+':item/base/'+k
            if d['kind'] in ARMOR:
                pat=json.loads(data.read('data/'+NS+'/trim_pattern/'+id+'.json'))
                assert pat['asset_id']==NS+':'+id
                sprite='trims/models/armor/'+id+'_quartz'
                assert NS+':'+sprite in sprites and 'assets/'+NS+'/textures/'+sprite+'.png' in files
            for state,props in variants(d['kind']):
                ref=select(rules,dict(props,custom_model_data=cmd,trim_type=.1))
                if props: assert select(rules,props).startswith('minecraft:item/')
                assert ref==NS+':item/'+id+('' if state=='idle' else '_'+state)
                path='assets/'+ref.replace(':','/models/')+'.json'
                assert solidpack.read(path)==solids.read(path)
                mesh=json.loads(solids.read(path))
                sprite=json.loads(z.read(path))
                layer='layer1' if k.startswith('leather_') else 'layer0'
                if layer=='layer1':
                    assert sprite['textures']['layer0']==NS+':item/clear'
                    assert Image.open(BytesIO(z.read('assets/'+NS+'/textures/item/clear.png'))).getbbox() is None
                assert sprite['textures'][layer]==NS+':item/equip/'+(id+'_'+state if state.startswith('pull') else str(cmd))
                assert root+str(cmd)+'.png' in files
                elements=mesh['elements']
                texture=z.read('assets/'+mesh['textures']['0'].replace(':','/textures/')+'.png')
                # Verify the packed model against every opaque texel of the 32px inventory.
                key=id+'_'+state if state.startswith('pull') else str(cmd)
                icon=Image.open(BytesIO(z.read(root+key+'.png')))
                tex=Image.open(BytesIO(texture))
                cells=set()
                projection={}
                for cube in elements:
                    bounds=[range(round(2*a+offset),round(2*b+offset)) for a,b,offset in zip(cube['from'],cube['to'],(0,0,.5))]
                    u,v,_,_=cube['faces']['south']['uv']
                    color=tex.getpixel((int(2*u),int(2*v)))[:3]
                    for x in bounds[0]:
                        for y in bounds[1]:
                            for z0 in bounds[2]:
                                p=(x,31-y,z0)
                                assert p not in cells,(id,'overlap',p)
                                cells.add(p)
                                if z0>projection.get(p[:2],(-100,None))[0]:projection[p[:2]]=z0,color
                image=icon.convert('RGBA')
                for x in range(32):
                    for y in range(32):
                        c=image.getpixel((x,y))
                        if (x,y) in projection:assert c[:3]==projection[x,y][1],(id,x,y)
                        elif c[3]:assert icon.getpixel((x,y))==0 and any((x+i,y+j) in projection for i,j in [(1,0),(-1,0),(0,1),(0,-1)])
                assert count_parts(elements)==(2 if d['kind'] in ('gauntlets','boots') else 1),(id,state)
                for e in elements:
                    assert all(-16<=x<y<=32 for x,y in zip(e['from'],e['to']))
                    assert set(e['faces'])==set(FACES)
                    assert all(f['texture']=='#0' and all(0<=v<=16 for v in f['uv']) for f in e['faces'].values())
                if state=='idle':
                    source=json.loads(bb.read(d['family']+'/'+d['stage']+'-'+d['species']+('-'+d['kind'] if d.get('extra') else '')+'.bbmodel'))
                    assert b64decode(source['textures'][0]['source'].split(',')[1])==texture
                    ids=[key for group in source['outliner'] for key in group['children']]
                    assert len(ids)==len(set(ids))==len(elements)
                    assert set(ids)=={e['uuid'] for e in source['elements']}
                    for source_box,model in zip(source['elements'],elements,strict=True):
                        assert all(source_box[key]==model[key] for key in ('from','to'))
                count+=1
        assert count==16
        print(f'PASS: {count} connected states, {len(sprites)} synced trim patterns, 12 editor files matched')


if __name__=='__main__':
    check()
