"""Four independent literal inventory studies; do not bind historical Raven Down."""

MATERIAL_STUDIES=(('stormfern_fiber',
  'Stormfern Fiber',
  ((0, 2, '.....d....dd....'),
   (0, 3, '....dld..dhl....'),
   (0, 4, '....dmd.dlmd.d..'),
   (0, 5, '....dsddlmd.dm..'),
   (0, 6, '....dmddmd.dld..'),
   (0, 7, '....dmdmd.dmd...'),
   (0, 8, '....dlmmddld....'),
   (0, 9, '.....dmlmmmd....'),
   (0, 10, '.....dlmlmd.....'),
   (0, 11, '......dbpbd.....'),
   (0, 12, '.....dbpbd......'),
   (0, 13, '.....dslmd......'),
   (0, 14, '.....dd.d.......')),
  {'b': '#967951',
   'd': '#2c3731',
   'h': '#c0c281',
   'l': '#90a16c',
   'm': '#637856',
   'p': '#c9a66c',
   's': '#455643'},
  ('kelp',)),
 ('blackglass_copper',
  'Blackglass Copper',
  ((0, 2, '......dd........'),
   (0, 3, '.....dlmd.dd....'),
   (0, 4, '.....dmmddlld...'),
   (0, 5, '...ddmmmdmmd....'),
   (0, 6, '..dlmmlmlmmsd...'),
   (0, 7, '..dmmmslhmmsd...'),
   (0, 8, '..dmmmhcmmmsd...'),
   (0, 9, '..dmmhccrmsmd...'),
   (0, 10, '...dmccrsmmsd...'),
   (0, 11, '...dmsrrsmssd...'),
   (0, 12, '....dssssssd....'),
   (0, 13, '....dssddddd....'),
   (0, 14, '.....dd.........')),
  {'c': '#be7154',
   'd': '#242632',
   'h': '#e7a173',
   'l': '#6e6d77',
   'm': '#4b4957',
   'r': '#905142',
   's': '#35333f'},
  ('raw_copper',)),
 ('frostiron_ingot',
  'Frostiron Ingot',
  ((0, 4, '.....ddddddddd..'),
   (0, 5, '....dhhhhhhhld..'),
   (0, 6, '...dhhlllllllsd.'),
   (0, 7, '..dhlbbbllllsmd.'),
   (0, 8, '.dlllllllllsmmd.'),
   (0, 9, '.dmmmmmmmmmsmsd.'),
   (0, 10, '..dsssssssssmd..'),
   (0, 11, '...ddddddddddd..')),
  {'b': '#8099a5',
   'd': '#303846',
   'h': '#d1dfdf',
   'l': '#a0b2bc',
   'm': '#718298',
   's': '#4c5a6e'},
  ('iron_ingot',)),
 ('raven_down',
  'Raven Down',
  ((0, 2, '.......d........'),
   (0, 3, '.....ddhdd.d....'),
   (0, 4, '....dlhhlddld...'),
   (0, 5, '...dlhllldmmmd..'),
   (0, 6, '..dlhllmmllmmd..'),
   (0, 7, '..dmlmmmsmmmmd..'),
   (0, 8, '...dmmmsbbbbmd..'),
   (0, 9, '....dmmmmbbsd...'),
   (0, 10, '....dlsmmsd.....'),
   (0, 11, '.....dlmsd.d....'),
   (0, 12, '.....dsmddsd....'),
   (0, 13, '......ddssmd....'),
   (0, 14, '........dd......')),
  {'b': '#6c6788',
   'd': '#292b41',
   'h': '#acaabc',
   'l': '#7f8299',
   'm': '#585b76',
   's': '#40425a'},
  ('feather',)))


def render(output, stock_file=None, previous=None, archived=None):
    from PIL import Image
    from hashlib import sha1
    from io import BytesIO
    from zipfile import ZipFile
    from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

    output.mkdir()
    art={}
    old={}
    for ident,_,rows,palette,_ in MATERIAL_STUDIES:
        im=glyph(rows,palette)
        if not connected(im):raise ValueError('discontinuous '+ident)
        art[ident]=im
        im.save(output/(ident+'_16.png'))
        if ident=='raven_down':
            file,member=archived,'native16/701.png'
        else:
            n='origins_issued_materials' if ident=='frostiron_ingot' else 'origins_regional'
            file,member=previous,f'assets/{n}/textures/item/{ident}.png'
        if file:
            with ZipFile(file) as z:
                old[ident]=Image.open(BytesIO(z.read(member))).convert('RGBA').resize((16,16),Image.Resampling.NEAREST)
    stock=slot=None
    if stock_file:
        if sha1(stock_file.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not the exact Java client assets')
        with ZipFile(stock_file) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in MATERIAL_STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,old,stock,slot,studies=MATERIAL_STUDIES).save(output/'Materials-Native-Scale.png')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path

    p=ArgumentParser(description=__doc__)
    for name in ('out','stock','previous','archived'):
        p.add_argument('--'+name,type=Path,required=name=='out')
    args=p.parse_args()
    render(args.out,args.stock,args.previous,args.archived)
