"""Standalone private historical pixel study. Writes loose source PNGs, not a pack."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import argparse,hashlib,io,json,zipfile

HIST='9bf1e015b1e38c13dac3c2cd860cfc0834e06018b9c8a6b4dd40ddd447623477'
CENS='088bab4176fa17a7ab82081bb1a7af83b55682471048aa819401fdb6de332c3e'
BASE='assets/origins_rpg/textures/item/equip/'
REDRAW={421802:'float',421804:'vigil',421805:'needle',421809:'dune',421811:'ember'}
COLORS={
 'float': '232c36 314658 3d6674 5d8990 9bb2a0 8b4a37 c56e45 e29654 f9b97a',
 'vigil': '26223a 39354d 575366 7f7c8d 846247 a28763 53386f 775599 a779d4 eac8ef',
 'needle':'262b36 3f4856 62717a 9da4a0 6e443a 9e644d d0986b 793a46 c45c56 355974 5d8eab',
 'dune':'362925 564035 79553e a7754a cc9858 e4b477 f5d39a 765841 b19367',
 'ember':'302437 4b3946 695045 987356 ca9b6e 782f3c af493f d67b4e f2ac66 eed4a1',
}

def art(key):
    bg=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(bg)
    pal=['#'+v for v in COLORS[key].split()]
    def p(index,*xy): d.polygon(list(zip(xy[::2],xy[1::2])),fill=pal[index])
    def l(index,*xy,w=1): d.line(list(zip(xy[::2],xy[1::2])),fill=pal[index],width=w)
    if key=='float':
        # Staggered boots: one high heel and one wide low toe; visible gap.
        p(0,4,4,15,3,19,5,19,10,16,15,16,19,19,20,19,24,15,26,3,26,2,23,2,18,5,15,5,10,3,9)
        p(1,5,7,16,8,14,15,14,21,17,22,17,24,4,24,4,20,8,16,7,8)
        p(2,9,9,14,8,12,16,10,19,6,20,7,18,9,16)
        p(3,8,11,12,12,11,15,8,16)
        p(4,7,19,11,18,11,20,6,21)
        p(5,4,5,14,4,17,6,16,10,6,10,4,8)
        p(6,5,5,14,5,15,6,14,8,6,9,5,7)
        l(8,6,6,12,5)
        p(0,20,10,27,10,29,12,28,18,24,22,24,23,29,23,30,26,30,28,27,30,17,30,15,28,16,24,19,20,20,17,18,15,18,12)
        p(1,20,14,27,15,26,19,22,23,22,25,27,24,28,26,28,28,17,28,17,26,22,19,22,16)
        p(2,22,17,26,17,24,20,21,24,18,25,19,23)
        l(3,23,18,21,22,18,24,w=2)
        l(4,21,24,24,25,26,25)
        p(5,20,11,27,11,28,12,27,16,21,16,19,14)
        p(7,20,12,26,11,26,13,24,14,20,14)
        l(8,21,12,24,12)
    elif key=='vigil':
        # Long dark shaft coupled to a single angular, open-iron pocket.
        p(0,3,28,3,24,11,15,11,12,9,10,11,7,15,5,20,5,23,2,26,3,28,5,28,9,30,12,29,19,25,23,19,23,16,21,9,29,6,30)
        p(1,4,26,15,14,17,14,19,18,7,28,5,28)
        l(2,6,25,13,17,w=2)
        l(4,6,23,9,26,w=2);l(5,7,23,9,25)
        l(4,10,19,12,21,w=2);l(5,11,18,13,20)
        p(2,11,9,16,6,20,6,23,3,25,3,27,5,27,9,29,12,28,18,24,21,20,21,17,19,17,15,15,13,17,11,24,11,25,8,25,5,23,5,21,8,16,8,13,11)
        d.polygon([(19,13),(26,12),(27,14),(26,18),(24,19),(20,19),(19,17)],fill=(0,0,0,0))
        p(6,20,17,21,14,23,13,24,9,26,13,26,16,24,19,21,19)
        p(7,21,17,23,14,24,12,25,15,24,17,24,18,21,18)
        p(9,22,17,24,14,24,17,23,18)
        l(3,12,9,16,7,20,7);l(3,20,11,24,10,25,8);l(3,20,20,24,20,27,18)
    elif key=='needle':
        # No eyeglass/coin silhouette: compact hexagonal survey cradle and free points.
        p(0,3,22,3,13,10,6,15,5,15,3,19,2,23,4,24,7,28,10,30,15,28,23,22,27,16,28,14,30,10,29,9,26,6,25)
        p(4,4,14,11,7,22,7,27,11,28,15,27,22,21,25,11,25,6,23,4,21)
        p(5,4,14,11,8,21,8,24,10,24,13,20,22,11,23,6,21,5,18)
        l(6,6,14,11,10,22,9,w=2);l(6,7,22,12,24,22,23)
        d.polygon([(8,15),(12,11),(20,10),(24,12),(25,16),(23,20),(19,22),(11,22),(8,19)],fill=(0,0,0,0))
        p(1,9,28,11,22,13,17,18,11,21,5,22,3,24,2,25,4,24,10,21,15,17,21,14,27,12,30)
        p(9,10,27,12,21,16,16,18,18,14,25,12,29)
        p(10,11,26,13,21,16,17,16,19,12,27)
        p(7,18,14,21,8,23,3,24,4,23,11,20,16)
        p(8,19,13,23,5,22,10,21,14)
        p(4,15,15,18,13,21,15,20,18,18,20,15,18)
        p(6,16,15,18,14,19,16,17,18,16,17)
    elif key=='dune':
        # Distinct plated shoulder, open collar, stepped overlapping salt-leather scales.
        p(0,2,9,6,4,10,4,13,7,18,7,22,3,26,4,29,7,30,14,28,17,24,18,25,25,24,28,20,30,9,29,6,27,8,20,7,17,3,15)
        p(1,4,9,8,5,10,5,14,10,18,10,23,5,26,5,29,9,28,14,23,16,22,20,23,26,21,28,10,27,8,26,10,20,9,15,5,14)
        d.polygon([(11,5),(14,8),(18,8),(20,5),(21,7),(18,11),(14,11),(12,9)],fill=(0,0,0,0))
        p(4,4,10,7,6,10,6,13,10,11,14,8,15,5,13)
        p(5,4,10,7,7,9,7,10,9,6,11)
        p(3,13,11,17,12,21,10,23,12,25,8,27,8,28,12,25,15,22,16,19,15,16,17,12,16,10,15)
        p(5,21,8,24,5,26,6,27,8,23,11)
        p(4,11,16,16,18,19,16,23,17,22,20,18,22,15,20,12,22,9,21)
        p(3,11,22,14,23,18,22,22,21,22,24,18,26,14,25,10,26)
        p(2,8,16,11,15,15,19,20,17,25,15,24,19,19,22,15,21,11,20,8,21)
        p(4,9,16,12,17,15,20,12,20,9,19)
        p(4,16,19,22,17,24,16,22,20,19,21)
        l(5,10,17,13,18);l(6,17,19,21,18);l(5,12,23,15,24)
        l(7,9,27,16,28,21,27,w=2);p(8,16,26,19,26,19,28,16,28)
    else:
        # A dark fork cradles the visible paired twists, not a bright perfect coin.
        l(0,5,3,6,9,11,13,15,15,22,11,25,6,26,3,w=4)
        l(2,5,3,6,9,11,13,15,15,22,11,25,6,26,3,w=2)
        l(3,5,4,7,8,10,11,w=2);l(3,23,10,26,5)
        l(4,6,7,7,8);l(4,9,11,10,11);l(4,24,8,25,7)
        p(0,13,11,16,10,19,12,20,17,24,17,26,21,24,26,21,28,16,30,11,29,7,26,7,22,10,18,12,17)
        p(1,13,13,15,12,18,13,18,19,21,19,21,21,17,23,13,20)
        p(4,15,12,17,12,17,15,15,16,14,14)
        p(5,9,24,10,20,13,19,15,21,14,23,16,25,20,24,22,22,20,21,19,21,20,18,23,18,25,21,23,25,20,27,16,29,12,28)
        p(6,10,23,11,20,13,20,14,22,13,24,16,26,20,25,23,22,22,20,24,21,22,24,19,27,15,28,12,27)
        p(7,10,23,12,20,13,21,12,23,13,25,16,26,15,27,12,26,11,25)
        p(8,21,19,23,20,23,22,21,24,20,24,22,21,21,21)
        l(9,11,23,12,21)
    return bg

def render(archive,census,out):
    actual=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if (actual(archive),actual(census))!=(HIST,CENS): raise ValueError('wrong historical evidence')
    entries=[e for e in json.loads(census.read_text())['entries'] if e['semantic_id'].startswith('legacy/equipment/')]
    assert len(entries)==16
    out.mkdir()
    (out/'loose-textures').mkdir()
    full=Image.new('RGB',(800,305),'#222831')
    blind=Image.new('RGB',(800,124),'#222831')
    label=ImageDraw.Draw(full)
    mono=ImageFont.load_default()
    names=('WADING BOOTS','VIGIL LANTERN','VEIN NEEDLE','DUNE CUIRASS','EMBERGUARD')
    proof=[]
    def paste(board,p,x,y,is_small):
        if is_small: p=p.resize((16,16),Image.Resampling.NEAREST)
        p=p.resize((p.width*3,p.height*3),Image.Resampling.NEAREST)
        board.paste(p,(x,y),p)
    with zipfile.ZipFile(archive) as z:
        for i,(number,key) in enumerate(REDRAW.items()):
            original=z.read(BASE+str(number)+'.png')
            old=Image.open(io.BytesIO(original)).convert('RGBA')
            expected=next(e for e in entries if e['semantic_id'].endswith('/'+key))
            assert any(o['member']==BASE+str(number)+'.png' for oo in expected['pixels'].values() for o in oo)
            new=art(key)
            new.save(out/'loose-textures'/f'{number}.png')
            small=new.resize((16,16),Image.Resampling.NEAREST)
            box=new.getbbox()
            assert box and min(box[0],box[1],32-box[2],32-box[3])>=1
            assert set(new.getchannel('A').tobytes())=={0,255}
            assert 6<=len(set(zip(*[b.tobytes() for b in small.split()])))<=12
            assert new.tobytes() != old.tobytes()
            proof.append({'carry':expected['identity_candidates'][0], 'original_path':BASE+str(number)+'.png',
                          'original_png_sha256':hashlib.sha256(original).hexdigest(),
                          'candidate_png_sha256':actual(out/'loose-textures'/f'{number}.png'),
                          'candidate_bbox':box,'native_16_opaque':sum(a==255 for a in small.getchannel('A').tobytes())})
            left=i*160
            label.text((left+8,10),names[i],font=mono,fill='#dae2df')
            for y,img in [(37,old),(176,new)]:
                paste(full,img,left+7,y,False);paste(full,img,left+106,y+24,True)
            label.text((left+9,138),'ARCHIVE  32 / 16',font=mono,fill='#929ca9')
            label.text((left+9,279),'REDRAW   32 / 16',font=mono,fill='#929ca9')
            paste(blind,new,left+7,12,False);paste(blind,new,left+106,36,True)
            blind.paste(small,(left+125,94),small)
    related={
      'beacon':'Ampharos historical ring; F007 Rift Ring is Abra and not a match.',
      'breakwater':'Blastoise historical shield; Cistern Buckler and Pebble Guard are different identities. Idle/block have identical pixel digest, but the block state remains a separate dispatch state.',
      'briar':'Roselia historical staff; no exact current match (colored foliage is not an identity match).',
      'dune':'F083 Spinefold Cuirass is a later agent-reviewed direction for Sandshrew, same broad slot but distinct mechanism and naming; not accepted as an alias or implemented replacement.',
      'ember':'F086 Saffron Shutter is a different agent-reviewed Vulpix Relic; Topknot Pendant has different owner and shape.',
      'float':'F009 Floatguard Vest uses Buizel flotation in the Chest slot, not the old Feet item. F017 Breakwater Treads is Piplup, not Buizel.',
      'loom':'Galvantula historical bow; F004 Windfeather Bow is Pidgey. Four separately hashed legacy bow frames, no cross-owner reuse.',
      'molt':'F063 Renewal Axe is an agent-reviewed Axew proposal; same role/family but no exact accepted historical alias, issuance or pixel replacement proven.',
      'needle':'F047 Bipolar Fork is a proposed Magnemite Weapon, not the historical Relic. No alias.',
      'spur':'F022 Rimeclaw Wraps is a proposed Sneasel Relic, not the historical dagger.',
      'thermal':'Charizard historical cloak vs F012 Wraithsilk Mantle (Gastly), separate owner/role.',
      'vigil':'Chandelure historical staff vs F014 Litwick Wickglass Lantern Relic; family no proof of same owner, slot or state.'}
    ledger=[]
    for e in entries:
        key=e['semantic_id'].split('/')[-1]
        i=e['identity_candidates'][0]
        ledger.append({'state':e['variant'],'semantic_id':e['semantic_id'],'historical_owner':i,
           'historical_pixels':list(e['pixels']), 'apparent_successor_comparison':related[key],
           'exact_modern_semantic_supersession':None,
           'candidate':f'loose-textures/{i["cmd"]}.png' if i['cmd'] in REDRAW else None,
           'archive_decision': 'old_pixels_retired_for_private_review_only' if i['cmd'] in REDRAW else
             ('defer_together_with_idle_keep_dispatch' if key=='breakwater' and e['variant']=='block' else 'unchanged_pending_private_review')})
    assert len(ledger)==16
    (out/'Legacy-Equipment-Supersession.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
    full.save(out/'Archived-Equipment-Before-After.png')
    blind.save(out/'Archived-Equipment-Blind.png')
    (out/'Sprite-Witness.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('census',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(); render(a.archive,a.census,a.out)
