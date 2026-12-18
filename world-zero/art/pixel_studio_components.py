"""Literal native workshop-component pixel studies; no binding here."""

COMPONENT_STUDIES=(('blackglass_rivet',
  'Blackglass Rivet',
  ((4, 3, 'ddddddddd'),
   (3, 4, 'dhhhhllllmd'),
   (3, 5, 'dllllmmmmmd'),
   (3, 6, 'dmmmmsssssd'),
   (4, 7, 'dddddddddd'),
   (6, 8, 'dhlmsd'),
   (6, 9, 'dlmmsd'),
   (6, 10, 'dlmmsd'),
   (6, 11, 'dmmsqd'),
   (6, 12, 'dsmqqd'),
   (6, 13, 'dddddd')),
  {'d': '#352228',
   'h': '#e8af83',
   'l': '#c28162',
   'm': '#9f6050',
   'q': '#5a5260',
   's': '#6c4546'},
  ('copper_ingot',)),
 ('stillwing_repair_kit',
  'Stillwing Repair Kit',
  ((4, 2, 'ddd'),
   (3, 3, 'dhbdd'),
   (3, 4, 'dhbhad'),
   (4, 5, 'dhhaad..dd'),
   (4, 6, 'dbaaad.dhpmd'),
   (3, 7, 'ddaaddhpmmdd'),
   (2, 8, 'dllsaddpmdld'),
   (1, 9, 'dlsssaapdsllmd'),
   (1, 10, 'dlllssssllllmd'),
   (1, 11, 'dmdmmmppmmdmmd'),
   (1, 12, 'dmdmmmppmmdmmd'),
   (2, 13, 'dmdssssssmdmd'),
   (3, 14, 'dddddddddddd')),
  {'a': '#576371',
   'b': '#8896a1',
   'd': '#322930',
   'h': '#beccc9',
   'l': '#bd8960',
   'm': '#8e624c',
   'p': '#d5b076',
   's': '#62463d'},
  ('brush',)),
 ('stormfern_wrap',
  'Stormfern Wrap',
  ((0, 4, '.......ddddddd..'),
   (0, 5, '....dddhhhhhhd..'),
   (0, 6, '...dlmdhllgldd..'),
   (0, 7, '..dhlsmhmlgmlmd.'),
   (0, 8, '..dlgslhmlgmmsd.'),
   (0, 9, '..dlvslhmlgmsd..'),
   (0, 10, '..dhldllmlvsd...'),
   (0, 11, '...dlhmmssddd...'),
   (0, 12, '....dddddd......')),
  {'d': '#3d3a2f',
   'g': '#596a50',
   'h': '#e1d6af',
   'l': '#c6bb90',
   'm': '#a89c74',
   's': '#766a4d',
   'v': '#889679'},
  ('paper',)),
 ('reedlock_poultice',
  'Reedlock Poultice',
  ((6, 3, 'ddddd'),
   (4, 4, 'ddqhhhdd'),
   (3, 5, 'dqhhhlhhdd'),
   (2, 6, 'dqhhlwwlqdd'),
   (2, 7, 'dhhlwmmwqmd'),
   (2, 8, 'dhhwmsswmsdd'),
   (2, 9, 'dqhwwmssshhdd'),
   (2, 10, 'dqhqhmqhhqlhd'),
   (3, 11, 'dqhhqqqlhlqd'),
   (4, 12, 'ddqhhqqlsqdd'),
   (6, 13, 'ddddddd')),
  {'d': '#374047',
   'h': '#d8d1a4',
   'l': '#9aaa7b',
   'm': '#4f7654',
   'q': '#9c9979',
   's': '#435e4d',
   'w': '#7f9d74'},
  ('rabbit_hide',)))


def render(output, vanilla=None, prior=None, review=None):
    from zipfile import ZipFile
    from io import BytesIO
    from hashlib import sha1
    from PIL import Image
    from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

    output.mkdir()
    art={}
    old={}
    for key,_,rows,palette,_ in COMPONENT_STUDIES:
        im=glyph(rows,palette)
        if not connected(im):raise ValueError('disconnected shape '+key)
        im.save(output/(key+'_16.png'))
        art[key]=im
        if key=='stillwing_repair_kit':
            archive=review or prior
            member='assets/origins_stillwing/textures/item/stillwing_repair_kit.png'
        else:
            archive=prior
            member=f'assets/origins_issued_materials/textures/item/{key}.png'
        if archive:
            with ZipFile(archive) as z:
                if member not in z.namelist() and key=='stillwing_repair_kit':
                    q=[m for m in z.namelist() if m.endswith('/stillwing_repair_kit.png') and 'textures/item/' in m]
                    if len(q)!=1:raise ValueError('expected one reviewed repair kit icon')
                    member=q[0]
                old[key]=Image.open(BytesIO(z.read(member))).convert('RGBA').resize((16,16),Image.Resampling.NEAREST)
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not official Java 1.21.1')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in COMPONENT_STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,old,stock,slot,studies=COMPONENT_STUDIES).save(output/'Components-Native-Scale.png')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    for k in ('out','vanilla','prior','review'):p.add_argument('--'+k,type=Path,required=k=='out')
    a=p.parse_args();render(a.out,a.vanilla,a.prior,a.review)
