"""Review the actual integrated Hangingwater blocks at human eye height."""
import argparse
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from render_stillwing import volume,look

def render(data,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    grid,mat=volume(data)
    sheet=Image.new('RGB',(1320,1348),(24,35,40))
    draw=ImageDraw.Draw(sheet)
    try:
        name=ImageFont.truetype('DejaVuSans.ttf',31)
        caption=ImageFont.truetype('DejaVuSans.ttf',17)
    except OSError:
        name=caption=ImageFont.load_default()
    draw.text((18,14),'HANGINGWATER PASS / ARTICUNO 4–6',font=name,fill=(230,238,242))
    draw.text((19,58),'Bloques del sector integrado · ojo a 1,62 bloques sobre los pies · no son capturas del cliente',font=caption,fill=(170,200,220))
    for i,camera in enumerate(data['upper_pass_cameras']):
        x=(i%2)*652+18;y=(i//2)*410+100
        foot=camera['feet']
        draw.text((x,y),camera['label']+f'  /  {foot[0]}, {foot[1]}, {foot[2]}',font=caption,fill=(230,238,242))
        image=look(grid,mat,data['base_y'],foot,camera['toward'])
        sheet.paste(image,(x,y+28))
    sheet.save(out,quality=91)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('geometry',type=Path);cli.add_argument('--out',type=Path,required=True)
    p=cli.parse_args();render(json.loads(p.geometry.read_text(encoding='utf8')),p.out)
