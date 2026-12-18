"""Four exact existing signature flat-art revisions; no model, pose, carrier or mount edits."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import importlib.util
import json
import sys
from PIL import Image,ImageDraw

PINS={
 'archive':'0752024a9c4a78a49c44bc4870d6ec15af1d99116354e690b296332bc841f891',
 'registry':'4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2',
 'boulder_mace':'f8624f8b1c58989ec4fe0a9e30927f41e5903206183c76ec7cf98c025dce1c1c',
 'build_rift_ring_art':'d1ff4b47ed7a4aab7888b910bfa903386eb572dd4aa9e654128f4cd31c0e8aa9',
 'canonical_rift_ring':'9ff9ced3d39a6351715d6f965f9acbddeef1090fbd02068da411a101515559b0',
 'rift_scepter':'436f54266758086ca2ec15b09a526e9877254a3c86b793f55c4526db4641b6fa',
 'topknot_pendant':'c5bae9ba5aeccc9cbff50bb3dbf51e2357a0d0fb9716c9013bb903314ad5e7bc',
}
ITEMS=(
 ('F001','Geodude','Guardian','Boulder Mace','art','boulder_mace',
  'boulder_mace_sprite_32.png','origins_geodude:item/boulder_mace'),
 ('F007','Abra','Mage','Rift Ring','regional','build_rift_ring_art',
  'assets/origins_rift_gear/textures/item/rift_ring_icon.png','origins_rift_gear:item/rift_ring'),
 ('F007','Abra','Mage','Rift Scepter','art','rift_scepter',
  'assets/origins_rift_scepter/textures/item/rift_scepter_icon.png','origins_rift_scepter:item/rift_scepter'),
 ('F002','Igglybuff','Priest','Topknot Pendant','art','topknot_pendant',
  'assets/origins_topknot/textures/item/topknot_pendant_icon.png','origins_topknot:item/topknot_pendant'),
)
def digest(b):return sha256(b).hexdigest()
def pin(p,k):
    raw=p.read_bytes()
    if digest(raw)!=PINS[k]:raise ValueError('Unreviewed source: '+k)
    return raw
def canvas():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    return im,d.polygon,d.line,d.rectangle
def png(i):
    b=BytesIO();i.save(b,'PNG');return b.getvalue()

def boulder():
    i,p,l,r=canvas()
    # Squat quarried head and short diagonal wrist grip: one dark rock mass,
    # not realistic long weapon art, not the Stonefist horizontal crest.
    p([(3,27),(4,24),(12,17),(11,15),(10,11),(11,8),(15,5),(17,3),(24,3),
       (26,5),(29,8),(30,12),(29,15),(27,18),(22,21),(19,21),(17,20),(9,29),
       (6,30),(4,29)],'#2e2929')
    p([(4,27),(6,24),(13,17),(16,18),(15,21),(9,28),(6,29)],'#714b36')
    p([(5,27),(7,25),(12,21),(13,20),(14,21),(10,25),(7,28)],'#9c7050')
    l([(6,26),(8,27)],'#c2946b');l([(9,23),(11,24)],'#b1815b')
    p([(12,17),(14,16),(17,17),(18,19),(16,21),(14,21),(12,20)],'#ab8155')
    l([(13,18),(15,17),(17,18)],'#d1ac7f')
    p([(12,10),(15,6),(18,4),(23,4),(26,6),(28,8),(29,12),(27,16),(24,18),
       (21,20),(18,19),(16,18),(13,16),(12,13)],'#555851')
    p([(12,10),(15,7),(18,5),(23,5),(25,6),(24,9),(21,11),(18,11),(16,13),(13,12)],'#818779')
    p([(19,12),(21,11),(25,9),(27,9),(28,11),(27,15),(24,17),(21,19),(19,18),(18,16)],'#666b5f')
    p([(24,5),(27,7),(28,10),(26,12),(24,12),(25,9),(23,8)],'#3e4542')
    p([(13,13),(17,13),(18,12),(20,12),(21,11),(23,11),(24,10),(27,10),
       (26,12),(24,13),(22,13),(20,15),(17,15),(15,16),(13,15)],'#b7aa86')
    l([(15,14),(18,14),(20,13),(22,12),(25,12)],'#ddcfac')
    l([(18,17),(20,18),(23,17),(25,16)],'#3e423d')
    l([(16,8),(19,6),(22,6)],'#aab09c')
    return png(i)

def ring():
    i,p,l,r=canvas()
    # A squat finger band and deliberately open sideways ellipse. Its large
    # crown is on the upper right, unlike the vertical hanging Topknot chain.
    p([(2,15),(5,11),(10,9),(16,8),(20,8),(22,5),(26,4),(29,6),(30,10),
       (29,14),(29,18),(27,22),(23,25),(18,27),(12,28),(7,26),(4,24),(2,20)],'#312732')
    p([(3,16),(6,13),(11,11),(17,9),(21,9),(25,10),(28,13),(28,17),(26,21),(23,24),
       (18,26),(12,27),(8,25),(5,23),(3,19)],'#936b4a')
    p([(6,17),(9,14),(14,13),(18,12),(22,13),(24,15),(25,18),(23,21),(19,23),
       (15,24),(11,24),(8,22),(6,20)],(0,0,0,0))
    l([(4,16),(6,14),(10,12),(14,11),(17,10)],'#dfb67f',2)
    l([(5,21),(8,24),(12,25),(17,25),(22,23),(25,20)],'#c39561',2)
    p([(18,10),(19,7),(22,5),(26,5),(29,7),(29,10),(27,14),(24,15),(21,14)],'#43334d')
    p([(20,9),(21,7),(24,6),(27,7),(28,9),(27,12),(24,13),(22,12)],'#9773b0')
    p([(21,8),(23,7),(26,7),(27,8),(25,9),(23,10),(21,10)],'#c8a9d9')
    l([(24,8),(25,9),(24,12)],'#e6d6ec',2)
    l([(22,13),(24,14),(27,13)],'#ac825d')
    return png(i)

def scepter():
    i,p,l,r=canvas()
    # Long dark grip and bronze split cradle. The cut lilac head floats in
    # clear silhouette air so it cannot read as a recolored mace.
    p([(3,26),(5,23),(11,18),(13,14),(14,11),(16,8),(18,6),(19,4),(22,3),
       (24,5),(25,8),(27,7),(29,7),(29,11),(28,14),(25,17),(22,18),(19,18),
       (17,20),(15,21),(13,23),(8,29),(6,30),(4,29)],'#302832')
    p([(4,26),(7,23),(12,19),(15,18),(16,20),(13,22),(8,28),(6,29)],'#544335')
    l([(6,26),(9,23),(13,20)],'#997c59',2)
    l([(5,27),(7,28)],'#b79569')
    p([(12,18),(14,15),(15,11),(17,8),(19,6),(20,7),(18,10),(17,13),(18,16),
       (21,16),(24,15),(26,13),(27,10),(27,8),(28,8),(28,11),(27,14),
       (24,16),(21,17),(18,17),(17,19),(15,20)],'#9b754b')
    l([(15,14),(17,10),(19,8)],'#d8ac6f',2)
    l([(20,17),(23,16),(26,14),(27,12)],'#d5ae76')
    p([(18,10),(20,10),(23,12),(25,12),(26,10),(26,12),(24,14),
       (21,15),(18,15),(18,14)],(0,0,0,0))
    p([(20,6),(22,4),(24,5),(26,8),(25,11),(23,13),(20,12),(19,10)],'#735987')
    p([(20,7),(22,5),(24,6),(25,8),(24,10),(22,11),(20,10)],'#aa83bd')
    p([(21,7),(22,6),(24,7),(23,8),(22,10),(21,9)],'#ddc2e7')
    l([(20,11),(23,12),(24,11)],'#463759')
    return png(i)

def topknot():
    i,p,l,r=canvas()
    # A tall broad chain dangles a rose drop. Open upper heart area is
    # deliberately much larger than the band hole on the Rift Ring.
    p([(4,8),(6,5),(10,3),(15,2),(21,2),(26,4),(28,7),(28,11),(26,14),
       (23,17),(22,19),(23,22),(22,25),(20,28),(17,30),(14,29),(11,27),
       (9,24),(9,21),(10,18),(7,16),(5,13),(4,11)],'#392b33')
    p([(5,8),(7,6),(11,4),(15,3),(20,3),(25,5),(27,7),(27,10),(25,13),
       (23,15),(20,17),(18,19),(13,19),(11,17),(8,15),(6,12),(5,10)],'#a78057')
    p([(7,9),(9,7),(13,6),(18,5),(22,6),(25,8),(25,10),(23,12),(20,14),
       (18,15),(14,15),(11,14),(9,12),(8,11)],(0,0,0,0))
    l([(6,8),(8,6),(11,5),(15,4),(18,4)],'#ebc991',1)
    l([(21,4),(24,5),(26,7)],'#d6b581',1)
    l([(7,13),(10,15),(12,16)],'#c49d68',2)
    l([(21,15),(24,13),(25,11)],'#d0a773',2)
    p([(11,18),(14,16),(18,16),(20,17),(22,20),(22,23),(20,26),(17,29),
       (14,28),(11,26),(10,23),(10,21)],'#ab7e5e')
    p([(12,19),(15,17),(18,17),(20,19),(21,22),(19,25),(17,27),(14,26),(12,24),(11,22)],
      '#9d5d78')
    p([(12,21),(14,19),(17,18),(19,19),(20,21),(19,23),(17,25),(15,25),(13,24),
       (14,23),(16,23),(17,22),(17,21),(16,20),(14,21),(14,22)],'#dd9fae')
    l([(13,20),(15,19),(17,19),(18,20)],'#f3c4c1')
    p([(14,21),(15,20),(17,20),(18,21),(18,23),(16,24),(14,24),
       (14,23),(16,23),(17,22),(16,21)],'#7c3f60')
    l([(10,23),(11,25),(14,27),(16,28)],'#d1ab7e')
    return png(i)

def baselines(world,archive,registry):
    text=json.loads(pin(archive,'archive'))
    board=json.loads(pin(registry,'registry'))
    notes=board['approvedNotes'];joined='\n'.join(line for b in text for line in b['lines'])
    if not any(n.startswith('F007:') and 'Rift Ring / Blink' in n and 'Rift Scepter / Spatial Anchor' in n for n in notes):
        raise ValueError('F007 approved signatures not found')
    pin(world/'canonical_rift_ring.py','canonical_rift_ring')
    out={}
    for fid,species,role,name,folder,mod,icon,model in ITEMS:
        if name not in joined or not any(r['id']==fid and r['species']==species and r['class']==role and
           r['approval']=='user_approved' for r in board['registry']):
            raise ValueError('Historical owner mismatch: '+name)
        loc=world/folder/(mod+'.py');raw=pin(loc,mod)
        for p in (world,world/'art',world/'regional'):sys.path.insert(0,str(p))
        spec=importlib.util.spec_from_file_location('_reviewed_'+mod,loc)
        module=importlib.util.module_from_spec(spec)
        exec(compile(raw,str(loc),'exec'),module.__dict__)
        actual=module.NS+':item/'+('rift_ring' if mod=='build_rift_ring_art' else getattr(module,'ID',getattr(module,'KEY','')))
        if actual!=model:raise ValueError('Existing render alias changed')
        if mod=='build_rift_ring_art':
            if (module.CARRIER,module.MODEL)!=('amethyst_shard',427007):
                raise ValueError('Unexpected ring carrier contract')
            held,_,atlas,_=module.assets()
        elif mod=='rift_scepter':atlas,_,_,held,_=module.build()
        elif mod=='boulder_mace':_,held,atlas,_=module.build()
        else:
            data=module.data()
            held=data['assets/origins_topknot/models/item/topknot_pendant.json']
            atlas=data['assets/origins_topknot/textures/item/topknot_pendant.png']
        bound=lambda key,fn:[fn(p[key][i] for p in held['elements']) for i in range(3)]
        out[mod]={'bytes':module.icon(),'referenceModel':held,'referenceAtlas':atlas,'existingModelSha256':digest(json.dumps(held,sort_keys=True).encode()),
                  'existingModelBounds':[bound('from',min),bound('to',max)],
                  'existingDisplayContexts':sorted(held.get('display',{}))}
    return out
def art():return {a[6]:f() for a,f in zip(ITEMS,(boulder,ring,scepter,topknot),strict=True)}

def export(world,archive,registry,out):
    old=baselines(world,archive,registry)
    new=art()
    proof={'schema':'origins/carry-signature-sprites/1','flatSize':32,'exactSourcePins':PINS,
           'privateArtReviewOnly':True,'mounted':False,'modelsChanged':False,'defaultRoutingChanged':False,
           'nativeClientTested':False,'items':[]}
    for fid,species,role,name,folder,mod,icon,model in ITEMS:
        entry={'item':name,'family':fid,'species':species,'role':role,'modelAlias':model,'flatIcon':icon,
               'retiredFlatPngSha256':digest(old[mod]['bytes']),'newFlatPngSha256':digest(new[icon]),
               **{k:v for k,v in old[mod].items() if k not in ('bytes','referenceModel','referenceAtlas')}}
        if mod=='build_rift_ring_art':entry.update(privateCarrier='minecraft:amethyst_shard',existingPrivateCMD=427007)
        proof['items'].append(entry)
    with ZipFile(out,'x') as z:
        for k,v in sorted((new|{'Sprite-Proof.json':(json.dumps(proof,indent=2)+'\n').encode()}).items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for x in ('world','archive','registry','out'):p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args();print(json.dumps(export(a.world,a.archive,a.registry,a.out),indent=2))
