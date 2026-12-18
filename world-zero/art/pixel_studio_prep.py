"""Native paired prep material studies; historical identities, never live bindings."""

PREP_STUDIES=(('cuero_crudo',
  'Cuero crudo',
  ((0, 2, '...dd.....ddd...'),
   (0, 3, '..dlld...dlhhd..'),
   (0, 4, '..dlhldddddlhhd.'),
   (0, 5, '...dlhhlllllldd.'),
   (0, 6, '....dlhlllmgd...'),
   (0, 7, '.....dhllmmgd...'),
   (0, 8, '.....dlmmmsgdd..'),
   (0, 9, '....dlmmggsssd..'),
   (0, 10, '...dmmdgdsssd...'),
   (0, 11, '..dmmd.dssssd...'),
   (0, 12, '..dsd...ddssd...'),
   (0, 13, '...d.......dd...')),
  {'d': '#553832',
   'g': '#89514d',
   'h': '#ddb08a',
   'l': '#c38b68',
   'm': '#a4664e',
   's': '#805143'},
  ('rabbit_hide',)),
 ('cuero_tratado_i',
  'Cuero tratado I',
  ((4,3,'ddddddddd'),
   (3,4,'dhllllllllsd'),
   (2,5,'dhllllmmmmssd'),
   (2,6,'dhllmmmmmmssd'),
   (2,7,'dhlmmmmmmsssd'),
   (2,8,'dhmmmmmmsbbd'),
   (2,9,'dmmbmmmbbmmd'),
   (2,10,'dmmmmmmbmmmd'),
   (2,11,'dlmmmmmmsssd'),
   (3,12,'dsssssssssd'),
   (4,13,'ddddddddd')),
  {'b': '#dfba92',
   'd': '#422f30',
   'h': '#c29c77',
   'l': '#9d7963',
   'm': '#805f53',
   's': '#614541'},
  ('leather',)),
 ('fibra_suave',
  'Fibra suave',
  ((0, 2, '........sd......'),
   (0, 3, '........hs..md..'),
   (0, 4, '.....d..ld.hhd..'),
   (0, 5, '.....l.hldhld...'),
   (0, 6, '....dm.hlhls....'),
   (0, 7, '....dlmhlhlld...'),
   (0, 8, '...dmlhlhlsd....'),
   (0, 9, '..dglhhlmmd.....'),
   (0, 10, '..dgghhsdd......'),
   (0, 11, '..dgglgd........'),
   (0, 12, '..dmlgsd........'),
   (0, 13, '..dsldd.........'),
   (0, 14, '...dd...........')),
  {'d': '#625239',
   'g': '#8f9567',
   'h': '#ebd8a6',
   'l': '#d1bb88',
   'm': '#b59b6a',
   's': '#8e764c'},
  ('string',)),
 ('tejido_i',
  'Tejido I',
  ((4,3,'dddddddddd'),
   (3,4,'dblhhhhhllsd'),
   (2,5,'dblhhhhhllmsd'),
   (2,6,'dblhmhlhlmsd'),
   (2,7,'dblhlmlhllsd'),
   (2,8,'dblmhlmlhmsd'),
   (2,9,'dblhlhlmllsd'),
   (2,10,'dbmmlmlmsdsd'),
   (2,11,'dblmmmmmsdsd'),
   (2,12,'dbsssssdsdd'),
   (2,13,'dddbddbdd'),
   (3,14,'bd..bd')),
  {'b': '#d8ce9c',
   'd': '#304b3d',
   'h': '#adba85',
   'l': '#829961',
   'm': '#5c7e59',
   's': '#41624d'},
  ('green_carpet',)))

PREP_STUDIES += (('engaste_i',
  'Engaste I',
  ((0, 3, '..dddd....dddd..'),
   (0, 4, '..dlhd....dlhd..'),
   (0, 5, '..dhmd....dmld..'),
   (0, 6, '..dlmd....dmld..'),
   (0, 7, '..dlmdd..dmlmd..'),
   (0, 8, '...dlmdddddmlmd.'),
   (0, 9, '...dlmmllmbbld..'),
   (0, 10, '...dmlmmbmmmd...'),
   (0, 11, '...dbmmbbmmd....'),
   (0, 12, '....dsbbbsdd....'),
   (0, 13, '.....dddddd.....')),
  {'b': '#91634f',
   'd': '#4e3934',
   'h': '#e4b486',
   'l': '#c99167',
   'm': '#a97458',
   's': '#785148'},
  ('gold_nugget',)),
 ('catalizador_i',
  'Catalizador I',
  ((0, 3, '.....dddddd.....'),
   (0, 4, '....dlhhlmmdd...'),
   (0, 5, '...dlhhllmmsd...'),
   (0, 6, '..dlhhlmmmlmsd..'),
   (0, 7, '..dlhlmllmmsld..'),
   (0, 8, '..dhlmssssslsd..'),
   (0, 9, '...dlphpphpmsd..'),
   (0, 10, '...dlpmsmmmsd...'),
   (0, 11, '....dmmmmmsd....'),
   (0, 12, '.....dssssdd....')),
  {'d': '#4f4b44',
   'h': '#cdca9f',
   'l': '#a6a582',
   'm': '#88846a',
   'p': '#b4ad8d',
   's': '#6a6656'},
  ('clay_ball',)))

PREP_ARCHIVE={"cuero_crudo":434020,"cuero_tratado_i":434130,"fibra_suave":434021,"tejido_i":434120,"engaste_i":434140,"catalizador_i":434150}

PAIRS=(("cuero_crudo","cuero_tratado_i"),("fibra_suave","tejido_i"))


def render(output, vanilla=None):
    from hashlib import sha1
    from io import BytesIO
    import json
    from zipfile import ZipFile
    from PIL import Image
    from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

    output.mkdir()
    originals={}
    for name,_,rows,palette,_ in PREP_STUDIES:
        sprite=glyph(rows,palette)
        if not connected(sprite):raise ValueError('floating pixels in '+name)
        originals[name]=sprite
        sprite.save(output/(name+'_16.png'))
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not exact Java client art')
        with ZipFile(vanilla) as z:
            stock={}
            for *_,refs in PREP_STUDIES:
                for n in refs:
                    folder='block' if n=='green_carpet' else 'item'
                    ref=f'assets/minecraft/textures/{folder}/{n}.png'
                    if n=='green_carpet' and ref not in z.namelist():ref='assets/minecraft/textures/block/green_wool.png'
                    stock[n]=Image.open(BytesIO(z.read(ref))).convert('RGBA')
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(originals,{},stock,slot,studies=PREP_STUDIES).save(output/'Prep-Materials-Native-Scale.png')
    (output/'Prep-Study-Identity.json').write_text(json.dumps({
       'historicalEchoShardCustomModelData':PREP_ARCHIVE,'semanticPairs':PAIRS,
       'runtimeItemIssued':False,'gameplayRecipeInferred':False},indent=2)+'\n')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--vanilla',type=Path)
    a=p.parse_args();render(a.out,a.vanilla)
