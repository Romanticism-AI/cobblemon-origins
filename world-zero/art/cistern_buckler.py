"""Original compact Blackglass shield; no default item-model override or issuance."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image, ImageDraw

NAME='Cistern Buckler'
KEY='cistern_buckler'
NS='origins_cistern'
REF=NS+':item/'+KEY
CMD=423279 # Exact separate private Cistern gameplay candidate, not a stock item
SIDES=('north','east','south','west','up','down')
RAMPS={
    'blackglass':('#171c25','#252d39','#374551','#58636d','#849295'),
    'hammered copper':('#412925','#6c4032','#985a3d','#c48555','#efb782'),
    'old patina':('#233c3a','#2e5854','#467774','#6d9f93','#a7bfb0'),
    'ash wood':('#262325','#473630','#644938','#8d6650','#b78a6e'),
    'cloth grip':('#201f28','#363040','#504451','#736271','#998686'),
    'steel rivet':('#202931','#303f49','#4f5961','#7b8587','#aab0a3'),
}
# Wide upper lip, braced lower point, asymmetrically rebuilt rim.
# The uneven copper reinforcement reflects a blacksmith's repurposed cistern hatch.
PARTS=(
    ('Stone crown','Basalt blade','blackglass',(5.35,13.00,6.12),(10.83,14.14,8.72)),
    ('Shoulder plate','Basalt blade','blackglass',(3.32,11.00,6.14),(12.89,13.00,8.70)),
    ('Broad blackglass body','Basalt blade','blackglass',(2.73,5.90,6.19),(13.21,11.00,8.67)),
    ('Lower cheek','Basalt blade','blackglass',(3.49,3.68,6.08),(12.21,5.90,8.64)),
    ('Sump edge','Basalt blade','blackglass',(4.88,2.20,6.17),(10.93,3.68,8.62)),
    ('Drain point','Basalt blade','blackglass',(6.38,1.45,6.23),(9.19,2.20,8.59)),
    ('Repaired crown rail','Copper joinery','hammered copper',(4.86,13.52,5.74),(11.17,14.30,9.01)),
    ('Heavy windward rail','Copper joinery','hammered copper',(2.48,6.61,5.63),(3.16,11.31,8.83)),
    ('Lower left repair','Copper joinery','hammered copper',(3.24,4.02,5.73),(4.00,6.43,8.85)),
    ('Left bridging plate','Copper joinery','hammered copper',(2.96,10.94,5.66),(4.14,12.82,8.94)),
    ('Right upper clamp','Copper joinery','hammered copper',(12.39,11.03,5.83),(13.11,12.77,8.95)),
    ('Right split cleat I','Copper joinery','old patina',(12.71,7.78,5.90),(13.41,10.42,8.92)),
    ('Right split cleat II','Copper joinery','hammered copper',(11.95,4.43,5.72),(12.72,7.11,8.92)),
    ('Basalt toe shoe','Copper joinery','steel rivet',(6.03,1.31,5.91),(9.52,2.22,8.92)),
    ('Cast sluice boss','Water mark','hammered copper',(6.04,6.23,5.20),(10.02,11.09,6.33)),
    ('Raised keel','Water mark','blackglass',(7.36,3.87,5.04),(8.37,12.27,5.81)),
    ('High index mark','Water mark','old patina',(8.47,10.10,4.99),(10.18,10.49,5.31)),
    ('Middle index mark','Water mark','old patina',(8.49,8.80,4.96),(9.89,9.16,5.29)),
    ('Low index mark','Water mark','old patina',(8.48,7.49,4.98),(9.59,7.84,5.27)),
    ('Left top fastening','Copper joinery','steel rivet',(3.39,10.81,5.37),(4.30,11.71,5.77)),
    ('Right bottom fastening','Copper joinery','steel rivet',(11.66,5.32,5.45),(12.46,6.14,5.94)),
    ('Lower throat fastening','Copper joinery','steel rivet',(7.36,2.75,5.48),(8.20,3.51,6.28)),
    ('Upper ash stave','Reverse padding','ash wood',(4.18,9.38,8.63),(11.79,11.33,9.06)),
    ('Lower ash stave','Reverse padding','ash wood',(4.32,5.31,8.57),(11.62,7.02,9.12)),
    ('Left hand anchor','Reverse padding','steel rivet',(5.25,7.46,8.61),(6.93,9.27,9.73)),
    ('Right hand anchor','Reverse padding','steel rivet',(9.07,7.55,8.66),(10.68,9.23,9.83)),
    ('Left handle post','Reverse padding','ash wood',(6.08,7.92,9.46),(6.86,8.93,10.78)),
    ('Right handle post','Reverse padding','ash wood',(9.22,7.91,9.63),(10.03,8.94,10.83)),
    ('Raised hand bridge','Reverse padding','cloth grip',(6.49,7.85,10.63),(9.74,9.05,11.49)),
)
POSITIONS={
    'gui':([13,153,11],[0,.3,0],1.06),
    'fixed':([0,180,0],[0,.2,0],.9),
    'ground':([0,0,0],[0,1.2,0],.67),
    'firstperson_lefthand':([4,-15,6],[-2.05,1.15,0],.8),
    'firstperson_righthand':([4,15,-6],[2.05,1.15,0],.8),
    'thirdperson_lefthand':([0,-5,4],[-.5,.85,.1],.92),
    'thirdperson_righthand':([0,5,-4],[.5,.85,.1],.92),
}


def png(im):
    io=BytesIO();im.save(io,'PNG');return io.getvalue()


def texture():
    im=Image.new('RGB',(64,64),'#222a32')
    d=ImageDraw.Draw(im)
    for row,(mat,colors) in enumerate(RAMPS.items()):
        for col in range(6):
            x,y=8*col,8*row
            mid=(2,2,2,1,3,1)[col]
            for j in range(8):
                for i in range(8):
                    # Deliberate offset banding; pixels repeat on the atlas, not random point noise.
                    band=(i+2*j+row)%8
                    grain=(.0 if mat=='cloth grip' else 1)
                    q=mid+(1 if band==1 and j<6 and grain else -1 if band in (6,7) else 0)
                    if mat=='blackglass' and i in (0,7):q=mid-1
                    if mat=='hammered copper' and j==1 and i in (1,2,5):q=mid+1
                    if mat=='ash wood' and j in (2,5):q=mid-1
                    if mat=='old patina' and i in (1,5) and j==2:q=mid+1
                    d.point((x+i,y+j),fill=colors[max(0,min(4,q))])
    return png(im)


def icon():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    edge=[(6,5),(9,4),(12,2),(21,2),(24,4),(28,5),(29,9),(27,19),(24,25),(19,28),(15,30),(11,27),(6,24),(3,18),(3,9)]
    d.polygon(edge,fill='#171c25')
    d.polygon([(6,8),(12,4),(21,4),(25,6),(25,11),(23,20),(19,25),(15,28),(11,25),(7,22),(5,17)],fill='#374551')
    d.polygon([(7,9),(10,7),(12,8),(10,14),(11,22),(13,26),(8,22),(6,17)],fill='#58636d')
    d.polygon([(20,6),(25,7),(25,12),(23,20),(20,24),(16,27),(18,19)],fill='#252d39')
    d.line([(7,5),(11,3),(21,3),(24,5)],fill='#efb782',width=2)
    d.line([(5,9),(4,17),(7,22),(9,24)],fill='#c48555',width=2)
    d.line([(26,6),(28,7),(27,11),(26,13)],fill='#985a3d',width=2)
    d.line([(26,16),(24,22),(21,25)],fill='#467774',width=2)
    d.polygon([(12,9),(15,6),(21,7),(21,12),(20,18),(16,22),(13,18)],fill='#6c4032')
    d.line([(14,9),(17,8),(20,9),(19,17),(17,20)],fill='#c48555',width=2)
    d.line([(14,7),(15,11),(15,21),(15,25)],fill='#171c25',width=2)
    for (a,b,w) in ((17,10,4),(17,13,3),(17,16,2)):
        d.line((a,b,a+w,b),fill='#6d9f93')
    for point in ((8,6),(6,16),(25,7),(21,24),(15,27)):
        d.point(point,fill='#deC39e')
    return png(im)


def data():
    atlas=texture()
    bb=[];model=[];groups=defaultdict(list)
    masks={m:i*8 for i,m in enumerate(RAMPS)}
    uid=lambda n:str(uuid5(NAMESPACE_URL,NS+'/'+n))
    display={k:{'rotation':a,'translation':b,'scale':[c]*3} for k,(a,b,c) in POSITIONS.items()}
    for label,group,mat,lo,hi in PARTS:
        y=masks[mat]
        uv={side:[8*i+.125,y+.125,8*i+7.875,y+7.875] for i,side in enumerate(SIDES)}
        core={'from':lo,'to':hi}
        bb.append(dict(core,name=label,uuid=uid(label),type='cube',origin=[8,8,8],box_uv=False,
                       faces={side:dict(uv=row,texture=0) for side,row in uv.items()}))
        model.append(dict(core,faces={side:dict(uv=[v*.25 for v in row],texture='#atlas') for side,row in uv.items()}))
        groups[group].append(uid(label))
    editable=dict(name=NAME,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                  resolution=dict(width=64,height=64),elements=bb,display=display,
                  outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True)
                           for g,ids in groups.items()],
                  textures=[dict(id='0',uuid=uid('atlas'),name=KEY+'.png',width=64,height=64,
                                uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',internal=True,
                                source='data:image/png;base64,'+b64encode(atlas).decode())])
    base=dict(gui_light='front',textures={'atlas':REF,'particle':REF},display=display,elements=model)
    raise_display={
        'firstperson_lefthand':{'rotation':[10,-21,19],'translation':[-2.75,2.2,1.35],'scale':[.86]*3},
        'firstperson_righthand':{'rotation':[10,21,-19],'translation':[2.75,2.2,1.35],'scale':[.86]*3},
        'thirdperson_lefthand':{'rotation':[-38,-4,0],'translation':[-.6,2,.4],'scale':[.92]*3},
        'thirdperson_righthand':{'rotation':[-38,4,0],'translation':[.6,2,.4],'scale':[.92]*3},
    }
    paths='assets/'+NS
    return editable,{
        f'{paths}/models/item/{KEY}.json':base,
        f'{paths}/models/item/{KEY}_blocking.json':{'parent':REF,'display':raise_display},
        f'{paths}/models/item/{KEY}_icon.json':{'parent':'minecraft:item/generated','textures':{'layer0':REF+'_icon'}},
        f'{paths}/textures/item/{KEY}.png':atlas,
        f'{paths}/textures/item/{KEY}_icon.png':icon(),
    }


def export(path):
    model,assets=data()
    proof=dict(schema='origins/cistern-buckler-art/1',item=NAME,type='shield',components=len(PARTS),
        editsStockModels=False,gameplayMounted=False,clientRenderVerified=False,candidateCmd=CMD,carrier='minecraft:shield',atlas=[64,64],icon=[32,32])
    files={f'{KEY}.bbmodel':model,**assets,'Art-Candidate-Proof.json':proof,
           'README.txt':('Original non-signature Moltres Blacksmith item art. Editable geometry, '
                         'native unbound item assets and a pixel icon. No vanilla overrides.\n').encode()}
    with ZipFile(path,'x') as f:
        for name,contents in sorted(files.items()):
            payload=contents if isinstance(contents,bytes) else (json.dumps(contents,indent=2,sort_keys=True)+'\n').encode()
            f.writestr(ZipInfo(name,(2026,1,1,0,0,0)),payload,ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    print(json.dumps(export(p.parse_args().out),indent=2))
