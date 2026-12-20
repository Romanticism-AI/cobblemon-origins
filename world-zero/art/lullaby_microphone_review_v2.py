"""Hand-placed F002 microphone pixels and editable model; no active selector."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from PIL import Image
from zipfile import ZipFile
import json
import lullaby_microphone as historical

KEY='lullaby_microphone'
NS='origins_lullaby_review'
REF=NS+':item/'+KEY
ICON_SHA='3c9a54dfd2b7f4074904bbaed936b9b099c1e6cd4cab29184eec53676d411d78'
ROWS=[[0,""],[0,""],[16,"ooooooo"],[15,"oiwwiieoo"],[14,"oiwaaeaeeoo"],[14,"owgggmgaaeoo"],[13,"oiammmmaaaaeo"],[13,"oiggggmggaaeo"],[13,"oiamememaaaao"],[13,"oigggggggaaaooo"],[13,"oiamememaeaao.pro"],[12,"ooiagggggaaao..orp"],[12,"osoeaamaaaao..opro"],[12,"osroaaaeeao...osro"],[12,"osroooooooo..osrro"],[13,"osrrooo....osrro"],[14,"osrrorroosrroo"],[15,"oosrsrrrsoo"],[15,"oobccboo"],[15,"ohvvvdo"],[14,"ohvvvdo"],[14,"ohvvvdo"],[14,"ovvvddo"],[13,"ohvvddo"],[13,"ohvvddo"],[13,"ovvvdo"],[13,"obcbdo"],[13,"oodooo"],[12,"ohdo"],[11,"ohdo"],[9,"ohooo"],[0,""]]
RGB={"o":[48,35,51],"k":[37,31,43],"d":[64,40,58],"g":[80,68,78],"m":[108,92,96],"a":[152,143,130],"e":[202,188,155],"i":[235,215,174],"w":[250,232,195],"r":[156,81,107],"p":[211,139,154],"s":[111,56,83],"v":[79,55,83],"h":[116,82,101],"b":[179,130,99],"c":[213,169,120]}
MATS={'rose':['#442333','#783e58','#ab5b75','#d989a0','#f6b9c2'],'ebon':['#211b2b','#32243b','#49344f','#725570','#aa8695'],
'mesh':['#29252a','#3c3438','#52474b','#716469','#938580'],'ivory':['#665257','#938074','#c8b8a0','#e7d9b9','#fff1d2'],
'brass':['#513229','#876042','#af7c4b','#d9ac71','#ffe2a6'],'grille':['#413944','#585053','#7b6c68','#a19687','#d2c2a9'],'cable':['#231f2b','#342941','#514059','#6b4d60','#a5778b']}
MATRIX={'rose':['23332211','23433211','23333211','23332211','23322211','23322211','22322111','11222111'],
'ebon':['12222211','22332212','23332212','11222111','12222211','22332212','23332212','11222111'],
'mesh':['12121211','01010101','21212121','10101010','21212121','10101010','21212121','11111111'],
'ivory':['23333221','23443221','23333221','23332221','23332221','23332221','22222211','11222111'],
'brass':['22333211','23443221','23333221','23332211','23322211','22322111','22221111','11111111'],
'grille':['23333221','33333321','33433321','33333321','33333321','23222211','22222211','11111111'],
'cable':['22222111','22322211','22222111','22322211','22222111','22322211','22222111','11222111']}
PARTS=[
["Ivory capsule barrel","Acoustic capsule","ivory",[7.18,9.18,6.46],[10.49,14.37,9.63]],["Rounded crown shoulder","Acoustic capsule","ivory",[7.43,14.17,6.61],[10.27,15.05,9.48]],["Crown center outer cap","Acoustic capsule","ivory",[7.78,14.87,6.94],[9.97,15.48,9.14]],["Capsule lower chamfer","Acoustic capsule","ivory",[7.5,8.83,6.75],[10.19,9.45,9.38]],
["Front graphite grille bore","Acoustic capsule","mesh",[7.58,9.77,6.31],[10.1,13.92,6.6]],["Rear graphite grille bore","Acoustic capsule","mesh",[7.6,9.81,9.53],[10.09,13.89,9.79]],["Front grille bar 1","Acoustic capsule","grille",[7.63,10.26,6.23],[10.05,10.49,6.38]],
["Front grille bar 2","Acoustic capsule","grille",[7.63,11.17,6.22],[10.05,11.4,6.39]],["Front grille bar 3","Acoustic capsule","grille",[7.63,12.1,6.24],[10.05,12.33,6.37]],["Front grille bar 4","Acoustic capsule","grille",[7.63,13.02,6.22],[10.05,13.25,6.37]],
["Rear grille bar 1","Acoustic capsule","grille",[7.65,10.27,9.74],[10.04,10.5,9.88]],["Rear grille bar 2","Acoustic capsule","grille",[7.65,11.18,9.73],[10.04,11.41,9.89]],["Rear grille bar 3","Acoustic capsule","grille",[7.65,12.1,9.75],[10.04,12.33,9.87]],["Rear grille bar 4","Acoustic capsule","grille",[7.65,13.03,9.73],[10.04,13.26,9.9]],
["Right rose side ear","Asymmetric shock yoke","rose",[11.32,9.11,7.46],[11.95,12.48,8.7]],["Right ear enamel end","Asymmetric shock yoke","rose",[11.2,12.08,7.61],[11.86,12.77,8.55]],["Right upper support pin","Asymmetric shock yoke","brass",[10.28,11.5,7.79],[11.68,11.91,8.41]],["Right yoke rising dogleg","Asymmetric shock yoke","rose",[10.99,8.56,7.44],[11.89,9.53,8.73]],
["Right yoke bend","Asymmetric shock yoke","rose",[10.33,8.03,7.42],[11.54,8.88,8.78]],["Low left yoke support","Asymmetric shock yoke","rose",[6.13,8.83,7.53],[6.86,10.46,8.66]],["Lower left support pin","Asymmetric shock yoke","brass",[6.56,9.58,7.79],[7.34,9.97,8.39]],["Left yoke bend","Asymmetric shock yoke","rose",[6.35,8.31,7.46],[7.33,9.17,8.74]],
["Saddle crossbeam","Asymmetric shock yoke","rose",[6.82,7.83,7.38],[10.89,8.57,8.81]],["Gold yoke ferrule","Held voice grip","brass",[7.59,7.3,7.31],[9.28,8.12,8.89]],["Plum shank","Held voice grip","ebon",[7.76,1.5,7.5],[9.08,7.56,8.69]],["Narrow plum wrapped sleeve","Held voice grip","ebon",[7.61,2.3,7.39],[9.22,6.94,8.82]],
["Grip heel collar","Held voice grip","brass",[7.72,1.2,7.49],[9.05,1.84,8.72]],["Cord strain relief","Captured cable","ebon",[8.05,.76,7.72],[8.71,1.5,8.48]],["Cloth cable initial step","Captured cable","cable",[7.72,.56,7.8],[8.45,1.02,8.38]],["Cloth cable western bend","Captured cable","cable",[7.26,.35,7.89],[8,.77,8.33]],["Cloth cable short captured tail","Captured cable","cable",[6.65,.31,7.93],[7.49,.66,8.3]]]
POSE={'gui':([0,9,-14],[-.55,.15,0],.91),'fixed':([0,180,0],[0,0,0],.81),'ground':([0,0,0],[0,2.15,0],.55),
'firstperson_righthand':([9,-24,-14],[.63,1.20,.05],.79),'firstperson_lefthand':([9,24,14],[-.72,1.20,.05],.79),
'thirdperson_righthand':([6,-16,-14],[.22,1.65,0],.74),'thirdperson_lefthand':([6,16,14],[-.22,1.65,0],.74)}

def icon():
    im=Image.new('RGBA',(32,32))
    for y,(x,run) in enumerate(ROWS):
        if x+len(run)>32:raise ValueError('clipped pixel row')
        for c,k in enumerate(run):
            if k!='.':im.putpixel((x+c,y),(*RGB[k],255))
    if sha256(im.tobytes()).hexdigest()!=ICON_SHA:raise ValueError('manual art bytes differ')
    return im

def atlas():
    im=Image.new('RGB',(64,64),'#2c2430')
    for row,(key,ramp) in enumerate(MATS.items()):
        for face,shift in enumerate((0,-1,0,-1,1,-1)):
            for y,line in enumerate(MATRIX[key]):
                for x,a in enumerate(line):
                    src=int(line[7-x] if face in (2,3) else a)
                    color=ramp[max(0,min(4,src+shift))]
                    im.putpixel((face*8+x,row*8+y),tuple(bytes.fromhex(color[1:])))
    return im

def data():
    pixel=historical.png(atlas());display={n:dict(rotation=r,translation=t,scale=[s]*3) for n,(r,t,s) in POSE.items()}
    groups=defaultdict(list);parts=[];native=[];uid=lambda n:str(uuid5(NAMESPACE_URL,NS+'/'+n))
    for n,g,m,lo,hi in PARTS:
        row=list(MATS).index(m)*8
        uv={f:[c*8+.125,row+.125,c*8+7.875,row+7.875] for c,f in enumerate(historical.SIDES)}
        common={'from':lo,'to':hi}
        parts.append(dict(common,name=n,uuid=uid(n),type='cube',origin=[8,8,8],box_uv=False,faces={f:dict(uv=u,texture=0) for f,u in uv.items()}))
        native.append(dict(common,faces={f:dict(uv=[v/4 for v in u],texture='#0') for f,u in uv.items()}))
        groups[g].append(uid(n))
    bb=dict(name='Lullaby Microphone · V2',meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
        resolution=dict(width=64,height=64),elements=parts,display=display,
        outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ls,export=True,visibility=True) for g,ls in groups.items()],
        textures=[dict(id='0',uuid=uid('atlas'),name=KEY+'.png',width=64,height=64,uv_width=64,uv_height=64,namespace=NS,folder='item',
                       mode='bitmap',internal=True,source='data:image/png;base64,'+b64encode(pixel).decode())])
    base='assets/'+NS
    return {KEY+'.bbmodel':bb,f'{base}/models/item/{KEY}.json':dict(gui_light='front',textures={'0':REF,'particle':REF},display=display,elements=native),
            f'{base}/textures/item/{KEY}.png':pixel,f'{base}/textures/item/{KEY}_icon.png':historical.png(icon()),
            f'{base}/models/item/{KEY}_icon.json':dict(parent='minecraft:item/generated',textures={'layer0':REF+'_icon'})}

def build(catalog,out):
    historical.approval(catalog)
    assets=data();proof={'schema':'origins/lullaby-microphone-art-review/2','item':'Lullaby Microphone','family':'F002','rawIconSha256':ICON_SHA,
        'cubes':len(PARTS),'production_mount':False,'selectorChanged':False,'minecraft_visual_review':False}
    historical.write_new(out,{**assets,'Art-Candidate-Proof.json':proof});return proof|{'archiveSha256':sha256(out.read_bytes()).hexdigest()}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    print(json.dumps(build(a.catalog,a.out),indent=2))
