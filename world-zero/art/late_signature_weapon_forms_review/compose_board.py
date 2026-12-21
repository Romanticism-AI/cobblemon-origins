"""Stock-free offline Blender review; native-size and 16px inventory fallback."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
S=[('mantid_sickles','F054 Mantid Sickles [pair]'),('rimeglass_nozzle_editable','F030 Rimeglass Nozzle'),('seedline_crook','F036 Seedline Crook'),('plumbhook','F090 Plumbhook')]
def compose(root,out):
 b=Image.new('RGB',(1510,1250),'#34363d');d=ImageDraw.Draw(b)
 for i,title in enumerate(['Prior GUI','Study GUI','Study front','Study rear','Inventory prior vs study / 96,32,16 px']):d.text((i*220+4,5),title,fill='white')
 for i,(s,title) in enumerate(S):
  y=25+i*240;d.text((4,y),title,fill='white')
  for j,(v,f) in enumerate([('old','gui'),('new','gui'),('new','front'),('new','rear')]):
   im=Image.open(root/f'{s}_{v}-{f}.png').convert('RGB').resize((210,210),Image.Resampling.LANCZOS);b.paste(im,(j*220,y+20))
  for n,v in enumerate(['old','new']):
   im=Image.open(root/f'{s}_{v}/icon.png').convert('RGBA')
   for k,bg in enumerate(['#35333c','#bfb19f']):
    x=885+k*310;Y=y+20+n*105;d.rectangle((x,Y,x+304,Y+101),fill=bg)
    for size,dx in [(96,6),(32,112),(16,156)]:
     z=im.resize((size,size),Image.Resampling.NEAREST);b.paste(z,(x+dx,Y+3),z)
    d.text((x+180,Y+4),f'{v} native {im.width}',fill='#ddd' if k==0 else '#28282e')
 y=990;d.text((5,y),'Declared held transforms only; comparison without player model; pair has individual independent hands.',fill='white')
 for i,s in enumerate(['mantid_left','mantid_right','rimeglass_nozzle_editable','seedline_crook','plumbhook']):
  for j,v in enumerate(['old','new']):
   im=Image.open(root/f'{s}_{v}-declared-held.png').convert('RGB').resize((135,135),Image.Resampling.LANCZOS);b.paste(im,(i*300+j*137,y+25))
  d.text((i*300+4,y+163),s+' prior | study',fill='white')
 d.text((5,1230),'Source-only candidate; not an authenticated or rendered native Minecraft client. Visual review remains open.',fill='white')
 b.save(out)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('render_dir',type=Path);p.add_argument('output',type=Path);a=p.parse_args();compose(a.render_dir,a.output)
