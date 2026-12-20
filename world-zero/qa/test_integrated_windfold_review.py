"""Run against retained exact archives; missing original terrain must fail."""
from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
from unittest.mock import patch
import json
import build_integrated_windfold_review as mod
import compose_authored_habitat_successor as world

def main(a):
    with TemporaryDirectory() as d:
        tmp=Path(d)
        try:
            with patch.object(mod,'GEOMETRY',world.BASE):
                mod.current_world_witness(a.original_geometry)
        except ValueError as e:
            assert 'stand/target geometry lost: Runnel Shelf' in str(e)
        else:raise AssertionError('The pre-survey landscape was incorrectly admitted')
        w=tmp/'world.zip'
        result=world.compose(a.original_geometry,a.grove,{'windfold':a.windfold,'cinderwake':a.cinderwake,'rimeglass':a.rimeglass},w)
        assert result['archive']==mod.GEOMETRY and result['unchangedRegions']==49
        p=tmp/'packs.zip'
        pack=mod.build(a.base.read_bytes(),a.survey_terrain,a.survey.read_bytes(),w,p)
        assert pack['archive']=='f54f07e0877c494c080a81ec7bfeb3b29c24dbb02de89f806ab3bc3a476895d5'
        assert pack['unchangedMembers']==18 and len(pack['actualAuthoredGeometry'])==3
        # Exact retained geometry is enforced before emitting a replacement.
        try:mod.build(a.base.read_bytes(),a.survey_terrain,a.survey.read_bytes(),a.original_geometry,tmp/'wrong.zip')
        except ValueError:assert not (tmp/'wrong.zip').exists()
        else:raise AssertionError('An alias provider was generated for missing terrain')
        for k in pack['members']:assert isinstance(pack['members'][k],str)
        print('Old-missing-face fail-before, exact six-region geometry rebuild, three observed close-facing workstands, one-member replacement PASS')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','original_geometry','grove','windfold','cinderwake','rimeglass','survey_terrain','survey'):p.add_argument(k,type=Path)
    main(p.parse_args())
