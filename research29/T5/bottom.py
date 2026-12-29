"""两个换位，严格最大。仅对 bottom.md 第 3 节的闭盒作整数运算。"""
from collections import Counter

n = 2**16
counts = Counter()


def discard(box):
    (r, h), (a, c), (p, q), (y, z) = box  # r, R, M, y 各自放大 n 倍的上下界
    if r > min(c, q) or y > q:
        return 'order'
    if (n-p)*(n+3*r) < 3*r*(n+r):  # 右端除以 n+3*r 后随 r 增
        return 't'
    low = min(p*(n-p), q*(n-q))
    high = n*n//4 if 2*p <= n <= 2*q else max(p*(n-p), q*(n-q))
    yz_low = y*max(0, p-z)
    yz_high = z*(q-y)
    if low + yz_low > h*(2*n-h):
        return 'diameter'
    upper = c*(n+h) - (n+a)*p - (n-h)*y + 2*q*q - 2*yz_low
    if upper <= 0:
        return 'sign'
    dl = max(0, a*a-c*q+p*p-yz_high, a*a-c*q+3*p*p//4)
    dj = max(0, n*n-h*(n-r)-high-(n-r)*z-yz_high)
    if upper*upper < dl*dj:
        return 'angle'
    return None


def verify(box):
    reason = discard(box)
    if reason:
        counts[reason] += 1
        return
    i = max(range(len(box)), key=lambda j: box[j][1]-box[j][0])
    lo, hi = box[i]
    mid = (lo+hi)//2
    if mid == lo:
        raise ArithmeticError(box)
    counts['split'] += 1
    for side in [(lo, mid), (mid, hi)]:
        verify(box[:i] + [side] + box[i+1:])


if __name__ == '__main__':
    verify([(0, n//4), (0, n//4), (n//8, 7*n//8), (0, n)])
    print('two transpositions, l != 3:', dict(sorted(counts.items())))
    print('boxes', sum(counts.values()), 'open 0')
