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
   'd': '#1d2a22',
   'h': '#c0c281',
   'l': '#90a16c',
   'm': '#637856',
   'p': '#c9a66c',
   's': '#455643'},
  ('kelp',)),
 ('blackglass_copper',
  'Blackglass Copper',
  ((0, 2, '....ddd.........'),
   (0, 3, '...dllmd..dd....'),
   (0, 4, '...dmllmddlld...'),
   (0, 5, '..dlmmllsdldmmd.'),
   (0, 6, '..dmmlldllmdssd.'),
   (0, 7, '.dlmsdmdmmrmsd..'),
   (0, 8, '.dmssdmdmhrssd..'),
   (0, 9, '.dmsddmhhcrssd..'),
   (0, 10, '..dmsdcrcsrssd..'),
   (0, 11, '..dsscccssmssd..'),
   (0, 12, '...ddrssmmssd...'),
   (0, 13, '.....dssmssd....'),
   (0, 14, '.......ddd......')),
  {'c': '#c28b63',
   'd': '#383d51',
   'h': '#e0ad79',
   'l': '#95a0ab',
   'm': '#687385',
   'r': '#96664e',
   's': '#50576e'},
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
  ((11,2,'dd'),
   (8,3,'ddlhdd'),
   (6,4,'ddhlhlmd'),
   (5,5,'dlhlhlmmd'),
   (4,6,'ldhlhllmmd'),
   (4,7,'dlhhlmmsd'),
   (3,8,'ddlhlmmsd'),
   (3,9,'dhhlmssd'),
   (4,10,'dhllssd'),
   (2,11,'dddhmsd'),
   (3,12,'dlhmd'),
   (3,13,'dqld'),
   (2,14,'dd')),
  {'d': '#3c405c',
   'h': '#acaecc',
   'l': '#8491b0',
   'm': '#636d90',
   'q': '#706683',
   's': '#515677'},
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
