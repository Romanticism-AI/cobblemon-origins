"""Five final historic sprite candidates and a 16-state evidence register."""
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw
import argparse, hashlib, json, zipfile

TEX='assets/origins_rpg/textures/item/equip/'
HIST='9bf1e015b1e38c13dac3c2cd860cfc0834e06018b9c8a6b4dd40ddd447623477'
CENSUS='088bab4176fa17a7ab82081bb1a7af83b55682471048aa819401fdb6de332c3e'
P1='0e25545b7562f8203d8c136c2285c4cbbfadf4f64be7c5fb4065e3cd853f6b82'
P2='5f94bec0b19f91b10e5750992c93e2a014353c89dd80ec71a063bb403d9ee5b8'
ITEMS={421808:('beacon','BEACON RING'),421806:('briar','BRIAR STAFF'),421810:('molt','MOLT AXE'),421801:('spur','LEDGE HOOK'),421812:('thermal','THERMAL MANTLE')}
PALETTES={
    'beacon':'262733 3c4b55 62717a 8c9993 adaa8c 6f414e a84d53 d77267 f2a48c e9c49b',
    'briar':'293232 475145 667050 8c9366 66504b 8c6c54 502f48 8a4c63 c27180 32485f 557b8e 87a3a9',
    'molt':'242b2e 3c5148 59735a 729075 8d895f c3b38a e4d6ab f6eac5 62463d 956951 ba875f',
    'spur':'272738 394253 52647a 7b95a9 a7bdc4 d0dace 533e42 87604f b0876b c6aa79',
    'thermal':'253237 34494a 456765 5a817b 86a49a 534644 845445 b27356 d79567 e5b08a 779087',
}
def sha(data):return hashlib.sha256(data).hexdigest()

