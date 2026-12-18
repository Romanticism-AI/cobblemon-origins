from unittest import TestCase

from bind_issued_workshop_materials import NS, bind, row, select, vanilla


class BindWorkshop(TestCase):
    def test_adjacent_targets_only_change_the_intended_paper(self):
        old = {**vanilla('paper'), 'overrides': [
            row(423212, 'origins_stillwing:item/stillwing_repair_kit'),
            row(423213, 'origins_stillwing:item/base_paper')]}
        targets = {423241: f'{NS}:item/stormfern_wrap', 423242: f'{NS}:item/reedlock_poultice'}
        new, extra, markers = bind('paper', old, targets)
        self.assertGreater(markers, 9)
        self.assertEqual(extra, {})
        for n in (None, -9, *range(423200, 423257), (2**31)-1):
            self.assertEqual(select(new, n), targets.get(n, select(old, n)))

    def test_new_rivet_and_cistern_preserve_distinct_slots(self):
        old = {**vanilla('copper_ingot'), 'overrides': [
            row(423244, 'cistern:item/fitting'), row(423245, 'cistern:item/base')]}
        new, extra, _ = bind('copper_ingot', old, {423243: f'{NS}:item/blackglass_rivet'})
        self.assertEqual(extra, {})
        self.assertEqual([select(new, n) for n in (423242, 423243, 423244, 423245)],
                         [None, f'{NS}:item/blackglass_rivet', 'cistern:item/fitting', 'cistern:item/base'])

    def test_flat_iron_reset_and_fail_closed_conflicts(self):
        new, extra, _ = bind('iron_ingot', vanilla('iron_ingot'), {423214: f'{NS}:item/frostiron_ingot'})
        self.assertEqual(select(new, 423215), f'{NS}:item/vanilla_iron_ingot')
        self.assertEqual(extra[f'assets/{NS}/models/item/vanilla_iron_ingot.json'], vanilla('iron_ingot'))
        for bad in ([row(423214, 'other:item/conflict')],
                    [row(423212, 'other:item/a'), row(423211, 'other:item/b')],
                    [row(423210.5, 'other:item/float')], [row(3, 'minecraft:item/iron_ingot')],
                    [{'predicate': {'custom_model_data': 423213, 'pulling': 1}, 'model': 'other:item/action'}]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bind('iron_ingot', {**vanilla('iron_ingot'), 'overrides': bad},
                     {423214: f'{NS}:item/frostiron_ingot'})
