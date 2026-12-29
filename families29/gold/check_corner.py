"""Replay the two lane operations in D棱角.md.

Only the combinatorics of one layer and one receiving window are tested.
The real-coordinate separation and the final cancellation are proved separately.
All intervals here are half-open. Use Python 3.10+ with assertions enabled.
"""

from itertools import product
from random import Random


def run(start, end):
    assert 0 <= start <= end
    return (1 << end) - (1 << start)


def slots(p):
    """All subsets of a transverse slot, both endpoints and all intermediate rows."""
    all_y = (1 << p) - 1
    for k in range(1 << p):
        other = all_y ^ k
        for distance in (p, 3 * p):
            occupied = [other] + [0] * distance
            for flag, first in ((k, 0), (other, 1)):
                for t in range(first, first + distance, p):
                    for x in range(t, t + p):
                        assert occupied[x] & flag == 0
                        occupied[x] |= flag
            assert occupied == [all_y] * distance + [other]
    return 2 << p


def rod(digits):
    A = [0]
    for base, step in digits:
        A = sorted(x + i * step for x in A for i in range(base))
    p = digits[-1][0] * digits[-1][1]
    assert len(A) == len(set(A)) and max(A) < p
    C = []
    used = 0
    mask = sum(1 << a for a in A)
    for i in range(p):
        if (used >> i) & 1:
            continue
        assert not (used & (mask << i))
        used |= mask << i
        C.append(i)
    assert used == run(0, p)
    return p, A, C


def corner(tiles, marked, b, rng):
    """Rows are numbered from the missing corner out. Bit 0 is the bottom."""
    p, A, C = tiles
    n = len(marked)
    occupied = [0] * (n + p)
    last = {}
    prefix = 0
    irregular = 0
    holes = 0
    for row, disturbed in enumerate(marked):
        h = b + 1 + row
        before = prefix
        assert occupied[row] & ~run(0, prefix) == 0
        send = run(0, prefix) ^ occupied[row]
        if disturbed:
            irregular += 1
            # A bounded cap and a periodic tail. Replay the actual scattered
            # cap, then only vertical translates whose first points lie above
            # the new slot. The last retained translate can interlace the slot.
            cap = rng.randrange(2 * p)
            occupied[row] |= run(h - cap, h)
            prefix += p
            assert h - cap > prefix
            for k in range(0, h - cap - prefix, p):
                for c in C:
                    top = h - cap - 1 - k - c
                    if top < prefix:
                        continue
                    mask = sum(1 << (top - a) for a in A)
                    assert not mask & occupied[row]
                    assert mask & run(0, before) == 0
                    occupied[row] |= mask
            remaining = run(before, prefix) & ~occupied[row]
            send |= remaining
            if remaining and ((remaining + (remaining & -remaining)) & remaining):
                holes += 1
        else:
            prefix += (h - prefix) % p
            send |= run(before, prefix)
            for j in range(prefix, h, p):
                vertical = run(j, j + p)
                assert occupied[row] & vertical == 0
                occupied[row] |= vertical
        assert prefix <= row + 2 * p * (irregular + 1)
        assert prefix <= h
        # Check every horizontal translate and store a second record of
        # the first free receiving position at each height.
        for start in range(row, n, p):
            for q in range(start, start + p):
                assert occupied[q] & send == 0
                occupied[q] |= send
        end = row + ((n - row + p - 1) // p) * p
        assert n <= end < n + p
        while send:
            bit = send & -send
            send ^= bit
            assert bit not in last
            last[bit] = end
        assert occupied[row] == run(0, h)
    for q in range(n, n + p):
        assert occupied[q] == sum(bit for bit, stop in last.items() if q < stop)
    assert occupied[n + p - 1] == 0 and prefix + p < b + n
    return holes


def main():
    assert __debug__
    nslots = sum(slots(p) for p in (2, 3, 4, 5, 7, 8, 10, 12))
    rng = Random(20261229)
    cases = gaps = 0
    for digits in (
        [(2, 1)],
        [(2, 1), (2, 4)],
        [(2, 1), (2, 6)],
        [(2, 1), (2, 4), (2, 16)],
        [(2, 1), (5, 4)],
        [(2, 1), (5, 10)],
    ):
        tiles = rod(digits)
        p = tiles[0]
        for marks in product((False, True), repeat=7):
            for extra in (0, 1):
                sequence = list(marks) + [False] * (extra * (3 * p + 5))
                b = 4 * p * (sum(marks) + 1) + 10 * p + rng.randrange(p)
                gaps += corner(tiles, sequence, b, rng)
                cases += 1
    assert gaps > 0
    print(
        f"windows={nslots} corner rows tested in {cases} cases, "
        f"noncontiguous slot remainders={gaps}"
    )


if __name__ == "__main__":
    main()
