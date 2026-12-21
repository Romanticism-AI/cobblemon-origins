"""Read all three exact original native region members, with no world launch."""
from argparse import ArgumentParser
from pathlib import Path
from verify_capstone_return_routes import ROUTES,route,read,need
from verify_ashen_return_route import verify,pinned

def all_routes(region_root,ashen_proof,ashen_job):
    out={}
    for name,(region,coords,digest,_,_,anchors) in ROUTES.items():
        blocks=read(pinned(region_root/region.removeprefix('region/'),digest),coords)[1]
        out[name]=route(name,blocks,anchors)
        broken=blocks|{anchors[-1][0]:'basalt'}
        try:route(name,broken,anchors)
        except ValueError as e:need('official dry exit witness changed' in str(e),'wrong obstruction refusal')
        else:raise ValueError('blocked original return accepted')
    out['ASHENCROWN']=verify(ashen_proof,ashen_job,region_root/'r.0.4.mca')[0]
    return out

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('region_root','ashen_proof','ashen_job','out'):p.add_argument(key,type=Path)
    a=p.parse_args();routes=all_routes(a.region_root,a.ashen_proof,a.ashen_job)
    with a.out.open('x') as f:
        for name,points in routes.items():
            print(name,len(points)-1,'exact reciprocal signed return edges')
            f.write(name+'='+','.join(':'.join(map(str,p)) for p in points)+'\n')
