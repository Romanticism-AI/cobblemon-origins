"""Create an exact grouped, offline HTML source-art catalogue without loot odds.

All raster data is the original native 16px. CSS nearest-neighbor scaling at 4×
and 1× can be inspected on light/dark backgrounds; no stock textures redistributed.
"""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
from audit_coverage import audit,ART,HERE,MATERIAL,PIXEL,render,glyph,DROP_STUDIES,require


def catalogue(catalog,manual=HERE/'manual.json',quality=HERE/'quality_holds.json'):
    coverage=audit(catalog,manual)
    expected={(r['name'],r['category']):r for r in coverage['items']}
    images={}
    def add(key,im):
        require(key not in images and sha256(im.tobytes()).hexdigest()==expected[key]['rgbaSha256'],'raster/provenance mismatch')
        buf=BytesIO();im.save(buf,format='PNG',optimize=False)
        images[key]='data:image/png;base64,'+b64encode(buf.getvalue()).decode('ascii')
    for row in json.loads(manual.read_text())['studies']:
        m=row['manual'];add((m['name'],m['category']),render(row))
    names={name:category for name,category in expected}
    for row in json.loads((ART/'material_native_alternatives/manual.json').read_text())['studies']:
        name=row['manual']['name']
        if name in MATERIAL:add((name,names[name]),render(row))
    for study,name,rows,palette,_ in DROP_STUDIES:
        if name in PIXEL:add((name,names[name]),glyph(rows,palette))
    require(images.keys()==expected.keys(),'catalogue image inventory missing')
    q=json.loads(quality.read_text());require(q['schema']=='origins/signed-drop-art-quality-holds/1','invalid hold schema')
    holds=q['holds'];require(set(holds)<=set(names) and all(isinstance(v,str) and v for v in holds.values()),'unsigned/missing hold reason')
    signed=json.loads(catalog.read_text())
    registry={r['id']:r for r in signed['registry']}
    groups=defaultdict(list)
    for b in signed['batch']:
        f=registry[b['id']];realm=tuple(f['realms'])
        group=realm[0] if len(realm)==1 else 'Cross-realm'
        groups[group].append((f,b['drops']))
    def picture(key):
        uri=images[key]
        desc=escape(key[0])
        return ''.join(f'<div class="sample {"light" if bg=="Light" else "dark"}"><span>{bg}</span><div><img class="native" width="16" height="16" alt="{desc} at 1×" src="{uri}"><img class="zoom" width="64" height="64" alt="{desc} at 4×" src="{uri}"></div><span>1× · 4×</span></div>' for bg in ('Light','Dark'))
    fragments=[]
    for group in ('Articuno','Zapdos','Moltres','Cross-realm'):
        family_rows=groups[group];require(family_rows,'missing realm group')
        fragments.append(f'<section id="{group}"><h2>{group} <small>{len(family_rows)} families</small></h2><div class="families">')
        for f,drops in family_rows:
            fragments.append(f'<article class="family" data-family="{f["id"]}"><header><b>{f["id"]} · {escape(f["species"])}</b><small>{escape(" / ".join(f["realms"]))}</small></header><div class="drops">')
            for item in sorted(drops,key=lambda x:(x['category']=='rare_signature',x['name'])):
                key=item['name'],item['category'];p=expected[key];kind={'rare_signature':'Rare signature','common_shared':'Common shared','common_specific':'Common specific'}[key[1]]
                quality_label='HELD — silhouette' if key[0] in holds else 'Candidate — not approved'
                reason=holds.get(key[0],'Offline candidate; actual inventory/client review remains pending.')
                fragments.append(f'<div class="drop" data-name="{escape(key[0])}" data-category="{key[1]}"><span class="badge {key[1]}">{kind}</span><h3>{escape(key[0])}</h3><div class="specimens">{picture(key)}</div><small>{escape(p["status"])}</small><p class="quality {"held" if key[0] in holds else ""}"><b>{quality_label}</b><br>{escape(reason)}</p></div>')
            fragments.append('</div></article>')
        fragments.append('</div></section>')
    hold_list=''.join(f'<li><b>{escape(k)}</b> — {escape(v)}</li>' for k,v in sorted(holds.items()))
    css="""
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#1e2527;color:#edefe8;font-family:system-ui,sans-serif;font-size:14px}
main{max-width:1250px;margin:0 auto;padding:24px}h1{font-size:28px;color:#e6d4a5;margin-bottom:5px}h2{margin-top:30px;border-bottom:1px solid #557075;padding-bottom:9px;color:#e6d4a5}
p{line-height:1.45}a{color:#c6d8c8} nav{position:sticky;top:0;background:#283437;display:flex;gap:14px;flex-wrap:wrap;padding:13px;z-index:1;border-radius:8px}
.families{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}.family{background:#2a3639;border:1px solid #485e63;border-radius:10px;padding:10px}
.family header{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:3px 2px 10px;border-bottom:1px solid #41575a}small{color:#b9c8c6;font-weight:400}.drops{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.drop{padding:8px 3px;min-width:0}h3{font-size:14px;margin:8px 0;min-height:38px}.specimens{display:grid;gap:4px}.sample{border-radius:4px;padding:4px;color:#15191a}.sample.dark{background:#3e4241;color:white}.sample.light{background:#b9bbb2}.sample>div{display:flex;align-items:center;justify-content:center;gap:8px;min-height:68px}.sample>span{font-size:10px}img{image-rendering:pixelated;image-rendering:crisp-edges;flex-shrink:0}.native{width:16px;height:16px}.zoom{width:64px;height:64px}.badge{display:inline-block;background:#435d46;border-radius:4px;padding:3px 5px;font-size:10px}.rare_signature{background:#735542;color:#ffe6ba}.common_shared{background:#446375}.quality{font-size:11px;color:#b9c8c6}.quality.held{color:#ffd39c}.notice{background:#283437;border-left:3px solid #d2a06b;padding:12px 16px}.hold-list{columns:2;line-height:1.45}.hold-list li{margin-bottom:7px;break-inside:avoid}.top{font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:#95a9a9}.numbers{color:#dce2ce;font-size:16px}
@media(max-width:720px){main{padding:14px}.families{grid-template-columns:1fr}.hold-list{columns:1}.drops{grid-template-columns:repeat(2,minmax(0,1fr))}}@media print{body{background:white;color:black}.family{break-inside:avoid}.family,.notice,nav{background:#e8ece7;color:black}.quality,.quality.held,small{color:#242a29}h1,h2{color:black}nav{position:static}}
"""
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ORIGINS · Stage II Drop Art Review</title><style>{css}</style></head><body><main id="top">
<div class="top">ORIGINS · Evidence of source only · Unbound</div><h1>Stage II — Drop Art Catalogue</h1>
<p class="numbers"><b>{len(images)}</b> unique signed materials · <b>77</b> reviewed families · <b>{len(holds)}</b> explicit silhouette holds</p>
<p class="notice"><b>Offline art review, not a resource pack.</b> Every image is the authored 16×16 RGBA raster. Each appears at actual 1× and nearest-neighbor 4× on light and dark backgrounds. All assets remain candidates, including retained prior artwork. Real Minecraft display, visual approval, item binding, issuing and loot odds are unverified or unchanged. Shared-family labels are reused exactly, not new materials. The first thirteen early registry families are outside this exact Stage II batch.</p>
<nav aria-label="Realm groups"><a href="#Articuno">Articuno</a><a href="#Zapdos">Zapdos</a><a href="#Moltres">Moltres</a><a href="#Cross-realm">Cross-realm</a><a href="#holds">Held ambiguities ({len(holds)})</a><a href="#top">Top</a></nav>
{''.join(fragments)}
<section id="holds"><h2>Explicit unresolved silhouettes</h2><p>These are the specific visual ambiguities carried forward from offline review, not the only remaining quality work.</p><ul class="hold-list">{hold_list}</ul></section>
<footer><p class="top">Exact signed catalogue SHA-256 {coverage['catalogSHA256']} · No runtime selectors or assets mounted.</p></footer></main></body></html>'''
    return html,coverage,holds


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();html,cov,holds=catalogue(a.catalog);a.out.write_text(html,encoding='utf-8')
    print(f'{cov["candidateSourceLabels"]} signed unique labels, {cov["signedFamilyCount"]} exact families, {len(holds)} explicit unresolved silhouette holds, no runtime approval.')
