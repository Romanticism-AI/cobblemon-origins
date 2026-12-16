#!/usr/bin/env python3
"""Build the Stage II catalog from catalog.json, with optional archival attachments."""
from pathlib import Path
from collections import Counter
from xml.sax.saxutils import escape
import argparse, json, re
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfWriter

p=argparse.ArgumentParser()
p.add_argument('--catalog',default=str(Path(__file__).with_name('catalog.json')))
p.add_argument('--output',default='ORIGINS_Stage_II_Registro_v0.21.pdf')
p.add_argument('--archive-text')
p.add_argument('--archive-pdf')
a=p.parse_args()
d=json.loads(Path(a.catalog).read_text())
assert [r['id'] for r in d['registry']]==[f'F{x:03d}' for x in range(1,91)]
assert all(len(b['skills'])==5 and len({s['name'] for s in b['skills']})==5 for b in d['batch'])
assert {r['id'] for r in d['registry'] if r['approval']=='agent_reviewed'}=={b['id'] for b in d['batch']}
assert all(0 <= x['chance_pct'] <= 100 and x['units'] > 0 for b in d['batch'] for x in b['drops'])
roster={r['id']:r for r in d['registry']}
for s,m in [('Body',''),('Bold','-Bold')]:
    pdfmetrics.registerFont(TTFont(s, '/usr/share/fonts/truetype/dejavu/DejaVuSans'+m+'.ttf'))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
tmp=Path(a.output).with_suffix('.part.pdf')
C=canvas.Canvas(str(tmp),pagesize=(595.28,841.89))
C.setTitle('Cobblemon ORIGINS · Registro de vínculos · v'+d['version'])
C.setAuthor('Cobblemon ORIGINS')
NAVY='#132835'; INK='#233544'; TEAL='#00675f'; GRAY='#526371'; PALE='#edf5f3'
page=0; y=0; current_section=''; current_title=''
def color(h): return colors.HexColor(h)
def new(section,title,sub=''):
    global page,y,current_section,current_title
    current_section,current_title=section,title
    if page: C.showPage()
    page+=1
    C.setFillColor(color(NAVY)); C.rect(0,734,596,109,fill=1,stroke=0)
    C.setFillColor(color('#73d9ca')); C.setFont('Bold',10); C.drawString(40,806,'COBBLEMON ORIGINS  /  TRES CORONAS  /  ALPHA I')
    C.setFillColor(colors.white); C.setFont('Bold',24); C.drawString(40,771,title)
    C.setFont('Body',9); C.drawString(40,749,sub[:110])
    C.setStrokeColor(color('#b7c9c9')); C.line(40,47,555,47)
    C.setFillColor(color(GRAY)); C.setFont('Body',8); C.drawString(40,33,'ETAPA II   /   v'+d['version']+'   /   '+section.upper())
    C.drawRightString(555,33,str(page))
    y=714
def para(s,sz=9,leading=None,gap=5,w=514,x=40):
    global y
    po=Paragraph(s,ParagraphStyle('p',fontName='Body',fontSize=sz,leading=leading or sz*1.33,textColor=color(INK),splitLongWords=True))
    _,h=po.wrap(w,9000)
    if y-h <53:
        new(current_section,current_title,'Continuación')
        if y-h <53: raise RuntimeError(f'Oversize text: {s[:70]}')
    po.drawOn(C,x,y-h); y-=h+gap
def title(t):
    global y
    y-=3; para(f'<font color="{TEAL}"><b>{escape(t.upper())}</b></font>',8.4,11,4)
def item(k,v,sz=8.7):
    para('<b>'+escape(k)+'</b> '+escape(v),sz)
def link(k,url):
    para(f'<link href="{escape(url)}" color="{TEAL}">{escape(k)}</link>',8.3,11,2)
