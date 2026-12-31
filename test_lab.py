import unittest
from lab import simulate

class Simulation(unittest.TestCase):
    def test_example(self):
        case = dict(left={'3':[74,1,['titan']], '24':[11,2,['shojin']]},
                    right={'3':[0,2,['bramble']], '24':[43,1,['rageblade']]})
        result = simulate(case)
        self.assertEqual(result, simulate(case))
        score, ticks, _, casts, hits = result
        self.assertEqual((score, ticks, len(casts), len(hits)), (9,86,9,102))

if __name__ == '__main__':
    unittest.main()
