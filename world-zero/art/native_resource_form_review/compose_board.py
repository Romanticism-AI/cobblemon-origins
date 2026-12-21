"""Separate stock-free candidate plate and private context comparison (never user delivery)."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
def boards(r,out):
 out.mkdir()
 keys=[('stormfern','Stormfern Fiber'),('lockbank','Lockbank Silt Clay'),('sootcap','Sootcap')]
 for mode,states,filename in [('isolated',['available','recovering'],'Stock-Free-Node-States.png'),('context',['stock','available','recovering'],'Private-Exact-Context.png')]:
  im=Image.new('RGB',(300*len(states),950),'#30343a');d=ImageDraw.Draw(im)
  for x,s in enumerate(states):d.text((300*x+5,6),s+' / '+mode,fill='white')
  for y,(key,label) in enumerate(keys):
   d.text((5,28+y*306),label,fill='white')
   for x,s in enumerate(states):im.paste(Image.open(r/f'{key}-{s}-{mode}.png').convert('RGB'),(300*x,48+y*300))
  im.save(out/filename)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('render_dir',type=Path);p.add_argument('output_dir',type=Path);a=p.parse_args();boards(a.render_dir,a.output_dir)
