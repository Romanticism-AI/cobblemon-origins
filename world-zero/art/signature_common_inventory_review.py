"""Manual pixel inventory art alternatives for three distinct candidate common materials."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from PIL import Image
import json

ART={'glacial_shard': {'name': 'Glacial Shard', 'sha': '0701c95a0f8535c3482dc2414d514cc2fdbc4d125ab189f64499ba3949178e49', 'count': 284, 'bounds': (3, 2, 24, 30), 'rows': [[0, ''], [0, ''], [22, 'oo'], [20, 'oowo'], [19, 'owwo'], [18, 'ohwwco'], [17, 'ohwwcco'], [16, 'ohweccvo'], [15, 'ohwecccvo'], [14, 'ohweeccvvo'], [13, 'ohweeccvvvo'], [12, 'ohweeccvvvo'], [11, 'ohweeeccvvooo'], [10, 'ohweeeccvvvvso'], [9, 'ohweeeccvvvssso'], [8, 'ohweeeccvvvssso'], [7, 'ohweeeccvvvssso'], [6, 'ohweeeccvsssso'], [5, 'ohweeeccvsssso'], [4, 'ohweeeccvsssso'], [3, 'ohweeeccvsssso'], [4, 'oeweeccvssssso'], [4, 'oeeccvvssssso'], [5, 'oeccvvssssso'], [6, 'ocvvsssssso'], [6, 'ocvvssssso'], [7, 'ocvsssooo'], [8, 'ovsssoo'], [9, 'ossoo'], [9, 'ooo'], [0, ''], [0, '']], 'palette': {'o': [34, 49, 65], 'h': [174, 211, 215], 'w': [231, 239, 222], 'e': [144, 191, 201], 'c': [99, 160, 183], 'v': [75, 133, 162], 's': [57, 98, 134]}}, 'ironstone_chip': {'name': 'Ironstone Chip', 'sha': '9b33b36896a006384a4324e7a173b101cb97984b17964b546e410a430a067422', 'count': 349, 'bounds': (3, 9, 28, 27), 'rows': [[0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [12, 'oooooooooooo'], [9, 'ooohhhlmmmcccoooo'], [7, 'oohhhmllmmmcccacssso'], [4, 'ooobhhhmlmmmcccaccsssoo'], [3, 'obbhhhllmmccccaccsssooo'], [3, 'obhmmllmmmccccaccssddoo'], [3, 'ohmmllmmmcccaaaccsdddoo'], [3, 'obmmllmmmcccaaaccsdddgo'], [3, 'obmmcccccccaaacccsdgggso'], [3, 'obmmcccccccaccccsdggggso'], [4, 'obmcccccccccccsdggggsso'], [5, 'obmcccacccsddsgggggssoo'], [6, 'obmccaccsdddsgggggssoo'], [8, 'obmccssddggggggssoo'], [10, 'ooosssddgggggssoo'], [12, 'ooossdggggssoo'], [14, 'ooosdddssooo'], [17, 'ooooooo'], [0, ''], [0, ''], [0, ''], [0, ''], [0, '']], 'palette': {'o': [38, 39, 48], 'b': [167, 153, 130], 'h': [179, 177, 158], 'm': [131, 137, 137], 'l': [205, 198, 172], 'c': [108, 108, 114], 'a': [136, 94, 77], 's': [86, 80, 94], 'd': [70, 66, 84], 'g': [124, 128, 143]}}, 'dusk_soot': {'name': 'Dusk Soot', 'sha': 'c84c54031da66ac7e139316cb390ba2b8e9d574e465d65ec344b66dbe04a594a', 'count': 379, 'bounds': (2, 9, 31, 30), 'rows': [[0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [0, ''], [17, 'oo'], [15, 'ooloo'], [14, 'ollmmoo'], [13, 'olmmmssoo'], [11, 'oomlmmssssoo'], [10, 'olmmmmsmsssoo'], [8, 'oollmmssmsssdoo'], [8, 'olmmmsmsmsssddo'], [6, 'ooolmmssmsssdddoo'], [5, 'ololmmmssmsssddsoo..oo'], [4, 'ollmlmlmmsssddssmoo.omo'], [4, 'omlmmmmmmsssddsssssooosssoo'], [3, 'olmmmmmssmsssddssmssdsssssoo'], [2, 'oolmlmmmssmsssddssmmssssdsoo'], [2, 'ommmsmmmsssmmsssdsssmssddssoo'], [2, 'osmmmmmmssssmsssddddsssddssso'], [2, 'ooddssmmmmsssmssddddsssdsssoo'], [4, 'ooddssmmmmssddddddssssdoo'], [6, 'ooosssssddddddddddoo'], [9, 'oooooooddddddooo'], [13, 'ooooooooooo'], [0, ''], [0, '']], 'palette': {'o': [38, 32, 42], 'l': [132, 113, 116], 'm': [102, 84, 98], 's': [73, 63, 80], 'd': [52, 44, 62]}}}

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
        emit('Art-Review-Proof.json',(json.dumps({'schema':'origins/manual-signature-common-review/1','icons':proof,'selectorChanged':False,'productionMounted':False,'heldAppearanceChanged':False},indent=2)+'\n').encode())
    return sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(build(a.out))
