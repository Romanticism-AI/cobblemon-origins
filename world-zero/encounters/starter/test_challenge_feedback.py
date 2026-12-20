"""Read exact emitted controls: unmet local puzzles must never advance."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from build_starter import build, load_manifest

CASES={
    'moraine':('combine','moraine_clarifier','omc_ctl','Runner'),
    'reedglass':('test','reedglass_load','orl_ctl','Gangboard'),
    'cinderline':('test','cinderline_tram_detour','otr_ctl','Split Tram'),
    'iceglass':('test','iceglass_cross_lens','oir_ctl','West Lens'),
    'fulgar':('combine','fulgar_loop','ofl_ctl','High Walk'),
    'blackglass':('combine','blackglass_balance','obhb_gate','counterweight'),
    'whiteout':('combine','whiteout_compass','owq_ctl','intake North'),
    'thunderhead':('combine','thunderhead_shunt','ots_ctl','one feed'),
    'ashencrown':('combine','ashen_vows','oav_ctl','Three Pledges'),
}

def check(manifest):
    rooms=load_manifest(manifest)
    opts={f:True for _,f,_,_ in CASES.values()}
    with TemporaryDirectory() as d:
        prefix=Path(d)
        path='data/origins_starter/function/check.mcfunction'
        for mode,kwargs in [('current',opts),('without-providers',{}),
                            ('archived',{**opts,'archive_pair_origin':True,'archive_challenge_feedback':True})]:
            out=prefix/mode
            build(out,rooms,verified=True,hooks=True,**kwargs)
            lines=(out/path).read_text().splitlines()
            for site,(phase,_,gate,needle) in CASES.items():
                ix=[i for i,l in enumerate(lines) if l.endswith((f':step/{site}/{phase}',f':pair/{site}/{phase}'))]
                assert len(ix)==2
                if mode=='without-providers':
                    assert all(gate not in l for l in lines)
                    continue
                matches=[lines[i] for i in ix]
                guard=f' if score #armed {gate} matches 1'
                assert all(guard in l for l in matches)
                repl=lines[max(ix)+1:max(ix)+5]
                if mode=='archived':
                    assert all(needle not in l for l in repl)
                    continue
                assert len(repl)==4 and all(needle in l for l in repl[::2]),(site,repl)
                for fallback,advances in zip(repl[::2],matches):
                    assert fallback.startswith(advances.split(guard)[0]+' if score @s ocs_size matches ')
                    # Same mode-specific active role gates, after the exact
                    # inherited site/identity/footprint checks.
                    expected=advances.split(' if score @s ocs_size matches ')[1].split(' run return run ')[0]
                    assert f' if score @s ocs_size matches {expected}{guard}' in fallback
                    assert ' run return run function ' not in fallback and ' run return run tellraw @s ' in fallback
                assert all('physical exit is still open' in l and guard not in l for l in repl[1::2])
                assert all('_done =' not in l for l in repl)
                assert lines[max(ix)].endswith(f':pair/{site}/{phase}')
                assert 'Health:0.0f' in repl[0] and 'if block ' in repl[0]
    print('Nine exact optional controls: correct station/role and missing provider => actionable non-mutating cue; no provider, no recovery branch; archived cues unchanged.')

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('manifest',type=Path);check(p.parse_args().manifest)
