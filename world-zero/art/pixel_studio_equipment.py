"""Hand-authored native inventory silhouettes for three exact Bond drafts."""
from argparse import ArgumentParser
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from pixel_studio_seed import STOCK_SHA, glyph, opaque_components, proof_board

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

STUDIES += (('nightglass_visor',
 'Nightglass Visor',
 ((0, 3, '....dddd...ddd..'),
  (0, 4, '..ddmhhmd.dmmsd.'),
  (0, 5, '.dmhhmmssddsmmh.'),
  (0, 6, '.dmmsmmsdbsmmmd.'),
  (0, 7, '.dsrppplsddrpld.'),
  (0, 8, '.dslrllrd.dslrd.'),
  (0, 9, '..dsrrrsd.dssd..'),
  (0, 10, '...dsmssdd.ddd..'),
  (0, 11, '....dddd........')),
 {'b': '#9b7859',
  'd': '#2a2533',
  'h': '#8c8692',
  'l': '#ac5f6c',
  'm': '#666271',
  'p': '#cf8c89',
  'r': '#824355',
  's': '#454150'},
 ('leather_helmet', 'amethyst_shard')),)

STUDIES += (('harmony_ribbon',
  'Harmony Ribbon',
  ((0, 1, '.......ddd......'),
   (0, 2, '......dggbd.....'),
   (0, 3, '......dg..bd....'),
   (0, 4, '......dg..bd....'),
   (0, 5, '..dd..dgbbd..dd.'),
   (0, 6, '.dlldddggbdddpd.'),
   (0, 7, '.dhllmdldmdsppd.'),
   (0, 8, '..dmmmlmlmsppdd.'),
   (0, 9, '...dddlhmmsdd...'),
   (0, 10, '.....dlmddppd...'),
   (0, 11, '....dlmd..dppd..'),
   (0, 12, '....dhmd...dpd..'),
   (0, 13, '...dlmd....dbd..'),
   (0, 14, '...dbd..........')),
  {'b': '#a8794d',
   'd': '#432633',
   'g': '#d9ac70',
   'h': '#e18e90',
   'l': '#c66872',
   'm': '#9e4757',
   'p': '#89536c',
   's': '#693144'},
  ('leather', 'gold_nugget')),
 ('stonefist_gauntlets',
  'Stonefist Gauntlets',
  ((0, 1, '....dddd........'),
   (0, 2, '...dggssd.......'),
   (0, 3, '..dggssgdd......'),
   (0, 4, '..dgssmdd.d.d...'),
   (0, 5, '..dgmmbdddhdsd..'),
   (0, 6, '..ddbbd.dshghdd.'),
   (0, 7, '...ddd.dshgsgsd.'),
   (0, 8, '.......dgmsmgdd.'),
   (0, 9, '......ddhgsmdmd.'),
   (0, 10, '......dgmgmmgmd.'),
   (0, 11, '......ddmggmdd..'),
   (0, 12, '.......dgbbbd...'),
   (0, 13, '.......drorkd...'),
   (0, 14, '........dddd....')),
  {'b': '#715044',
   'd': '#30292c',
   'g': '#9a876e',
   'h': '#ead4ad',
   'k': '#573c32',
   'm': '#635649',
   'o': '#c08e5a',
   'r': '#9a6a47',
   's': '#ccb699'},
  ('raw_iron', 'iron_ingot')))

STUDIES += (('breakwater_treads',
  'Breakwater Treads',
  ((0, 2, '...dddd.........'),
   (0, 3, '..dlssld........'),
   (0, 4, '..dmslmd........'),
   (0, 5, '.dmsmmlldd......'),
   (0, 6, '.dlmmmmhlmd.....'),
   (0, 7, '.dbgmmmlmsdddd..'),
   (0, 8, '..dsssssddldssd.'),
   (0, 9, '..ddd....dlssld.'),
   (0, 10, '........dlmlmmd.'),
   (0, 11, '.....ddhlmmlmmd.'),
   (0, 12, '....dhhllmmmmmd.'),
   (0, 13, '....dmlmmlmmgbd.'),
   (0, 14, '.....dss.ssd.dd.')),
  {'b': '#906e4d',
   'd': '#323c4a',
   'g': '#be925d',
   'h': '#a3b7bc',
   'l': '#7b94a5',
   'm': '#5b7486',
   's': '#4b5669'},
  ('leather_boots',)),
 ('pebble_guard',
  'Pebble Guard',
  ((0, 1, '...dddddd.......'),
   (0, 2, '..dskkssdd......'),
   (0, 3, '..dkgssmssdd....'),
   (0, 4, '.dskgsbbbbbdd...'),
   (0, 5, '.dskgmboohbdd...'),
   (0, 6, '.dskgmsdgkbd....'),
   (0, 7, '.dskggdggkhd....'),
   (0, 8, '..dgmgdggkhd....'),
   (0, 9, '..dkgmsdgkbd....'),
   (0, 10, '..dkgmbbohbdd...'),
   (0, 11, '...dsmssmsd.....'),
   (0, 12, '...dsmssdd......'),
   (0, 13, '....dssdd.......'),
   (0, 14, '.....ddd........')),
  {'b': '#674b39',
   'd': '#302928',
   'g': '#756657',
   'h': '#d2ad68',
   'k': '#b3a088',
   'm': '#51473f',
   'o': '#9e764f',
   's': '#8b7863'},
  ('raw_iron',)))

