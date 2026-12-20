"""Exact native site survey negative controls; no modified archive is written."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from survey_regional_hunt_beds import *
def main(a):
    result=build(a.world,a.roster)
    assert len(result['sitedCandidates'])==4 and not result['nativeSpawnEnabled']
    with ZipFile(a.world) as z:
      for site,p in zip(SITES,result['sitedCandidates'],strict=True):
        _,worlds=load((z,),site[7]);w=worlds[z];x,y,zz=p['bed']
        # A real floor/support obstruction invalidates the candidate, not
        # silently moving the creature to an unauthorized adjacent bed.
        changed=dict(w);changed[(x,y,zz)]='minecraft:basalt'
        try:survey(changed,site)
        except ValueError as e:assert 'flat clear' in str(e)
        else:raise AssertionError('Unauthorized moved/obstructed bed')
        assert visible(w,tuple(p['firstVisibleApproach']),tuple(p['bed']))
        assert p['retreatSteps']>=12 and p['retreatLineOfSightBroken']
        for first,second in zip(p['retreatFeet'],p['retreatFeet'][1:]):
            assert tuple(second) in set(adjacent(w,tuple(first)))
    print('Four exact habitat geometry/clear sight, dry retreats and four obstructed bed mutation refusals PASS')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('world',type=Path);p.add_argument('roster',type=Path);main(p.parse_args())
