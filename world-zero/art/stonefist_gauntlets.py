"""Stage II F001 art: native editable Stonefist Gauntlets, never mounts a resource pack."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
from PIL import Image,ImageDraw

N='Stonefist Gauntlets'; K='stonefist_gauntlets'; NS='origins_rpg'
R='assets/'+NS; M=R+'/models/signature/'+K+'.json'
T=R+'/textures/signature/'+K+'_rpg_atlas.png'
I=R+'/textures/signature/'+K+'_rpg_icon.png'
REF=NS+':signature/'+K
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
ARCH='0752024a9c4a78a49c44bc4870d6ec15af1d99116354e690b296332bc841f891'
OLD='250be34eec3729f7dabfdc5ac2ba3f02871600c37955bda5d4d70fdff9e8a100'
FACES=('north','east','south','west','up','down')
PALETTE={
 'fracture':('#302b2d','#453e3c','#554d49','#6e645b','#978879'),
 'gneiss':('#3c3836','#554d43','#766d5d','#a4977d','#cfbea0'),
 'cleavage':('#52453b','#7c6a54','#a79274','#c6b294','#e7d5b4'),
 'wrist':('#2d2021','#49312b','#654537','#8b6047','#b4805b'),
 'binding':('#483229','#654735','#8f654a','#ad825a','#cfab7a'),
 'catch':('#42342a','#60472c','#8a6438','#ad8251','#d8b683')
}
# The main hand has a single exposed fractured head, not two floating fists.
# One knuckle is broken short and slopes into a broad thumb spar. Gaps are
# physically recessed and deep; strata on top are part volumes, not pixels.
P=(
 ('Palm wool and hide','Wrist and lining','wrist',(5.42,5.20,7.18),(11.18,10.18,11.22)),
 ('Wrist return','Wrist and lining','wrist',(5.61,2.56,7.04),(10.58,5.67,10.51)),
 ('Lower wrap turn','Wrist and lining','binding',(5.40,3.25,6.85),(10.89,4.16,10.69)),
 ('Upper wrap turn','Wrist and lining','binding',(5.28,4.62,6.54),(11.06,5.61,10.91)),
 ('Loose wrap edge','Wrist and lining','wrist',(6.07,2.06,8.71),(8.34,3.11,10.32)),
 ('Side clamp rivet','Wrist and lining','catch',(10.83,4.89,8.04),(11.39,5.86,9.36)),
 ('Front wrap strip','Wrist and lining','binding',(7.04,4.02,6.31),(9.98,5.08,6.88)),
 ('Dark palm heel','Stone bedding','fracture',(5.70,5.66,5.94),(10.96,8.26,8.30)),
 ('Compressed matrix','Stone bedding','fracture',(4.29,8.07,4.73),(11.96,11.71,8.55)),
 ('Wrist stone below the ridge','Stone bedding','gneiss',(5.34,6.64,5.11),(10.31,8.77,7.97)),
 ('Left pressure shoulder','Stone bedding','gneiss',(3.69,8.35,5.36),(5.74,10.27,8.61)),
 ('Outer notch thumb','Stone bedding','gneiss',(11.35,7.61,6.24),(13.32,9.61,9.82)),
 ('Thumb pale chalk bevel','Stone bedding','cleavage',(12.12,8.79,6.69),(13.04,10.10,8.36)),
 ('Thumb shale root','Stone bedding','fracture',(10.91,7.26,7.03),(12.42,8.84,10.78)),
 ('Little knuckle cut base','Stonefall ridges','gneiss',(3.71,10.12,4.22),(5.67,12.47,7.99)),
 ('Little knuckle chip','Stonefall ridges','cleavage',(4.32,11.94,4.00),(5.59,13.04,6.64)),
 ('Ring knuckle bedding','Stonefall ridges','gneiss',(5.78,10.38,3.63),(7.77,13.84,8.48)),
 ('Ring knuckle ledge','Stonefall ridges','cleavage',(5.91,12.38,3.06),(7.62,14.43,5.88)),
 ('Middle weathered knuckle','Stonefall ridges','gneiss',(7.88,10.25,3.44),(10.08,14.11,8.61)),
 ('Middle split face','Stonefall ridges','cleavage',(8.14,12.89,2.89),(10.19,14.89,6.49)),
 ('Middle chipped crown','Stonefall ridges','gneiss',(8.32,14.27,4.07),(9.86,15.28,6.88)),
 ('Index diagonal seat','Stonefall ridges','gneiss',(10.25,9.93,4.22),(12.17,12.92,8.81)),
 ('Index narrow fragment','Stonefall ridges','cleavage',(10.53,12.21,3.79),(12.41,13.41,6.37)),
 ('Layer beneath ring seam','Stonefall ridges','cleavage',(5.03,9.10,4.32),(7.26,10.36,5.04)),
 ('Layer beneath middle seam','Stonefall ridges','gneiss',(7.43,8.68,4.15),(9.52,9.71,5.02)),
 ('Dark crushed rear edge','Stone bedding','fracture',(6.07,9.54,8.27),(10.55,10.59,9.47)),
 ('Rear knuckle root now visible','Stone bedding','gneiss',(7.20,10.35,8.21),(9.41,11.57,9.26))
)
POSE={
 'gui':([16,143,12],[0,0,0],.97),
 'ground':([0,0,0],[0,1.75,0],.51),
 'fixed':([0,180,0],[0,0,0],.79),
 'firstperson_righthand':([8,-15,36],[.75,1.10,-.30],.80),
 'firstperson_lefthand':([8,15,-36],[-.75,1.10,-.30],.80),
 'thirdperson_righthand':([2,-16,28],[.25,1.55,.35],.69),
 'thirdperson_lefthand':([2,16,-28],[-.25,1.55,.35],.69),
}

def pinned(path,checksum):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=checksum:raise ValueError('Reference digest mismatch: '+path.name)
    return raw

def approve(catalog,archive,underlay):
    doc=json.loads(pinned(catalog,CAT))
    if not any(r['id']=='F001' and r['species']=='Geodude' and r['class']=='Guardian' and r['approval']=='user_approved' for r in doc['registry']):
        raise ValueError('No approved Geodude Guardian baseline')
    old=json.loads(pinned(archive,ARCH))[0]['lines']
    if old[83:85]!=['Stonefist Gauntlets /','arma 2 manos'] or 'Double Impact / 8' not in old[85:88]:
        raise ValueError('Historical piece identity not found')
    pinned(underlay,OLD)
    with ZipFile(underlay) as z:
        route=json.loads(z.read('assets/minecraft/models/item/iron_ingot.json'))
        if route['overrides']!=[
            {'predicate':{'custom_model_data':423200},'model':REF},
            {'predicate':{'custom_model_data':423201},'model':NS+':signature/vanilla_iron_ingot'}] or M not in z.namelist():
            raise ValueError('Historical scope is not the frozen exact Gauntlets route')

def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()

def atlas():
    im=Image.new('RGB',(64,64),'#342c2e');d=ImageDraw.Draw(im)
    for row,(key,c) in enumerate(PALETTE.items()):
        for col,face in enumerate(FACES):
            x,y=col*8,row*8
            p=lambda px,py:(x+px,y+py)
            l=lambda coords,fill:d.line([p(a,b) for a,b in coords],fill=fill)
            mid=(3,2,2,2,3,1)[col]
            d.rectangle((x,y,x+7,y+7),fill=c[mid])
            if key in ('fracture','gneiss','cleavage'):
                l(((0,1),(2,1),(3,2),(6,2),(7,3)),c[min(mid+1,4)])
                l(((0,6),(2,5),(4,5),(6,4),(7,4)),c[mid-1])

                if col in (1,3):l(((1,7),(3,7),(5,6)),c[mid-1])
                for a,b in ((5,1),) if col in (1,2,3,4) else ():d.point(p(a,b),fill=c[max(0,mid-1)])
                if key=='cleavage':l(((1,3),(2,3),(3,4),(5,4)),c[4])
                if face in ('south','down'):l(((0,6),(6,6),(7,7)),c[0])
            else:
                l(((0,0),(7,0)),c[min(mid+1,4)]);l(((0,6),(7,6)),c[mid-1])
                for i in (1,3,5,7):d.point(p(i,5),fill=c[4 if key=='binding' else mid])
                if key=='catch':l(((1,2),(6,2),(6,4)),c[4])
    return png(im)

def icon():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    p=d.polygon;l=d.line
    # Secondary hand, visibly smaller, in the depth of the composition.
    p([(5,4),(9,2),(13,3),(15,5),(15,10),(13,13),(12,19),(6,18),(4,15),(3,10)],fill='#332c2b')
    p([(5,5),(9,3),(12,4),(14,6),(13,10),(11,12),(7,12),(4,10)],fill='#76695b')
    p([(6,6),(9,4),(12,5),(11,8),(8,10),(5,9)],fill='#a99982')
    p([(5,12),(11,12),(10,16),(11,18),(6,17),(5,15)],fill='#6b4739')
    l([(5,14),(8,15),(11,14)],fill='#b08158')
    # Main glove: diagonal mass gathering into fitted warm wrist. Three
    # large crests remain distinct at 16px downsampling.
    p([(10,13),(10,10),(13,8),(16,9),(17,6),(20,5),(23,6),(24,8),(27,8),
       (30,11),(30,16),(28,19),(29,21),(26,24),(24,24),(23,28),(21,30),(17,31),
       (13,29),(12,25),(11,23),(8,20),(8,17)],fill='#2f2929')
    p([(12,14),(11,11),(13,9),(16,11),(17,10),(18,7),(21,6),(23,8),(22,12),
       (24,13),(25,9),(27,9),(29,12),(29,15),(27,18),(23,20),(19,20),(15,19),(11,20),(9,18)],
      fill='#867664')
    p([(13,10),(15,11),(16,14),(14,16),(12,14),(11,12)],fill='#ad9c82')
    p([(18,8),(21,7),(22,9),(21,12),(19,14),(17,12)],fill='#d0bea0')
    p([(25,10),(27,10),(28,12),(28,14),(24,16),(23,14)],fill='#b8a68a')
    l([(12,13),(14,13),(16,14)],fill='#e4d0ab')
    l([(18,10),(19,10),(20,9),(22,9)],fill='#f3e0bc')
    l([(25,12),(27,12),(28,13)],fill='#e3ceae')
    p([(10,17),(13,15),(16,16),(16,19),(14,22),(11,21),(9,19)],fill='#af9a7c')
    p([(16,17),(18,14),(21,14),(23,16),(25,16),(28,16),(26,20),(22,22),(18,21),(15,21)],
      fill='#766957')
    l([(16,18),(19,19),(21,17),(25,17),(27,16)],fill='#cbbb9c')
    l([(15,20),(18,21),(22,21),(25,19)],fill='#51453e')
    p([(13,22),(16,21),(19,22),(22,22),(25,21),(26,22),(23,25),(22,28),(20,29),
       (17,30),(14,28),(13,25)],fill='#77503d')
    p([(13,24),(17,24),(21,24),(25,22),(24,24),(22,26),(17,27),(14,26)],fill='#bc895b')
    l([(15,28),(18,29),(21,28),(22,27)],fill='#a67451')
    d.point((23,24),fill='#e1b67f')
    return png(im)

def data():
    tex=atlas()
    uid=lambda n:str(uuid5(NAMESPACE_URL,REF+'/'+n))
    displays={key:{'rotation':r,'translation':t,'scale':[s]*3} for key,(r,t,s) in POSE.items()}
    def make(parts,label):
        groups=defaultdict(list);java=[];editable=[]
        for name,group,m,a,b in parts:
            row=list(PALETTE).index(m)*8
            uv={face:[i*8+.125,row+.125,i*8+7.875,row+7.875] for i,face in enumerate(FACES)}
            shape={'from':a,'to':b}
            java.append(dict(shape,faces={f:{'uv':[v/4 for v in coords],'texture':'#atlas'} for f,coords in uv.items()}))
            editable.append(dict(shape,name=name,uuid=uid(label+name),type='cube',box_uv=False,origin=[8,8,8],
                                 faces={f:{'uv':coords,'texture':0} for f,coords in uv.items()}))
            groups[group].append(uid(label+name))
        return dict(name=N+' / '+label,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
             resolution=dict(width=64,height=64),elements=editable,display=displays,
             outliner=[dict(name=g,uuid=uid(label+g),origin=[8,8,8],children=ids,export=True,visibility=True) for g,ids in groups.items()],
             textures=[dict(id='0',uuid=uid('atlas'),name=K+'_rpg_atlas.png',width=64,height=64,uv_width=64,uv_height=64,
               namespace=NS,folder='signature',internal=True,mode='bitmap',source='data:image/png;base64,'+b64encode(tex).decode())]),java
    held,e=make(P,'held source')
    pair=[]
    for n,g,m,a,b in P:
        pair.append(('Primary / '+n,'Primary • '+g,m,(a[0]+7,a[1],a[2]),(b[0]+7,b[1],b[2])))
        pair.append(('Companion / '+n,'Companion • '+g,m,(14-b[0],a[1]-.63,a[2]+.45),
                        (14-a[0],b[1]-.63,b[2]+.45)))
    paired,_=make(pair,'pair display - do not export as held alias')
    tex_ref=REF+'_rpg_atlas';icon_ref=REF+'_rpg_icon'
    return {'Editable/Stonefist-Gauntlets-Held.bbmodel':held,
            'Editable/Stonefist-Gauntlets-Pair.bbmodel':paired,
            M:dict(gui_light='front',textures={'atlas':tex_ref,'particle':tex_ref},display=displays,elements=e),
            R+'/models/signature/'+K+'_icon.json':dict(parent='minecraft:item/generated',textures={'layer0':icon_ref}),
            T:tex,I:icon()}

def export(catalog,archive,underlay,out):
    approve(catalog,archive,underlay)
    evidence={'schema':'origins/stonefist-gauntlets-art/1','family':'F001','species':'Geodude','class':'Guardian',
       'item':N,'historicalCarrier':'minecraft:iron_ingot','historicalCMD':423200,'historicalNextFallback':423201,
       'existingVisualAlias':REF,'currentGameplayIssuanceVerified':False,'damageOrSkillsChanged':False,
       'pairPresentationOnly':True,'automaticMount':False,
       'canonicalCatalog':CAT,'approvalArchive':ARCH,'historicalVisualPack':OLD}
    files={'Art-Candidate-Proof.json':evidence,**data(),
           'README.txt':b'Optional art only. Open Editable/*.bbmodel in Blockbench. This ZIP is not a resource pack or gameplay installer. The held source exports one silhouette. The pair source is display/reference only. The flat inventory icon is a separate alias; Minecraft Java 1.21.1 legacy routing does not split GUI and held model here. No claim of live issuance or client testing.\n'}
    with ZipFile(out,'x') as z:
        for path,obj in sorted(files.items()):
            payload=obj if isinstance(obj,bytes) else (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
            z.writestr(ZipInfo(path,(2026,1,1,0,0,0)),payload,compress_type=ZIP_DEFLATED,compresslevel=9)
    return evidence

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','archive','underlay','out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(export(a.catalog,a.archive,a.underlay,a.out),indent=2))
