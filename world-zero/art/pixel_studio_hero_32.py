"""Independent 32px art studies: never resized from the 16px assets."""
from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import Image,ImageColor,ImageDraw,ImageFont

from pixel_studio_equipment import STUDIES as EQUIPMENT
from pixel_studio_seed import glyph
from pixel_studio_tools_specimens import DAILY_STUDIES

GUARD={
 4:((9,'dddddddddddddd'),),
 5:((7,'ddhhhhhllhhhhddd'),),
 6:((6,'dhhhlpphmlhhlmmddd'),),
 7:((5,'dhhllphmmmhhllmmsdd'),),
 8:((4,'dhhhlpmlhhhhmmmmswdd'),),
 9:((4,'dhhllphmlhhlmmpmwwsd'),),
 10:((4,'dlhlmhlmhhllmpmlwwsd'),),
 11:((4,'dlhmplmmhllmmmlswbsd'),),
 12:((4,'dlhmpmmhhllmpmlswbsd'),),
 13:((4,'dhmmplmhhllmlmmswbod'),),
 14:((4,'dhmmslmlhllmmlswwbod'),),
 15:((4,'dlmmslmmlhllmlswwbod'),),
 16:((4,'dwlmsmlmlhllmlswwbod'),),
 17:((4,'dbddsmmlhhllmlswwbod'),),
 18:((4,'dbodmsmlhllmlswwbod'),),
 19:((5,'dobdmmshlmmmswwobd'),),
 20:((5,'doodmsmlhllmswwod'),),
 21:((6,'doodmmmllmmsswod'),),
 22:((6,'dooowmmllmswwodd'),),
 23:((7,'dooowmmmmmswodd'),),
 24:((8,'doobwmmmswwodd'),),
 25:((9,'dobbwwsswodd'),),
 26:((10,'dobbwssodd'),),
 27:((11,'doowooddd'),),
 28:((12,'ddddddd'),),
}
GUARD_PAL=dict(d='#452f23',h='#fff1cc',l='#e6c99a',m='#c6a374',s='#aa805c',p='#f5dcb1',
               w='#825738',o='#60432f',b='#9b6943')

SHEARS={
 3:((6,'dddddddd'),(21,'dddddd')),
 4:((5,'dahhhmaad'),(20,'dahmaad')),
 5:((5,'dahhaaaad'),(20,'dahmmad')),
 6:((5,'dahmmaaad'),(20,'dammaad')),
 7:((6,'dhmmmsad'),(20,'dmmasad')),
 8:((6,'dhmmmasd'),(19,'dhamasad')),
 9:((7,'dhmmasd'),(19,'dmmsasd')),
 10:((7,'daamassd'),(18,'damasasd')),
 11:((8,'damassd'),(18,'damasasd')),
 12:((9,'dmassddddd'),(19,'dssasd')),
 13:((10,'dmasdmdasssasdd'),),
 14:((11,'dasdppbdasasdd'),),
 15:((10,'dasaapbddasasd'),),
 16:((9,'dassdddwdasssdd'),),
 17:((8,'dassdwvd.ddsmaad'),),
 18:((7,'dassdwvd..ddsmmad'),),
 19:((6,'dassdwvd...ddsmad'),),
 20:((6,'daswvd..dd..dssmd'),),
 21:((5,'daswvd..dsd..dssmd'),),
 22:((5,'daswvd..dsd..dsmmd'),),
 23:((4,'daswvd...dsd...dsmd'),),
 24:((4,'daswvd...dsd...dsmd'),),
 25:((4,'daswvd...dsd...dsmd'),),
 26:((4,'dawwvd...dsd...dsmd'),),
 27:((4,'dawwwvvvwd...dsasmd'),),
 28:((5,'dawwwwwd.....dsasmd'),),
 29:((6,'dddddd.......dddddd'),),
}
SHEARS_PAL=dict(d='#354649',a='#536e71',m='#779495',h='#c6d2be',s='#445c61',
                p='#d3b177',b='#a98454',w='#8c7350',v='#614d39')
