import unittest
from select_guardian_multi_balance import select, penalty

def choice(w, turns=5, censored=0):
    return dict(humanPair=w,wildPair=32-w-censored,tie=0,censored=censored,medianTurns=turns)
def row(variant,counts):
    return dict(site='diagnostic',variant=variant,choices=[choice(*n) for n in counts])
class SelectTest(unittest.TestCase):
    def test_penalty(self):
        self.assertLess(penalty(choice(23),32),penalty(choice(32,1),32))
        self.assertLess(penalty(choice(23),32),penalty(choice(0),32))
        self.assertLess(penalty(choice(23),32),penalty(choice(23,5,9),32))
    def test_selection(self):
        b=row('canonical-proposal',[(32,2)]*4)
        v=row('draft-b-not-approved',[(22,6)]*4)
        selected,scores=select(dict(candidateOnly=True,authorization=False,seedsPerPair=32,sites=[b,v]))
        self.assertEqual('draft-b-not-approved',selected['diagnostic'])
        self.assertLess(scores['diagnostic']['draft-b-not-approved'],scores['diagnostic']['canonical-proposal'])
    def test_refuse(self):
        b=row('canonical-proposal',[(23,5)]*4)
        p=dict(candidateOnly=True,authorization=False,seedsPerPair=32,sites=[b,b])
        with self.assertRaises(ValueError):select(p)
        p['sites']=[b];p['authorization']=True
        with self.assertRaises(ValueError):select(p)
        p['authorization']=False;p['seedsPerPair']=16
        with self.assertRaises(ValueError):select(p)
if __name__=='__main__': unittest.main()
