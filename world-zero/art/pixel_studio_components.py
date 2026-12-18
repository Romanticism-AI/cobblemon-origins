"""Literal native workshop-component pixel studies; no binding here."""

COMPONENT_STUDIES=(('blackglass_rivet',
  'Blackglass Rivet',
  ((0, 2, '......dddd......'),
   (0, 3, '.....dlhhld.....'),
   (0, 4, '....dlhhllmd....'),
   (0, 5, '....dhlllmmmd...'),
   (0, 6, '....dmmmmsmmd...'),
   (0, 7, '.....dddlddd....'),
   (0, 8, '.......dlmsd....'),
   (0, 9, '.......dlmsd....'),
   (0, 10, '.......dlmsd....'),
   (0, 11, '.......dmsd.....'),
   (0, 12, '.......dmsd.....'),
   (0, 13, '.......dqd......'),
   (0, 14, '........d.......')),
  {'d': '#413037',
   'h': '#e8af83',
   'l': '#c28162',
   'm': '#9f6050',
   'q': '#5a5260',
   's': '#6c4546'},
  ('copper_ingot',)),
 ('stillwing_repair_kit',
  'Stillwing Repair Kit',
  ((0, 2, '....ddd.........'),
   (0, 3, '...dhbhd........'),
   (0, 4, '...dhbbad.......'),
   (0, 5, '....dhbaad.dd...'),
   (0, 6, '...ddsaaddmld...'),
   (0, 7, '..dlssssaamlmdd.'),
   (0, 8, '.dlmsmdmmdmllmd.'),
   (0, 9, '.dlslllllllllmd.'),
   (0, 10, '.dmmmmmmmmmmmmd.'),
   (0, 11, '.dmmmmmppmmmsmd.'),
   (0, 12, '..dsssmmldmmmdd.'),
   (0, 13, '...dddddddddddd.')),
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
  ((0, 3, '.........dd.....'),
   (0, 4, '.......ddhld....'),
   (0, 5, '.....ddhllmd....'),
   (0, 6, '...ddlwwwmmdd...'),
   (0, 7, '..dlwwwwmsmmd...'),
   (0, 8, '..dlwwwmssmmd...'),
   (0, 9, '..dmmssswlmsd...'),
   (0, 10, '..dssslwwmsdd...'),
   (0, 11, '...dqsmmmssdd...'),
   (0, 12, '...dqqssssdd....'),
   (0, 13, '....ddd.dd......')),
  {'d': '#344234',
   'h': '#c7c99d',
   'l': '#96a572',
   'm': '#647f58',
   'q': '#515751',
   's': '#4e634c',
   'w': '#7a9b8b'},
  ('dried_kelp',)))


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
