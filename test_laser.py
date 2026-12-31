"""Run: python test_laser.py"""
import math
import numpy as np
import laser as A, langit as L
z = A.air(1., 1013.25, 288.15, 50, math.radians(45), 0, .532); assert 2.4 < z < 2.5, z                      # straight up at sea level: about 2.4 m
assert 1.9 < A.air(.5, 1013.25, 288.15, 50, math.radians(45), 0, .532) / z < 2.0                            # at 30 degrees almost twice as much
crd = "h2 MONL 7110 4 12 3 ILRS\nh4  1 2026 12 10 23 59 0 2026 12 11 0 1 0 0 0 0 0 1 0 2 0\nc0 0  532.000 new la1\n20 86399.0 822.2 279.5 33. 0\n11 86399.5 0.006 new 2 5.0\n11 1.5 0.004 new 2 5.0\n11 2.5 0.004 new 1 5.0\nh8\n"
q = A.points(crd); d = L.sec('20261210T000000'); assert [x[0] for x in q] == ['7110'] * 2 and abs(q[0][1] - d - 86399.503) < 1e-6 and abs(q[1][1] - d - 86401.502) < 1e-6      # over midnight; another kind of time is left out
assert abs(q[0][2] - .003 * A.C) < 1e-6 and q[0][3:] == (.532, 822.2, 279.5, 33.)
s = '+SOLUTION/ESTIMATE\n' + ''.join(f' 1 {t} 7110  A    {n} 15:001:00000 m    2 {v} 0.1\n' for n, k in ((1, 1.), (2, 2.)) for t, v in (('STAX', k), ('STAY', 0), ('STAZ', 0), ('VELX', .5), ('VELY', 0), ('VELZ', 0))) + '-SOLUTION/ESTIMATE'
assert abs(A.snx(s)['7110'][0] - 8.) < .01                                                                  # the last solution, moved 12 years on
e = A.ecc(' 7110  A    1 L 11:317:00000 18:136:86399 XYZ  -1.2140  -2.4030   1.7100        71100412\n 7110  A    1 L 18:137:00000 00:000:00000 XYZ  601.1170-470.9420   1.7117        71100412'); assert e['7110'].tolist() == [601.117, -470.942, 1.7117]
print('ok')
