"""Two authored bow endpoints and exact-sourced brace/pendant studies, with no routing."""

ACTION_STUDIES=(('windfeather_bow',
  'Windfeather Bow / Idle',
  ((0, 1, '.....dps........'),
   (0, 2, '.....qgmmd......'),
   (0, 3, '.....q.dgmd.....'),
   (0, 4, '.....q..dgmd....'),
   (0, 5, '.....q...dmd....'),
   (0, 6, '.....q...dvb....'),
   (0, 7, '.....q...dwd....'),
   (0, 8, '.....q...dwd....'),
   (0, 9, '.....q...dvb....'),
   (0, 10, '.....q..dgmd....'),
   (0, 11, '.....q.dgmd.....'),
   (0, 12, '.....q.gmd......'),
   (0, 13, '.....qgmd.......'),
   (0, 14, '.....dps........')),
  {'b': '#a98555',
   'd': '#303b38',
   'g': '#4a6658',
   'm': '#648a72',
   'p': '#aec7b0',
   'q': '#717f78',
   's': '#cbd7c6',
   'v': '#8b694c',
   'w': '#645145'},
  ('bow',)),
 ('windfeather_bow_pull2',
  'Windfeather Bow / Full Draw',
  ((0, 1, '......dps.......'),
   (0, 2, '......sgmmd.....'),
   (0, 3, '.....s..dgmd....'),
   (0, 4, '.....s...dgmd...'),
   (0, 5, '....s.....dmd...'),
   (0, 6, '....s.....dvb...'),
   (0, 7, '...s......dwd...'),
   (0, 8, '...s......dwd...'),
   (0, 9, '....s.....dvb...'),
   (0, 10, '....s....dgmd...'),
   (0, 11, '.....s..dgmd....'),
   (0, 12, '.....s.dgmd.....'),
   (0, 13, '......sgmmd.....'),
   (0, 14, '......dps.......')),
  {'b': '#a98555',
   'd': '#303b38',
   'g': '#4a6658',
   'm': '#648a72',
   'p': '#aec7b0',
   's': '#cbd7c6',
   'v': '#8b694c',
   'w': '#645145'},
  ('bow_pulling_2',)),
 ('frostiron_brace',
  'Frostiron Brace',
  ((0, 2, '.....dddddd.....'),
   (0, 3, '....dhhhlllldd..'),
   (0, 4, '...dhhllmmmbd...'),
   (0, 5, '..dhllmssdd.....'),
   (0, 6, '..dhlmmd........'),
   (0, 7, '..dlmld.........'),
   (0, 8, '..dlmld.........'),
   (0, 9, '..dlmmd.........'),
   (0, 10, '..dlmsdd...dd...'),
   (0, 11, '...dlmmbppppbd..'),
   (0, 12, '...dbmsspppppd..'),
   (0, 13, '....dddddddddd..')),
  {'b': '#d4a06a',
   'd': '#35414e',
   'h': '#cbdeda',
   'l': '#a4bec4',
   'm': '#7e9baa',
   'p': '#9f7854',
   's': '#596d7e'},
  ('iron_ingot',)),
 ('topknot_pendant',
  'Topknot Pendant',
  ((0, 1, '.......ddl......'),
   (0, 2, '.....dhl..md....'),
   (0, 3, '....dm.....md...'),
   (0, 4, '...dm.......md..'),
   (0, 5, '...dh.......sd..'),
   (0, 6, '....dl.....md...'),
   (0, 7, '.....dld..md....'),
   (0, 8, '.......dlmd.....'),
   (0, 9, '......dmldd.....'),
   (0, 10, '....ddmcppldd...'),
   (0, 11, '....dmprcpqmd...'),
   (0, 12, '....dmrppqqmd...'),
   (0, 13, '.....dmmrrmd....'),
   (0, 14, '.......dld......')),
  {'c': '#f2b2b4',
   'd': '#463229',
   'h': '#edd28d',
   'l': '#d7ab71',
   'm': '#a67b48',
   'p': '#c67d94',
   'q': '#5b344b',
   'r': '#8f4c6b',
   's': '#77553b'},
  ('gold_nugget',)))


ACTION_STUDIES += (('loom_bow',
  'Loom Bow / Idle',
  ((0, 1, '....sddd........'),
   (0, 2, '....sohodd......'),
   (0, 3, '....sdddodh.....'),
   (0, 4, '....s...doddd...'),
   (0, 5, '....s....drod...'),
   (0, 6, '....s....dgod...'),
   (0, 7, '....s....dgvd...'),
   (0, 8, '....s....dgvd...'),
   (0, 9, '....s....dgod...'),
   (0, 10, '....s....drod...'),
   (0, 11, '....s...doddd...'),
   (0, 12, '....sdddodh.....'),
   (0, 13, '....sooodd......'),
   (0, 14, '....sddd........')),
  {'d': '#392a33',
   'g': '#624656',
   'h': '#db9f56',
   'o': '#a87345',
   'r': '#794b39',
   's': '#cbcab1',
   'v': '#a58aaa'},
  ('bow',)),
 ('loom_bow_pull2',
  'Loom Bow / Full Draw',
  ((0, 3, '....sddddd......'),
   (0, 4, '...ssohooodd....'),
   (0, 5, '...sdrrddgodd...'),
   (0, 6, '..ss.....dgod.l.'),
   (0, 7, '..s......dgvdll.'),
   (0, 8, '.ssaaaaaaaaaall.'),
   (0, 9, '..s......dgvdll.'),
   (0, 10, '..ss.....dgod.l.'),
   (0, 11, '...sdrrddgodd...'),
   (0, 12, '...ssooooddd....'),
   (0, 13, '....sddddd......')),
  {'a': '#ad97a7',
   'd': '#392a33',
   'g': '#624656',
   'h': '#db9f56',
   'l': '#ddddc4',
   'o': '#a87345',
   'r': '#794b39',
   's': '#cbcab1',
   'v': '#a58aaa'},
  ('bow_pulling_2',)))


ACTION_SOURCE={
 'windfeather_bow':'Windfeather Bow CMD 423202, exact reviewed overlay idle; no model selector change.',
 'windfeather_bow_pull2':'Same item, existing reviewed pull2 endpoint at pull >= 0.9; no intermediate state or runtime change.',
 'frostiron_brace':'Iron ingot CMD 423240, exact private OFF Blacksmith output.',
 'topknot_pendant':'Stage II F002 approved necklace design, no runtime CMD inferred.',
 'loom_bow':'Archived Galvantula Loom, bow CMD 421807 default. No mount, evolved bond or current alias.',
 'loom_bow_pull2':'Same archived bow at pulling=1 and pull>=0.9; intermediate archive not revised.',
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
    for ident,_,rows,pal,_ in ACTION_STUDIES:
        im=glyph(rows,pal)
        if not connected(im,allow_diagonal=ident=='windfeather_bow_pull2'):
            raise ValueError('discontinuous state: '+ident)
        im.save(output/(ident+'_16.png'));art[ident]=im
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not exact Java 1.21.1')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in ACTION_STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,{},stock,slot,studies=ACTION_STUDIES).save(output/'Action-States-Native-Scale.png')
    (output/'Action-Study-Identity.json').write_text(json.dumps({'studies':ACTION_SOURCE,
      'mounted':False,'selectorChanges':False,'registeredNewState':False},indent=2)+'\n')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--vanilla',type=Path)
    a=p.parse_args();render(a.out,a.vanilla)
