"""Original seven authored inventory glyphs, stock-free contact comparison."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
ITEMS=(
 ('Rift Scepter','rift-scepter',32,'ce594c347e6f1ae9991fde8fe12e8450224442bd2018daba911b422aa28765b4'),
 ('Rimeglass Nozzle','rimeglass-nozzle',16,'b55cbbb7ba098ef3211fa40c8ae28ff6bfb89aa22464e219ef76705607fa4995'),
 ('Fortune Mosaic','fortune-mosaic',16,'cc0e995d97877347bcd93e806c0b007ab769b1e786ff39adcea26130b9d63134'),
 ('Riverhull Shield','riverhull-shield',16,'4d4d34ad22dbd74a5bfdbcb4554c732d758782cb996b72f0a7474f105ec33800'),
 ('Renewal Axe','renewal-axe',16,'941c2bcf2c5b5a6ff13c3cc7ea8268530ce444e23681953ca0df5686cb2ae57c'),
 ('Drift Reed Bow','drift-reed-bow',16,'e5de7a17e8148ff789f56b7da51a4efbe61bcf4cfbc006028bad10ac11a735ad'),
 ('Cinderrail Focus','cinderrail-focus',16,'c6dc8fe443e2fb0bd56ce5ee3747022feab760f2e434974e2de26e3388dd31f2'))
def build(root,fontfile):
    im=Image.new('RGB',(840,440),'#171d25');d=ImageDraw.Draw(im)
    font=lambda n:ImageFont.truetype(str(fontfile),n)
    d.text((24,14),'ORIGINS / Signature inventory studies',font=font(25),fill='#e7edf0')
    d.text((24,46),'Original pixels · native size and nearest-neighbor enlargement · review only',font=font(13),fill='#afbfcf')
    for i,(label,key,n,pin) in enumerate(ITEMS):
        x=24+(i%4)*202;y=80+(i//4)*174
        files=list((root/(key+'-java-review')).rglob('*inventory.png'));assert len(files)==1
        src=Image.open(files[0]).convert('RGBA')
        assert src.size==(n,n) and sha256(src.tobytes()).hexdigest()==pin
        d.rounded_rectangle([x,y,x+190,y+158],8,fill='#252e3a',outline='#445364')
        d.text((x+10,y+8),label,font=font(13),fill='#e6edf0')
        d.text((x+10,y+28),f'{n}×{n}',font=font(11),fill='#a8bac8')
        for xx,bg in [(x+16,'#adb0b3'),(x+91,'#383842')]:
            block=Image.new('RGBA',(64,64),bg)
            block.alpha_composite(src.resize((64,64),Image.Resampling.NEAREST));im.paste(block.convert('RGB'),(xx,y+49))
        for xx,bg in [(x+16,'#adb0b3'),(x+91,'#383842')]:
            block=Image.new('RGBA',(36,36),bg)
            block.alpha_composite(src,((36-n)//2,(36-n)//2));im.paste(block.convert('RGB'),(xx,y+118))
    return im
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
    a=p.parse_args()
    with a.out.open('xb') as f:build(a.root,a.font).save(f,'PNG')
