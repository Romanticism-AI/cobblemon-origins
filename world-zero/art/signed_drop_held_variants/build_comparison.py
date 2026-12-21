"""Render the 34 exact held alternatives beside original 16x art; no stock files or approvals."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path
import json
from review_variants import review, ART, render, require

def uri(image):
    b=BytesIO();image.save(b,format='PNG')
    return 'data:image/png;base64,'+b64encode(b.getvalue()).decode('ascii')

def compare(source,catalog):
    items,proof=review(source,catalog)
    old={}
    for folder in ('signed_drop_native16_candidates','material_native_alternatives'):
        for row in json.loads((ART/folder/'manual.json').read_text())['studies']:
            name=row['manual']['name']
            if name not in old:old[name]=render(row)
    html=[]
    for slug,im,p in items:
        before=old[p['name']]
        require(sha256(before.tobytes()).hexdigest()==p['priorRGBA'],'old image mismatch')
        def block(image,label):
            data=uri(image)
            return f'<div class="asset"><b>{label}</b>'+''.join(
                f'<div class="samples {bg}"><img width="16" height="16" alt="{label} 1×" src="{data}"><img width="64" height="64" alt="{label} 4×" src="{data}"></div>'
                for bg in ('day','night'))+'</div>'
        html.append(f'<article><h2>{escape(p["name"])}</h2><small>{p["family"]} · {escape(p["equipmentAssociation"])}</small><div class="row">{block(before,"Current")}{block(im,"Alternative")}</div><p><b>HOLD:</b> {escape(p["heldAmbiguity"])}</p></article>')
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ORIGINS • Held material variants</title><style>
body{background:#202b32;color:#f0efea;font:15px system-ui;margin:20px}main{max-width:1200px;margin:auto}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:10px}article{padding:12px;background:#2f4047;border:1px solid #577078;border-radius:7px}h2{font-size:17px;margin:0 0 7px;color:#f2ddae}.row{display:flex;gap:8px;padding-top:7px}.asset{flex:1}small,p{color:#c4cdca}p b{color:#ffd19a}.samples{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:6px;min-height:68px;border-radius:3px}.day{background:#b9bbb2}.night{background:#343638}img{image-rendering:pixelated;image-rendering:crisp-edges}h1{color:#f2ddae}.notice{padding:12px;background:#273b44;border-left:3px solid #bba577}
</style><body><main><h1>ORIGINS — Held variant comparisons</h1><div class="notice">34 alternative silhouettes. Existing 136 signed source keys and all 34 original quality holds remain unchanged; no good or bad comparative judgment here is approval. Original exact native 16px rasters at 1× and nearest-neighbor 4×, light &amp; dark; no stock artwork, no installed resource pack, no native graphical client observation.</div><div class="grid">"""+''.join(html)+'</div></main></body></html>'

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('source','catalog','out'):p.add_argument(name,type=Path)
    a=p.parse_args();a.out.write_text(compare(a.source,a.catalog))
