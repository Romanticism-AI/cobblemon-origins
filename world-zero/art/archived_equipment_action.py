"""Retained Galvantula/Blastoise item action redraw. Loose art only."""
from pathlib import Path
from PIL import Image, ImageDraw
from io import BytesIO
import hashlib
import argparse
import json
import zipfile

PINS=('9bf1e015b1e38c13dac3c2cd860cfc0834e06018b9c8a6b4dd40ddd447623477',
      '75ae473ef582fc085d614fd217d8aa857f95b07e7250ff1331e09020ccd388ab')
STEMS=('421807','loom_pull0','loom_pull1','loom_pull2','421803')
MODELS=('loom','loom_pull0','loom_pull1','loom_pull2','breakwater','breakwater_block')
TEX='assets/origins_rpg/textures/item/equip/'
# top, draw midpoint, bottom, head centre. Coordinates on a 16-pixel grid.
POSES=(((5,1),(5,8),(5,14),None),((5,1),(4,8),(5,14),(12,7)),
       ((5,2),(2,8),(4,13),(13,8)),((4,3),(1,8),(4,12),(13,9)))
SILK='#b5ab8e'
HEAD='#bda4d1'
def sha(b): return hashlib.sha256(b).hexdigest()

def stair(a,b):
    x,y=a; X,Y=b; dx=abs(X-x);dy=abs(Y-y)
    rx=1 if X>x else -1;ry=1 if Y>y else -1
    err=dx-dy
    yield x,y
    while (x,y)!=(X,Y):
        e=2*err
        if e>-dy and x!=X: err-=dy; x+=rx; yield x,y
        if e<dx and y!=Y: err+=dx; y+=ry; yield x,y

def bow(frame):
    im=Image.new('RGBA',(16,16))
    d=ImageDraw.Draw(im)
    top,pull,base,head=POSES[frame]
    core=[(9,7),(10,7),(10,9),(9,10),(8,9),(8,8)]
    t=(
        [(5,1),(7,1),(10,2),(12,4),(11,6),(10,7),(8,7),(9,5),(9,4),(7,3),(5,3)],
        [(5,1),(7,1),(10,2),(12,4),(11,6),(10,7),(8,7),(9,5),(9,4),(7,3),(5,3)],
        [(5,2),(8,2),(11,3),(12,4),(11,6),(10,7),(8,7),(9,5),(8,4),(6,4),(5,3)],
        [(4,3),(7,3),(10,3),(12,4),(12,5),(10,7),(8,7),(9,5),(6,5),(4,4)],
    )[frame]
    b=(
        [(8,9),(10,9),(12,11),(11,12),(8,14),(5,14),(5,12),(7,12),(9,10)],
        [(8,9),(10,9),(12,11),(11,12),(8,14),(5,14),(5,12),(7,12),(9,10)],
        [(8,9),(10,9),(12,11),(11,12),(8,13),(4,13),(4,12),(7,11),(9,10)],
        [(8,9),(10,9),(12,10),(12,11),(9,12),(4,12),(4,11),(7,10),(9,10)],
    )[frame]
    for limb in (t,b):
        d.polygon(limb,fill='#955a41',outline='#362737')
    d.line([(top[0]+1,top[1]+1),(8,top[1]+1),(10,top[1]+2)],fill='#d19458')
    d.line([(base[0]+1,base[1]-1),(7,base[1]-1),(10,base[1]-2)],fill='#c27c49')
    d.point((11,4),'#b8855f');d.point((11,11),'#ab7251')
    d.polygon(core,fill='#5d466b',outline='#3c2a46')
    d.line([(10,6),(10,7)],fill='#9880a6');d.point((9,9),'#8a729d')
    if head is not None:
        hx,hy=head
        # Game glyph: a little lavender diamond, not a realistic projectile.
        d.line([pull,(hx-2,hy)],fill='#96735c')
        d.polygon([(hx-1,hy-1),(hx,hy-1),(hx+1,hy),(hx,hy+1),(hx-1,hy+1),(hx-1,hy)],fill=HEAD)
        d.point((hx,hy), '#f1d9dd')
    for pt in (*stair(top,pull),*stair(pull,base)): d.point(pt,SILK)
    im=im.resize((32,32),Image.Resampling.NEAREST)
    d=ImageDraw.Draw(im)
    # These one-pixel accents do not replace the structural 16px clusters.
    for q in [(21,9),(22,10),(17,22),(15,24)]:
        if im.getpixel(q)[3]: d.point(q,'#a9744e')
    return im

