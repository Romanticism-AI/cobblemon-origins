"""Stock-free exact reference art selection board, with no model runtime claim."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
from base64 import b64encode
from html import escape
import json
PIN='5e5d49500d44b6abe4a1091b6c5e4b05bde6afd711eae2726b37fa5a893fba87'
def board(pack):
 if sha256(pack.read_bytes()).hexdigest()!=PIN:raise ValueError('exact pack')
 with ZipFile(pack) as z:
  r=json.loads(z.read('origins-stage33-signature-review.json'));parts=[]
  for root in sorted({x['family'] for x in r['items']}):
   rr=[x for x in r['items'] if x['family']==root];parts.append(f'<article><header>{root} · {escape(rr[0]["species"].split(":")[1].title())} · {rr[0]["role"]}</header>')
   for x in rr:
    mode=x['mode'];name=escape(x['label']);reason=escape(x['reason'])
    parts.append(f'<div class="item"><b>{name}</b><small>{mode.upper()} · {escape(x["designSlot"] or "unallocated")}</small>')
    if x['selectedInOptionalArchive']:
     ref=x['prospectiveModel'].split(':',1)[1];p='assets/origins_signature_design/textures/'+ref+('_inventory.png' if mode=='model' else '.png')
    else:p=x.get('unboundReference')
    if p:
     uri='data:image/png;base64,'+b64encode(z.read(p)).decode();n=x['size']
     for bg in ('dark','light'):parts.append(f'<div class="{bg}"><img alt="{name} native" width="{n}" height="{n}" src="{uri}"><img alt="{name} at 16px" width="16" height="16" src="{uri}"><img alt="{name} enlarged" width="64" height="64" src="{uri}"></div>')
    if mode=='model':parts.append(f'<small>Exact {x["cuboids"]} cuboid item-display source. Icon shown here is inventory reference only, not the selected Java GUI rendering.</small>')
    if x['selectedInOptionalArchive']:parts.append(f'<small>Reserved visual code {x["modelReservation"]}; neutral draft carrier, not native equip.</small>')
    parts.append(f'<p>{reason}</p></div>')
   parts.append('</article>')
 return """<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>ORIGINS Stage33 Signature Review</title><style>body{background:#283038;color:#e9e5d8;font:14px system-ui;padding:20px}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}article{border:1px solid #666f73;background:#36414a;padding:10px;border-radius:6px}header{border-bottom:1px solid #687078;padding-bottom:8px;color:#ecd4a2}small{display:block;color:#c7d0cf;padding:4px 0}p{font-size:12px;line-height:1.4}img{image-rendering:pixelated;flex-shrink:0}.dark,.light{display:flex;gap:10px;align-items:center;justify-content:center;height:72px;margin:4px 0;background:#30333a}.light{background:#bfb5a5}.item{padding:8px 0;border-bottom:1px solid #6c727b}</style></head><body><h1>Stage33 / Signature items — 90 families</h1><p>96 earlier choices plus new Flockfork Sight: 97 optional visual selectors (42 item displays, 55 flat inventory), five held choices and four unresolved slots. F011 remains deliberately unselected. Every raster is from the chosen original source or exact explicit pixel border repair; visible references do not prove worn armor, attack/draw states, native equip or graphical client approval. No stock bitmaps included.</p><main>"""+''.join(parts)+"</main></body></html>"
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(board(a.pack))
