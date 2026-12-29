"""Compare with the frozen v0.2.0 rules and check all ordered lookups through a million."""
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lookup import NAMES, PROPER, baseline_v2, construction
from research29.index import construction as latest


def powers(first):
    while first <= 10**6:
        yield first
        first *= 2


def check():
    rows = Counter()
    for s in NAMES:
        for k in range(1,121):
            assert construction(s,k) == latest(s,k)
            rows[s] += bool(latest(s,k)[1])
    assert rows == dict(T=48,C=120,O=54,D=40,I=40)
    print("PASS k <= 120", dict(rows), sum(rows.values()))
    for s in 'DI':
        extra = []
        for k in range(1,10**6+1):
            old = baseline_v2(s,k)[1]
            new = latest(s,k)[1]
            assert not old or new
            if k % 6 == 0 or old == PROPER:
                assert new == PROPER, (s,k)
            if new and not old:
                extra.append(k)
        dyadic = list(powers(320)) + (list(powers(200)) if s == 'D' else [])
        more = [14,28,100,140] if s == 'D' else [28,50,100]
        assert extra == sorted(dyadic+more)
        print("PASS", s, "through 1000000:", len(dyadic), "dyadic +", more, "=",len(extra))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    check()
