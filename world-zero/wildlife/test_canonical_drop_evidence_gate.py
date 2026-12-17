from dataclasses import replace
from uuid import UUID
import unittest

from canonical_drop_evidence_gate import Binding, Start, End, inspect_pair
from canonical_drop_tables import Species


class GateTest(unittest.TestCase):
    # Model cases exercise rejection; these are not native events or claims.
    native = Species('F028','cobblemon:swinub',('Articuno',),'agent_reviewed',())
    binding = Binding(UUID(int=1),UUID(int=2),'test-world','Articuno','F028','cobblemon:swinub',True)
    start = Start(UUID(int=3),UUID(int=4),binding,True)
    end = End(UUID(int=3),UUID(int=4),UUID(int=2),1,1,'VICTORY',True,True,True,True)

    def test_exact_pair_yields_only_existing_server_binding(self):
        self.assertIs(inspect_pair(self.start,self.end,self.binding,self.native,True),self.binding)

    def test_no_current_binding_or_start_no_candidate(self):
        for start,current in [(None,self.binding),(self.start,None),
                              (self.start,replace(self.binding,encounter=UUID(int=6))),
                              (self.start,replace(self.binding,world='other'))]:
            with self.assertRaises(ValueError):
                inspect_pair(start,self.end,current,self.native,True)

    def test_cannot_infer_real_defeat_for_capture_flee_or_changed_actor(self):
        for key,value in [('result','CAPTURE'),('result','FLED'),('result','FORFEIT'),('result','STOPPED'),
                          ('winner_count',2),('winner_count',True),('loser_count',2),('pvw',False),
                          ('participant',UUID(int=99)),('battle',UUID(int=66)),('original_specimen',UUID(int=99)),
                          ('exact_faint',False),('wild_unowned_original',False),('faced',False)]:
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                inspect_pair(self.start,replace(self.end,**{key:value}),self.binding,self.native,True)

    def test_wrong_realm_form_or_session(self):
        for fields in ({'realm':'Moltres'},{'base_form':False},{'species':'cobblemon:piloswine'},
                       {'encounter':UUID(int=0)},{'encounter':self.start.battle}):
            bind = replace(self.binding,**fields)
            with self.assertRaises(ValueError):
                inspect_pair(replace(self.start,binding=bind),self.end,bind,self.native,True)
        with self.assertRaises(ValueError):
            inspect_pair(self.start,self.end,self.binding,self.native,False)


if __name__=='__main__':
    unittest.main()
