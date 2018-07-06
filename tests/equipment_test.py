import unittest


class AntennaRotatorEquipmentTest(unittest.TestCase):
    def setUp(self):
        import visa
        rm = visa.ResourceManager('../equipments/fmeter.yaml@sim')
        self.rm = rm

    def test(self):
        r = self.rm.open_resource('ASRL0::INSTR')
        result = r.query('C').strip()
        self.assertEqual(result, '012')

if __name__ == '__main__':
    unittest.main()