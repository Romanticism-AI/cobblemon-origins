"""Typeset paired comparison with explicit virtual render/provenance labels."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
parser=argparse.ArgumentParser()
parser.add_argument('output_directory',type=Path)
base=parser.parse_args().output_directory
size=(2260,1710)
im=Image.new('RGB',size,'#191c2a'); dr=ImageDraw.Draw(im)
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def text(x,y,s,size=20,color='#dedee9',bold=False): dr.text((x,y),s,font=font(size,bold),fill=color)
text(40,25,'COBBLEMON ORIGINS  /  MOLTRES  /  NIVEL 10',24,'#e5ab7c',True)
text(40,54,'Ashen Crown',61,'#fff6e9',True)
text(42,134,'Colapso del tubo de lava · Comparación del relieve',24)
text(1555,71,'RENDER EXTERNO · BLENDER',26,'#e5ab7c',True)
text(1555,111,'No es una captura de Minecraft.',23)
bg=Image.new('RGB',(1080,650))
bd=ImageDraw.Draw(bg)
for y in range(650):
    t=y/649
    bd.line((0,y,1080,y),fill=tuple(round(a+(b-a)*t) for a,b in zip((55,56,77),(28,31,47))))
notes=[('01  /  FLANCO DE ENTRADA','El paso hacia la boca queda a la izquierda de la nueva cresta.'),
       ('02  /  FLANCO DEL DERRUMBE','Desde el lado opuesto se ven el escalonamiento del basalto y la fractura oscura.')]
for row,(shot,(title,sub)) in enumerate(zip(('slope','approach'),notes)):
    y=193+row*725
    for col,label in enumerate(('before','candidate')):
        x=40+col*1100
        dr.rectangle((x,y+40,x+1079,y+689),outline='#69657d')
        vox=Image.open(base/f'{shot}-{label}.png').convert('RGBA')
        im.paste(bg,(x,y+40)); im.paste(vox,(x,y+40),vox)
        text(x,y,title if col==0 else sub,20,'#d7d7e5',col==0)
        dr.rectangle((x+18,y+54,x+365,y+98),fill='#191c2a')
        text(x+29,y+63,'ANTES · ANVIL ALOJADO' if col==0 else 'DESPUÉS · ANVIL CANDIDATO',19,'#f7e5d6',True)
text(40,1624,'2.658 bloques añadidos · Ningún bloque previo reemplazado · Cámaras, materiales e iluminación idénticos por par.',23,'#f7e5d6',True)
text(40,1661,'Extracto de geometría real de Anvil. Fondo y materiales de estudio, no del juego. Los vacíos no son terreno reconstruido.',20)
im.save(base/'ORIGINS-Ashen-Crown-Comparacion-3D.jpg',quality=93,subsampling=0)
