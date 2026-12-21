"""Inspect exact selected textures of optional pack at native 1x, 16px inventory fallback and 4x.
Stock-free self-contained HTML: no code execution, no runtime or model installation."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from base64 import b64encode
from html import escape
from argparse import ArgumentParser
from io import BytesIO
import json
from PIL import Image
from verify_stock_codec import PIN
def board(p):
 if sha256(p.read_bytes()).hexdigest()!=PIN:raise ValueError('exact review pack')
 with ZipFile(p) as z:
  r=json.loads(z.read('origins-stage33-drop-review.json'));groups=[]
  for origin in ('canonical','proposal_only'):
   rows=[x for x in r['items'] if x['origin']==origin]
   groups.append(f'<h2>{origin.replace("_"," ").title()} · {len(rows)}</h2><section>')
   for x in rows:
    stem=x['identity'].split(':')[1];data=z.read('assets/origins_drop/textures/item/'+stem+'.png')
    im=Image.open(BytesIO(data));size=x['size'];uri='data:image/png;base64,'+b64encode(data).decode()
    name=escape(x['label']);quality=escape(x['qualityHold'] or 'Visual review pending')
    groups.append(f'<article><b>{name}</b><small>{x["modelId"]} · {size}px · {escape(x["category"])}</small><div class="s"><div class="dark"><img width="{size}" height="{size}" src="{uri}"><img width="16" height="16" src="{uri}"><img width="{4*size}" height="{4*size}" src="{uri}"></div><div class="light"><img width="{size}" height="{size}" src="{uri}"><img width="16" height="16" src="{uri}"><img width="{4*size}" height="{4*size}" src="{uri}"></div></div><small>{quality}</small></article>')
   groups.append('</section>')
 return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ORIGINS Stage33 Drop Review</title><style>body{font:14px system-ui;background:#283038;color:#eae5d7;padding:20px}section{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}article{background:#36414a;border:1px solid #637076;border-radius:6px;padding:10px}small{display:block;color:#c0c9c9;padding:4px 0}img{image-rendering:pixelated;flex-shrink:0}.s>div{display:flex;align-items:center;justify-content:center;gap:9px;min-height:72px;margin:4px 0;padding:5px}.dark{background:#313038}.light{background:#bfb7a6}.notice{background:#3e4c53;padding:12px;border-left:3px solid #d4a35d}</style></head><body><h1>Stage33 — 153 drop textures</h1><p class="notice">Independent optional resource-pack review. Exact selected original artwork: 136 prior signed native16 source textures unchanged, 14 proposal native16 and three proposal native32. Every row shows authored native 1×, 16px fallback and 4× zoom on dark/light backgrounds. No model activation, loot approval or graphical Minecraft proof. Held quality issues remain unresolved.</p>"""+''.join(groups)+"</body></html>"
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(board(a.pack))
