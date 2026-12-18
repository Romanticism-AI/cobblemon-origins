"""Two hand-pixeled ORIGINS inventory studies; no resource-pack binding."""
from argparse import ArgumentParser
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageColor

# Each run starts at its authored x, y. Every character is one opaque pixel.
# There are no brushes, gradients, resizing steps, procedural shading masks,
# stock color samples or borrowed silhouettes in the exported art.
CAKE=(
 (6,3,"nnnn"),
 (4,4,"nmmmhmnn"),
 (2,5,"nmmhhhhmmmnn"),
 (1,6,"nmmhhmhmhmmmn"),
 (1,7,"nmmhmmmmmmnnnd"),
 (1,8,"dmmnnmcccssssd"),
 (1,9,"dsccppccssmnd"),
 (1,10,"dscppccsssmdd"),
 (2,11,"dcccsccssmdd"),
 (3,12,"ddsssssddd"),
 (5,13,"dddddd"),
)
CAKE_COLORS=dict(d='#572817',n='#863c1d',m='#bd6d29',h='#e69645',
                 s='#c58b51',c='#efd08b',p='#fff0b2')

FITTING=(
 (4,3,"ddddddd"),
 (3,4,"dpppphhddb"),
 (2,5,"dphhmmmmdeeb"),
 (2,6,"dhmmmmmvdbbb"),
 (2,7,"dmmddvwd"),
 (2,8,"dmmvvd"),
 (2,9,"dmhwwd"),
 (2,10,"dmhmmmd"),
 (2,11,"dmhhmmmmmdebb"),
 (3,12,"ddmmmmmdmbbb"),
 (5,13,"ddddddddd"),
)
FITTING_COLORS=dict(d='#512a20',m='#ad5433',h='#e5844e',p='#ffc285',
                    b='#485054',e='#93938a',v='#46766b',w='#8caaa0')


# Independently drawn material and jewelry studies, also literal source pixels.
CHOKER=((0, 2, '..oo............'),
 (0, 3, '..hs......oo....'),
 (0, 4, '..pso....oho....'),
 (0, 5, '..ohp....hps....'),
 (0, 6, '..oph....spo....'),
 (0, 7, '..opho..ohso....'),
 (0, 8, '...osp..pso.....'),
 (0, 9, '...papopsp......'),
 (0, 10, '...dhrdodpp.....'),
 (0, 11, '....drdrdaoo....'),
 (0, 12, '.....odardr.....'),
 (0, 13, '......odrao.....'),
 (0, 14, '.......oo.......'))
CHOKER_COLORS={'a': '#df8591',
 'd': '#542937',
 'h': '#917289',
 'o': '#241d29',
 'p': '#66526b',
 'r': '#9e455e',
 's': '#4e4056'}
TIMBER=((0, 3, '...DD.....D.....'),
 (0, 4, '..DBBD...DBD....'),
 (0, 5, '.DBBBMDDDMBBD...'),
 (0, 6, '.DMBBBBBMMBDWWD.'),
 (0, 7, '.DBMMBBBMMMDCWD.'),
 (0, 8, '.DMMMMMMMMDHCWD.'),
 (0, 9, '..DSSMMMMMDSWWD.'),
 (0, 10, '...DSSSSMDSCSD..'),
 (0, 11, '....DDDDDDDSD...'),
 (0, 12, '..........DD....'))
TIMBER_COLORS={'B': '#817063',
 'C': '#b18c62',
 'D': '#322a28',
 'H': '#efcf9b',
 'M': '#62544c',
 'S': '#473c37',
 'W': '#d8b886'}

STUDIES=(('trail_cake','Trail Cake',CAKE,CAKE_COLORS,('pumpkin_pie','cookie')),
         ('cistern_fitting','Cistern Fitting',FITTING,FITTING_COLORS,('copper_ingot','shears')),
         ('hushbead_choker','Hushbead Choker',CHOKER,CHOKER_COLORS,('lead','beetroot')),
         ('frostpine_timber','Frostpine Timber',TIMBER,TIMBER_COLORS,('stick','charcoal')))
STOCK_SHA='30c73b1c5da787909b2f73340419fdf13b9def88'


def glyph(rows, colors):
    img=Image.new('RGBA',(16,16))
    seen=set()
    palette={code:ImageColor.getrgb(value)+(255,) for code,value in colors.items()}
    for x,y,run in rows:
        if not (0<=x<16 and 0<=y<16 and x+len(run)<=16) or y in seen:
            raise ValueError('an authored row is outside the native sprite or repeated')
        seen.add(y)
        for offset,c in enumerate(run):
            if c!='.':img.putpixel((x+offset,y),palette[c])
    return img


def connected(im):
    opaque={(x,y) for x in range(16) for y in range(16) if im.getpixel((x,y))[3]==255}
    found={next(iter(opaque))}; q=list(found)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            p=(a,b)
            if p in opaque and p not in found:found.add(p);q.append(p)
    return opaque==found


