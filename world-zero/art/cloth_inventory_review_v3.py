"""Manual pixel inventory art alternatives for two previously ambiguous cloth forms."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from PIL import Image
import json

ART={'harmony_ribbon': {'name': 'Harmony Ribbon', 'sha': 'f706cd95a1225b8ddfe4d4ed5544810b4fac9424200a44a11a5729b8a7337ffb', 'count': 429, 'bounds': (3, 2, 31, 31), 'rows': [[0, ''], [0, ''], [9, 'oooo'], [7, 'oohhhpoo'], [6, 'ohhprhsoo'], [5, 'ohhprrhsoo'], [4, 'ohhprrrhsoo'], [4, 'ohprisrrhssoo....ooo'], [3, 'ohprisstthsssoo.oshhso'], [3, 'ohisstvvthrrrsookrrhso'], [3, 'ohrsvvvrvthrrrokkkhrso'], [3, 'orhvrvvvthrrrkkp...kso'], [3, 'orrhvvvrthrrrokp...kso'], [4, 'orrhhhrrhhrrrrokkksoo'], [5, 'osrrhhrrrhhrrsookrso'], [6, 'osrrrhhhrrrsssosrhsoo'], [7, 'osrrrrrsssso..osrrhssoo'], [9, 'oosrrrrso.osrrhrrsso'], [11, 'oosrrso..osrrhrrhsso'], [11, 'osrrhso..osrrhrrhsso'], [11, 'osrrrhsoo.osrrhhrso'], [12, 'ossrrsso.osrrhhrrso'], [13, 'osrrso..osrrrhrrso'], [14, 'osso...osrrhrrso'], [15, 'oo....osrrhrrso'], [20, 'osrrhrrhso'], [20, 'osrrhrrhso'], [19, 'osrrhhrrhso'], [19, 'osrhroo..so'], [18, 'osrsoo....oso'], [18, 'ooo........oo'], [0, '']], 'palette': {'o': [50, 29, 43], 's': [95, 45, 68], 'r': [161, 70, 99], 'h': [204, 109, 132], 'p': [242, 167, 160], 'i': [228, 142, 152], 't': [129, 66, 93], 'v': [74, 40, 70], 'k': [199, 139, 75]}}, 'thermal_mantle': {'name': 'Thermal Mantle', 'sha': '9761662919c795e8b08fc3bf26022e7c55e9ae80d3aa7e0127c3431e339cf63d', 'count': 534, 'bounds': (1, 2, 31, 31), 'rows': [[0, ''], [0, ''], [7, 'oooo.........oooo'], [6, 'oiiiio.......oiwwo'], [5, 'oiiweeo.....oiwwieo'], [4, 'oiwwieef....oiwiiieo'], [3, 'oiwwieeffooooewwiiieoo'], [2, 'oiwwwieefffffiwiiwieeoo'], [1, 'oiweiiieeeefeiwiiwiiieoo'], [1, 'oiwiehkkefiwiieiiwwiiefso'], [1, 'ofeihkpkhiieiiwiiiiieefso'], [2, 'ofehkkckhiieiiieefeefffo'], [4, 'ofhhewffiiieeeefffssoo'], [5, 'ossmdmofffeefssobmso'], [5, 'osbmdmmbssoossmbmsso'], [5, 'osbmdmmmbsssmmbmmsso'], [6, 'obmdmmmmbssmmbmmsso'], [6, 'obmdmmmmmbssmbmmmssso'], [6, 'obmdmmmsmbssmbmmmssso'], [6, 'obmdmmmssmbssmbmmmssso'], [6, 'obmdmmmsssmbssmbmmmssso'], [6, 'obmdmmmsssmmbssmbmmmssso'], [6, 'obmdmmmssssmmbssmbmmmmso'], [8, 'ossmsossssmmmbssmbmsso'], [11, 'osssssmmmbssmbmmso'], [13, 'oossssmmmmbsmbmmso'], [16, 'ossssmmmbsmbmso'], [18, 'oosssmmmbsmso'], [21, 'osssmmmbso'], [24, 'oosmmso'], [28, 'ooo'], [0, '']], 'palette': {'o': [33, 37, 43], 'w': [245, 224, 184], 'i': [226, 205, 167], 'e': [190, 165, 133], 'f': [145, 119, 95], 's': [46, 72, 77], 'd': [50, 72, 75], 'm': [69, 101, 102], 'b': [100, 139, 135], 'h': [111, 76, 56], 'k': [166, 100, 60], 'p': [239, 174, 102], 'c': [194, 127, 72]}}}

def image(key):
    source=ART[key];im=Image.new('RGBA',(32,32))
    for y,(x,line) in enumerate(source['rows']):
        if x+len(line)>32:raise ValueError('manual row clipped')
        for i,c in enumerate(line):
            if c!='.':im.putpixel((x+i,y),(*source['palette'][c],255))
    if sha256(im.tobytes()).hexdigest()!=source['sha']:raise ValueError('manual row hash mismatch: '+key)
    return im

def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()

def build(out):
    with ZipFile(out,'x',ZIP_DEFLATED,compresslevel=9) as z:
        def emit(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        proof={}
        for key,row in ART.items():
            im=image(key)
            emit(key+'.png',png(im))
            emit(key+'-pixel-grid.json',(json.dumps({'rows':row['rows'],'palette':row['palette'],'size':32},indent=2)+'\n').encode())
            proof[key]={'rawRGBASha256':row['sha'],'opaquePixels':row['count'],'bounds':row['bounds']}
        emit('Art-Review-Proof.json',(json.dumps({'schema':'origins/manual-cloth-inventory-review/3','icons':proof,'selectorChanged':False,'productionMounted':False,'heldAppearanceChanged':False},indent=2)+'\n').encode())
    return sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(build(a.out))
