import unittest
from quality import assess, REQUIRED
class QualityTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(assess([]),[])
    def test_pending(self):
        r=assess([(1,"A",k,100,"pending") for k in REQUIRED])[0]
        self.assertFalse(r["dimensions_verified"])
    def test_verified(self):
        r=assess([(1,"A",k,100,"verified") for k in REQUIRED])[0]
        self.assertTrue(r["dimensions_verified"])
        self.assertFalse(r["engineering_ready"])
    def test_conflict(self):
        rows=[(1,"A",k,100,"verified") for k in REQUIRED]
        rows.append((1,"A","transport_mass",200,"verified"))
        self.assertFalse(assess(rows)[0]["dimensions_verified"])
    def test_configurations_separate(self):
        self.assertEqual(len(assess([(1,"A","transport_mass",100,"verified"),(1,"B","transport_mass",200,"verified")])),2)
