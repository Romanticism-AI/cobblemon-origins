"""Supplement exact later six-held alternative to the original targeted comparison."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw
from build import sprite,png
P=Path(__file__).resolve().parent
def render():
 prior=(P.parent/"stage33-six-held-art-refinement/manual.json").read_bytes()
 assert hashlib.sha256(prior).hexdigest()=="0cf09d0ff24c2f8aa5df8ea10fcdbc7cff9774f7a973f1fd268709a5dbaf05a9"
 current=json.loads((P/"manual.json").read_bytes());old=(P.parent/"stage33-targeted-identity-sprite-review/manual.json").read_bytes();assert hashlib.sha256(old).hexdigest()==current["sourceSha"]
 a={r["identity"]:r for r in json.loads(old)["studies"]};b={r["identity"]:r for r in json.loads(prior)["studies"]};im=Image.new("RGB",(980,552),"#25292f");d=ImageDraw.Draw(im)
 for i,row in enumerate(current["studies"]):
  y=i*275+6;d.text((12,y),row["label"],fill="white");p=a[row["identity"]];q=b[row["identity"]]
  vals=[("Earlier targeted hold",sprite(p["rows"],p["palette"])),("Six-held later review",sprite(q["rows"],q["palette"])),("New native 32",sprite(row["source32"],row["palette"])),("New native 16",sprite(row["source16"],row["palette"]))]
  for j,(l,icon) in enumerate(vals):
   x=j*245+12;d.text((x,y+18),l,fill="white");mag=icon.resize((176,176),Image.Resampling.NEAREST);im.paste(mag,(x,y+36),mag)
   for k,col in enumerate(("#c6c6c6","#53535b")):
    xx=x+55*k;d.rectangle((xx,y+218,xx+47,y+265),fill=col);im.paste(icon,(xx+(48-icon.width)//2,y+218+(48-icon.height)//2),icon)
   sil=Image.new("RGBA",icon.size,"#e7e8e9");sil.putalpha(icon.getchannel("A"));sil=sil.resize((48,48),Image.Resampling.NEAREST);im.paste(sil,(x+114,y+218),sil)
 return png(im)
if __name__=="__main__":Path(sys.argv[1]).write_bytes(render())
