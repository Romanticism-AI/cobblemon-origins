"""Recovered original four unresolved hand-keyed icon studies. No selector/slot/name approval."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from hashlib import sha256
import json
OUT=Path(__file__).parent
PALETTES={
 'crownfin':{'o':'#35232a','b':'#53303a','s':'#823a38','r':'#be4b39','m':'#e87536','h':'#f7a94d','w':'#ffe6a3','g':'#b88138','G':'#e8be56','L':'#fff0b1','k':'#79513f','K':'#ad7850'},
 'balloon':{'o':'#582f49','s':'#974e71','m':'#ce7396','p':'#ed9eb2','h':'#ffd7d2','w':'#fff4e7','g':'#a87947','G':'#edc978','k':'#74513d','c':'#8a4969'},
 'bell':{'G':'#f3c563','g':'#aa7136','o':'#4b3224','s':'#79512f','b':'#aa7136','m':'#d99b43','h':'#f3c563','w':'#ffedaf','k':'#382c2b','r':'#7d3442','R':'#b75056'},
 'mantle':{'o':'#233449','s':'#2e4964','b':'#3a6381','m':'#477f9d','h':'#73abbd','w':'#b7e3d7','p':'#957595','P':'#c4a0af','g':'#ab8759','G':'#e3c991'}
}
def sprite(name,size,rows):
 p=PALETTES[name];im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
 for y,line in rows.items():
  for run in line.split():
   span,code=run[:-1],run[-1];a,*b=span.split('-');x=int(a);z=int(b[0]) if b else x
   assert 0<=x<=z<size and 0<=y<size and code in p,(name,y,run)
   d.line((x,y,z,y),fill=p[code],width=1)
 return im
TINY={
'crownfin':{
 1:'13-14o',2:'12o 13w 14o',3:'10o 11h 12w 13m 14o',4:'10o 11w 12m 13s 14o',5:'8o 9h 10h 11m 12s 13o',
 6:'8o 9h 10m 11r 12o',7:'6o 7h 8h 9m 10r 11o',8:'5-6o 7h 8m 9r 10o',9:'5o 6G 7g 8w 9m 10o',
 10:'4o 5G 6L 7G 8g 9o',11:'3o 4k 5G 6g 7o 8o',12:'2o 3K 4k 5o',13:'1o 2G 3k 4o',14:'1-3o'
},'balloon':{
 1:'5-9o',2:'3-4o 5-7h 8-9p 10-11o',3:'2o 3-5h 6-8p 9-11m 12o',4:'2o 3h 4w 5h 6-9p 10-11m 12o',
 5:'2o 3h 4-8p 9-10m 11s 12o',6:'2o 3-6p 7-9m 10-11s 12o',7:'3o 4-7m 8-10s 11o',8:'4-5o 6-9s 10o',
 9:'6o 7-8m 9o',10:'7o 8G 9o',11:'8g',12:'7g',13:'6g 7G',14:'6k 7g'
},'bell':{
 1:'6-9o',2:'6o 7G 8g 9o',3:'5o 6r 7R 8r 9o',4:'5-10o',5:'4o 5-6h 7-8m 9b 10s 11o',
 6:'4o 5h 6w 7-8m 9b 10s 11o',7:'4o 5h 6-7m 8-10b 11o',8:'3o 4h 5-6m 7-9b 10-11s 12o',
 9:'2o 3-5h 6-10m 11-12s 13o',10:'2o 3-5w 6-10h 11-12b 13o',11:'3-5o 6-9k 10-12o',
 12:'6o 7G 8b 9o',13:'7-8o'
},'mantle':{
 1:'6-8o 10-11o',2:'4-5o 6h 7w 8m 9o 10h 11w 12o',
 3:'3o 4h 5-7m 8h 9G 10g 11h 12b 13o',
 4:'2o 3h 4-6m 7b 8h 9G 10g 11m 12b 13o',
 5:'2o 3h 4-5m 6b 7h 8-9m 10b 11m 12s 13o',
 6:'2o 3m 4-5b 6h 7-8m 9-10b 11m 12s 13o',
 7:'1o 2h 3m 4b 5h 6-7m 8-10b 11s 12o',
 8:'1o 2m 3b 4h 5-6m 7b 8m 9b 10s 11o',
 9:'1o 2m 3h 4-5m 6-8b 9p 10o',
 10:'1o 2h 3-4m 5b 6m 7p 8P 9o',
 11:'1o 2m 3b 4m 5p 6P 7o',
 12:'1o 2P 3p 4m 5P 6o',13:'2o 3P 4p 5o',14:'3-4o'
}}
DETAIL={
'crownfin':{
 2:'27-29o',3:'26o 27-28w 29o',4:'25o 26w 27h 28m 29o',5:'24o 25w 26h 27-28m 29o',6:'23o 24w 25h 26m 27r 28s 29o',
 7:'22o 23w 24h 25-26m 27r 28s 29o',8:'19o 20h 21w 22w 23h 24m 25r 26m 27r 28s 29o',9:'18o 19h 20L 21w 22h 23m 24r 25h 26m 27s 28o',
 10:'19o 20w 21h 22m 23r 24m 25r 26s 27o',11:'18o 19w 20h 21m 22r 23h 24m 25s 26o',
 12:'15o 16h 17w 18w 19h 20-21m 22h 23m 24r 25o',13:'15o 16h 17w 18h 19m 20r 21m 22r 23s 24o',
 14:'15o 16w 17h 18m 19r 20m 21r 22s 23o',15:'12o 13h 14w 15w 16h 17m 18r 19m 20r 21s 22o',
 16:'12o 13h 14w 15h 16m 17r 18m 19r 20s 21o',17:'10-11o 12o 13w 14h 15m 16r 17m 18r 19s 20o',
 18:'9o 10G 11g 12L 13w 14h 15m 16r 17s 18-19o',19:'8o 9G 10L 11G 12g 13L 14m 15r 16s 17o 18G 19o',
 20:'8o 9g 10G 11L 12G 13g 14G 15m 16r 17g 18L 19G 20o',21:'7o 8K 9k 10g 11G 12L 13G 14g 15G 16G 17L 18G 19g 20o',
 22:'6o 7K 8k 9K 10o 11g 12G 13L 14G 15g 16G 17g 18-19o',23:'5o 6K 7k 8K 9k 10o 11-12o 13g 14G 15g 16-17o',
 24:'4o 5K 6k 7K 8k 9o 13-15o',25:'3o 4G 5K 6k 7K 8o',26:'2o 3G 4L 5G 6k 7o',27:'2o 3g 4G 5g 6o',28:'2-5o'
},'balloon':{
 2:'10-20o',3:'8-9o 10-14h 15-19p 20-21o',4:'6-7o 8-11h 12-14w 15-19p 20-22m 23o',
 5:'5o 6-9h 10-12w 13-17h 18-21p 22-23m 24o',6:'4o 5-8h 9w 10-12h 13-19p 20-23m 24o',
 7:'4o 5h 6w 7-11h 12-19p 20-23m 24s 25o',8:'3o 4-5h 6w 7-9h 10-19p 20-23m 24s 25o',
 9:'3o 4-6h 7-10p 11-17p 18-22m 23-24s 25o',10:'3o 4-6h 7-15p 16-20m 21p 22-23m 24s 25o',
 11:'3o 4-5h 6-13p 14-18m 19-20p 21m 22-24s 25o',12:'4o 5-12p 13-17m 18p 19-21m 22-24s 25o',
 13:'4o 5-9p 10-16m 17p 18-21m 22-23s 24o',14:'4o 5-7p 8-15m 16p 17-20m 21-23s 24o',
 15:'5o 6-8p 9-14m 15p 16-20m 21-22s 23o',16:'6o 7-11m 12-15p 16-19m 20-21s 22o',
 17:'7o 8-12m 13-15p 16-19m 20s 21o',18:'8-9o 10-15m 16-19s 20o',19:'10-11o 12-16s 17-19o',
 20:'12o 13-16m 17o',21:'11o 12-13h 14m 15m 16h 17-18o',22:'11o 12m 13G 14-15g 16G 17m 18o',23:'12o 13g 14G 15g 16G 17o',
 24:'15g 16G',25:'16g 17k',26:'16G 17g',27:'15G 16g',28:'14g 15G',29:'13g 14G 15k',30:'13-14k'
},'bell':{
 2:'13-19o',3:'12o 13-15h 16-18b 19o',4:'12o 13h 14-17o 18b 19o',5:'12o 13-15h 16-18b 19o',
 6:'10-12o 13r 14R 15r 16h 17b 18-20o',
 7:'9o 10-12R 13r 14-16o 17-19r 20-21o',8:'8o 9R 10-12r 13-18o 19r 20-22o',
 9:'7o 8R 9r 10-11o 12-14h 15-18m 19-21b 22o',10:'6o 7R 8r 9-11h 12w 13-17m 18-20b 21s 22o',
 11:'6o 7r 8o 9h 10w 11-13h 14-17m 18-20b 21s 22o',12:'5o 6R 7r 8o 9h 10w 11h 12-17m 18-20b 21s 22o',
 13:'5-6o 8o 9h 10-11w 12h 13-17m 18-20b 21s 22o',14:'7o 8h 9w 10-11h 12-17m 18-21b 22s 23o',
 15:'7o 8-9h 10w 11h 12-16m 17-21b 22-23s 24o',16:'7o 8-9h 10w 11h 12-16m 17-21b 22-23s 24o',
 17:'6o 7-9h 10w 11h 12-16m 17-21b 22-23s 24o',18:'5o 6-9h 10-11w 12h 13-17m 18-22b 23-24s 25o',
 19:'4o 5-10h 11-12w 13-17h 18-22m 23-25b 26o',20:'3o 4-11h 12-16w 17-21h 22-25m 26s 27o',
 21:'3o 4-9w 10-16h 17-22m 23-25b 26s 27o',22:'3o 4-6h 7-10b 11-20s 21-23b 24-26s 27o',
 23:'4-6o 7-10s 11-13k 14-18k 19-22s 23-26o',24:'7-10o 11-14k 15-18k 19-22o',25:'13o 14-16b 17o',
 26:'13o 14h 15m 16b 17o',27:'14-16o'
},'mantle':{
 2:'12-15o 19-23o',
 3:'9-11o 12h 13w 14h 15m 16-18o 19h 20-21w 22m 23o',
 4:'7-8o 9h 10-12w 13h 14m 15-16b 17s 18h 19-21w 22h 23b 24o',
 5:'5-6o 7h 8-10h 11-13m 14h 15-17b 18m 19h 20G 21g 22h 23m 24b 25o',
 6:'4o 5h 6-8h 9-11m 12b 13h 14-17m 18b 19h 20G 21w 22G 23h 24m 25b 26o',
 7:'3o 4h 5-7m 8-10m 11-12b 13h 14-17m 18b 19h 20g 21G 22g 23m 24-26b 27o',
 8:'3o 4h 5-7m 8-9b 10h 11-12m 13h 14-16m 17-18b 19h 20-22m 23-25b 26s 27o',
 9:'3o 4h 5-7m 8b 9h 10-12m 13h 14-17m 18b 19m 20h 21-23m 24-26b 27o',
 10:'2o 3h 4-6m 7-8b 9h 10-12m 13b 14-17m 18b 19-21m 22h 23-25b 26s 27o',
 11:'2o 3h 4-5m 6-7b 8h 9-11m 12b 13m 14-16b 17m 18-19b 20-21m 22h 23-25b 26s 27o',
 12:'2o 3h 4m 5-7b 8h 9-11m 12b 13m 14-16b 17m 18-19b 20m 21h 22-24m 25b 26s 27o',
 13:'2o 3m 4-6b 7h 8-10m 11b 12m 13-15b 16m 17-19b 20h 21-23m 24b 25s 26o',
 14:'2o 3m 4-5b 6h 7-9m 10b 11m 12-14b 15m 16-18b 19h 20-22m 23b 24s 25o',
 15:'2o 3m 4b 5h 6-8m 9b 10m 11-13b 14m 15-17b 18h 19-21m 22b 23s 24o',
 16:'1o 2h 3b 4h 5-7m 8b 9m 10-12b 13m 14-16b 17h 18-20m 21b 22s 23o',
 17:'1o 2h 3b 4h 5-6m 7b 8m 9-11b 12m 13-15b 16h 17-19m 20b 21s 22o',
 18:'1o 2m 3b 4h 5-6m 7b 8m 9-10b 11m 12-14b 15h 16-18m 19b 20s 21o',
 19:'1o 2m 3h 4-5m 6b 7m 8-10b 11m 12-13b 14h 15-17m 18b 19p 20o',
 20:'1o 2m 3h 4m 5b 6m 7-9b 10m 11-12b 13h 14-15m 16b 17p 18P 19o',
 21:'1o 2m 3h 4m 5b 6m 7-8b 9m 10-11b 12h 13m 14b 15p 16P 17p 18o',
 22:'1o 2m 3h 4m 5b 6m 7b 8m 9-10b 11h 12m 13p 14P 15p 16o 17o',
 23:'1o 2m 3h 4m 5b 6m 7b 8m 9b 10h 11p 12P 13p 14o 15o',
 24:'1o 2p 3h 4m 5b 6m 7b 8m 9p 10P 11p 12o 13o',
 25:'1o 2P 3p 4m 5b 6m 7p 8P 9p 10o 11o',
 26:'2o 3P 4p 5m 6P 7p 8o 9o',
 27:'3o 4P 5-6p 7P 8o',28:'4-7o'
}}
def board(icons):
 im=Image.new('RGB',(920,650),'#d2c8b9');d=ImageDraw.Draw(im);font=ImageFont.load_default()
 d.text((18,12),'ORIGINS / UNALLOCATED SIGNATURE VISUAL STUDIES / NOT IN RUNTIME',fill='#27231f',font=font)
 d.text((18,29),'Original pixel rows. Native 16 slot and separate full 32 art. Enlarged color and monochrome for inspection.',fill='#453f35',font=font)
 labels={'crownfin':'Crownfin Sword / F003 (name unresolved)','balloon':'Decoy Balloon / F002 (off-hand kind unresolved)','bell':'Resonant Bell / F010 (slot unresolved)','mantle':'Wraithsilk Mantle / F012 (slot unresolved)'}
 for j,(name,(small,big)) in enumerate(icons.items()):
  y=60+j*145;d.text((18,y),labels[name],fill='#27231f',font=font)
  for c,src in enumerate([small,big.resize((16,16),Image.Resampling.NEAREST),big]):
   xx=26+c*72;pad=18 if c<2 else 34;d.rectangle((xx,y+20,xx+pad,y+20+pad),fill='#a8a8a8',outline='#676767');im.paste(src,(xx+1,y+21),src)
   d.rectangle((xx,y+65,xx+pad,y+65+pad),fill='#292d36',outline='#686d75');im.paste(src,(xx+1,y+66),src)
  for c,src in enumerate([small,big]):
   xx=255+c*160;z=src.resize((128,128),Image.Resampling.NEAREST);d.rectangle((xx,y+10,xx+127,y+137),fill='#857e71');im.paste(z,(xx,y+10),z)
  for c,src in enumerate([small,big.resize((16,16),Image.Resampling.NEAREST)]):
   mask=src.getchannel('A');sil=Image.new('RGBA',src.size,'#2d2b29');sil.putalpha(mask);z=sil.resize((96,96),Image.Resampling.NEAREST);xx=605+c*116;d.rectangle((xx,y+23,xx+95,y+118),fill='#eee6d7');im.paste(z,(xx,y+23),z)
 im.save(OUT/'inventory-size-board.png')
def main():
 icons={};manifest=[]
 for name in PALETTES:
  tiny=sprite(name,16,TINY[name]);large=sprite(name,32,DETAIL[name]);icons[name]=(tiny,large)
  for size,img in ((16,tiny),(32,large)):
   namefile=f'{name}-{size}.png';img.save(OUT/namefile);alpha=img.getchannel('A');bbox=alpha.getbbox();assert bbox and all(0<v<size for v in bbox)
   manifest.append(dict(study=name,size=size,file=namefile,sha256=sha256((OUT/namefile).read_bytes()).hexdigest(),bounds=bbox,opaquePixels=sum(x==255 for x in alpha.getdata()),selection='HOLD'))
 board(icons);(OUT/'manifest.json').write_text(json.dumps(dict(schema='origins/unallocated-signature-pixel-study/1',selectorBinding=False,namesRatified=False,rows=manifest),indent=2)+'\n')
if __name__=='__main__':main()
