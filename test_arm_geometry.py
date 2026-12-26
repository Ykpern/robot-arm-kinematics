from arm_geometry import inverse, forward
import math
a = inverse(2, 1, 2, 1)
p = forward(2, 1, *a)
assert math.dist(p, (2, 1)) < 1e-08
try:
    inverse(1, 1, 3, 0)
except ValueError:
    pass
else:
    raise AssertionError('Unreachable')
print('Kinematics tests passed')
