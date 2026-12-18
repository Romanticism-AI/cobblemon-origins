"""Original linked-family study art; no drop rules or optional pack routing."""

DROP_STUDIES=(('basalt_knuckle',
  'Basalt Knuckle',
  ((0, 4, '..dd..ddd..dd...'),
   (0, 5, '.dlhddlhmddlhdd.'),
   (0, 6, '.dhlmlhlmlmhlmd.'),
   (0, 7, '.dlmlllmmlhlmmd.'),
   (0, 8, '.dmmallmllmmsmd.'),
   (0, 9, '..dmssamalsammd.'),
   (0, 10, '...ddmmassmsmdd.'),
   (0, 11, '......ddsmssmd..'),
   (0, 12, '.......dssmmd...'),
   (0, 13, '........dddd....')),
  {'a': '#77635a',
   'd': '#382e2c',
   'h': '#c4ac8c',
   'l': '#93816d',
   'm': '#6c6158',
   's': '#544743'},
  ('flint',)),
 ('rat_tail',
  'Rat Tail',
  ((0, 2, '.........ddddd..'),
   (0, 3, '.........dlhlsd.'),
   (0, 4, '..........dhlmd.'),
   (0, 5, '.........dlmdd..'),
   (0, 6, '........dlmd....'),
   (0, 7, '......ddlmd.....'),
   (0, 8, '....ddmldd......'),
   (0, 9, '...dlmmdd.......'),
   (0, 10, '..dlmdd.........'),
   (0, 11, '..dmd...d.......'),
   (0, 12, '..dlmd.ds.......'),
   (0, 13, '...dlmmmdd......'),
   (0, 14, '....ddddd.......')),
  {'d': '#432e48', 'h': '#cd9296', 'l': '#ab7584', 'm': '#875e75', 's': '#67485f'},
  ('lead',)),
 ('colored_feather',
  'Colored Feather',
  ((0, 2, '.........ddd....'),
   (0, 3, '........dhhld...'),
   (0, 4, '........dhlld...'),
   (0, 5, '.......dhcld....'),
   (0, 6, '.......dhbcdd...'),
   (0, 7, '......dblbbd....'),
   (0, 8, '......dclbmd....'),
   (0, 9, '......dmhsd.....'),
   (0, 10, '.....dmhsd......'),
   (0, 11, '.....dlhd.......'),
   (0, 12, '....dld.........'),
   (0, 13, '....ld..........'),
   (0, 14, '...ld...........')),
  {'b': '#777990',
   'c': '#ac9996',
   'd': '#43343d',
   'h': '#e6cba9',
   'l': '#cca483',
   'm': '#ac7666',
   's': '#725052'},
  ('feather',)),
 ('amber_plumage',
  'Amber Plumage',
  ((0, 3, '..dd....dd......'),
   (0, 4, '..dlhd.dqhdd.d..'),
   (0, 5, '..dlhqddqhlmdld.'),
   (0, 6, '...dmhqhllhmlmd.'),
   (0, 7, '...dmlhhllhlmd..'),
   (0, 8, '....dsmhllmhlmd.'),
   (0, 9, '.....dsmhlssmmd.'),
   (0, 10, '.....dbslmmmd...'),
   (0, 11, '......dslmmd....'),
   (0, 12, '.......dsmd.....'),
   (0, 13, '........dd......')),
  {'b': '#624147',
   'd': '#473130',
   'h': '#e4aa65',
   'l': '#cc884d',
   'm': '#a5623e',
   'q': '#edc986',
   's': '#784633'},
  ('rabbit_hide',)))


DROP_PROVENANCE={
 'basalt_knuckle': 'Archived Geodude Basalt Knuckle; historical echo_shard 430011 only.',
 'rat_tail': 'Archived Rattata Rat Tail; historical echo_shard 430021 only.',
 'colored_feather': 'Pidgey F004 Stage II approvedNotes; no runtime item ID established here.',
 'amber_plumage': 'Pidgey F004 Stage II approvedNotes; no runtime item ID established here.',
}


def render(output, vanilla=None):
    from hashlib import sha1
    from io import BytesIO
    import json
    from zipfile import ZipFile
    from PIL import Image
    from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

    output.mkdir()
    art={}
    for key,_,rows,palette,_ in DROP_STUDIES:
        im=glyph(rows,palette)
        if not connected(im):raise ValueError('disconnected shape '+key)
        im.save(output/(key+'_16.png'))
        art[key]=im
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not exact Java 1.21.1')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in DROP_STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,{},stock,slot,studies=DROP_STUDIES).save(output/'Drops-Native-Scale.png')
    (output/'Drop-Study-Identity.json').write_text(json.dumps({'studies':DROP_PROVENANCE,
       'assignedDropTable':False,'mounted':False,'activeDropClaim':False},indent=2)+'\n')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--vanilla',type=Path)
    a=p.parse_args();render(a.out,a.vanilla)