def draw(key):
    im=Image.new('RGBA',(32,32))
    d=ImageDraw.Draw(im)
    c=['#'+x for x in PALETTES[key].split()]
    def p(i,*xy):d.polygon(list(zip(xy[::2],xy[1::2])),fill=c[i])
    def l(i,*xy,w=1):d.line(list(zip(xy[::2],xy[1::2])),fill=c[i],width=w)
    def cut(*xy):d.polygon(list(zip(xy[::2],xy[1::2])),fill=(0,0,0,0))
    if key=='beacon':
        # Low oblique octagonal ferrule; angled raised red beacon, four short petals.
        p(0,2,17,5,13,13,10,16,5,20,4,22,2,25,3,26,6,29,8,29,12,27,14,28,18,29,22,26,27,20,29,12,29,6,26,3,23)
        p(1,3,18,7,14,15,12,23,13,26,16,28,22,25,26,20,28,12,28,6,25,4,22)
        p(2,4,18,8,14,14,13,23,14,27,17,28,21,26,23,19,25,11,25,6,22)
        p(3,4,18,8,15,13,14,16,15,12,17,8,20,9,23,7,22)
        p(2,26,22,24,25,20,27,15,27,13,26,21,25)
        cut(8,20,12,17,19,16,23,17,24,20,21,22,16,24,11,23,9,22)
        p(1,15,14,15,8,19,5,23,5,25,7,28,8,28,12,26,14,25,17,20,17)
        p(5,17,10,18,7,21,6,24,6,27,9,27,12,25,14,20,15,17,13)
        p(6,17,10,20,7,24,7,26,9,25,12,20,13,18,12)
        p(7,19,8,22,7,25,8,24,10,21,11,18,11)
        l(8,20,8,23,8);l(9,21,8,22,8)
        p(2,14,10,16,9,17,13,19,14,18,17,16,16)
        p(3,19,5,20,4,21,6,19,7)
        p(4,24,4,26,5,25,8,24,7)
        p(3,27,11,29,10,28,13,25,14,25,12)
        l(3,23,15,24,15)
    elif key=='briar':
        # Forked staff; one left low garnet calyx and one high pale blue.
        p(0,3,28,4,23,10,18,12,14,10,11,7,13,4,12,3,8,5,5,8,4,12,5,14,8,14,12,16,14,21,9,20,5,23,2,27,2,30,5,29,8,26,10,24,10,24,12,20,17,15,20,12,25,8,29,5,30)
        p(4,4,27,6,23,11,18,13,13,15,13,16,15,15,18,12,23,8,28,5,29)
        l(5,6,27,10,23,12,20,w=2)
        p(1,14,14,17,15,20,13,23,9,24,9,23,12,20,16,15,19,13,19)
        l(2,15,16,18,16,22,12,w=2);l(3,18,16,21,13)
        p(1,5,10,8,10,10,9,12,10,14,13,15,16,13,17,11,14,8,12,6,12)
        l(3,11,11,13,15)
        p(6,4,9,6,6,9,5,12,6,13,8,12,10,10,12,7,12,5,11)
        p(7,5,8,8,6,10,6,12,8,10,9,8,9,7,11,5,10)
        l(8,6,8,8,7,10,7,w=2);l(8,8,10,10,9)
        p(9,21,6,23,3,26,3,29,5,28,8,26,9,23,8,22,8)
        p(10,22,6,24,4,27,4,28,5,26,6,25,8,23,7)
        l(11,24,4,26,4);l(11,25,7,27,6)
        l(5,6,24,8,25);l(3,9,20,11,21)
    elif key=='molt':
        # Diagonal short grip under a squat, chipped, ivory fang wedge.
        p(0,3,25,11,17,15,12,14,9,16,5,21,3,26,4,29,7,30,11,28,17,26,21,22,22,20,20,20,16,17,16,12,22,8,29,5,30,3,28)
        p(8,4,26,12,17,16,13,19,14,17,17,11,23,8,28,5,29)
        l(9,6,26,11,22,16,16,w=2);l(10,7,26,10,24)
        p(1,14,14,15,10,18,8,22,10,24,13,21,16,15,17)
        p(2,15,13,17,11,21,11,23,13,20,15,16,15)
        l(3,15,12,17,10,19,10,w=2)
        p(4,18,6,21,4,25,5,28,7,29,11,27,16,25,20,22,21,21,19,22,16,23,13,22,12,21,10,19,10)
        p(5,19,6,22,5,25,6,28,8,28,11,26,14,26,16,24,19,22,20,22,18,24,13,23,11,21,9,19,9)
        p(6,20,6,23,5,26,6,28,8,28,10,26,12,24,11,22,8,20,8)
        p(7,23,6,26,7,27,8,27,10,25,9,24,8,22,7)
        l(6,27,12,25,17,w=2);l(4,22,10,24,12,24,14)
        l(10,5,27,7,29)
    elif key=='spur':
        # The upper crest hooks inward, with a separate crescent aperture at the nose.
        p(0,3,25,5,21,10,17,11,11,14,6,21,3,28,3,30,5,29,9,25,11,23,10,23,8,25,6,21,7,17,11,16,16,17,19,13,23,8,28,5,29,3,28)
        p(1,10,17,12,12,14,8,20,4,27,4,29,5,28,9,25,10,24,9,26,6,24,6,20,7,16,11,15,17,14,19,11,19)
        p(2,11,17,12,12,15,7,20,5,24,5,22,6,18,8,15,12,14,16,13,18)
        p(3,12,15,13,11,16,7,21,5,23,5,22,6,18,8,15,12,14,14)
        l(5,15,9,17,7,20,6,w=2);l(4,26,5,28,6,28,8);l(3,27,8,25,9)
        p(6,4,25,7,21,10,19,13,21,10,24,7,28,5,28)
        l(7,6,25,9,22,11,21,w=2);l(8,6,25,7,26);l(9,5,25,7,27,w=2)
        p(6,9,18,11,16,14,16,17,18,15,20,12,21,9,20)
        p(8,10,18,12,17,14,17,16,18,14,19,11,19)
        l(9,11,18,13,18)
    else:
        # Long, two-panel wind membrane. Dark collar and broad torn hem, not a wingsuit.
        p(0,8,4,12,2,15,3,18,3,20,2,24,4,24,8,26,12,28,18,30,24,29,27,24,28,21,27,18,30,15,28,12,30,8,29,2,27,2,24,5,18,6,12,8,8)
        p(1,9,4,12,3,15,4,18,4,20,3,23,5,23,9,25,12,27,18,29,25,27,26,24,27,21,26,18,28,15,26,12,29,8,28,3,26,6,19,7,13,9,8)
        p(3,9,8,12,6,15,10,14,16,12,20,9,27,5,26,5,24,8,17,8,12)
        p(2,12,12,15,10,15,17,14,21,12,27,10,28,11,24,11,19)
        p(2,19,7,22,7,23,12,25,17,26,23,25,25,22,24,20,26,18,25,17,18,18,12)
        p(3,21,10,22,11,24,15,25,20,23,20,21,16)
        cut(13,3,18,3,19,4,17,6,15,6,13,5)
        p(5,9,5,12,4,15,7,17,7,20,4,23,5,23,8,20,10,17,11,15,11,12,9,8,8)
        l(8,10,5,13,6,15,8,17,8,20,6,22,5,w=2)
        p(5,8,7,12,8,15,10,17,10,21,8,24,7,24,10,22,12,18,12,16,15,13,14,10,12,7,12)
        l(7,9,9,13,10,16,12,18,10,23,9,w=2)
        p(9,15,11,17,11,17,13,15,13)
        l(7,11,12,10,16,8,22,w=2);l(7,20,11,22,15,25,22,w=2)
        l(6,16,14,16,18,15,25,w=2);l(4,8,15,8,18,6,23,w=2)
        l(4,20,13,21,16,22,19);l(10,20,24,21,25,23,24)
        l(8,5,25,8,26,10,25);l(7,24,26,27,25)
        cut(14,27,15,25,16,25,17,27,16,28,15,28)
    return im

