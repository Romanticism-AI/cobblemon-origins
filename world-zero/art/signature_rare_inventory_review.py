"""Manual pixel inventory art alternatives for three specific candidate signature rare materials."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from PIL import Image
import json

ART={'scentstone_nodule': {'name': 'Scentstone Nodule', 'sha': '744007a327216f904ad28c71d3e27ca2f137e96032e69b823b65bc3aa0d3f55c', 'count': 461, 'bounds': (3, 3, 27, 29), 'rows': [[0, ''], [0, ''], [0, ''], [11, 'oooooo'], [8, 'ooohiiiooo'], [6, 'oofhhiiieeoo'], [5, 'ofhhiiiieefooo'], [4, 'ofhiiiieeefbsoo'], [4, 'ohiiiieeorrfbsooo'], [3, 'ofhiiieeo..orfbsso'], [3, 'ofhiiieeo..orfbsssoo'], [3, 'ofhiieeoorrrfbbssssoo'], [3, 'ofhieeofrbffbbssssboo'], [3, 'ofhieeofrbfrbsssbbbbso'], [3, 'ofhieoofrbrbsssbbmmbso'], [3, 'ofhiioffbrbssbbmmmmbso'], [3, 'ofhiiioffbsssbbmmmmbso'], [3, 'ofhiiieoofbssbbmmmbsso'], [4, 'ohiiieeeooofbsbbbbbssoo'], [4, 'ofhiiieeefoobbbbbbbsso'], [4, 'ofhhiiieeeffobbsbbssso'], [5, 'ofhhiiieeefeefbbsssoo'], [5, 'ofhhhiieeeeefbfssssoo'], [6, 'ofhhhiieeeefffbsssoo'], [7, 'ofhhheeeeffffssooo'], [8, 'oofhhheeffffssooo'], [9, 'oooffhheffssssoo'], [11, 'ooofffssssooo'], [14, 'oooooooo'], [0, ''], [0, ''], [0, '']], 'palette': {'o': [42, 42, 52], 'f': [127, 140, 146], 'h': [170, 187, 188], 'i': [214, 221, 201], 'e': [183, 193, 178], 'r': [156, 111, 76], 'b': [100, 116, 111], 's': [76, 91, 99], 'm': [113, 123, 109]}}, 'magnetite_scale': {'name': 'Magnetite Scale', 'sha': '90a5c72c27849a8fc4b566b51664cd739d462ba2777f62efba85791bb17f5b36', 'count': 372, 'bounds': (4, 3, 23, 30), 'rows': [[0, ''], [0, ''], [0, ''], [15, 'ooooo'], [12, 'ooohhhooo'], [10, 'oofhhmmsdoo'], [8, 'oofhhmmsdssoo'], [7, 'ofhhmmsdsmmdoo'], [6, 'ohhmmsdsmmmssoo'], [6, 'ohmmsdsmmmmsdsoo'], [5, 'ohmmsdsmmmmmsdsso'], [5, 'ohmsdsmmmmmmsdsso'], [5, 'ofmsdsmhmmmsmdsso'], [4, 'ofmsdsmhmmmsmdssoo'], [4, 'ohmsdsmhmmsmmssssoo'], [4, 'ohmsdsmmmmsmsdsssso'], [4, 'ohmsdsmmmmsmsdsssso'], [4, 'ofmssdsmmmsmsdsssoo'], [5, 'ofmsdsmmmsmdsssoo'], [5, 'ofmsdsmmmsmdsssoo'], [6, 'ofmsdsmmsmdsssoo'], [6, 'ofmsdsmmsmdsssoo'], [7, 'ofmsdsmsmdsssoo'], [8, 'ofmsdssmdssdoo'], [9, 'ofmdssmdsdoo'], [10, 'ofmsssdssoo'], [11, 'ofssdssoo'], [12, 'oosddoo'], [13, 'ooddoo'], [14, 'oooo'], [0, ''], [0, '']], 'palette': {'o': [30, 35, 46], 'f': [127, 151, 169], 'h': [178, 194, 196], 'm': [89, 113, 139], 's': [65, 83, 104], 'd': [43, 58, 77]}}, 'hollow_hornstone': {'name': 'Hollow Hornstone', 'sha': '4fd29132a723b30aa64520a2eb6141883a4baf4d3323c56d1b69c36fc48482c9', 'count': 386, 'bounds': (3, 3, 27, 30), 'rows': [[0, ''], [0, ''], [0, ''], [6, 'oooooooo'], [5, 'oogkkkoooo'], [4, 'ogkeekkdsoo'], [4, 'ogkroddgkdsoo'], [3, 'ogkroodggkdsoo'], [3, 'ogkroddggkmdsoo'], [3, 'ogkroddggkmmdssoo'], [3, 'ogkrodddggkmmmdsoo'], [3, 'ogkeoddddggkmmmdssso'], [4, 'ogkkeodgggkmmmmdsssoo'], [4, 'ogkkkeegggkmmmmmdssssoo'], [5, 'oogkkkegggkmmmmdsdssoo'], [6, 'ooskkkgggsmmmmdsdssoo'], [7, 'ooskkgggsmmmdsdssoo'], [8, 'ooskggssmmmdsdssoo'], [9, 'oosggssmmmdsdssoo'], [10, 'oogsmmmmmmdsssoo'], [11, 'oosmmmmmdsdsoo'], [12, 'oosmmmmmdsdsoo'], [13, 'oosmmmmdsdsoo'], [14, 'oosmmmdsdsoo'], [15, 'oosmmdgsssoo'], [16, 'oosmgmdsdoo'], [17, 'oosmgmsdoo'], [18, 'oossogdo'], [19, 'ooo.ooo'], [20, 'ooo'], [0, ''], [0, '']], 'palette': {'o': [42, 31, 40], 'g': [113, 99, 102], 'k': [157, 137, 125], 'e': [215, 179, 138], 'r': [96, 72, 75], 'd': [57, 47, 58], 'm': [105, 70, 76], 's': [80, 56, 68]}}}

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
        emit('Art-Review-Proof.json',(json.dumps({'schema':'origins/manual-signature-rare-review/1','icons':proof,'selectorChanged':False,'productionMounted':False,'heldAppearanceChanged':False},indent=2)+'\n').encode())
    return sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(build(a.out))