STUDIES += (('cistern_buckler',
 'Cistern Buckler',
 ((0, 1, '.....dddddd.....'),
  (0, 2, '....dchhhcbdd...'),
  (0, 3, '..ddbcbmmmmsbd..'),
  (0, 4, '..dchmmslssmsd..'),
  (0, 5, '.dchmlmcsqgmsd..'),
  (0, 6, '.dccmmcbsmsmsd..'),
  (0, 7, '.dccmmcbsqgmsd..'),
  (0, 8, '.dbhmmcbsmsmsd..'),
  (0, 9, '..dbmmbssgmsbd..'),
  (0, 10, '..dcmmsssmmcbd..'),
  (0, 11, '...dlmmmssmmbd..'),
  (0, 12, '....dmmslmmd....'),
  (0, 13, '.....dsmlsdd....'),
  (0, 14, '......dddd......')),
 {'b': '#91684f',
  'c': '#c38a62',
  'd': '#30323b',
  'g': '#66918a',
  'h': '#d0a175',
  'l': '#79888a',
  'm': '#616e76',
  'q': '#8aaba0',
  's': '#46505a'},
 ('copper_ingot',)),)

STUDIES += (('rift_scepter',
  'Rift Scepter',
  ((0, 1, '........l.......'),
   (0, 2, '.....dh.pl......'),
   (0, 3, '.....hb.pl.hd...'),
   (0, 4, '.....db.vl.bh...'),
   (0, 5, '.....ds.v..bh...'),
   (0, 6, '.....ds....sd...'),
   (0, 7, '.....dsbsbsdd...'),
   (0, 8, '......dbsddd....'),
   (0, 9, '......dbsd......'),
   (0, 10, '......dabd......'),
   (0, 11, '.....dgabd......'),
   (0, 12, '.....dgad.......'),
   (0, 13, '....dgad........'),
   (0, 14, '....dbd.........')),
  {'a': '#795c50',
   'b': '#a57955',
   'd': '#3c303d',
   'g': '#987587',
   'h': '#d1a779',
   'l': '#b18dc9',
   'p': '#e3cfea',
   's': '#5c4354',
   'v': '#8264a1'},
  ('amethyst_shard', 'stick')),
 ('rift_ring',
  'Rift Ring',
  ((0, 2, '...........ddd..'),
   (0, 3, '.........ddmpd..'),
   (0, 4, '........dppwdpd.'),
   (0, 5, '.......dmpwpvvd.'),
   (0, 6, '......dmpwwvvd..'),
   (0, 7, '....ddbbpwpvdd..'),
   (0, 8, '...dbhddpwvdgd..'),
   (0, 9, '..dgh...dddgbd..'),
   (0, 10, '..dg.......gbd..'),
   (0, 11, '..dgb.....gbd...'),
   (0, 12, '...dgb...gbd....'),
   (0, 13, '....ddggddd.....'),
   (0, 14, '......ddd.......')),
  {'b': '#644733',
   'd': '#302335',
   'g': '#98704c',
   'h': '#c19565',
   'm': '#523860',
   'p': '#a877c5',
   'v': '#705195',
   'w': '#fcddff'},
  ('amethyst_shard',)))

EQUIPMENT_PROVENANCE={
    'lullaby_microphone': 'Approved F002 Igglybuff Priest art identity; no gameplay CMD or held-model replacement.',
    'nightglass_visor': 'F013 approved Hoothoot Hunter direction, native 16px art; no armor layer, item issuance, effect or coefficients.',
    'harmony_ribbon': 'Approved F010 Chingling Priest art identity; no implemented Harmonic Ward, holder model change or item route.',
    'stonefist_gauntlets': 'Historical iron_ingot CMD 423200 only; exact approved Geodude visual, no active slot, alias or issuance.',
    'breakwater_treads': 'Exact F017 Piplup Hunter Feet visual candidate, agent reviewed; no wearable effect, command or historical shield alias.',
    'pebble_guard': 'Exact F001 historic geodude_shield art row. The old PNG is its UV atlas, not a flat sprite; no CMD inferred.',
    'cistern_buckler': 'Exact private shield CMD 423279 visual, not Cistern Fitting or Ribshell. No active alteration or new craft/offhand claim.',
    'rift_scepter': 'Exact F007 Abra Mage art with detached focus; no active Spatial Anchor, live route or weapon effects.',
    'rift_ring': 'F007 Rift Ring, historical private amethyst_shard CMD 427007 only; no new issuance, affinity, stats or routing.',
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
        parts=opaque_components(img)
        if (ident=='rift_scepter' and (len(parts)!=2 or min(parts)!=8)) or (ident!='rift_scepter' and len(parts)!=1):
            raise ValueError('unexpected connected groups in authored art: '+ident)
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
