import unittest
from layout import route,simulate,pair_evidence
class LayoutTests(unittest.TestCase):
    def test_route_returns_to_staging_and_is_order_independent(self):
        self.assertEqual(route([(1,3)],4,2),20)
        self.assertEqual(route([(1,3),(5,2)],4,2),route([(5,2),(1,3)],4,2))
    def test_capacity_failure_releases_no_distance(self):
        with self.assertRaisesRegex(ValueError,"five"):simulate([{"indices":[0,1],"invoices":2}],capacity=4)
    def test_repeated_invoice_occurrence_does_not_inflate_support(self):
        evidence=pair_evidence([{"A","B"},{"A"},{"B"},{"C"}],["A","B"])[0]
        self.assertEqual(evidence["shared_baskets"],1);self.assertEqual(evidence["support_pct"],25);self.assertEqual(evidence["lift"],1)
    def test_route_scale_applies_to_both_layouts(self):
        p=[{"indices":[0,1,2],"invoices":7}];a=simulate(p);b=simulate(p,8,4)
        self.assertEqual(b["baseline_metres"],a["baseline_metres"]*2);self.assertEqual(b["proposed_metres"],a["proposed_metres"]*2)
if __name__=="__main__":unittest.main()
