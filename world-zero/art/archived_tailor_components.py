"""Six exact historic cloth and cured leather sprite candidates; loose previews only."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
from PIL import Image, ImageDraw
PACK='9bf1e015b1e38c13dac3c2cd860cfc0834e06018b9c8a6b4dd40ddd447623477'
CAT='9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e'
OLD_PATH='assets/origins_rpg/textures/item/sprite/'
DESIGN={
4120:('CLOTH I','28332f 3e5142 567255 77906a a2ab7a c9c695 e1d6ab'),
4121:('CLOTH II','28373a 364f50 4d6c65 6e8c7b 96ab91 b9bc92 d1cba5'),
4122:('CLOTH III','382e36 6a4942 98654c bd8a62 deb080 e9c89a 5c6768'),
4130:('CURED LEATHER I','332b31 654742 895b4c a77659 c2936d dab382 80534b'),
4131:('CURED LEATHER II','302c32 60434b 875a56 aa7968 ca9b7a dbb48d 795663'),
4132:('CURED LEATHER III','272d35 473e48 735753 997364 b79372 d1ad84 5d5c60'),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def art(k):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    c=['#'+x for x in DESIGN[k][1].split()]
    def p(i,*xy): d.polygon(list(zip(xy[::2],xy[1::2])),fill=c[i])
    def l(i,*xy,w=1):d.line(list(zip(xy[::2],xy[1::2])),fill=c[i],width=w)
    if k==4120:
        # Handloom offcut: irregular selvage and scalloped/frayed short end.
        p(0,2,15,7,9,21,5,29,9,29,16,26,20,25,25,20,28,17,27,13,29,10,26,5,26,2,22)
        p(1,3,16,8,10,21,6,27,9,28,15,25,19,24,24,20,27,15,26,13,28,10,25,5,25,3,22)
        p(2,4,16,9,11,21,7,26,10,25,15,20,18,16,19,12,23,7,23)
        p(3,7,15,11,12,21,9,25,11,23,14,17,16,13,20,8,21)
        p(4,10,14,13,12,21,10,23,11,19,13,15,14,12,17,8,19)
        l(5,7,20,13,18,18,15,24,13,w=2);l(2,12,23,16,21,20,21,24,18,w=2)
        l(5,7,23,8,25,w=2);l(6,12,24,13,26);l(4,18,23,20,25,w=2)
    elif k==4121:
        # Second weave has an obvious folded-over end: two broad distinct facets.
        p(0,3,14,5,9,14,4,19,4,21,7,26,8,30,13,28,20,23,25,18,28,13,27,7,25,3,22)
        p(1,4,15,6,10,14,5,18,5,20,8,26,9,29,13,27,19,23,24,18,27,13,26,7,24,4,22)
        p(2,4,16,9,13,16,11,22,9,27,10,28,14,25,19,20,22,14,23,9,21,5,22)
        p(3,6,15,12,12,18,11,22,10,26,12,25,15,20,18,14,19,10,18,7,20)
        p(4,11,14,17,12,22,11,25,12,23,14,18,15,14,16)
        p(3,6,10,13,6,17,5,19,7,19,10,14,10,9,13,5,15)
        l(5,7,10,13,7,17,6,w=2);l(4,8,21,11,20,15,22,21,20,27,16,w=2)
        l(2,8,24,12,24,16,26,21,24,w=2);l(6,26,17,25,19)
    elif k==4122:
        # Compact layered bolt; long wrapped selvage and square folded nose.
        p(0,2,17,5,11,10,7,23,3,28,6,30,11,29,20,25,24,17,28,10,29,4,26,2,22)
        p(1,3,17,6,12,11,8,23,4,28,7,29,12,28,19,24,23,17,27,10,28,5,25,3,21)
        p(2,5,16,9,11,14,9,23,6,27,8,28,11,25,16,19,19,12,21,7,21,4,19)
        p(3,8,14,12,10,22,7,25,8,26,10,23,14,18,17,12,18,7,18)
        p(4,12,12,21,8,24,9,24,10,20,13,16,15,10,16)
        p(2,5,21,9,22,14,23,17,22,21,20,25,17,27,15,27,18,24,21,17,25,11,27,7,25)
        l(5,7,18,13,19,20,16,25,12,w=2);l(6,9,24,14,25,20,22,24,20,w=2)
        l(4,10,26,13,26,18,24,w=2);l(5,18,11,21,10);l(2,12,14,16,12,20,11,w=2);l(6,11,23,12,24,w=2)
    elif k==4130:
        # Tanned belly hide, four irregular lugs, one darker underside.
        p(0,3,7,7,5,8,9,13,9,19,5,24,5,27,9,26,12,29,16,29,20,24,22,22,26,19,25,14,27,10,29,7,27,8,23,5,20,3,20,2,17,5,14,5,11)
        p(1,4,8,6,7,7,10,13,10,20,6,24,6,26,9,25,13,28,16,28,19,23,21,21,25,19,24,14,26,10,28,8,27,9,22,6,19,4,19,3,17,6,14)
        p(2,6,12,10,11,14,11,20,8,24,8,24,12,23,15,26,17,24,20,20,20,17,23,11,25,11,22,8,19,7,17)
        p(3,8,13,15,12,21,9,23,10,21,14,23,17,20,19,17,19,14,23,11,23,12,19,9,16)
        p(4,10,13,14,13,19,11,21,11,19,14,15,15,13,17,11,17)
        l(5,12,14,16,13,19,12,w=2);l(6,12,22,15,21,18,19,w=2)
    elif k==4131:
        # Folded hide flap, narrower throwing a deep diagonal suede underside.
        p(0,4,6,10,5,13,7,16,4,22,3,26,5,27,9,25,13,27,17,29,20,27,24,23,25,21,29,17,28,16,24,10,25,7,23,5,18,3,16,5,11)
        p(1,5,7,10,6,13,8,17,5,22,4,25,6,26,9,24,13,25,17,28,20,26,23,22,24,21,28,18,27,17,23,10,24,8,23,6,18,4,16,6,11)
        p(2,6,8,10,8,13,10,17,7,22,5,24,7,23,11,22,14,23,16,20,21,17,22,12,22,9,21,8,17,6,15,7,12)
        p(3,8,9,11,9,14,11,18,8,21,7,22,8,20,12,17,13,14,17,12,20,10,19,9,15,8,15)
        p(4,9,10,12,11,16,10,19,8,21,8,19,11,16,11,13,13,12,16,10,16)
        p(6,20,19,23,17,26,19,26,21,23,23,20,26,19,24,20,22)
        l(5,10,12,15,11,19,9,w=2);l(4,20,23,23,21,25,20)
    else:
        # Broad heavy cured panel, with cut shoulders and curved rolled hem.
        p(0,2,13,6,7,11,6,13,4,17,5,20,3,25,5,28,10,29,15,28,21,29,25,27,28,22,29,15,26,12,27,6,24,3,20)
        p(1,3,14,7,8,11,7,13,5,17,6,20,4,24,6,27,10,28,15,27,21,28,25,26,27,22,28,15,25,12,26,7,23,4,20)
        p(2,4,15,8,9,12,8,14,6,17,7,21,6,24,8,26,11,26,18,25,22,22,24,16,23,12,24,8,22,6,18)
        p(3,7,14,10,10,14,9,18,9,22,7,24,9,24,12,21,15,16,16,13,19,9,18)
        p(4,10,12,14,10,18,10,21,9,23,10,21,12,17,13,14,14,10,16,9,15)
        p(6,7,20,12,21,16,20,20,22,24,20,26,21,27,25,25,27,22,27,15,24,11,25,8,23)
        l(4,9,22,12,23,16,22,20,24,24,24,w=2);l(5,11,12,16,11,19,11);l(5,23,25,25,25)
    return im

def build(history,registry,out):
    if (sha(history.read_bytes()),sha(registry.read_bytes())) != (PACK,CAT):raise ValueError('wrong historical source')
    catalog=json.loads(registry.read_text())['items']
    out.mkdir();(out/'loose-textures').mkdir()
    boards=[Image.new('RGB',(6*136,298),color) for color in ('#222831','#e6dfd3')]
    proof=[]
    with zipfile.ZipFile(history) as z:
        for i,(number,(label,_)) in enumerate(DESIGN.items()):
            index=str(number)
            ident=catalog[index];assert ident['cmd']==430000+number and ident['vanilla']=='echo_shard'
            path=OLD_PATH+index+'.png';oldpng=z.read(path)
            old=Image.open(io.BytesIO(oldpng)).convert('RGBA')
            new=art(number);assert set(new.getchannel('A').tobytes())=={0,255}
            assert old.tobytes()!=new.tobytes()
            dest=out/'loose-textures'/(index+'.png');new.save(dest)
            proof.append({'historic':ident,'historic_path':path,'old_png_sha256':sha(oldpng),'new_png_sha256':sha(dest.read_bytes()),'review_only':True})
            for board,ink in zip(boards,('#dadfdd','#322e2b')):
                d=ImageDraw.Draw(board);x=i*136;d.text((x+7,6),label,fill=ink)
                for src,y,tag in [(old,27,'ARCHIVE'),(new,160,'REDRAW')]:
                    n=src.resize((16,16),Image.Resampling.NEAREST)
                    for xx,yy,im in [(x+6,y,src.resize((96,96),Image.Resampling.NEAREST)),(x+103,y+24,n.resize((32,32),Image.Resampling.NEAREST)),(x+109,y+72,n)]:
                        board.paste(im,(xx,yy),im)
                    d.text((x+7,y+101),tag+'   32 / 16',fill=ink)
    for i,label in enumerate(('Dark','Light')):boards[i].save(out/f'Tailor-Components-Before-After-{label}.png')
    (out/'Tailor-Components-Witness.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','registry','output'):p.add_argument(name,type=Path)
    a=p.parse_args();build(a.archive,a.registry,a.output)
