"""Player-eye plates from exact Emberwell voxel payload, not client captures."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))
from render_stillwing import PALETTE, look, overview, volume
from PIL import Image, ImageDraw
from emberwell import generate

if __name__=='__main__':
    directory=Path(sys.argv[1]);directory.mkdir(parents=True,exist_ok=True)
    PALETTE.update({'basalt':(78,75,75),'smooth_basalt':(102,100,95),'tuff':(129,126,110),
        'polished_blackstone_bricks':(53,48,56),'terracotta':(151,101,81),
        'cut_copper':(184,100,61),'copper_block':(193,108,70),'dead_bush':(129,103,70)})
    w=generate();vox,mat=volume(w)
    sheet=Image.new('RGB',(1000,650),(34,27,27)); d=ImageDraw.Draw(sheet)
    d.text((10,10),'EMBERWELL SANCTUARY / MOLTRES | Exact voxels at player eye height',fill=(250,223,205))
    for i,c in enumerate(w['cameras']):
        x,y=(i%2)*500+6,(i//2)*308+35
        d.text((x,y),c['label'],fill=(250,223,205))
        sheet.paste(look(vox,mat,w['base_y'],c['feet'],c['toward'],pixels=(487,275)),(x,y+22))
    sheet.save(directory/'Emberwell-Player-Eye.jpg',quality=90)
    overview(w,vox,mat).save(directory/'Emberwell-Topography.png')
