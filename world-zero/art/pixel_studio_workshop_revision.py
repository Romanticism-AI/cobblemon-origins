"""Literal workshop and archival silhouette alternatives, without a pack or item routes."""

from argparse import ArgumentParser
from hashlib import sha1
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw

from pixel_studio_actions import ACTION_STUDIES
from pixel_studio_archival_gear import ARCHIVAL_GEAR
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_equipment import STUDIES as BOND_STUDIES
from pixel_studio_seed import STOCK_SHA, STUDIES, glyph, opaque_components

ALTERNATIVES = (
    (
        'stonefist_gauntlets_split_pair', 'Stonefist Gauntlets / Separate Cuffs',
        ('................',
         '...dd.dd........',
         '..dhdhhd........',
         '.dhhssgdd.......',
         '.dlmmslrd.......',
         '..dsmmsd........',
         '..dbbbbd........',
         '..dkrkod...dd...',
         '...dddd...dhhdd.',
         '..........dhlhd.',
         '.........dhhssd.',
         '........dlhsmmd.',
         '........ddmmbd..',
         '.........dkord..',
         '..........ddd...',
         '................'),
        {'d':'#443838','h':'#e5cda9','s':'#b7a082','l':'#ccb18c',
         'g':'#907862','m':'#776358','r':'#a57756','b':'#8a614b',
         'k':'#65483a','o':'#ad815c'},
    ),
    (
        'stonefist_gauntlets_thumb', 'Stonefist Gauntlets / Knuckle and Thumb',
        ('................',
         '................',
         '......dddddd....',
         '....ddhglhsdd...',
         '...dhhhlhghhd...',
         '...dhhlmmgmhd...',
         '..ddhgghmssmd...',
         '.dhhdggmssmd....',
         '.dhhmgmmssmd....',
         '..dlsmmsmdd.....',
         '...dsssmdd......',
         '....dbbbbd......',
         '....drrkbd......',
         '....dkrrbd......',
         '.....dddd.......',
         '................'),
        {'d':'#403539','h':'#e7c6a0','s':'#b79b7a','l':'#c9ac88',
         'g':'#8a7665','m':'#6d5c54','b':'#8f6149','r':'#bc855b','k':'#604437'},
    ),
    (
        'harmony_ribbon_straight_tail', 'Harmony Ribbon / Long Hem',
        ('................',
         '........ddd.....',
         '.......dghd.....',
         '.......dg.d.....',
         '...dd..ddhd.....',
         '..dhlddmdmddd...',
         '.dhlllmdsdlhld..',
         '.dlsdmmhlllld...',
         '..ddddmllldd....',
         '.....dsmlpd.....',
         '....dlmslpd.....',
         '....dlmslpd.....',
         '...dlhmsdd......',
         '...dlmsd........',
         '..ddmdd.........',
         '................'),
        {'d':'#4b3040','s':'#73384b','m':'#924b65','l':'#b66c83',
         'h':'#e8a6ae','p':'#855771','g':'#b78960'},
    ),
    (
        'stormfern_wrap', 'Stormfern Wrap',
        ('................',
         '................',
         '.........dddd...',
         '........dhlmbd..',
         '......ddhlmmbd..',
         '.....dhhllmsbd..',
         '....dhlmlmsbd...',
         '...dhllglmbd....',
         '..dhlmgmmbd.....',
         '.dhlllmsbd......',
         '.dhcbssbd.......',
         '.dhlcsbd........',
         '..dhlbd.........',
         '...ddd..........',
         '................',
         '................'),
        {'d':'#4b4437','h':'#ded0a5','l':'#c3b88c','m':'#a49975',
         'b':'#65564d','s':'#8b7b61','g':'#728368','c':'#a87960'},
    ),
    (
        'wickglass_lantern', 'Wickglass Lantern',
        ('................',
         '......dddd......',
         '.....dhbbmd.....',
         '.....dh..md.....',
         '.....dm..md.....',
         '....ddmddmdd....',
         '...dhhhmmmsdd...',
         '...dmb....smd...',
         '...dmb.vl.smd...',
         '...dmbvlp.smd...',
         '...dmbvlp.smd...',
         '...dmbvlw.smd...',
         '...dmmbwmmsmd...',
         '..dhhhmmmmmssd..',
         '...dddddddddd...',
         '................'),
        {'d':'#463345','h':'#e5a966','b':'#bd7a55','m':'#865739',
         's':'#63627a','v':'#8964c3','l':'#c49bec','p':'#f1cdf7','w':'#f5d6ac'},
    ),
    (
        'wickglass_lantern_clear_loop', 'Wickglass Lantern / Open Handle',
        ('................',
         '.....dddddd.....',
         '....dhbbbbmd....',
         '....dh....md....',
         '....db....md....',
         '...ddhmmmmmd....',
         '..dhhhmmmmmmd...',
         '..dmb......sd...',
         '..dmb..v...sd...',
         '..dmb.vlv..sd...',
         '..dmbvplv..sd...',
         '..dmbvlpw..sd...',
         '..dmbbwwmsssd...',
         '..dhhhmmmmssd...',
         '...dddddddddd...',
         '................'),
        {'d':'#453548','h':'#eab075','b':'#bb7f56','m':'#8b5e40',
         's':'#706b85','v':'#a86ed7','l':'#ce9aee','p':'#f1d1fb','w':'#f5d6ac'},
    ),
    (
        'lullaby_microphone', 'Lullaby Microphone',
        ('................',
         '.......dddd.....',
         '......dhhild....',
         '.....dihssmid...',
         '.....dhsmssid...',
         '.....dismmmid...',
         '.....dhssmgid.d.',
         '......dwwhdddpr.',
         '.....dwwddgddrd.',
         '.....dgdgddrd...',
         '....dglgddd.....',
         '....dggdd.......',
         '....dldd........',
         '...dgdd.........',
         '...ddd..........',
         '................'),
        {'d':'#422e40','i':'#e6cfae','h':'#f3dfbd','s':'#626572',
         'l':'#ab96a0','m':'#8e798f','p':'#e89ba9','r':'#ae5e72',
         'w':'#b58c78','g':'#795b78'},
    ),
    (
        'ribshell_buckler', 'Ribshell Buckler',
        ('................',
         '................',
         '....dddddddd....',
         '...dTtTTttTtd...',
         '..dThdlhdhTtd...',
         '..dThhldlhTtd...',
         '..dTlhslshtmd...',
         '..dTlmslsmTmd...',
         '...dtmslsmtd....',
         '...dtmslsmtd....',
         '....dtmsmtd.....',
         '.....dtttd......',
         '......dtd.......',
         '.......d........',
         '................',
         '................'),
        {'d':'#41454f','h':'#e9d1a6','l':'#cea784','s':'#856c65',
         'm':'#977b72','T':'#a1b6ac','t':'#627e7c'},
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
         '......dddd......',
         '.....dh..ld.....',
         '....dlhddrdd....',
         '....dhlbirrd....',
         '....dcrcirsd....',
         '...dcrrcirsmd...',
         '...dcrrcirsmd...',
         '...dcrrcirsamd..',
         '..ddcrccirsmmd..',
         '..dcrrsrisammd..',
         '..drrrsrisamamd.',
         '.ddrrsrrimmamdd.',
         '.dmmmdmddaad....',
         '..ddd.d..dd.....',
         '................'),
        {'d':'#503143','r':'#a35455','c':'#cf7863','h':'#e3b873','l':'#b28564',
         'm':'#5d3e59','s':'#743b52','a':'#6f6170','b':'#f2ce7e','i':'#55364b'},
    ),
    (
        'loom_bow_pull2', 'Loom Bow / Full Draw Alternative',
        ('................',
         '......sddd......',
         '.....ssohdd.....',
         '....ss..doodd...',
         '...ss....dgod...',
         '...s.....dgod...',
         '..ss.....dgod...',
         '..s......dgvd.l.',
         '.ssaaaaaaaaalll.',
         '..s......dgvd.l.',
         '..ss.....dgod...',
         '...s.....dgod...',
         '...ss....dgod...',
         '....ss..doodd...',
         '.....ssoddd.....',
         '................'),
        {'a':'#ad97a7','d':'#392a33','g':'#624656','h':'#db9f56','l':'#ddddc4',
         'o':'#a87345','s':'#cbcab1','v':'#a58aaa'},
    ),
    (
        'stillwing_repair_kit', 'Stillwing Repair Kit',
        ('................',
         '................',
         '................',
         '.......dddddd...',
         '......dfhhhdd...',
         '.....dfhffdd....',
         '...dddhffdd.....',
         '..dmmqffdd......',
         '..dqkqkddddd....',
         '..dfkbbmmhqdd...',
         '..dfbbbbhbfqd...',
         '..dfbbhhhbfbd...',
         '..dssbubhubbd...',
         '...dddddddddd...',
         '................',
         '................'),
        {'d':'#46313a','f':'#ad7b66','h':'#e5bb87','s':'#735452',
         'm':'#acb6b1','k':'#a6bbc3','q':'#6e8291',
         'b':'#9f7160','u':'#c38b5a'},
    ),
    (
        'stillwing_repair_kit_split_stow', 'Stillwing Repair Kit / Tool and Wedges',
        ('................',
         '................',
         '..........ddd...',
         '.........dhhhd..',
         '........dhhbbd..',
         '........ddbmd...',
         '.........ddrd...',
         '........dordd...',
         '..dddd..dord....',
         '.dhbcdd.drd.....',
         '.dhbbbd..d......',
         '.dlbbdd.........',
         '.dlcmmd.........',
         '..dddd..........',
         '................',
         '................'),
        {'d':'#4c3c41','h':'#d9b594','b':'#a27962','c':'#ebc987',
         'l':'#c79b69','m':'#8e6860','r':'#9ba6aa','o':'#b9c5c5'},
    ),
    (
        'blackglass_rivet', 'Blackglass Rivet',
        ('................',
         '................',
         '.......ddddd....',
         '......dhhhlmd...',
         '.....dhhhlmsmd..',
         '....dhhhlmssmd..',
         '....dlhlmsqsmd..',
         '....dmmmsqqsmd..',
         '...ddmsqqssdd...',
         '..dmdddddddd....',
         '..dlmsdd........',
         '..dsddd.........',
         '...ddd..........',
         '................',
         '................',
         '................'),
        {'d':'#393034','h':'#ebbc9a','l':'#c48863','m':'#9f6551',
         'q':'#8a8791','s':'#6e626c'},
    ),
    (
        'reedlock_poultice', 'Reedlock Poultice',
        ('................',
         '................',
         '................',
         '.....dddddd.....',
         '....dhhhhbdd....',
         '...dhhbcbhlsd...',
         '..dhhbbcbhmld...',
         '..dhbbccblmsd...',
         '..dhbcgbllsqdd..',
         '..dhlgqwlmcsdd..',
         '..dhllcwlmdcd...',
         '...dhlllcd.dcd..',
         '....dddddd..dd..',
         '................',
         '................',
         '................'),
        {'d':'#4e463c','b':'#d8cba2','c':'#9d7855',
         'g':'#719a59','h':'#ece0b8','l':'#bfb18c','m':'#8d7b62','q':'#4d7149',
         's':'#a2977b','w':'#657f60'},
    ),
    (
        'reedlock_poultice_folded_compress', 'Reedlock Poultice / Folded Compress',
        ('................',
         '................',
         '................',
         '.....ddddd......',
         '...ddphhhlddd...',
         '..dhppphlshldd..',
         '..dphhhlshhhlld.',
         '..dhhhlshhhplmd.',
         '.dhhhllshhlllmd.',
         '.dlhllmhlhlmgqd.',
         '..dlmlllllmgqgd.',
         '..dlmmmlmgggmsd.',
         '...dhhhlmmmsddd.',
         '....dssssssdd...',
         '......ddddd.....',
         '................'),
        {'d':'#4d524b',
         's':'#788177',
         'm':'#a29f88',
         'l':'#c4bea1',
         'h':'#ddd3b4',
         'p':'#efe5ce',
         'g':'#72886a',
         'q':'#9aa983'},
    ),
)


