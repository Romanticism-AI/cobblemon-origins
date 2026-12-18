"""Hand-shaped native 32px ORIGINS signature sprites. No 3D or carrier changes."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
from PIL import Image,ImageDraw

PIN={
 'stone': '917875bca6ee2f5796319084dae299b9a9332dcecabb63cf966b5701bfa6d8b8',
 'archive':'0752024a9c4a78a49c44bc4870d6ec15af1d99116354e690b296332bc841f891',
 'registry':'4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2',
 'equipment':'ceefe4e6e8f7e45b25348a039f3615eabc8606738c5f28d4376236588f53492a',
 'pebble_source':'c0c351a56c802574b6a1b6437c08dc075b63761a5765691c5b452b3ec2188774',
 'wind_source':'bd3a2f39ec2fe3069aae5396ed29d6379e59d81d50970765da5f395d0345b939'}
STONE='assets/origins_rpg/textures/signature/stonefist_gauntlets_rpg_icon.png'
PEBBLE='assets/origins_geodude/textures/item/pebble_guard_icon.png'
WIND='assets/origins_frostpine/textures/item/windfeather_bow'
STAGES=('idle','pull0','pull1','pull2')
def digest(b):return sha256(b).hexdigest()
def pin(p,k):
    raw=p.read_bytes()
    if digest(raw)!=PIN[k]:raise ValueError('Exact comparison reference mismatch: '+k)
    return raw
def image():
    i=Image.new('RGBA',(32,32));d=ImageDraw.Draw(i)
    return i,d.polygon,d.line,d.point
def png(i):
    b=BytesIO();i.save(b,'PNG');return b.getvalue()

def stonefist():
    i,p,l,d=image()
    # One powerful silhouette: three tall staggered knuckles and one thumb
    # block. There is a 2-3 px notch between each ridge and a clear small cuff.
    p([(3,17),(3,12),(5,12),(5,8),(7,6),(10,6),(12,8),(12,5),(15,3),(19,3),
       (21,5),(21,7),(23,5),(27,5),(29,8),(29,14),(27,17),(27,20),(24,23),(24,27),
       (22,29),(13,29),(11,27),(11,23),(8,22),(5,22),(3,20)],'#2e2826')
    # Warm wrapped cuff laid below the rock rather than striped across it.
    p([(12,19),(22,19),(24,22),(23,24),(23,27),(21,28),(14,28),(12,26)],'#6a4b35')
    p([(13,24),(17,24),(20,23),(23,23),(22,25),(18,26),(13,26)],'#ab7952')
    l([(13,27),(18,27),(21,26)],'#866041')
    d((22,24),'#d3a46e')
    # Dark rock bed around recessed highlights. Largest bright masses are
    # on the forward face, with no individual dusty pixels on the silhouette.
    p([(5,13),(8,11),(12,11),(15,9),(19,9),(22,10),(26,9),(28,11),(28,14),
       (26,17),(26,19),(23,22),(18,23),(14,22),(11,22),(10,20),(6,21),(4,19)],'#554b43')
    p([(6,9),(8,7),(10,7),(12,10),(12,13),(10,15),(7,14),(6,13)],'#a6937b')
    p([(7,9),(8,8),(10,8),(11,10),(10,11),(7,11)],'#d6c3a0')
    p([(13,6),(15,4),(18,4),(20,6),(20,12),(17,14),(13,13)],'#b7a385')
    p([(14,6),(16,5),(18,5),(19,7),(18,8),(14,8)],'#eddbb5')
    p([(22,8),(24,6),(26,6),(28,9),(28,12),(25,14),(22,13)],'#9b8a72')
    p([(23,8),(25,7),(26,7),(27,9),(26,10),(23,10)],'#d7c4a0')
    # Broken diagonal mineral strata, with clean shadow between knuckles.
    p([(5,16),(7,14),(10,15),(11,17),(10,20),(7,20),(5,19)],'#95856c')
    l([(5,16),(7,15),(9,16)],'#c3af8b',2)
    p([(11,18),(13,16),(17,16),(19,14),(23,14),(25,16),(24,18),(21,20),(16,21),
       (13,20),(11,20)],'#81705b')
    l([(12,18),(15,18),(18,17),(20,16),(23,16)],'#c4b092',2)
    l([(16,21),(19,21),(22,20)],'#39312b')
    return png(i)

def pebble():
    i,p,l,d=image()
    # Real quarry shield, not an oval boulder: the long angled face tapers
    # into a stepped off-center base. A rear wrist loop shows in side view.
    p([(24,11),(27,10),(29,11),(30,13),(30,18),(28,20),(25,20),(24,18)],'#302822')
    p([(26,12),(28,12),(29,14),(29,17),(27,19),(26,18),(27,16),(27,14),(25,14)],'#8d684a')
    p([(4,10),(6,6),(9,5),(13,4),(20,4),(23,6),(26,7),(26,9),(28,10),
       (28,16),(25,20),(24,23),(21,25),(20,27),(17,30),(14,29),(13,27),
       (11,27),(9,24),(7,23),(6,21),(4,20),(3,17),(3,12)],'#2b2828')
    p([(5,11),(7,7),(10,6),(13,5),(20,5),(22,7),(25,8),(25,11),(27,12),
       (26,16),(24,19),(23,22),(20,24),(19,26),(17,28),(14,28),(14,26),
       (12,26),(10,23),(8,22),(7,20),(5,19),(4,17),(4,13)],'#6d6256')
    p([(5,11),(8,8),(11,8),(13,6),(18,6),(21,8),(20,11),(17,12),(11,12),
       (9,13),(6,15),(5,15)],'#a2927c')
    p([(5,16),(10,13),(16,12),(20,11),(24,10),(25,13),(24,16),(21,18),
       (20,21),(17,22),(16,25),(14,25),(12,24),(11,22),(9,22),(7,19),(5,18)],'#827364')
    p([(4,16),(9,15),(12,14),(15,14),(17,12),(21,12),(23,10),(25,10),
       (24,13),(21,15),(17,15),(14,17),(9,17),(6,19),(5,18)],'#d5c19b')
    l([(6,16),(11,15),(15,15),(18,13),(22,13)],'#ecdbb9')
    p([(6,20),(9,19),(11,21),(15,21),(19,20),(18,23),(16,25),(14,26),(12,24),(10,23),(8,22)],'#574b43')
    p([(23,19),(26,16),(25,19),(24,23),(21,25),(20,27),(17,29),
       (16,27),(19,24),(20,21)],'#4b423a')
    l([(11,22),(13,23),(15,23)],'#b19c7b')
    l([(6,12),(8,9),(11,9),(13,7),(16,7)],'#c2ac88')
    l([(23,22),(24,20)],'#806c55')
    return png(i)

def windfeather(stage='idle'):
    i,p,l,d=image()
    k=STAGES.index(stage)
    # Thick asymmetric recurved limbs with one pale fletched accent at each
    # end. Deliberate aperture remains readable at half scale.
    p([(25,2),(27,2),(27,6),(23,8),(19,9),(16,12),(15,16),(16,20),
       (19,24),(23,25),(26,25),(29,28),(28,30),(24,30),(21,28),(17,27),
       (13,24),(10,20),(9,16),(10,12),(12,8),(16,5),(20,5),(23,4)],'#26312e')
    p([(25,3),(26,3),(26,5),(22,7),(18,8),(15,11),(14,15),(14,19),
       (17,23),(20,25),(24,26),(27,27),(28,29),(25,29),(22,27),(18,26),
       (14,23),(11,19),(10,16),(11,12),(13,8),(16,6),(20,6),(23,5)],'#65705b')
    p([(11,13),(13,10),(16,7),(19,6),(22,6),(20,8),(17,9),(15,11),(13,14),
       (13,18),(16,22),(20,25),(23,26),(26,27),(25,28),(22,27),(19,26),
       (15,24),(12,21),(11,18)],'#939a7e')
    # Pale feather shapes are large fused clusters, not single sparkling dots.
    p([(20,5),(23,4),(25,2),(26,2),(26,4),(24,6),(21,7),(18,8),
       (17,7),(19,7)],'#d8cfac')
    l([(20,6),(23,5),(25,3)],'#efe2bd')
    p([(22,25),(25,25),(28,27),(29,28),(28,29),(26,29),(23,27),(20,27),
       (19,26)],'#c4bb98')
    l([(23,26),(26,27),(27,28)],'#e1d2ad')
    p([(10,13),(13,13),(14,15),(14,18),(13,20),(11,20),(10,18),(10,17)],
      '#523a30')
    l([(10,14),(13,14)],'#ac8963')
    l([(11,19),(13,19)],'#9e7957')
    # Charcoal sheath means the chord survives bright cards too.
    tips=(24,5),(26,27)
    draw=(25,16) if not k else ((26,28,29)[k-1],16)
    l([tips[0],draw,tips[1]],'#373930',2)
    l([tips[0],draw,tips[1]],'#c9bc9a',2)
    if k:
        l([(13,16),draw],'#a9906f',2)
        p([(12,16),(16,14),(16,17)],'#d2c29e')
        d((draw[0],draw[1]),'#f1dfb0')
    return png(i)

def reference(world,stone,archive,registry,equipment):
    doctor=json.loads(pin(archive,'archive'))
    catalog=json.loads(pin(registry,'registry'))
    tsv=pin(equipment,'equipment').decode()
    if not any('geodude_shield\tgeodude\tGeodude\t' in row and '\tPebble Guard\t' in row for row in tsv.splitlines()):
        raise ValueError('Pebble Guard has no exact source identity')
    if not any(q['id']=='F001' and q['species']=='Geodude' and q['class']=='Guardian' and q['approval']=='user_approved' for q in catalog['registry']):
        raise ValueError('Geodude approved role missing')
    if not any(q['species']=='Pidgey' and q['class']=='Hunter' and q['approval']=='user_approved' for q in catalog['registry']):
        raise ValueError('Pidgey approved role missing')
    if doctor[0]['lines'][83:85]!=['Stonefist Gauntlets /','arma 2 manos'] or 'Windfeather Bow / arma' not in doctor[0]['lines']:
        raise ValueError('Confirmed historical English name missing')
    pin(world/'art/pebble_guard.py','pebble_source')
    pin(world/'articuno/build_frostpine_art.py','wind_source')
    pin(stone,'stone')
    with ZipFile(stone) as r: baseline=r.read(STONE);proof=json.loads(r.read('Art-Candidate-Proof.json'))
    if proof.get('historicalCMD')!=423200 or proof.get('existingVisualAlias')!='origins_rpg:signature/stonefist_gauntlets':
        raise ValueError('Exact Stonefist visual baseline missing')
    for p in (world/'articuno',world/'art'):sys.path.insert(0,str(p))
    import build_frostpine_art as bow
    if bow.ITEMS.get('windfeather_bow')!=('Windfeather Bow','bow',423202):
        raise ValueError('Windfeather route ownership changed')
    return {'stonefist':baseline,**{'windfeather_'+q:bow.sprite('windfeather_bow',q) for q in STAGES}}

def assets():
    return {STONE:stonefist(),PEBBLE:pebble(),
        **{WIND+('' if st=='idle' else '_'+st)+'.png':windfeather(st) for st in STAGES}}

def export(world,stone,archive,registry,equipment,out):
    prior=reference(world,stone,archive,registry,equipment)
    writes=assets()
    info={'schema':'origins/signature-native-sprite-redraw/1','spriteSize':32,'blind16Sampling':'nearest-neighbor',
          'stonefist':{'model':'origins_rpg:signature/stonefist_gauntlets','historicalCMD':423200,'old':'native 32px art candidate'},
          'pebbleGuard':{'model':'origins_geodude:item/pebble_guard','cmd':None,'old':'No prior flat native inventory sprite; 64px atlas is not an icon.'},
          'windfeather':{'model':'origins_frostpine:item/windfeather_bow','cmd':423202,'states':STAGES},
          'identityFiles':PIN,'priorSprites':{k:digest(v) for k,v in prior.items()},
          'spriteBytes':{k:digest(v) for k,v in writes.items()},
          'existingModelGeometryChanged':False,'vanillaOverrideChanged':False,'automaticMount':False,
          'minecraftClientVerified':False}
    with ZipFile(out,'x') as z:
        for path,b in sorted((writes|{'Sprite-Review-Proof.json':(json.dumps(info,indent=2,sort_keys=True)+'\n').encode()}).items()):
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),b,compress_type=ZIP_DEFLATED,compresslevel=9)
    return info
if __name__=='__main__':
    c=ArgumentParser(description=__doc__)
    for name in ('world','stone','archive','registry','equipment','out'):c.add_argument('--'+name,type=Path,required=True)
    a=c.parse_args()
    print(json.dumps(export(a.world,a.stone,a.archive,a.registry,a.equipment,a.out),indent=2))