def shield():
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    c=['#253139','#354d55','#466b72','#62898a','#8faaa0','#67513f','#9c9675','#c6b38b','#e5d1a0','#a4b8aa','#577079']
    def p(i,*xy):d.polygon(list(zip(xy[::2],xy[1::2])),fill=c[i])
    def l(i,*xy,w=1):d.line(list(zip(xy[::2],xy[1::2])),fill=c[i],width=w)
    # The broad upper shell lobs support an asymmetric lower rim with old chips.
    p(0,2,9,7,5,13,2,20,2,27,6,30,12,29,19,25,25,19,29,14,30,8,27,3,22,2,17)
    p(6,3,10,8,6,14,3,20,3,26,7,28,11,27,14,29,14,28,19,24,24,19,28,15,29,9,26,4,22,3,16)
    p(7,4,10,9,6,14,4,20,4,25,7,27,11,26,14,28,15,26,20,22,24,17,27,14,27,10,24,7,24,5,20,4,16)
    p(1,6,11,9,8,15,5,20,5,24,8,26,12,25,19,21,23,16,26,12,24,8,22,6,18)
    p(3,7,12,10,9,14,7,17,10,14,15,9,17,7,16)
    p(4,8,11,13,8,15,8,12,10,11,12,7,14)
    p(2,16,5,20,6,24,9,23,12,17,10,15,7)
    p(3,18,6,22,8,23,10,20,9)
    p(2,15,16,18,12,23,13,24,17,21,22,17,24,14,22)
    p(3,16,16,18,13,22,14,23,16,19,17,17,19,15,19)
    p(2,7,18,12,17,14,20,13,23,9,21)
    l(8,4,11,8,7,12,5,w=2);l(8,15,4,19,4,22,6,w=2)
    l(8,5,18,6,20,9,23);l(7,18,27,21,25,23,23,w=2)
    l(5,26,17,26,19,24,21);l(5,10,25,13,27,w=2)
    l(9,9,12,11,10,13,10);l(9,18,15,20,15);l(10,19,21,22,18)
    return im

def read(p): return json.loads(p)
def evidence(z):
    selectors={}
    for carrier,cmd in [('bow',421807),('shield',421803)]:
        j=read(z.read(f'assets/minecraft/models/item/{carrier}.json'))
        selectors[carrier]=[x for x in j['overrides'] if x['predicate'].get('custom_model_data')==cmd]
    assert [x['model'] for k in selectors for x in selectors[k]]==['origins_rpg:item/'+m for m in MODELS]
    models=[read(z.read(f'assets/origins_rpg/models/item/{m}.json')) for m in MODELS]
    expected=['origins_rpg:item/equip/'+s for s in (*STEMS,STEMS[-1])]
    assert [m['textures']['layer0'] for m in models]==expected
    assert models[-1]['display']!=models[-2]['display']
    return {'owner_selectors':selectors,'models':dict(zip(MODELS,expected)),
            'identical_shield_texture_state_dispatch_kept':True,
            'shield_firstperson_righthand':{k:m['display']['firstperson_righthand'] for k,m in zip(MODELS[-2:],models[-2:])}}

def scale(im,n):return im.resize((n,n),Image.Resampling.NEAREST)

def build(old,models,out):
    if tuple(sha(x.read_bytes()) for x in (old,models))!=PINS: raise ValueError('Unrecognized archived artifacts')
    with zipfile.ZipFile(old) as z:
        originals=[z.read(TEX+x+'.png') for x in STEMS]
    with zipfile.ZipFile(models) as z:
        proof=evidence(z)
        assert [Image.open(BytesIO(b)).convert('RGBA').tobytes() for b in originals]==[Image.open(BytesIO(z.read(TEX+x+'.png'))).convert('RGBA').tobytes() for x in STEMS]
    out.mkdir()
    (out/'loose-textures').mkdir()
    board=Image.new('RGB',(805,310),'#222831')
    blind=Image.new('RGB',(805,130),'#222831')
    names=['LOOM / IDLE','LOOM / EARLY','LOOM / DRAW','LOOM / FULL','BREAKWATER / BOTH']
    nd=ImageDraw.Draw(board)
    for i,(stem,prev) in enumerate(zip(STEMS,originals)):
        im=bow(i) if i<4 else shield()
        native=scale(im,16)
        im.save(out/'loose-textures'/f'{stem}.png')
        proof.setdefault('art',{})[stem]={'path':TEX+stem+'.png','old_sha256':sha(prev),'new_sha256':sha((out/'loose-textures'/f'{stem}.png').read_bytes())}
        x=i*161
        nd.text((x+6,10),names[i],fill='#dae2df')
        for y,src in [(32,Image.open(BytesIO(prev)).convert('RGBA')),(173,im)]:
            for xx,yy,p in [(x+8,y,scale(src,96)),(x+108,y+20,scale(scale(src,16),48)),(x+126,y+76,scale(src,16))]:
                board.paste(p,(xx,yy),p)
        for xx,yy,p in [(x+8,9,scale(im,96)),(x+108,29,scale(native,48)),(x+126,85,native)]:
            blind.paste(p,(xx,yy),p)
        nd.text((x+8,133),'ARCHIVE 32 / 16',fill='#929ca9')
        nd.text((x+8,277),'REDRAW  32 / 16',fill='#929ca9')
    board.save(out/'Legacy-Action-Before-After.png')
    blind.save(out/'Legacy-Action-Blind.png')
    (out/'Legacy-Action-Witness.json').write_text(json.dumps(proof,indent=2)+'\n')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('historical_art','historical_models','out'):cli.add_argument(name,type=Path)
    args=cli.parse_args();build(args.historical_art,args.historical_models,args.out)
