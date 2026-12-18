import unittest

from audit_rare_availability import illustrative_report, scenario


class AvailabilityCadence(unittest.TestCase):
    def test_matches_explicit_five_minute_hypotheses(self):
        report=illustrative_report()
        for row,mean,median,p90 in zip(report['cases'],(100,200,400,None),
                                      (70,140,280,None),(225,455,920,None),strict=True):
            self.assertEqual(row['meanMinutesToRare'],mean)
            self.assertEqual(row['medianMinutesToRare'],median)
            self.assertEqual(row['p90MinutesToRare'],p90)
        self.assertIs(report['newDefaultRateApproved'],False)
        self.assertIs(report['scenarioInputsFromLiveGameplay'],False)
        self.assertAlmostEqual(report['cases'][1]['noRareChanceByHorizon'],.7379983458)

    def test_handle_no_possible_win_and_certain_win_correctly(self):
        self.assertEqual(scenario(0,1)['noRareChanceByHorizon'],1.)
        self.assertIsNone(scenario(.3,0)['p90MinutesToRare'])
        self.assertEqual(scenario(1,1)['p90MinutesToRare'],5)
        self.assertEqual(scenario(1,1)['noRareChanceByHorizon'],0.)
        self.assertEqual(scenario(1,1,horizon_minutes=4)['noRareChanceByHorizon'],1.)

    def test_reject_invalid_assumptions(self):
        for pair in ((-1,.5),(1.01,.5),(.5,float('nan')),(True,.5)):
            with self.subTest(pair=pair),self.assertRaises(ValueError):
                scenario(*pair)


if __name__=='__main__':
    unittest.main()