WICKGLASS={2: ((13, 'dddddd'),),
 3: ((12, 'dlhlllbd'),),
 4: ((11, 'dlhcclbd'),),
 5: ((11, 'dlcb..bd'),),
 6: ((10, 'dlcb...bd'),),
 7: ((10, 'dlcb...bd'),),
 8: ((9, 'dhlcb...bd'),),
 9: ((8, 'dhlccbbbsbd'),),
 10: ((8, 'dlcccllcbbdd'),),
 11: ((7, 'dlcclllllcbssd'),),
 12: ((7, 'dlcbdsssssbbssd'),),
 13: ((6, 'dlcbdsggggmmsssd'),),
 14: ((6, 'dlcbdsggvgmmsmd'),),
 15: ((6, 'dlcbdsggpgmmssd'),),
 16: ((6, 'dlcbdsgvfpmmssd'),),
 17: ((6, 'dlcbdsgpfvgmssd'),),
 18: ((6, 'dlcbdsmfwwvmssd'),),
 19: ((6, 'dlcbdsvfwwpmssd'),),
 20: ((6, 'dlcbdsvfwwpgssd'),),
 21: ((6, 'dlcbdsmpwwpgssd'),),
 22: ((6, 'dlcbdsmvppvgssd'),),
 23: ((6, 'dlcbdsssvvgmssd'),),
 24: ((6, 'dlcbdsssssmmssd'),),
 25: ((5, 'dlcccbsssssssbbbsd'),),
 26: ((5, 'dlccccbbbbbbbbbsdd'),),
 27: ((4, 'dlhlccbbbbbbbbbbssdd'),),
 28: ((4, 'dcccbsssssssssssdddd'),),
 29: ((5, 'dddddddddddddddddd'),)}
WICKGLASS_PAL={'b': '#805437',
 'c': '#aa7446',
 'd': '#312635',
 'f': '#d9a5cd',
 'g': '#7e6685',
 'h': '#e4bb81',
 'l': '#d09b5d',
 'm': '#685064',
 'p': '#bd87b4',
 's': '#4a3646',
 'v': '#91689b',
 'w': '#efc8dd'}

# F002 three-quarter view, not a rescaled frontal plate.
MICROPHONE={2: ((17, 'ddddd'),),
 3: ((15, 'ddhhhidd'),),
 4: ((14, 'dhhhiiidd'),),
 5: ((13, 'dhhiiiiidd'),),
 6: ((13, 'dihhgssiidd'),),
 7: ((13, 'dihssssgidd'),),
 8: ((8, 'dd'), (13, 'dihgggssidd')),
 9: ((7, 'dpd'), (13, 'dihssssgidd')),
 10: ((7, 'dprd'), (13, 'dihssssgidd')),
 11: ((7, 'dprd'), (13, 'dihgggssidd')),
 12: ((7, 'drrd'), (13, 'dihssssgidd')),
 13: ((7, 'drrd'), (13, 'dihssssgidd')),
 14: ((8, 'dprd'), (13, 'dihggiiiwd')),
 15: ((8, 'drrd'), (13, 'diiiwwwwdd'), (24, 'dd')),
 16: ((8, 'drrd'), (13, 'diwwwwdddmd')),
 17: ((9, 'dprddwwrrmd'),),
 18: ((9, 'drprrrrmmdd'),),
 19: ((10, 'drrpmmmd'),),
 20: ((11, 'dwwgmwd'),),
 21: ((11, 'dgmmmsdd'),),
 22: ((11, 'dgmmmsdd'),),
 23: ((10, 'dgmmmsdd'),),
 24: ((10, 'dgmmmsdd'),),
 25: ((10, 'dsmmmsd'),),
 26: ((10, 'dsmmmsd'),),
 27: ((9, 'dsmmmsd'),),
 28: ((9, 'drmmrdd'),),
 29: ((9, 'dddddd'),)}
MICROPHONE_PAL={'d': '#372a3a',
 'g': '#89667c',
 'h': '#eedabb',
 'i': '#cfb79c',
 'm': '#784f66',
 'p': '#ca879e',
 'r': '#9d5a73',
 's': '#594055',
 'w': '#9f7760'}

HERO=(('ribshell_buckler','Ribshell Buckler',GUARD,GUARD_PAL,EQUIPMENT),
      ('rootweave_shears','Rootweave Shears',SHEARS,SHEARS_PAL,DAILY_STUDIES),
      ('wickglass_lantern','Wickglass Lantern',WICKGLASS,WICKGLASS_PAL,EQUIPMENT),
      ('lullaby_microphone','Lullaby Microphone',MICROPHONE,MICROPHONE_PAL,EQUIPMENT))


