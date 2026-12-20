"""Manual pixel inventory art alternatives for feather down and a headed copper fastener."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from PIL import Image
import json

ART={'raven_down': {'name': 'raven down', 'sha': 'c622e6e6d7642483485f1850e5033a1509f993c15038b4e7b4ac5125d6902c19', 'count': 377, 'bounds': (3, 2, 28, 31), 'rows': [[0, ''], [0, ''], [21, 'ooo'], [19, 'oogtooo'], [17, 'oohhgmsoo'], [16, 'ohhhgmmsoo'], [15, 'oghhgmdsssoo'], [15, 'ohhmmsdssmmso'], [13, 'ooghmmsdsgmmso'], [12, 'oghhmmmssggmsoo'], [11, 'oghmmssdggmmsoo'], [11, 'oghmssdsgmmsoo'], [9, 'oo.ogmmsssghmmsoo'], [8, 'ogookmsssgghmmsoo'], [7, 'ohhoggssghghmssoo'], [6, 'ooghggsghgmmsssoo'], [5, 'oghhmghgmmssmmsoo'], [4, 'oohhmghgmmssmmsoo'], [3, 'ooghhmhmmsdsmmssoo'], [3, 'ohhmmghmssdsmmsoooo'], [4, 'ogmmghhmsdsmmmmsmgsoo'], [5, 'ohmghhmsdsmssmsssoo'], [4, 'oomghhmsdsmmsoo..oo'], [3, 'ogmmhhmsdsmmsoo'], [4, 'ohhtmssmmssoo'], [3, 'ohiehtmsssso'], [4, 'oiehtmsoo'], [4, 'oehtsoo'], [3, 'oehtso'], [3, 'oehoo'], [3, 'oao'], [0, '']], 'palette': {'o': [34, 35, 49], 's': [61, 67, 84], 'm': [76, 85, 104], 'd': [49, 52, 67], 'g': [109, 125, 146], 'h': [139, 156, 171], 'e': [188, 179, 160], 'i': [226, 210, 181], 't': [171, 178, 176], 'k': [101, 115, 139], 'a': [215, 195, 166]}}, 'blackglass_rivet': {'name': 'blackglass rivet', 'sha': '44473e5708477a61eab88e4c9d8d94445e1da9bc6b119dc809f46d51cf459b95', 'count': 450, 'bounds': (3, 3, 28, 29), 'rows': [[0, ''], [0, ''], [0, ''], [14, 'oooooooo'], [11, 'ooohhhwwwcooo'], [9, 'oobhhhwwwwcccsoo'], [7, 'oobhhpphwwwwwccccsoo'], [6, 'obhhpphhwwwwwcccccsoo'], [5, 'obhhhhhhwwwwccccccssoo'], [4, 'obhhhwwwwwwccccccssaaso'], [4, 'obhhwwwwwccccccccssaaso'], [3, 'obhhwwwwccccccccssaaasdo'], [3, 'obwwwwwccccccccssaaaaado'], [3, 'obwwwwcccccccccsaaaaaddo'], [3, 'obwwwcccccccaaaassssddoo'], [3, 'obwccccccaaaaaasssddgoo'], [4, 'obcccccaaaaaacsssddgoo'], [4, 'ooccccaaaaaacsssdddgoo'], [5, 'ooocacaaacsssdddgggoo'], [6, 'ooossssssssdddgggooo'], [8, 'oooooodddddgggoooo'], [11, 'ooooookkkkkddoooo'], [14, 'oommmsmddoo'], [14, 'odmmsmddgoo'], [15, 'odmmgmddgoo'], [16, 'odmggggvgo'], [16, 'oovgveeeoo'], [17, 'oooggeoo'], [19, 'oooo'], [0, ''], [0, ''], [0, '']], 'palette': {'o': [34, 32, 43], 'd': [56, 61, 72], 's': [81, 57, 58], 'a': [136, 65, 49], 'c': [171, 81, 55], 'w': [197, 98, 65], 'h': [219, 122, 76], 'p': [252, 186, 124], 'b': [241, 153, 95], 'k': [72, 76, 89], 'm': [92, 100, 114], 'g': [120, 132, 145], 'v': [145, 153, 164], 'e': [182, 185, 174]}}}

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
        emit('Art-Review-Proof.json',(json.dumps({'schema':'origins/manual-material-inventory-review/4','icons':proof,'selectorChanged':False,'productionMounted':False,'heldAppearanceChanged':False},indent=2)+'\n').encode())
    return sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(build(a.out))
