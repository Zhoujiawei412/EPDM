"""研究快照的可复算性、单位、跨牌号隔离及同轴解析解。"""
import unittest
try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipIf(np is None, '研究扩展需要 NumPy')
class ResearchChecks(unittest.TestCase):
    def setUp(self):
        from research import run
        self.r = run
        self.mine = run.paper('mine.csv',run.MINE,14,run.MINE_URL)
        self.pump = run.paper('pump.csv',run.PUMP,15,run.PUMP_URL)

    def test_units(self):
        self.assertEqual([x['grade'] for x in self.mine if self.r.margin(x['strength'],x['logrho'])>=0],['2032PM'])
        self.assertAlmostEqual(10**self.pump[-1]['logrho']/1e15,16)

    def test_exclusion(self):
        grades, dow, refs = self.r.read_db()
        train = self.r.holdout(self.mine+dow, self.pump)
        self.assertFalse({r['alias'] for r in self.pump} & {r['alias'] for r in train})
        candidates, audit=self.r.candidates(grades,self.mine+dow+self.pump,refs)
        self.assertEqual(len(grades),len(audit))
        self.assertTrue(candidates)
        self.assertTrue(all(r['sources'].startswith('https://') for r in candidates))
        self.assertEqual(len({r['alias'] for r in candidates}),len(candidates))

    def test_coaxial(self):
        from research.terminal import solve
        n=24
        peak,voltage,_,_=solve(n,1.,cylindrical=True)
        radius=np.r_[np.linspace(21,37,n+1),np.linspace(37,105,n+1)[1:]]
        exact=200*np.log(105/radius)/np.log(105/21)
        self.assertLess(max(abs(voltage-exact)),.08)
        self.assertLess(abs(peak/(200/(37*np.log(5)))-1),.07)

    def test_new_study_predictions(self):
        from research.models import predict
        r=dict(self.mine[0],study='新配方')
        result=predict(self.mine,[r],'strength',hierarchical=True)
        self.assertEqual(result,predict(self.mine,[r],'strength',hierarchical=True))
        mean,lo,hi=result[0]
        self.assertLess(lo,mean)
        self.assertGreater(hi,mean)

