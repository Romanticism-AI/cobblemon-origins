"""Literal workshop and archival silhouette alternatives, without a pack or item routes."""

from argparse import ArgumentParser
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw

from pixel_studio_archival_gear import ARCHIVAL_GEAR
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_equipment import STUDIES as BOND_STUDIES
from pixel_studio_seed import STOCK_SHA, STUDIES, glyph, opaque_components

ALTERNATIVES = (
    (
        'ribshell_buckler', 'Ribshell Buckler',
        ('................',
         '................',
         '....dd.dd.dd....',
         '...dhhddhddihd..',
         '..dhhilhlihlhd..',
         '..dhlslhslslfd..',
         '..dhmslhsmsmfd..',
         '..dlmsmhsmsmfd..',
         '...dmsmlsmsfd...',
         '...dmsmlsmfd....',
         '....dmssmfd.....',
         '.....dmsfd......',
         '.....ddfdd......',
         '......dtd.......',
         '.......d........',
         '................'),
        {'d':'#483f48','h':'#e4c5a8','i':'#efd8b3','l':'#c5a58c',
         's':'#855e60','m':'#a58881','f':'#6a575f','t':'#b47958'},
    ),
    (
        'trail_cake', 'Trail Cake',
        ('................',
         '................',
         '................',
         '...dddd.........',
         '..dqqhddd.......',
         '..dqqqqhhdd.....',
         '..dhhqqpqqhdd...',
         '..dhhhhhhhhlldd.',
         '..dcpcpccmldmmd.',
         '..dooooomommmmd.',
         '..dpccpcmmmdmdd.',
         '..dmmmmmdddddd..',
         '...dddddd.......',
         '................',
         '................',
         '................'),
        {'d':'#573c33','h':'#dac096','l':'#b08b69','q':'#edd5aa','c':'#ba9467',
         'p':'#ddbb83','o':'#87543b','m':'#8d6150'},
    ),
    (
        'wading_boots', 'Wading Boots',
        ('................',
         '................',
         '................',
         '...dddd.........',
         '...dyod.dddd....',
         '...dood.dhyd....',
         '...dald.dold....',
         '..ddccd.dcad....',
         '.ddhccd.dctdd...',
         '.dhccsd.dcshdd..',
         '.dttrdd.dlcthd..',
         '..dddd..drrttd..',
         '.........dddd...',
         '................',
         '................',
         '................'),
        {'d':'#413740','h':'#96c9b0','y':'#ffbd78','o':'#c3814f','l':'#567070',
         'a':'#638e86','c':'#5c9991','s':'#346462','t':'#37636a','r':'#916a50'},
    ),
    (
        'frostpine_timber', 'Frostpine Timber',
        ('................',
         '................',
         '................',
         '..........ddd...',
         '........ddhhdd..',
         '......ddhbchsd..',
         '....ddhhcchwsd..',
         '..ddhhccwddwsd..',
         '.dhhwwdddwdssd..',
         '.dhdddwwwddsd...',
         '.dhcwwdssddd....',
         '.dhcwdsddd......',
         '.dddsddd........',
         '..ddd...........',
         '................',
         '................'),
        {'d':'#55403b','h':'#e6c78d','c':'#c39464','b':'#b89967','w':'#916641','s':'#715244'},
    ),
    (
        'thermal_mantle', 'Thermal Mantle',
        ('................',
         '................',
         '......dddd......',
         '....ddhmmhdd....',
         '...dhhhlhhrrd...',
         '...drhhbhrcrd...',
         '..dcrracrrsrd...',
         '..dcrrcrrrrsmd..',
         '.dcrrcrrrrrsmd..',
         '.drrrcrrrssrmmd.',
         '.drrcrrrssrmmad.',
         '.drcrrrsrmmaadd.',
         '..drrrrmadddd...',
         '...ddddddd......',
         '................',
         '................'),
        {'d':'#463046','r':'#92426b','c':'#d77883','h':'#dfae63','l':'#b78343',
         'm':'#55436a','s':'#633759','a':'#756180','b':'#ffe18b'},
    ),
    (
        'stillwing_repair_kit', 'Stillwing Repair Kit',
        ('................',
         '................',
         '................',
         '...ddddddddd....',
         '...dfhhhhhhdd...',
         '...dfccccccd....',
         '...dfcfffccd....',
         '..dddddffccddd..',
         '..dsfmdddssbqd..',
         '..dskkffqbbqdd..',
         '..dbqskkbqdddd..',
         '..dffbbhbbbdsd..',
         '..dssbuhubbsdd..',
         '...dddddddddd...',
         '................',
         '................'),
        {'d':'#45343b','f':'#b7895e','h':'#f2ce93','c':'#81624e',
         's':'#643f43','m':'#b6b9b4','k':'#9eb0b2','q':'#5b7e87',
         'b':'#9f7160','u':'#c38b5a'},
    ),
    (
        'blackglass_rivet', 'Blackglass Rivet',
        ('................',
         '................',
         '.........dddd...',
         '........dhhlmd..',
         '.......dhhlqsmd.',
         '.......dlmqssmd.',
         '......ddmqqssd..',
         '.....dhdddssdd..',
         '....dhlmddddd...',
         '...dhmsdd.......',
         '..dlmsdd........',
         '..dmqdd.........',
         '..dddd..........',
         '................',
         '................',
         '................'),
        {'d':'#393034','h':'#ebc6a5','l':'#c69474','m':'#9f6b57','q':'#acbcc5','s':'#6d737a'},
    ),
    (
        'reedlock_poultice', 'Reedlock Poultice',
        ('................',
         '................',
         '...........dd...',
         '..........dhgd..',
         '.........dhggd..',
         '....dddddhgmd...',
         '...dsbbssggdd...',
         '..dsbbaagwdsd...',
         '..dbacbsbwsssd..',
         '..dbaabscwsscd..',
         '..dssaswcscpdd..',
         '..ddcpwcppddd...',
         '...dddddddd.....',
         '................',
         '................',
         '................'),
        {'d':'#4a4a39','a':'#d9bd87','b':'#f2dfaa','c':'#a88861',
         'g':'#719a59','h':'#a2ba69','m':'#4d7149','p':'#805f4c',
         's':'#c6aa7e','w':'#578674'},
    ),
)


