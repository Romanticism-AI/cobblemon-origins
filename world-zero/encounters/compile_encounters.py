"""Compile the first three dungeon contracts from measured authoring sources."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
if __package__:
    from .scheduler import catalog
else:
    from scheduler import catalog

def tuples(p):
    tree=ast.parse(p.read_text())
    result={}
    for statement in tree.body:
        if isinstance(statement,ast.Assign) and len(statement.targets)==1 and isinstance(statement.targets[0],ast.Name):
            key=statement.targets[0].id
            try:result[key]=ast.literal_eval(statement.value)
            except (ValueError,TypeError):pass
    return result

def compile_contracts(world_root,offsets=None):
    offsets={} if offsets is None else offsets
    definitions=catalog()
    assert not definitions['activation']
    assert len(definitions['dungeons'])==9
    authored=[]
    for dungeon in definitions['dungeons']:
        p=world_root/dungeon['realm']/dungeon['source']; literals=tuples(p)
        anchor=literals.get('ENTRY')
        if dungeon['id']=='ashencrown':anchor=literals['STATIONS']['lookout']
        if tuple(anchor)!=tuple(dungeon['entry']):
            raise ValueError(('authorship mismatch',dungeon['id'],anchor,dungeon['entry']))
        x,z=offsets.get(dungeon['realm'],(0,0))
        if type(x)!=int or type(z)!=int or x%16 or z%16:raise ValueError('require whole chunk offset')
        if dungeon['level']!=3:continue
        if dungeon['id']=='moraine':
            local={k:literals[v] for k,v in [('prepare','INTRO'),('test','TEST'),('combine','RETURN'),('guardian_location_proposed','BOSS')]}
        elif dungeon['id']=='reedglass':
            e=literals['ENTRY']; names={'prepare':'intake','test':'inspection','combine':'relief','guardian_location_proposed':'tailrace'}
            local={k:(e[0]-d,e[1]+v,e[2]+u) for k,n in names.items() for u,v,d in (literals['POINTS'][n],)}
        elif dungeon['id']=='cinderline':
            names={'prepare':'survey_desk','test':'fracture','combine':'vent_sightline','guardian_location_proposed':'cold_seam'}
            local={k:literals['POINTS'][n] for k,n in names.items()}
        else:raise ValueError('unhandled level3 fixture')
        local['return']=anchor
        # Existing fixture points are instrumentation, never substitute for a native guardian.
        mechanics={'moraine':['drain','gauge','ledge_window'],'reedglass':['intake','inspection','relief','tailrace'],'cinderline':['fracture','vent_sightline','cold_seam','survey_desk']}[dungeon['id']]
        authored.append({'requiredMechanics':mechanics,'id':dungeon['id'],'realm':dungeon['realm'],'activation':False,'rewardPolicy':None,
            'geometrySha256':hashlib.sha256(p.read_bytes()).hexdigest(),'localAnchors':local,
            'worldAnchors':{k:(a+x,b,c+z) for k,(a,b,c) in local.items()},'declaredOffset':[x,z],
            'placementVerified':False,'nativeAdapter':'missing','guardianAuthored':False})
    return {'schema':'origins/encounter-compiled/1','activation':False,'geometryBaseline':definitions['authorshipBaseline'],'contracts':authored}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--offsets',type=Path,help='JSON {realm:[x,z]}; absent outputs local-only')
    a=p.parse_args();o=json.loads(a.offsets.read_text()) if a.offsets else None
    a.output.write_text(json.dumps(compile_contracts(a.root,o),indent=2)+'\n')
