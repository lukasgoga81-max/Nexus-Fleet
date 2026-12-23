import unittest
from extract import extract

class ExtractionTests(unittest.TestCase):
    def test_mass(self):
        r=list(extract("Operating weight: 24.5 t",1,{}))
        self.assertEqual(r[0]["value"],24500)
        self.assertEqual(r[0]["unit"],"kg")
        self.assertEqual(r[0]["review_status"],"pending")
    def test_width(self):
        self.assertEqual(list(extract("Transport width 2.75 m",1,{}))[0]["value"],2750)
    def test_range_rejected(self):
        self.assertEqual(list(extract("Operating weight 24-26 t",1,{})),[])
    def test_wrong_unit(self):
        self.assertEqual(list(extract("Transport height 4 kg",1,{})),[])
    def test_thousands(self):
        self.assertEqual(list(extract("Transport weight 24,500 kg",1,{}))[0]["value"],24500)

if __name__ == "__main__":
    unittest.main()