def build(archive,census,pilot,action,out):
    supplied=(archive,census,pilot,action)
    if tuple(sha(x.read_bytes()) for x in supplied)!=(HIST,CENSUS,P1,P2):
        raise ValueError('Unrecognized exact archive inputs')
    entries=[x for x in json.loads(census.read_text())['entries'] if x['semantic_id'].startswith('legacy/equipment/')]
    assert len(entries)==16
    out.mkdir()
    (out/'loose-textures').mkdir()
    dark=Image.new('RGB',(820,303),'#222831')
    light=Image.new('RGB',(820,303),'#e4dfd4')
    original_files={}
    final={}
    with zipfile.ZipFile(archive) as z:
        for i,(number,(key,label)) in enumerate(ITEMS.items()):
            stem=str(number)
            old=Image.open(BytesIO(z.read(TEX+stem+'.png'))).convert('RGBA')
            im=draw(key); native=im.resize((16,16),Image.Resampling.NEAREST)
            assert im.size==(32,32) and set(im.getchannel('A').tobytes())=={0,255}
            assert im.tobytes()!=old.tobytes()
            path=out/'loose-textures'/f'{stem}.png';im.save(path)
            final[stem]=path.read_bytes()
            for board,ink in [(dark,'#d8dedb'),(light,'#322e2c')]:
                d=ImageDraw.Draw(board);x=i*164
                d.text((x+8,7),label,fill=ink)
                for src,y,tag in [(old,26,'ARCHIVE'),(im,164,'REDRAW')]:
                    sample=src.resize((16,16),Image.Resampling.NEAREST)
                    big=src.resize((96,96),Image.Resampling.NEAREST)
                    medium=sample.resize((48,48),Image.Resampling.NEAREST)
                    board.paste(big,(x+8,y),big);board.paste(medium,(x+109,y+15),medium)
                    board.paste(sample,(x+125,y+70),sample);d.text((x+8,y+103),tag+'   32 / 16',fill=ink)
        for x in entries:
            number=x['identity_candidates'][0]['cmd']
            state=x['variant']; k=f'{number}' if not state.startswith('pull') else 'loom_'+state
            original_files[k]=z.read(TEX+k+'.png')
    for p in (pilot,action):
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if n.startswith('loose-textures/') and n.endswith('.png'):
                    k=Path(n).stem
                    if k in final: raise ValueError('Overlapping reviewed texture')
                    final[k]=z.read(n)
    expected=set(original_files);assert set(final)==expected and len(expected)==15
    forms={k:Image.open(BytesIO(b)).convert('RGBA').tobytes() for k,b in final.items()}
    assert len({sha(x) for x in forms.values()})==15
    registry=[]
    for x in entries:
        ident=x['identity_candidates'][0]
        n=ident['cmd'];state=x['variant'];k=f'{n}' if not state.startswith('pull') else 'loom_'+state
        orig=Image.open(BytesIO(original_files[k])).convert('RGBA').tobytes()
        assert forms[k]!=orig
        registry.append({'identity':ident,'semantic_id':x['semantic_id'],'state':state,
                         'exact_historic_texture_path':TEX+k+'.png','candidate_file':f'loose-textures/{k}.png',
                         'candidate_batch':('archive_finish' if n in ITEMS else 'archive_action' if n in (421803,421807) else 'archive_pilot'),
                         'previous_png_sha256':sha(original_files[k]),'candidate_png_sha256':sha(final[k]),
                         'candidate_rgba_sha256':sha(forms[k]),'disposition':'archived_redraw_candidate_only',
                         'modern_supersession':None})
    report={'scope':'historical review only; no mounting, binding, gameplay, default or client claims',
            'input_sha256':dict(zip(('earlier_pack','census','pilot','action'),(HIST,CENSUS,P1,P2))),
            'semantic_states':len(registry),'historical_owning_ids':len({x['identity']['cmd'] for x in registry}),
            'distinct_drawn_forms':len(forms),'modern_supersessions':0,
            'known_shared_depiction':{'historic_cmd':421803,'states':['idle','block'],'forms':1},
            'items':registry}
    (out/'Archive-Equipment-Complete-Register.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    dark.save(out/'Archive-Final-Before-After-Dark.png')
    light.save(out/'Archive-Final-Before-After-Light.png')

if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    for n in ('history','census','pilot','action','output'):cmd.add_argument(n,type=Path)
    args=cmd.parse_args()
    build(args.history,args.census,args.pilot,args.action,args.output)
