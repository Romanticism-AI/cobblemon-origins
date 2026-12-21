"""Private stock comparison; never redistribute Mojang reference textures."""
from argparse import ArgumentParser
from hashlib import sha1
from pathlib import Path
from PIL import Image,ImageDraw
from zipfile import ZipFile
from io import BytesIO
from review_profession import review,require,ALTERNATIVES,glyph
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
REFS={'stormfern_wrap':'paper','reedlock_poultice':'paper','frostiron_brace':'iron_ingot',
      'cistern_fitting':'copper_ingot','stillwing_repair_kit':'paper','stormkeeper_shears':'shears'}
def board(source,stock,output):
    require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock client JAR')
    data,large,proof=review(source)
    _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]=='stormfern_wrap_short_roll')
    wrap=glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal)
    sheet=Image.new('RGB',(930,520),'#29343c');d=ImageDraw.Draw(sheet)
    with ZipFile(stock) as z:
        for n,(key,(name,alt,old)) in enumerate(data.items()):
            x=n%3*310;y=n//3*260;d.text((x+5,y+5),name,fill='#eee')
            reference=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+REFS[key]+'.png'))).convert('RGBA')
            for j,(bg,c) in enumerate((('#282828','white'),('#b9b2a8','black'))):
                yy=y+27+j*100;d.rectangle((x+3,yy,x+306,yy+95),fill=bg)
                for k,(im,label) in enumerate(((old[0],'prior16'),(old[1],'prior32→16'),(alt,'alternative'),(large if key=='cistern_fitting' else wrap if key=='stormfern_wrap' else reference,'hand32' if key=='cistern_fitting' else 'prior choice' if key=='stormfern_wrap' else 'stock'))):
                    px=x+7+k*75;d.text((px,yy+3),label,fill=c)
                    native=im.resize((16,16),Image.Resampling.NEAREST)
                    sheet.paste(native,(px+2,yy+24),native)
                    big=native.resize((48,48),Image.Resampling.NEAREST)
                    sheet.paste(big,(px+20,yy+19),big)
    sheet.save(output)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('stock',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();board(a.source,a.stock,a.out)
