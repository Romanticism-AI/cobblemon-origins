"""Hand-authored native inventory silhouettes for three exact Bond drafts."""
from argparse import ArgumentParser
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from pixel_studio_seed import STOCK_SHA, connected, glyph, proof_board

# Lantern: a tall squared handle and violet ember visible behind two rails,
# not a compact hanging Vanilla lantern or a glowing full body.
LANTERN=(
 (5,1,"ohhho"),
 (5,2,"oh..mo"),
 (5,3,"om..mo"),
 (4,4,"ohhmmmoo"),
 (3,5,"ohhmmmmooo"),
 (3,6,"omm.vv.boo"),
 (3,7,"om..b..boo"),
 (3,8,"om..l..boo"),
 (3,9,"om.llp.boo"),
 (3,10,"om.vppvboo"),
 (3,11,"omvvpvvboo"),
 (3,12,"oommmmmooo"),
 (2,13,"ohhhmmmmmooo"),
 (3,14,"oooooooooo"),
)
LANTERN_COLOR=dict(o='#312330',h='#d59852',m='#834c31',v='#635a78',
                   b='#443c55',l='#bd91f0',p='#f5c5fa')

# Shell buckler: wide fan that tapers toward the wrist, broad radial planes
# and a dark upper bevel separating the hard shell from a leather lining.
SHELL=((0, 2, '.....ddddddd....'),
 (0, 3, '...ddhihhiihdd..'),
 (0, 4, '..dhihhhiihhhdd.'),
 (0, 5, '.dhilshshhlhhmd.'),
 (0, 6, '.dhlsmmmsmmlhmd.'),
 (0, 7, '.dhlsbpplbbhhmd.'),
 (0, 8, '.dlhpbpbbpbmmmd.'),
 (0, 9, '..dhbsbpbbplmd..'),
 (0, 10, '..dlhmmmbpmmd...'),
 (0, 11, '...dlmssmmmd....'),
 (0, 12, '....dlmssmmdd...'),
 (0, 13, '.....dmlmmmdd...'),
 (0, 14, '.......dddd.....'))
SHELL_COLOR={'b': '#503f42',
 'd': '#483c3c',
 'h': '#dfc29a',
 'i': '#ebd6af',
 'l': '#c49a70',
 'm': '#a78360',
 'p': '#9d654f',
 's': '#7a5a49'}

# Prism: high central tine and uneven secondary points anchored in one
# metal V-foot. Rose inlay marks the join, not the edges of every crystal.
PRISM=(
 (8,1,"dd"),
 (7,2,"dhhd"),
 (6,3,"dhhcdd"),
 (5,4,"dhhccmd"),
 (5,5,"dhcccmd"),
 (5,6,"dhcccmd"),
 (4,7,"ddhcccmdd"),
 (3,8,"ddcchccmcd"),
 (2,9,"oddmchcmcmdo"),
 (2,10,"omdmchrmcmdo"),
 (3,11,"omdmhrrmmmo"),
 (4,12,"ommmrrmmo"),
 (5,13,"ommmmoo"),
 (6,14,"ooo"),
)
PRISM_COLOR=dict(o='#3b374b',m='#6f8790',d='#385250',c='#97c5b6',
                 h='#d3ebcd',r='#db92a6')

STUDIES=(('wickglass_lantern','Wickglass Lantern',LANTERN,LANTERN_COLOR,('lantern','soul_lantern')),
         ('ribshell_buckler','Ribshell Buckler',SHELL,SHELL_COLOR,('nautilus_shell','scute')),
         ('concord_prism','Concord Prism',PRISM,PRISM_COLOR,('amethyst_shard','prismarine_shard')))
STUDIES += (('lullaby_microphone',
 'Lullaby Microphone',
 ((0, 1, '......dddd......'),
  (0, 2, '.....dhhhid.....'),
  (0, 3, '.....dhggid.d...'),
  (0, 4, '..d..disgid.dpd.'),
  (0, 5, '.dpd.dhggid.drd.'),
  (0, 6, '.drd.disgid.drd.'),
  (0, 7, '..drddiiiwd.drd.'),
  (0, 8, '..dprdddwdwddr..'),
  (0, 9, '...dprmrrrmd....'),
  (0, 10, '.....dwmmwd.....'),
  (0, 11, '......dgmd......'),
  (0, 12, '......dgmd......'),
  (0, 13, '......dsmd......'),
  (0, 14, '......drmd......')),
 {'d': '#362739',
  'g': '#856479',
  'h': '#f0dabb',
  'i': '#cfb79b',
  'm': '#785069',
  'p': '#d691a1',
  'r': '#a75f79',
  's': '#5b4055',
  'w': '#9f7864'},
 ('mace', 'spyglass')),)

EQUIPMENT_PROVENANCE={
    'lullaby_microphone': 'Approved F002 Igglybuff Priest art identity; no gameplay CMD or held-model replacement.',
}
EARLIER={
 'wickglass_lantern':'F014-wickglass-lantern/assets/origins_wickglass/textures/item/wickglass_lantern_icon.png',
 'ribshell_buckler':'F016-ribshell-buckler/icons/ribshell_buckler_16.png',
 'concord_prism':'F018-concord-prism/icons/concord_prism_16.png',
}


def render(output, vanilla=None, previous=None):
    output.mkdir()
    art={}
    for ident,_,rows,palette,_ in STUDIES:
        img=glyph(rows,palette)
        if not connected(img):raise ValueError('disconnected authored art: '+ident)
        art[ident]=img
        img.save(output/(ident+'_16.png'))
    old={}
    if previous:
        with ZipFile(previous) as z:
            old={n:Image.open(BytesIO(z.read(k))).convert('RGBA').resize((16,16),Image.Resampling.NEAREST)
                 for n,k in EARLIER.items()}
    stock=slot=None
    if vanilla:
        if sha1(vanilla.read_bytes()).hexdigest()!=STOCK_SHA:raise ValueError('not official Java 1.21.1')
        with ZipFile(vanilla) as z:
            textures=set(z.namelist())
            def item(n):
                path=f'assets/minecraft/textures/item/{n}.png'
                if n=='scute' and path not in textures:path='assets/minecraft/textures/item/turtle_scute.png'
                return Image.open(BytesIO(z.read(path))).convert('RGBA')
            stock={n:item(n) for *_,refs in STUDIES for n in refs}
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    proof_board(art,old,stock,slot,studies=STUDIES).save(output/'Equipment-Native-Scale.png')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('out','vanilla','previous'):p.add_argument('--'+k,type=Path,required=k=='out')
    a=p.parse_args();render(a.out,a.vanilla,a.previous)