def paint32(rows,palette):
    art=Image.new('RGBA',(32,32))
    rgb={n:ImageColor.getrgb(v)+(255,) for n,v in palette.items()}
    seen=set()
    for y,runs in sorted(rows.items()):
        for x,run in runs:
            for px,c in enumerate(run,x):
                if c=='.':continue
                if not 1<=px<=30 or not 1<=y<=30 or (px,y) in seen:
                    raise ValueError(f'draft goes outside frame or repaints a pixel at {px},{y}')
                seen.add((px,y))
                art.putpixel((px,y),rgb[c])
    return art


def presentation(out,*,same_view=False,microphone=False):
    out.mkdir()
    board=Image.new('RGB',(840,511),'#242d2f'); d=ImageDraw.Draw(board)
    font=ImageFont.truetype('DejaVuSans.ttf',13)
    big=ImageFont.truetype('DejaVuSans-Bold.ttf',22)
    d.text((24,17),'ORIGINS | 16 y 32 píxeles: dos dibujos distintos',font=big,fill='#f1e4c7')
    d.text((24,53),'Ranuras pequeñas: ambos dibujos a 16 px para juzgar la lectura.',font=font,fill='#c4ccce')
    report={}
    high={}
    for k,_,rows,pal,_ in HERO:
        high[k]=hero=paint32(rows,pal)
        hero.save(out/(k+'_32.png'))
        report[k]={'size':[32,32],'independentManualRows':True,'slotComparisonNearestAt16':True,
                   'sameViewAcrossSizes':k not in ('ribshell_buckler','lullaby_microphone'),'changesAnyHeldMesh':False}
    chosen=HERO[-1:] if microphone else (HERO[1:3] if same_view else HERO[:2])
    for i,(k,name,rows,pal,old_group) in enumerate(chosen):
        _,_,a,b,_=next(x for x in old_group if x[0]==k)
        native=glyph(a,b)
        hero=high[k]
        x=24+i*402
        d.rounded_rectangle((x,90,x+367,466),radius=10,fill='#2c383a')
        d.text((x+14,105),name,font=big,fill='#f4e6ca')
        for j,(pic,label) in enumerate(((native,'16 px original'),(hero,'32 px, redibujo aparte'))):
            for row,(bg,edge) in enumerate((('#8b8b8b','#bcbcbc'),('#2f3536','#5b6563'))):
                xx=x+15+j*173; yy=154+row*129
                d.rectangle((xx,yy,xx+97,yy+97),fill=bg,outline=edge)
                zoom=pic.resize((96,96),Image.Resampling.NEAREST)
                board.paste(zoom,(xx+1,yy+1),zoom)
                xx+=105
                d.rectangle((xx,yy+6,xx+33,yy+39),fill=bg,outline=edge)
                small=pic.resize((16,16),Image.Resampling.NEAREST)
                board.paste(small,(xx+9,yy+15),small)
            d.text((x+15+j*173,393),label,font=font,fill='#c7d2d1')
        annotation={
            'ribshell_buckler':'Escudo: reverso a 16 px, frente a 32 px.',
            'rootweave_shears':'Tijeras: misma vista diagonal, sin cambio de modelo.',
            'wickglass_lantern':'Farol: misma vista; a 16 px la llama se lee mejor.',
            'lullaby_microphone':'Frente a 16 px; vista de tres cuartos a 32 px.'
        }[k]
        d.text((x+15,427),annotation,font=font,fill='#c7d2d1')
    d.text((25,483),'Borradores de arte de inventario: sin pack, modelo, cambios de equipo ni captura de cliente.',font=font,fill='#cbd3d1')
    board.save(out/'Native-16-vs-32-Study.png')
    (out/'Independent-32px-Proof.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('output',type=Path)
    views=a.add_mutually_exclusive_group()
    views.add_argument('--same-view',action='store_true')
    views.add_argument('--microphone',action='store_true')
    p=a.parse_args();presentation(p.output,same_view=p.same_view,microphone=p.microphone)
