from itertools import combinations
from math import comb
from pathlib import Path
import json
import unittest
from audit_power import critical, first_hit, historical, numerators, report


class AuditTests(unittest.TestCase):
    def test_exhaustive_small_population(self):
        # Invert every feasible count directly. Enumerate every possible
        # sample and count all its passes, independently of the convolution.
        M, N, den = 12, 10, 4
        for K in (0, 1, 2, 4):
            expected = []
            for b in range(M+1):
                success = 0
                for sample in combinations(range(M), b):
                    n = sum(i < N for i in sample)
                    k = sum(i < K for i in sample)
                    upper = k
                    for candidate in range(k, N-n+k+1):
                        cdf_num = sum(comb(candidate, i)*comb(N-candidate, n-i)
                                      for i in range(k+1))
                        if den*cdf_num >= comb(N, n):
                            upper = candidate
                    success += 10*upper <= N
                expected.append(success)
            self.assertEqual(numerators(N,K,M,den), tuple(expected))

    def test_strict_boundary(self):
        # For N=2 and one failure, drawing a single success gives CDF = 1/2.
        self.assertEqual(critical(2,1,2),(-1,-1,0))
        self.assertEqual(numerators(2,0,2,2),(0,0,1))
        self.assertEqual(numerators(2,1,2,2),(0,0,0))

    def test_historical_levels_and_minima(self):
        menu = list(historical())
        self.assertEqual(len(menu),44)
        hit = []
        for _, N, K in menu:
            count = numerators(N,K)
            self.assertEqual(count[0],0)
            self.assertEqual(count[-1],int(K*10<=N))
            if K*10 > N:
                for b, x in enumerate(count):
                    self.assertLessEqual(880*x,comb(500,b))
            else:
                hit.append((N,K,first_hit(count,80),first_hit(count,95)))
        self.assertEqual(sorted(hit),[(125,9,477,484)]*2+
                         [(125,11,497,499),(125,12,500,500)])
        self.assertEqual(numerators(125,12)[499],387)

    def test_original_audit(self):
        original = Path(__file__).resolve().parents[1]/'multimodel'/'audit.json'
        passes = []
        for source in json.loads(original.read_text()).values():
            for item in source['candidates']:
                N = item['kept']
                c = critical(N, N//10+1)[item['sampled']]
                passes.append(item['failed'] <= c)
                self.assertEqual(passes[-1], item['upper'] <= .10)
        self.assertEqual(passes,[False] * 44)

    def test_record(self):
        saved = json.loads(Path(__file__).with_name('power.json').read_text())
        self.assertEqual(saved,json.loads(json.dumps(report())))


if __name__ == '__main__':
    unittest.main()