def render(stock_archive, output):
    if sha1(stock_archive.read_bytes()).hexdigest() != STOCK_SHA:
        raise ValueError('expected the pinned Java 1.21.1 reference assets')
    with ZipFile(stock_archive) as z:
        slot = Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    if slot.size != (18, 18):
        raise ValueError('wrong native inventory slot')
    output.mkdir()
    before = {r[0]: glyph(r[2],r[3]) for r in (*COMPONENT_STUDIES,*STUDIES,*ARCHIVAL_GEAR,*BOND_STUDIES)}
    board = Image.new('RGBA', (326, 50+60*len(ALTERNATIVES)), '#202024')
    draw = ImageDraw.Draw(board)
    draw.text((13,10),'ORIGINS / WORKSHOP READABILITY',fill='#fff0d6')
    draw.text((13,27),'True inventory size at left; 3x inspection at right',fill='#b8b3af')
    for row, (key, label, grid, palette) in enumerate(ALTERNATIVES):
        if len(grid) != 16 or any(len(r) != 16 for r in grid):
            raise ValueError('a drawing must be authored on all 16 rows')
        new = glyph(tuple((0,y,r) for y,r in enumerate(grid) if r != '.'*16), palette)
        pieces=opaque_components(new)
        if (key=='wading_boots' and (len(pieces)!=2 or min(pieces)<30)) or (key!='wading_boots' and len(pieces)!=1):
            raise ValueError('unexpected silhouette components: '+key)
        y = 49+row*60
        draw.text((12,y+9),label,fill='#fff0d6')
        for col, im in enumerate((before[key],new)):
            x = 137+38*col
            board.alpha_composite(slot,(x,y))
            board.alpha_composite(im,(x+1,y+1))
            draw.rectangle((x,y+20,x+17,y+37),fill='#34323d',outline='#575361')
            board.alpha_composite(im,(x+1,y+21))
            bx = 217+52*col
            draw.rectangle((bx,y-1,bx+47,y+46),fill='#8a8a8a')
            board.alpha_composite(im.resize((48,48),Image.Resampling.NEAREST),(bx,y-1))
            draw.text((x,y+39),('Old','New')[col],fill='#b8b3af')
        new.save(output/(key+'_16.png'))
    board.convert('RGB').save(output/'Workshop-Silhouette-Revisions.png')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('stock_archive', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    render(a.stock_archive,a.output)