SOURCE_IDENTITIES={
    'reedlock_poultice_folded_compress':'reedlock_poultice',
    'wickglass_lantern_clear_loop':'wickglass_lantern',
    'stillwing_repair_kit_split_stow':'stillwing_repair_kit',
    'stonefist_gauntlets_split_pair':'stonefist_gauntlets',
    'stonefist_gauntlets_thumb':'stonefist_gauntlets',
    'harmony_ribbon_straight_tail':'harmony_ribbon',
}
SEPARATE_MASSES={'stillwing_repair_kit_split_stow','stonefist_gauntlets_split_pair'}


def render(stock_archive, output):
    if sha1(stock_archive.read_bytes()).hexdigest() != STOCK_SHA:
        raise ValueError('expected the pinned Java 1.21.1 reference assets')
    with ZipFile(stock_archive) as z:
        slot = Image.open(BytesIO(z.read('assets/minecraft/textures/gui/sprites/container/slot.png'))).convert('RGBA')
    if slot.size != (18, 18):
        raise ValueError('wrong native inventory slot')
    output.mkdir()
    before = {r[0]: glyph(r[2],r[3]) for r in (*COMPONENT_STUDIES,*STUDIES,*ARCHIVAL_GEAR,*BOND_STUDIES,*ACTION_STUDIES)}
    board = Image.new('RGBA', (326, 50+60*len(ALTERNATIVES)), '#202024')
    draw = ImageDraw.Draw(board)
    draw.text((13,10),'ORIGINS / WORKSHOP READABILITY',fill='#fff0d6')
    draw.text((13,27),'True inventory size at left; 3x inspection at right',fill='#b8b3af')
    for row, (key, label, grid, palette) in enumerate(ALTERNATIVES):
        if len(grid) != 16 or any(len(r) != 16 for r in grid):
            raise ValueError('a drawing must be authored on all 16 rows')
        new = glyph(tuple((0,y,r) for y,r in enumerate(grid) if r != '.'*16), palette)
        pieces=opaque_components(new)
        if ((key in SEPARATE_MASSES and (len(pieces)!=2 or min(pieces)<20)) or
            (key not in SEPARATE_MASSES and len(pieces)!=1)):
            raise ValueError('unexpected silhouette components: '+key)
        y = 49+row*60
        title,sep,variant=label.partition(' / ')
        draw.text((12,y+9),title,fill='#fff0d6')
        if sep:
            draw.text((12,y+23),variant,fill='#b8b3af')
        for col, im in enumerate((before[SOURCE_IDENTITIES.get(key,key)],new)):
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
