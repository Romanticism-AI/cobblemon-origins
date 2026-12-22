"""Hand-keyed 16/32 alternatives; exact previous held V3 comparison, no selector or live pack."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).parent
SOURCE=ROOT.parent/"stage33-targeted-identity-sprite-review"/"manual.json"
def sha(b):return hashlib.sha256(b).hexdigest()
def png(im):
    b=io.BytesIO();im.save(b,format="PNG",optimize=False);return b.getvalue()
def sprite(rows,palette):
    n=len(rows);assert n in (16,32) and all(len(r)==n for r in rows)
    im=Image.new("RGBA",(n,n))
    for y,row in enumerate(rows):
        for x,char in enumerate(row):
            if char==".":continue
            assert 0<x<n-1 and 0<y<n-1 and char in palette
            im.putpixel((x,y),tuple(bytes.fromhex(palette[char]))+(255,))
    assert im.getbbox() is not None
    return im
def board(studies):
    b=Image.new("RGB",(810,560),"#25292f");d=ImageDraw.Draw(b)
    for i,(label,cells) in enumerate(studies):
        top=12+276*i;d.text((16,top),label,fill="#ffffff")
        for j,(name,im) in enumerate(cells):
            x=16+266*j;d.text((x,top+18),name,fill="#e0dfdd")
            # Enlarged original pixels, true native image at slot light and dark, opaque binary silhouette.
            mag=im.resize((160,160),Image.Resampling.NEAREST);b.paste(mag,(x,top+36),mag)
            for k,color in enumerate(("#c6c6c6","#53535b")):
                xx=x+55*k;d.rectangle((xx,top+202,xx+47,top+249),fill=color)
                b.paste(im,(xx+(48-im.width)//2,top+202+(48-im.height)//2),im)
            alpha=im.getchannel("A");sil=Image.new("RGBA",im.size,"#e7e8e9");sil.putalpha(alpha);ss=sil.resize((48,48),Image.Resampling.NEAREST);b.paste(ss,(x+114,top+202),ss)
    return b
def outputs(manual_raw,old_raw):
    data=json.loads(manual_raw);assert data["schema"]=="origins/quarry-float-native-art-v4/1" and data["reviewOnly"] is True and sha(old_raw)==data["sourceSha"]
    previous={r["identity"]:r for r in json.loads(old_raw)["studies"]};out={};compare=[];manifest=[]
    for row in data["studies"]:
        old=previous[row["identity"]];assert old["judgment"].startswith("HOLD") and old["label"]==row["label"]
        name=row["label"].lower().replace(" ","-");prior=sprite(old["rows"],old["palette"]);new16=sprite(row["source16"],row["palette"]);new32=sprite(row["source32"],row["palette"])
        assert len({sha(png(prior)),sha(png(new16)),sha(png(new32))})==3
        assert new16.tobytes()!=new32.resize((16,16),Image.Resampling.NEAREST).tobytes()
        for n,im in [(16,new16),(32,new32)]:out[f"{name}-{n}.png"]=png(im)
        compare.append((row["label"],[("Prior held V3",prior),("New native 32",new32),("Separate native 16",new16)]))
        manifest.append(dict(identity=row["identity"],priorHeldSha=sha(png(prior)),new16Sha=sha(png(new16)),new32Sha=sha(png(new32)),judgment=row["judgment"],reason=row["reason"],active=False))
    out["inventory-board.png"]=png(board(compare));out["manifest.json"]=(json.dumps(dict(schema="origins/quarry-float-art-v4-receipt/1",reviewOnly=True,sourceSha=sha(old_raw),studies=manifest,boardSha=sha(out["inventory-board.png"])),indent=2,sort_keys=True)+"\n").encode()
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument("archive",type=Path);ap.add_argument("board",type=Path);a=ap.parse_args();out=outputs((ROOT/"manual.json").read_bytes(),SOURCE.read_bytes())
    with zipfile.ZipFile(a.archive,"w")as z:
        for name,raw in sorted(out.items()):
            item=zipfile.ZipInfo(name,(1980,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,raw,compresslevel=9)
    a.board.write_bytes(out["inventory-board.png"])
if __name__=="__main__":main()
