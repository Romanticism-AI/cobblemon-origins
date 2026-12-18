"""Six exact historic warm-family drop sprite candidates; loose previews only."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
from PIL import Image, ImageDraw
PACK='9bf1e015b1e38c13dac3c2cd860cfc0834e06018b9c8a6b4dd40ddd447623477'
CAT='9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e'
OLD_PATH='assets/origins_rpg/textures/item/sprite/'
DESIGN={
 161:('SAND SCALE','342b2c 655043 8e6a4d b68a5d dcb076 f0cb8d fce1a7'),
 162:('DUNE TALON','353033 5f5044 8b7462 b6a180 d4c19c ead9b6 f7eacf 9d744d'),
 272:('DUGTRIO WHISKERS','352e39 50404d 6a4d55 8b6466 b08682 cbaa9d e2c0ad'),
 291:('CURLED TUFT','392a34 713d3d 9b5143 c16b49 da8959 edaa70 f4c185'),
 841:('COAL EMBER','292b34 41333a 654044 8e4945 ba584c dd794e f2ac61 f9d48b'),
 842:('VOLCANIC PLATE','2e2b33 3c4249 56585f 6f7376 969794 754649 a86552 d08667'),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def art(k):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    c=['#'+x for x in DESIGN[k][1].split()]
    def p(i,*xy): d.polygon(list(zip(xy[::2],xy[1::2])),fill=c[i])
    def l(i,*xy,w=1):d.line(list(zip(xy[::2],xy[1::2])),fill=c[i],width=w)
    if k==161:
        # A single low flake, not a nugget: expose two thin side strata under a scalloped rim.
        p(0,2,17,4,12,8,8,13,7,16,5,22,6,26,8,29,12,29,16,26,21,24,24,17,27,10,26,4,24,2,21)
        p(1,3,18,7,14,12,13,22,10,26,11,28,15,26,19,23,23,17,26,11,25,5,23,3,21)
        p(3,3,17,6,12,10,9,14,8,17,6,22,7,26,9,28,13,26,16,23,19,17,22,11,22,6,21)
        p(4,4,16,7,12,10,10,15,10,18,8,23,8,26,11,24,14,20,15,16,19,10,19,6,18)
        p(5,7,13,10,11,15,11,19,9,22,9,23,10,20,12,15,13,12,16,8,16)
        l(6,10,12,14,12,17,10,20,10,w=2);l(2,5,21,10,23,17,24,22,22,25,19,w=2)
        l(6,9,16,11,16,13,15);l(2,14,19,17,18,20,17);l(4,10,23,15,24)
    elif k==162:
        # One broad sweeping hooked talon; intact tip and layered dull attachment.
        p(0,3,14,3,9,8,5,14,4,20,7,24,11,27,16,28,21,27,26,24,29,21,28,22,24,21,20,17,17,14,17,9,20,5,19)
        p(1,4,11,6,8,10,6,15,5,20,8,24,13,26,17,27,22,26,26,24,28,22,27,23,24,22,20,18,17,15,15,9,18,6,17)
        p(3,8,9,13,6,17,7,21,9,24,13,26,18,26,23,24,27,23,27,24,23,22,19,19,16,14,13,10,14)
        p(4,11,8,15,7,20,10,24,14,25,19,25,24,24,25,23,20,20,16,16,12,12,12)
        p(5,13,8,16,8,21,11,24,16,25,20,23,17,19,13,16,11,13,10)
        l(6,15,9,18,10,20,12,w=2);l(6,23,16,24,19)
        p(7,5,11,9,8,12,8,12,11,11,14,8,17,6,17)
        l(2,6,13,9,10,w=2);l(4,6,12,7,11)
    elif k==272:
        # Thin shed filaments fan from one root collar. Empty air separates all three tips.
        p(0,3,25,5,23,9,22,11,19,12,13,11,7,8,4,8,2,10,2,15,7,16,13,15,19,16,17,19,10,21,7,24,5,26,5,26,7,23,11,22,16,19,21,21,19,25,17,29,17,30,19,28,20,24,21,20,24,14,26,10,27,6,29,3,28)
        p(2,5,25,9,24,12,22,14,18,14,12,13,7,10,4,9,3,11,3,15,8,15,14,15,19,14,22,16,21,18,17,20,11,24,6,25,6,22,12,21,16,18,21,19,22,24,19,28,18,29,19,24,21,19,24,12,25,7,27,5,27)
        l(4,10,23,13,21,15,17,15,12,13,7,10,4,w=2)
        l(6,12,8,13,10,13,13,w=2)
        l(4,16,22,19,17,21,12,23,8,w=2)
        l(5,21,12,23,8,w=2);l(4,21,22,24,20,28,19,w=2)
        l(5,25,20,28,19)
        l(3,8,24,10,26,w=2);l(4,6,25,8,27,w=2);l(6,6,25,7,26)
    elif k==291:
        # Three wind-combed tips and hooked re-entrant curl, not a circular fireball.
        p(0,2,25,4,22,6,17,7,12,11,7,16,4,22,4,26,6,29,10,30,14,27,17,24,17,21,15,21,12,17,13,15,16,16,19,20,19,22,17,25,19,24,22,19,25,14,26,9,28,4,29,2,27)
        p(1,3,25,6,22,7,17,9,12,12,8,17,5,22,5,27,8,29,12,28,15,25,16,23,15,22,11,18,11,15,13,14,17,16,21,20,20,23,18,24,20,22,22,18,24,12,25,9,27,4,27)
        p(2,5,25,8,20,8,16,11,11,15,8,20,6,24,7,27,10,27,13,25,14,23,12,22,10,18,9,15,11,12,14,12,18,15,22,20,21,21,23,14,24,10,24,7,26)
        p(3,8,21,10,14,13,10,17,8,20,7,24,8,26,10,26,12,24,12,22,9,19,9,15,10,11,14,11,18,12,21,14,23,11,23,8,24,5,26)
        p(4,9,18,11,13,14,10,19,8,22,8,24,9,24,10,20,9,16,10,13,12,12,14,10,18)
        l(5,14,10,17,9,20,8,22,8,w=2);l(6,16,9,18,8)
        l(4,12,17,12,20,14,22,17,22,w=2)
    elif k==841:
        # Soaked cracked-charcoal clinker, one incandescent branching seam.
        p(0,2,20,4,15,4,11,8,8,12,8,15,3,19,2,21,6,24,5,28,10,28,14,30,17,29,23,25,26,20,28,12,28,8,26,3,26)
        p(1,3,20,5,16,5,12,8,9,12,9,15,5,19,3,21,8,24,7,27,10,27,15,29,18,28,22,24,25,20,27,12,27,8,25,4,25)
        p(2,6,12,10,10,13,10,17,8,20,10,19,14,15,15,11,15,8,17,5,16)
        p(2,21,9,24,8,26,11,26,14,22,15,20,13)
        p(2,6,21,10,18,14,18,18,19,21,16,27,16,28,19,25,22,23,24,19,24,17,26,12,26,8,24,5,24)
        p(3,7,20,10,17,14,16,18,15,20,15,23,12,25,12,26,15,24,18,23,19,25,21,23,23,20,22,17,22,14,25,12,25,13,22,10,22,8,23)
        p(4,9,19,12,18,16,17,20,16,24,14,25,15,21,18,20,20,23,21,22,22,20,21,17,21,14,24,13,23,14,21,11,21,9,22)
        l(6,11,20,16,19,21,17,24,15,w=2)
        l(5,18,20,21,20,22,21,w=2);l(5,16,19,15,22,w=2)
        l(7,15,19,18,18);l(2,7,13,10,11)
    else:
        # Heavy cooled plate with stepped low edge and fine red mineral seam, never a flame.
        p(0,2,15,6,10,12,9,16,6,21,6,25,8,29,9,30,13,29,17,27,20,27,23,21,26,15,26,12,24,7,24,3,21)
        p(1,3,16,7,11,13,10,16,7,21,7,25,9,29,10,29,13,28,16,26,18,26,22,20,25,15,25,12,23,8,23,4,21)
        p(2,4,15,8,12,13,11,17,8,21,8,25,10,28,10,28,13,25,15,23,16,20,19,15,20,11,18,8,19,5,18)
        p(3,6,15,9,12,14,12,18,9,21,9,22,11,20,13,16,13,13,16,10,16,7,17)
        p(3,22,12,27,11,27,12,24,14,22,16,19,17,18,17,20,14)
        l(4,8,14,12,13,15,13,18,11,w=2);l(4,23,12,26,11)
        l(5,5,19,9,21,13,21,17,23,22,22,25,19,w=2)
        l(6,7,20,11,21,15,21,17,22,20,22,w=2);l(7,12,21,15,21)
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
    for i,label in enumerate(('Dark','Light')):boards[i].save(out/f'Warm-Drops-Before-After-{label}.png')
    (out/'Warm-Drops-Witness.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','registry','output'):p.add_argument(name,type=Path)
    a=p.parse_args();build(a.archive,a.registry,a.output)
