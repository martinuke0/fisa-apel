import unittest
from fisa_apel.core import run

class Tests(unittest.TestCase):
    def test_renter(self):
        result = run({"owner": False, "monthly_bill": 800, "roof": "tile"}, {"min_monthly_bill": 180, "shade_visit_bill": 400, "looking_max_bill": 350})
        self.assertEqual(result["band"], "nu")

    def test_battery_retrofit(self):
        result = run({"owner": True, "has_pv": True, "wants_battery": True, "monthly_bill": 300, "roof": "tile", "shade": "low", "when": "now"}, {"min_monthly_bill": 180, "shade_visit_bill": 400, "looking_max_bill": 350})
        self.assertEqual(result["band"], "mergi")

if __name__ == '__main__':
    unittest.main()
