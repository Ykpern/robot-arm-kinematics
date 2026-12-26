import math

def forward(l1, l2, a, b):
    return (l1 * math.cos(a) + l2 * math.cos(a + b), l1 * math.sin(a) + l2 * math.sin(a + b))

def inverse(l1, l2, x, y):
    if l1 <= 0 or l2 <= 0:
        raise ValueError('Positive link lengths')
    c = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if not -1 <= c <= 1:
        raise ValueError('Unreachable target')
    b = math.acos(c)
    a = math.atan2(y, x) - math.atan2(l2 * math.sin(b), l1 + l2 * math.cos(b))
    return (a, b)
if __name__ == '__main__':
    angles = inverse(2, 1, 2, 1)
    print(angles, forward(2, 1, *angles))
