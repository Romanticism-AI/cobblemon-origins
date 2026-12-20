from fractions import Fraction
import unittest

from skinning_pace import CURVE,LEGACY,REVIEW,PACE,audit,probability_finished,p90_victories


class PaceTests(unittest.TestCase):
    def test_known_milestones_and_first_bonus(self):
        old,new=PACE[LEGACY],PACE[REVIEW]
        self.assertEqual((old.gain(0,0),old.gain(16,1),old.reaches(576)),(16,8,71))
        self.assertEqual((new.gain(0,0),new.gain(32,1),new.reaches(576)),(32,64,10))
        self.assertEqual(new.gain(575,9),1)
        self.assertEqual(new.gain(576,10),0)
        self.assertEqual(len({p.pin for p in PACE.values()}),len(PACE))
        self.assertEqual([new.reaches(v) for v in CURVE],[0,1,2,2,3,4,5,7,8,10])

    def test_exact_binomial_and_p90_bound(self):
        p=Fraction(3,4)
        self.assertEqual(probability_finished(1,2,p),Fraction(15,16))
        for needed,bound in ((1,2),(10,16),(71,102)):
            self.assertEqual(p90_victories(needed,p),bound)
            self.assertLess(probability_finished(needed,bound-1,p),Fraction(9,10))
            self.assertGreaterEqual(probability_finished(needed,bound,p),Fraction(9,10))

    def test_hypothetical_supply_caps_and_cadence(self):
        data=audit()
        self.assertTrue(data['modeled_only'])
        self.assertFalse(data['measured_field_cadence'])
        self.assertEqual(len(data['rows']),4*3*4*3)
        result={(r['lane'],r['hypothetical_eligible_wins_per_hour'],r['hypothetical_paid_batches_per_hour']):r
                for r in data['rows'] if r['chance']==.75}
        self.assertEqual(result[LEGACY,6,12]['expected_hunt_hours'],15.7778)
        self.assertEqual(result[REVIEW,6,12]['expected_hunt_hours'],2.2222)
        self.assertEqual(result[REVIEW,48,4]['ideal_overlapped_mean_hours_floor'],2.5)
        self.assertEqual(result[REVIEW,48,30]['ideal_overlapped_mean_hours_floor'],.3333)
        self.assertEqual(result[REVIEW,48,30]['ideal_overlapped_p90_hours_floor'],.3333)
        self.assertEqual(result[REVIEW,6,12]['p90_hunt_hours'],2.6667)
        self.assertGreater(result[REVIEW,6,12]['modeled_serial_mean_hours'],2.2)

    def test_bad_rate_inputs_fail_closed(self):
        for bad in (-1,577,True):
            with self.assertRaises(ValueError):
                PACE[REVIEW].gain(bad,0)
        for val in (Fraction(0),Fraction(2),.75):
            with self.assertRaises(ValueError):
                probability_finished(2,10,val)


if __name__=='__main__':
    unittest.main()