def proof_board(assets,before,stock=None,slot=None,*,studies=STUDIES):
    columns=3 if len(studies)==3 else 2
    rows=(len(studies)+columns-1)//columns
    height=382+(rows-1)*255
    out=Image.new('RGB',(22+419*columns,height),'#20292b')
    d=ImageDraw.Draw(out)
    try:
        bold=ImageFont.truetype('DejaVuSans-Bold.ttf',21)
        name=ImageFont.truetype('DejaVuSans-Bold.ttf',13)
        body=ImageFont.truetype('DejaVuSans.ttf',13)
    except OSError:
        bold=name=body=ImageFont.load_default()
    d.text((28,19),'ORIGINS | Estudios de sprites para inventario',fill='#f4e7cc',font=bold)
    d.text((28,54),'Dibujados en la cuadrícula de 16 × 16. Mismos píxeles en ambas escalas.',
           fill='#c1cfcc',font=body)
    for i,(ident,label,_,_,refs) in enumerate(studies):
        x,y=29+i%columns*419,88+i//columns*255
        d.rounded_rectangle((x,y,x+384,y+242),radius=10,fill='#2a3739')
        d.text((x+15,y+13),label,fill='#f5e4c9',font=name)
        d.text((x+17,y+44),'Anterior' if ident in before else 'Silueta',fill='#b8c9c6',font=body)
        d.text((x+111,y+44),'Redibujado',fill='#b8c9c6',font=body)
        d.text((x+219,y+44),'Tamaño real',fill='#b8c9c6',font=body)
        for j,(bg,edge) in enumerate((('#8b8b8b','#c8c8c8'),('#2f3536','#5e6969'))):
            yy=y+64+j*79
            first=before.get(ident)
            if first is None:
                first=Image.new('RGBA',(16,16),'#dfded3' if j else '#2c2e34')
                first.putalpha(assets[ident].getchannel('A'))
            for xx,src in ((x+18,first),(x+111,assets[ident])):
                d.rounded_rectangle((xx-1,yy-1,xx+66,yy+66),radius=4,fill=bg,outline=edge)
                pic=src.resize((64,64),Image.Resampling.NEAREST)
                out.paste(pic,(xx+1,yy+1),pic)
            for rep in range(1+len(refs) if stock else 1):
                xx=x+221+24*rep
                d.rectangle((xx-1,yy+22,xx+16,yy+39),fill=bg,outline=edge)
                if rep==0:
                    im=assets[ident]
                else:
                    im=stock[refs[rep-1]]
                if j==0 and slot is not None:
                    out.paste(slot,(xx-1,yy+22),slot)
                out.paste(im,(xx,yy+23),im)
            if stock:
                d.text((x+218,yy+42),'Nuevo + referencia vanilla' if len(refs)==1 else
                       'Nuevo + dos referencias vanilla',fill='#d3d8d3',font=ImageFont.load_default())
        d.text((x+17,y+222),'Sin suavizado ni recolor automático',fill='#bdcbc8',font=body)
    d.text((29,height-33),'Comparación de arte; no es una captura de Minecraft ni un pack instalado.',fill='#b5c2bf',font=body)
    return out


def bake(out, workshop=None, fitting=None, vanilla=None, bond=None):
    out.mkdir()
    handmade={}
    for key,_,pattern,palette,_ in STUDIES:
        im=glyph(pattern,palette)
        if not connected(im):raise ValueError('floating pixel component in '+key)
        handmade[key]=im
        im.save(out/f'{key}_16.png')
    before={}
    for key,pack,asset in (
        ('trail_cake',workshop,'assets/origins_moraine_art/textures/item/meltwater_cake.png'),
        ('cistern_fitting',fitting,'assets/origins_cistern_fitting/textures/item/cistern_fitting_icon.png'),
        ('hushbead_choker',bond,'F015-hushbead-choker/icons/hushbead_choker_16.png'),
        ('frostpine_timber',workshop,'assets/origins_stillwing/textures/item/frostpine_timber.png'),
    ):
        if pack:
            with ZipFile(pack) as z:
                candidates=[n for n in z.namelist() if n.endswith('.png') and '/textures/item/' in n and
                            key.split('_')[-1] in n]
                if asset not in z.namelist() and len(candidates)!=1:
                    raise ValueError('choose exact previously exported '+key)
                im=Image.open(BytesIO(z.read(asset if asset in z.namelist() else candidates[0]))).convert('RGBA')
                before[key]=im.resize((16,16),Image.Resampling.NEAREST)
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not official Java 1.21.1 client artwork')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(handmade,before,stock,slot).save(out/'Pixel-Studio-Native-Scale.png')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('out','workshop','fitting','vanilla','bond'):
        p.add_argument('--'+n,type=Path,required=n=='out')
    a=p.parse_args();bake(a.out,a.workshop,a.fitting,a.vanilla,a.bond)