new('Resumen','Registro de vínculos','Auditoría y fichas de diseño revisadas')
title('Estado de Etapa II')
counts=Counter(r['approval'] for r in d['registry'])
para(f"{counts['user_approved']} direcciones conservadas · {counts['agent_reviewed']} revisadas · {counts['pending']} pendientes",15,21,10)
for t in d['rules']: para(escape(t),9)
title('Distribución de la propuesta completa')
roles=('Guardian','Warrior','Rogue','Hunter','Mage','Priest')
sets=[d['registry']]+[[x for x in d['registry'] if k in x['realms']] for k in ('Articuno','Zapdos','Moltres')]
para('  |  '.join(['Reino']+list(roles)),8.5)
for name,subset in zip(('Global','Articuno','Zapdos','Moltres'),sets):
    ct=Counter(x['class'] for x in subset)
    item(name,' / '.join(str(ct[k]) for k in roles)+'   ·   '+str(len(subset))+' accesibles',9.3)
title('Riesgos que la suma no muestra')
for t in d['risks']: para(escape(t),8.5)
title('Límite de esta edición')
para('Ficha revisada no significa juego implementado o balance probado. El PDF histórico v0.20 no se recuperó como archivo: sus cambios rastreables se reconstruyen a partir del chat. El registro anterior conserva los anexos y las láminas históricas; aquí se recogen las decisiones previas y las 77 fichas revisadas.',8.8)

new('Continuidad histórica','Decisiones conservadas','Prevalece la última corrección confirmada sobre tablas históricas')
for t in d['approvedNotes']: para(escape(t),9.3)
title('Próximo paso')
para(escape(d['resume']),9.3)
title('Validación que sigue pendiente')
for t in d['acceptance']: para(escape(t),8.8)
for k in range(0,90,30):
    new('Auditoría', 'Auditoría · F%03d–F%03d'%(k+1,k+30), 'ID, especie, presencia por reino y criterio de clase de la Etapa II')
    for i,r in enumerate(d['registry'][k:k+30]):
        if i%2==0:
            C.setFillColor(color(PALE)); C.rect(40,y-14,515,16,fill=1,stroke=0)
        realm=''.join(x[0] for x in r['realms'])
        code={'user_approved':'A','agent_reviewed':'R','pending':'P'}[r['approval']]
        item(r['id']+'  '+r['species'], f'·  {realm}  ·  {code}  ·  {r["class"]}  /  {r["motif"]}',8)
    para('A = dirección aceptada; R = revisión multiagente; P = pendiente. Reinos: A Articuno, Z Zapdos, M Moltres.',8)
