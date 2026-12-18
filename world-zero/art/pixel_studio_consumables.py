"""Four historical, not registered, consumable icon drafts."""

CONSUMABLE_STUDIES=(('venda_i',
  'Venda I',
  ((0, 5, '...ddddddddddd..'),
   (0, 6, '..dbbbbllllbppd.'),
   (0, 7, '.dbppbhhhhmbppd.'),
   (0, 8, '.dpppbhhhhlppsd.'),
   (0, 9, '.dpsppllllmpbsd.'),
   (0, 10, '..dssppmmmmpssd.'),
   (0, 11, '...ddddddddddd..')),
  {'b': '#e39888',
   'd': '#6c4445',
   'h': '#fff7dd',
   'l': '#eedec5',
   'm': '#c2aa99',
   'p': '#c97c76',
   's': '#a86362'},
  ('paper',)),
 ('elixir_de_marea_i',
  'Elixir de marea I',
  ((0, 4, '....dddddddd....'),
   (0, 5, '..ddlmmmmlddd...'),
   (0, 6, '..dhhhllllmsdd..'),
   (0, 7, '..dlllmsmlsdsd..'),
   (0, 8, '...dhmmlmmsddsd.'),
   (0, 9, '...dbllmmmsdsd..'),
   (0, 10, '....dmlmmssd....'),
   (0, 11, '....dmssmssd....'),
   (0, 12, '.....dbbasdd....'),
   (0, 13, '.....dddddd.....')),
  {'a': '#b78950',
   'b': '#e5bd6e',
   'd': '#214655',
   'h': '#c9f0db',
   'l': '#8bd5cc',
   'm': '#5697a1',
   's': '#31687a'},
  ('water_bucket',)),
 ('pulimento_i',
  'Pulimento I',
  ((0, 3, '..........ddd...'),
   (0, 4, '.........dlhtd..'),
   (0, 5, '.......ddlhhtd..'),
   (0, 6, '....dddlhhstd...'),
   (0, 7, '..ddhllhslddd...'),
   (0, 8, '.dhlgglldllmmd..'),
   (0, 9, '.dhhmmmwwmllsd..'),
   (0, 10, '.dmllhhhhllmsd..'),
   (0, 11, '.dslmmmmmmmsd...'),
   (0, 12, '..dsmmmmssssd...'),
   (0, 13, '...ddddddddd....')),
  {'d': '#313b46',
   'g': '#807856',
   'h': '#edece5',
   'l': '#bdccd0',
   'm': '#8197a2',
   's': '#516777',
   't': '#aa876d',
   'w': '#ae986d'},
  ('iron_ingot',)),
 ('esencia_de_jardin_i',
  'Esencia de jardín I',
  ((0, 2, '......ddbd......'),
   (0, 3, '......dbad......'),
   (0, 4, '......dhld......'),
   (0, 5, '.....ddhmdd.....'),
   (0, 6, '.....dhllsd.....'),
   (0, 7, '....ddlmlsdd....'),
   (0, 8, '...ddhmlmlsdd...'),
   (0, 9, '...dhhmlmmsdd...'),
   (0, 10, '...dhlmmllmsd...'),
   (0, 11, '....dlmmlssd....'),
   (0, 12, '....dlmmsssd....'),
   (0, 13, '.....dssssd.....'),
   (0, 14, '......dddd......')),
  {'a': '#977156',
   'b': '#c89e67',
   'd': '#33433f',
   'h': '#dce6ae',
   'l': '#b1cc80',
   'm': '#67925e',
   's': '#486b56'},
  ('glass_bottle',)))


ARCHIVED_IDENTITIES={
    'venda_i':434200,
    'elixir_de_marea_i':434210,
    'pulimento_i':434220,
    'esencia_de_jardin_i':434230,
}


def render(output, vanilla=None):
    from pathlib import Path
    from hashlib import sha1
    from io import BytesIO
    from zipfile import ZipFile
    import json

    from PIL import Image
    from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

    output=Path(output);output.mkdir()
    art={}
    for ident,_,rows,palette,_ in CONSUMABLE_STUDIES:
        im=glyph(rows,palette)
        if not connected(im):raise ValueError('disconnected native shape '+ident)
        im.save(output/(ident+'_16.png')); art[ident]=im
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not official Java 1.21.1 art')
        with ZipFile(vanilla) as z:
            stock={n:Image.open(BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')
                   for *_,refs in CONSUMABLE_STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,{},stock,slot,studies=CONSUMABLE_STUDIES).save(output/'Archived-Consumables-Native-Scale.png')
    (output/'Archived-Consumable-Identity.json').write_text(json.dumps({
        'historicalLegacyTradeIds':ARCHIVED_IDENTITIES,'noPresentIssuanceClaim':True,
        'mountOrBindingChanged':False},indent=2)+'\n')


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--vanilla',type=Path)
    a=p.parse_args();render(a.out,a.vanilla)
