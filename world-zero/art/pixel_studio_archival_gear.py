"""Four historical idle equipment icons; no current variant or mesh assignment."""

ARCHIVAL_GEAR=(('wading_boots',
  'Wading Boots',
  ((0, 3, '...dddd.........'),
   (0, 4, '..dhhhd..dddd...'),
   (0, 5, '..dordd.dhhyhd..'),
   (0, 6, '..dcrdd.dorrdd..'),
   (0, 7, '..dcctd.dlcrld..'),
   (0, 8, '..dscdd.dlcctd..'),
   (0, 9, '.ddscdd.dlctdd..'),
   (0, 10, '.dssctd.dlscdd..'),
   (0, 11, '.dlrrld.ddsctd..'),
   (0, 12, '..dddd..dssctdd.'),
   (0, 13, '........dlrrrld.'),
   (0, 14, '.........ddddd..')),
  {'c': '#44706e',
   'd': '#2c2931',
   'h': '#eda45e',
   'l': '#49323b',
   'o': '#b46335',
   'r': '#774634',
   's': '#71a18c',
   't': '#293d41',
   'y': '#ffcb79'},
  ('iron_boots',)),
 ('dune_hauberk',
  'Dune Hauberk',
  ((0, 2, '..ddd......ddd..'),
   (0, 3, '.dghgdd..ddghgd.'),
   (0, 4, '.dgsgsddddsgsgd.'),
   (0, 5, '.dmdsgppgpsdbud.'),
   (0, 6, '.dddghgbgbgddd..'),
   (0, 7, '...dgssgssbd....'),
   (0, 8, '...dbghgbgbd....'),
   (0, 9, '...dgbsgssbd....'),
   (0, 10, '...dbghgbgbd....'),
   (0, 11, '...dbssbssbd....'),
   (0, 12, '...duphppuudd...'),
   (0, 13, '....dddddddd....')),
  {'b': '#a66d3b',
   'd': '#352b28',
   'g': '#e0ae65',
   'h': '#f5ca80',
   'm': '#79533a',
   'p': '#aa805c',
   's': '#cb9050',
   'u': '#504036'},
  ('chainmail_chestplate',)),
 ('thermal_mantle',
  'Thermal Mantle',
  ((0, 2, '.....ddddd......'),
   (0, 3, '...ddriirdd.....'),
   (0, 4, '..drcrddrcrd....'),
   (0, 5, '..drhdhhdhrd....'),
   (0, 6, '..dmrcrircmd....'),
   (0, 7, '..dmrriirrmd....'),
   (0, 8, '..dmrrittmmd....'),
   (0, 9, '..dmritatrmd....'),
   (0, 10, '..dritaatrrmd...'),
   (0, 11, '.drrmtaatirmd...'),
   (0, 12, '.drmddaddtmd....'),
   (0, 13, '.dmd..d..ddd....'),
   (0, 14, '..d.............')),
  {'a': '#4e7d75',
   'c': '#d07158',
   'd': '#2d2833',
   'h': '#efbf76',
   'i': '#422c39',
   'm': '#713648',
   'r': '#ac4b50',
   't': '#305252'},
  ('leather_chestplate',)),
 ('beacon_ring',
  'Beacon Ring',
  ((0, 2, '......ddd.......'),
   (0, 3, '.....dcpdd......'),
   (0, 4, '....dcpcrdd.....'),
   (0, 5, '....dccrryd.....'),
   (0, 6, '...ddyhyybd.....'),
   (0, 7, '..dyhgddgbd.....'),
   (0, 8, '.dyhgd..dgbd....'),
   (0, 9, '.dygd...dgbd....'),
   (0, 10, '.dygd..dgbd.....'),
   (0, 11, '.dygdddgbd......'),
   (0, 12, '..dgyggbd.......'),
   (0, 13, '...ddddd........')),
  {'b': '#77462e',
   'c': '#e3655f',
   'd': '#3c2930',
   'g': '#b5753d',
   'h': '#fed986',
   'p': '#f8aa82',
   'r': '#9d3447',
   'y': '#e5ab54'},
  ('gold_ingot',)))

ARCHIVAL_GEAR_CODES={'beacon_ring': 421808,
 'dune_hauberk': 421809,
 'thermal_mantle': 421812,
 'wading_boots': 421802}


def render(out, vanilla=None):
    from hashlib import sha1
    from io import BytesIO
    import json
    from zipfile import ZipFile
    from PIL import Image
    from pixel_studio_seed import STOCK_SHA,glyph,opaque_components,proof_board

    out.mkdir()
    art={}
    for key,_,rows,pal,_ in ARCHIVAL_GEAR:
        im=glyph(rows,pal)
        spans=opaque_components(im)
        if key=='wading_boots':
            if len(spans)!=2 or min(spans)<30:raise ValueError('two readable individual boots required')
        elif len(spans)!=1:raise ValueError('disconnected garment: '+key)
        im.save(out/(key+'_16.png')); art[key]=im
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not matching Java stock item art')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in ARCHIVAL_GEAR for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,{},stock,slot,studies=ARCHIVAL_GEAR).save(out/'Historical-Gear-Native-Scale.png')
    (out/'Archived-Gear-Identity.json').write_text(json.dumps({
       'historicalIdleCodes':ARCHIVAL_GEAR_CODES,'noCurrentDesignAlias':True,
       'equippedOrInstalled':False},indent=2)+'\n')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--vanilla',type=Path)
    a=p.parse_args();render(a.out,a.vanilla)