sprites=[["X262333 B774643 CBD7651 D402F54 E873F92 FDB7FE3 WF4DFCA","................/.....BBBBBB...../....XX....XX..../....XX....XX..../....XXXXXXXX..../...XBCCCCCCBX.../...XCDDDDDDBX.../...XCDDDEDDBX.../...XCDDEFEDBX.../...XCDEEFEDBX.../...XCDEFFEDBX.../...XBDDWWWDBX.../..XXXCCCCCCCXX../..XBBBBBBBBBBX../...XXXXXXXXXX.../................"],["X242431 B3D3548 C786C83 D7C2E53 ED96377 FF9A2A2","................/................/................/...XXCCXXCCXX.../..XBB......XBX../..XBX......XBX../..XB........BX../..XB........BX../...XB......BX.../...XC......CX.../....XEDBBDEX..../....XBDFEDBX..../......DEED....../......XDDX....../.......XX......./................"],["X323337 B654B48 C938B82 DC8C6A8 EF2E7C8 F727F83","................/................/....XXXXXXXX..../..XXEDXEDXEDXX../..XCEDCEDCEDED../.XDDEDCEDCEDEDX./.XDDDDCEDCEDDDX./.XDDDDCDDCDDCXX./..XCCCDDDCDDBX../..XXBCDCDCDBBX../...XBCCCDCDBB.../...XXXBFFFCBX.../.....XBBFFBB..../.......XBBX...../........XX....../................"],["X242733 B2D4261 C536C87 D745B43 EBA844C FE6B370","................/................/.......XXXXXX.../......XCCCCCCX../......XBBBBBBX../.......XCCBBBX../.......XCCBBBX../.......XCCBBBX../.....XXXBBBBBX../.....XCCBBBBBX../...XBBBBBBBBBX../...XCCCBXXXXXX../..XEFFFFFEEEEX../..XDEEDDEEDDEX../...XXXXXXXXXX.../................"],["X292D36 B586C72 C91A7A1 D4C877D EA1D5BB FE2F2D5 RBC5B74","................/................/..XXX......XXX../..XCX..XX..XCX../..XCX.XEDX.XCX../..XC..XFEX..CX../..XB..XFEX..BX../..XB..XFRX..BX../..XB..XEEX..BX../...XBBXDDXBBX.../...XXC.XX.CXX.../.....XBBBBX...../.....XBCCBX...../......XBBX....../......XXXX....../................"]]
for idx,b in enumerate(d['batch']):
    sprite = sprites[idx] if idx < len(sprites) and b['id'] == f'F{14+idx:03d}' else None
    r=roster[b['id']]
    new('Ficha revisada',b['id']+'  /  '+r['species'],r['class']+' — '+b['title']+'   ·   '+', '.join(r['types'])+'   ·   '+', '.join(r['realms']))
    if sprite:
        C.setFillColor(color(PALE)); C.roundRect(499,778,54,52,6,stroke=0,fill=1)
        pal, grid = sprite
        pal = {q[0]:q[1:] for q in pal.split()}
        for sy,row in enumerate(grid.split('/')):
            for sx,pix in enumerate(row):
                if pix!='.':
                    C.setFillColor(color('#'+pal[pix])); C.rect(506+sx*2.5,784+(15-sy)*2.5,2.5,2.5,stroke=0,fill=1)
    item('Hábitat:',b['habitat']); para(escape(b['identity']))
    title('Family Passive'); item(b['passive']['name']+':',b['passive']['effect'])
    title('Bond Skills')
    for s in b['skills']:
        item(s['name'],f"· CD {s['cooldown_s']:g} s · preparación {s['cast_s']:g} s · {s['target']}. {s['effect']}",8.6)
    title('Signature Equipment')
    for q in b['equipment']:
        item(q['item']+' / '+q['slot']+' — '+q['interaction']+':',q['effect'])
        item('Concepto original:',q['art'])
    title('Drops y receta provisional')
    para(escape(' + '.join(f"{x['name']} ({x['category']}, {x['chance_pct']}%, 1 unidad)" for x in b['drops'])+'. Tiradas independientes.'),8.5)
    item(b['recipe']['profession']+':',b['recipe']['components'])
    title('Rol, límites técnicos y revisión')
    item('Juego individual y grupal:',b['group'],8.3)
    item('Dependencias:',b['dependencies'],8.3)
    for review in b['reviews']: item('Revisión:',review,8.1)
    for i,url in enumerate(b['sources']): link('Fuente '+str(i+1),url)
if a.archive_text:
    for rec in json.loads(Path(a.archive_text).read_text()):
        new('Anexo recuperado',rec['title'],'Respaldo histórico · incluye propuestas superadas; no es validación')
        link('Abrir fuente original',rec['url'])
        for raw in rec['lines']:
            if y < 97: new('Anexo recuperado',rec['title'],'Continuación del respaldo histórico')
            if raw.startswith('#'):
                title(raw.lstrip('# ').replace('&#124;','/'))
            else:
                para(escape(raw),7.6,10,2)
C.save()
writer=PdfWriter()
writer.append(str(tmp))
if a.archive_pdf: writer.append(a.archive_pdf,outline_item='Registro original v0.07 (respaldo histórico)')
writer.add_metadata({'/Title':'Cobblemon ORIGINS · Etapa II · v'+d['version'],'/Author':'Cobblemon ORIGINS'})
with open(a.output,'wb') as f: writer.write(f)
tmp.unlink()

# Object streams preserve selectable text and reduce repeated page object overhead.
try:
    import fitz
except ImportError:
    pass
else:
    out = Path(a.output)
    minified = out.with_suffix('.min.pdf')
    with fitz.open(out) as document:
        document.save(minified, garbage=4, deflate=True, use_objstms=1)
    if minified.stat().st_size < out.stat().st_size:
        minified.replace(out)
    else:
        minified.unlink()
