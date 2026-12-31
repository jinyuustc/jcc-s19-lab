import unittest
from lab import simulate

class Simulation(unittest.TestCase):
    def test_example(self):
        case = dict(left={'3':[74,1,['titan']], '24':[11,2,['shojin']]},
                    right={'3':[0,2,['bramble']], '24':[43,1,['rageblade']]})
        result = simulate(case)
        self.assertEqual(result, simulate(case))
        score, ticks, _, casts, hits, maxima = result
        self.assertEqual((score, ticks, len(casts), len(hits)), (9,86,9,102))

    def test_mix_and_augments(self):
        case = dict(left={'2':[20,1,[]],'3':[0,2,['stoneplate']],'21':[37,1,[]]},
                    right={'3':[2,1,[]],'21':[1,1,['rageblade','bow']],'22':[18,1,[]],'23':[28,1,[]]},
                    round='2-1', left_mix=[10,0,0,0])
        first=simulate(case)[2][0]
        labeled=dict(case,left_augments=['trade_sector'],right_augments=['speedy_double_kill'])
        self.assertEqual(simulate(labeled),simulate(case))
        other=simulate(dict(case,left_mix=[0,0,0,10]))[2][0]
        self.assertGreater(first[2][1],other[2][1])
        # Isolate Frontman from the separately disputed decibel modifier.
        trace=simulate(dict(case,left_mix=[0,0,0,10],plate_tick=2))
        self.assertEqual(sorted(set(row[1] for row in trace[5])), [1564,1679,2237])
        for side,i in [('left',0),('right',3)]:
            alt=simulate({**case,side+'_augments':['tons_of_stats']})
            self.assertGreater(alt[2][0][i][1],first[i][1])

    def test_timed_42(self):
        import json
        from pathlib import Path
        line=next(line for line in Path(__file__).with_name('index.html').read_text().splitlines() if line.startswith("$('case42').onclick"))
        case=json.loads(line.split('board=',1)[1].split(';side=',1)[0])
        replay=simulate(case)
        self.assertLess(replay[0],0)
        self.assertEqual(replay[5][3][12],replay[5][0][12])
        self.assertGreater(replay[5][4][12],replay[5][3][12])
        self.assertNotEqual(simulate(dict(case,drink_tick=0)),replay)

if __name__ == '__main__':
    unittest.main()
