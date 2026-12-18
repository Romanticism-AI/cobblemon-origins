"""Four approved support-family signature icons, purpose-built at native 32px."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import importlib,json,sys
from PIL import Image,ImageDraw

ITEMS=(
 ('F002','Igglybuff','Priest','Lullaby Microphone','lullaby_microphone',
  'assets/origins_lullaby/textures/item/lullaby_microphone_icon.png','origins_lullaby:item/lullaby_microphone','icon'),
 ('F010','Chingling','Priest','Harmony Ribbon','harmony_ribbon',
  'assets/origins_harmony_ribbon/textures/item/harmony_ribbon_icon.png','origins_harmony_ribbon:item/harmony_ribbon','icon'),
 ('F012','Frillish','Guardian','Wraithsilk Mantle','wraithsilk_mantle',
  'wraithsilk_mantle_sprite_32.png','origins_frillish:item/wraithsilk_mantle','sprite'),
 ('F013','Hoothoot','Hunter','Nightglass Visor','nightglass_visor',
  'nightglass_visor_sprite_32.png','origins_hoothoot:item/nightglass_visor','sprite'),
)
PINS={'archive':'0752024a9c4a78a49c44bc4870d6ec15af1d99116354e690b296332bc841f891',
      'registry':'4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2',
 'lullaby_microphone':'f40869685b9e8534fabb3593800e345a4d9a1f2a8d471faf8a7dd21ba43915b2',
 'harmony_ribbon':'3bcabb7fb7691acc0405df57e5ba125141e4d780efe29806f260bf71a28664a9',
 'wraithsilk_mantle':'b0fb6a2cce23d4b4c2b4b44d5f0bd7dce1cec2494f388006f69deb40b5ba525b',
 'nightglass_visor':'b96d83cd805e8bc10f59691a32c2f47f694c41dd653f6f3b83a95a1de66d8977'}
def digest(b):return sha256(b).hexdigest()
def pin(p,k):
    raw=p.read_bytes()
    if digest(raw)!=PINS[k]:raise ValueError('Exact approved reference changed: '+k)
    return raw
def canvas():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    return im,d.polygon,d.line,d.rectangle
def png(i):
    b=BytesIO();i.save(b,'PNG');return b.getvalue()

def lullaby():
    i,p,l,r=canvas()
    # Capsule and grille above an unmistakably thin hand grip. The open
    # lower yoke cuts through to alpha; it is not a solid second handle.
    p([(4,27),(5,24),(9,21),(12,17),(11,15),(12,12),(14,10),(14,7),(17,4),
       (22,2),(26,3),(29,6),(29,10),(27,14),(25,16),(24,19),(21,21),(17,21),
       (14,20),(12,24),(8,28),(6,30)],'#352831')
    p([(5,27),(6,25),(12,20),(14,18),(17,19),(15,22),(9,28),(7,29)],'#57404c')
    p([(6,26),(11,22),(14,20),(15,21),(13,24),(9,27),(7,28)],'#826172')
    l([(8,24),(9,25)],'#b88a9a')
    l([(11,21),(12,23)],'#a1768d')
    p([(13,13),(15,11),(15,15),(17,17),(17,19),(15,18),(12,16)],'#ad6d83')
    p([(15,18),(17,19),(19,19),(22,17),(24,15),(25,16),(24,19),(21,20),(17,20)],'#c18494')
    p([(14,15),(16,15),(19,17),(21,17),(18,19),(16,18)],(0,0,0,0))
    p([(15,9),(16,6),(19,4),(23,3),(26,4),(28,6),(28,9),(25,13),
       (24,15),(21,16),(18,15),(16,13),(15,12)],'#caba9f')
    p([(16,8),(18,6),(21,5),(24,5),(26,6),(26,9),(24,12),(22,13),
       (19,13),(17,12),(16,10)],'#766569')
    p([(17,7),(21,5),(25,5),(26,6),(25,7),(23,7),(20,8),(18,9),(17,9)],'#e6d3ae')
    l([(18,10),(20,9),(24,8)],'#a68d83',1)
    l([(19,12),(22,11),(24,10)],'#b8a08d',1)
    p([(17,13),(19,14),(23,14),(25,13),(24,15),(21,16),(18,15)],'#ac8668')
    l([(19,15),(21,15),(24,14)],'#f0d7ac')
    return png(i)

def harmony():
    i,p,l,r=canvas()
    # Broad resonance loop, with a genuine eight-pixel empty center at 32.
    # The dusty salmon knot does not have a gem; long split satin tails
    # and outline make it a ribbon instead of a third necklace pendant.
    p([(12,3),(16,2),(21,3),(24,6),(24,10),(22,13),(20,14),(22,16),(24,21),
       (27,25),(29,28),(27,29),(23,27),(20,28),(18,26),(16,21),(13,24),(9,27),
       (5,29),(3,28),(6,24),(8,21),(8,17),(10,15),(11,14),(8,12),(7,10),(7,7),(9,4)],'#392a2b')
    p([(11,4),(16,3),(21,4),(23,6),(23,10),(21,12),(17,13),(12,13),
       (9,11),(8,9),(9,6)],'#aa8154')
    p([(12,6),(16,5),(20,6),(21,7),(21,9),(19,11),(15,11),(12,10),(11,9),(11,7)],(0,0,0,0))
    l([(9,7),(11,5),(15,4),(19,4),(21,5)],'#f0d4a0',1)
    l([(11,11),(14,12),(17,12),(20,11)],'#d5ad70')
    p([(11,16),(8,14),(6,14),(5,13),(3,14),(3,17),(5,20),(9,21),
       (13,19),(15,18)],'#4d3341')
    p([(19,16),(23,14),(26,15),(28,14),(29,15),(28,18),(25,20),(22,21),(19,19)],'#4d3341')
    p([(4,15),(7,15),(11,17),(12,18),(9,20),(6,19),(4,17)],'#a46575')
    p([(21,17),(24,16),(27,16),(28,15),(27,18),(24,19),(22,20),(20,18)],'#9d5f70')
    l([(5,16),(7,16),(9,17)],'#d09694')
    l([(23,17),(25,17),(27,16)],'#c28589')
    p([(11,14),(16,12),(21,14),(23,18),(23,20),(26,24),(27,27),(23,25),
       (21,26),(18,24),(16,20),(13,22),(10,24),(7,27),(5,28),(8,23),(9,20),(9,17)],'#a8646f')
    p([(16,17),(19,16),(21,17),(21,20),(23,23),(25,25),(21,24),(20,25),
       (18,23),(18,21)],'#d4999b')
    p([(10,20),(13,17),(16,17),(16,19),(13,21),(10,23),(7,25),(9,22)],'#d99188')
    p([(12,14),(15,13),(18,13),(21,15),(20,17),(17,18),(14,18),(12,16)],'#dfaa95')
    l([(13,14),(16,14),(19,15)],'#f4c5a6')
    l([(20,21),(22,22),(24,24)],'#7a465a')
    l([(10,21),(12,20),(14,19)],'#854e59')
    return png(i)

def wraithsilk():
    i,p,l,r=canvas()
    # Open neck and shoulder slope, followed by three physically separate
    # uneven drape ends; two muted pearls are broad pin highlights not glitter.
    p([(2,12),(4,8),(8,6),(9,4),(13,3),(16,5),(18,3),(22,4),(25,7),(28,9),
       (29,13),(29,18),(28,23),(26,24),(26,29),(23,29),(21,26),(19,27),(16,29),
       (14,28),(13,24),(10,27),(7,26),(6,23),(4,25),(3,23),(3,18),(2,16)],'#2d263c')
    p([(4,12),(5,9),(9,7),(10,5),(13,4),(16,6),(18,4),(22,5),(24,8),(27,10),
       (28,13),(28,19),(27,22),(25,24),(25,28),(23,28),(22,26),(22,23),
       (19,26),(16,28),(15,27),(14,23),(13,22),(11,25),(9,26),(7,24),
       (7,22),(5,23),(4,21),(4,17),(3,15)],'#625172')
    p([(8,8),(11,5),(13,5),(16,7),(18,5),(21,6),(24,8),(23,10),(21,9),
       (18,9),(16,10),(13,9),(11,9),(9,11)],'#b49ab8')
    p([(12,6),(13,5),(16,7),(18,5),(20,6),(20,8),(18,9),(16,9),(13,8),(12,8)],(0,0,0,0))
    p([(5,12),(9,9),(12,10),(13,13),(11,17),(10,21),(9,24),(8,24),(7,20),
       (5,22),(5,18),(4,16)],'#92799e')
    p([(12,13),(14,10),(16,11),(18,14),(17,18),(17,23),(16,26),(15,25),(14,21),
       (13,19),(12,19),(11,21)],'#6b587d')
    p([(18,11),(20,9),(23,9),(25,10),(27,13),(27,17),(26,20),(24,23),(24,27),
       (22,25),(22,21),(21,21),(20,24),(18,25),(19,21),(20,17)],'#607182')
    p([(20,12),(21,11),(24,11),(26,13),(26,15),(25,17),(24,16),(24,14),(22,14)],'#91a6a6')
    l([(5,13),(8,11),(10,11),(11,13)],'#b69db8',2)
    l([(11,8),(12,9),(14,9)],'#dec9bb',2)
    l([(18,9),(20,8),(21,9)],'#d8c8bb',2)
    l([(8,20),(8,22),(9,23)],'#a58caf')
    # Explicit silhouette cuts survive two-to-one sampling at the hem.
    p([(12,24),(13,24),(14,29),(12,30),(11,30)],(0,0,0,0))
    p([(20,24),(21,25),(22,30),(20,30),(19,29)],(0,0,0,0))
    p([(8,23),(10,22),(11,23),(10,27),(8,28),(7,27),(7,25)],'#524563')
    l([(8,25),(9,24),(9,26)],'#ad91b2')
    return png(i)

def nightglass():
    i,p,l,r=canvas()
    # Two different lens sizes and a stepped brass bridge; dark brow and
    # short outer hinge project at 16 px. Bottom cut is real alpha.
    p([(2,12),(3,10),(6,9),(9,8),(13,8),(16,9),(19,8),(24,8),(28,10),
       (30,12),(30,17),(28,19),(28,22),(25,24),(20,24),(18,22),(16,20),
       (14,22),(12,24),(7,24),(5,22),(4,20),(2,18)],'#272630')
    p([(3,12),(6,10),(10,9),(13,9),(16,11),(19,9),(23,9),(27,11),(29,13),
       (28,17),(27,17),(27,21),(25,23),(20,23),(18,21),(16,18),(14,21),
       (12,23),(8,23),(5,21),(5,18),(3,17)],'#4a4650')
    p([(5,14),(7,12),(11,11),(14,13),(14,19),(12,21),(8,21),(6,19)],'#914c57')
    p([(18,13),(20,11),(24,11),(27,13),(27,18),(25,21),(21,21),(19,19)],'#7b4352')
    p([(6,14),(8,13),(12,13),(13,15),(12,17),(7,17)],'#c17f85')
    p([(19,14),(21,13),(24,13),(26,14),(25,16),(21,17),(20,17)],'#b8717c')
    l([(7,15),(9,14),(11,14)],'#e5adb0')
    l([(21,14),(23,14),(24,15)],'#dca2a7')
    l([(8,20),(11,20),(12,19)],'#643545')
    l([(21,20),(24,20),(25,19)],'#5c3547')
    p([(14,13),(16,12),(18,13),(18,16),(16,17),(14,16)],'#b08e68')
    l([(15,13),(17,13)],'#e5c593')
    l([(5,12),(9,10),(12,10),(14,11)],'#a09a9c')
    l([(19,10),(22,10),(25,11)],'#9b909e')
    l([(2,14),(4,13),(4,15)],'#a88263')
    l([(27,12),(29,13),(29,16)],'#9c765c')
    return png(i)

def baselines(world,archive,registry):
    old=json.loads(pin(archive,'archive'))
    board=json.loads(pin(registry,'registry'))
    text='\n'.join(s for rev in old for s in rev['lines'])
    out={}
    for fid,species,role,name,mod,path,mdl,attr in ITEMS:
        if not any(r['id']==fid and r['species']==species and r['class']==role and r['approval']=='user_approved'
                   for r in board['registry']) or name not in text:
            raise ValueError('Unapproved identity: '+name)
        loc=world/'art'/(mod+'.py')
        verified=pin(loc,mod)
        # Execute the four established local art renderers only after exact
        # cryptographic verification; do not load a same-name arbitrary module.
        spec=importlib.util.spec_from_file_location('_reviewed_'+mod,loc)
        module=importlib.util.module_from_spec(spec)
        exec(compile(verified,str(loc),'exec'),module.__dict__)
        if mdl!=module.NS+':item/'+getattr(module,'ID',getattr(module,'KEY','')):
            raise ValueError('Established model alias mismatch')
        out[mod]=getattr(module,attr)()
    return out
def art():
    return {row[5]:f() for row,f in zip(ITEMS,(lullaby,harmony,wraithsilk,nightglass),strict=True)}
def export(world,archive,registry,out):
    old=baselines(world,archive,registry)
    new=art()
    proof={'schema':'origins/support-signature-sprites/1','artSize':32,'approvedSourcePins':PINS,
        'scope':'native flat icons only, original model alias and every gameplay/pack path outside these icons unchanged',
        'mountable':False,'clientVerified':False,'items':[
            {'family':fid,'species':species,'class':role,'name':name,'heldModel':mdl,
             'icon':path,'retiredFlatPngSha256':digest(old[mod]),'newFlatPngSha256':digest(new[path])}
             for fid,species,role,name,mod,path,mdl,_ in ITEMS]}
    with ZipFile(out,'x') as z:
        for k,v in sorted((new|{'Sprite-Proof.json':(json.dumps(proof,indent=2)+'\n').encode()}).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for x in ('world','archive','registry','out'):p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args();print(json.dumps(export(a.world,a.archive,a.registry,a.out),indent=2))
