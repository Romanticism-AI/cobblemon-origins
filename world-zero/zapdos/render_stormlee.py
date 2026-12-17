"""Player-eye storm terrain review; uses a renderer, never Articuno terrain."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))

import render_stillwing as voxels
from PIL import Image,ImageDraw,ImageFont

voxels.PALETTE.update({
 'basalt':(80,85,91),'polished_basalt':(99,104,111),'smooth_basalt':(87,91,96),
 'oxidized_copper':(95,135,132),'weathered_copper':(108,135,113),
 'exposed_copper':(157,117,93),'copper_block':(170,108,82),'lightning_rod':(182,118,87),
 'grass_block':(108,139,96),'mud':(100,91,79),'water':(82,124,127),'oak_leaves':(76,121,91),
 'birch_leaves':(109,143,91),'birch_log':(148,142,120),'fern':(109,145,104),'lily_pad':(122,151,94),
 'short_grass':(139,157,97),'stripped_oak_log':(149,114,76),
 'dark_oak_planks':(89,71,60),'cut_copper':(158,99,74),'stone_bricks':(141,145,137),
})
def review(d,out):
    out.mkdir(exist_ok=True,parents=True)
    grid,palette=voxels.volume(d)
    sheet=Image.new('RGB',(1320,916),(26,36,39))
    draw=ImageDraw.Draw(sheet)
    try:
        tit=ImageFont.truetype('DejaVuSans.ttf',28);label=ImageFont.truetype('DejaVuSans.ttf',17)
    except OSError:
        tit=label=ImageFont.load_default()
    draw.text((18,12),'STORMLEE SANCTUARY / ZAPDOS',font=tit,fill=(229,239,224))
    draw.text((20,58),('Maqueta de bloques con refugio' if d['authored_architecture'] else 'Terreno sin refugio construido')+
              ' · Ojo a 1,62 bloques sobre los pies · No es una captura de Minecraft',font=label,fill=(181,199,190))
    for i,c in enumerate(d['cameras']):
        x=(i%2)*650+20;y=(i//2)*409+94
        image=voxels.look(grid,palette,d['base_y'],c['feet'],c['toward'])
        draw.text((x,y),c['label']+' / '+', '.join(map(str,c['feet'])),font=label,fill=(228,232,219))
        sheet.paste(image,(x,y+29))
        image.save(out/f'{i+1:02d}.png')
    sheet.save(out/'Stormlee-Sanctuary-Player-Eye.jpg',quality=90)
    voxels.overview(d,grid,palette).save(out/'Stormlee-Topography.png')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geometry',type=Path);parser.add_argument('--out',type=Path,required=True)
    a=parser.parse_args();review(json.loads(a.geometry.read_text(encoding='utf8')),a.out)
