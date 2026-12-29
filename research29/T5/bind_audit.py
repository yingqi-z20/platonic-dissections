"""Check shard coverage, recursion counts, totals and write canonical output to stdout."""
from collections import Counter
from pathlib import Path
import sys

expected = Counter((37*i + 11*x + 47*y + 71*z) % 128
                   for i in range(4) for x in range(32)
                   for y in range(32) for z in range(32))
source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("bind.log")
if source.is_dir():
    lines = [(source / f"{i}.ok").read_text().strip() for i in range(128)]
else:
    lines = source.read_text().splitlines()[:128]
assert len(lines) == 128
sums = [0]*31
for i, line in enumerate(lines):
    row = [int(k) for k in line.split()]
    assert len(row) == 31 and min(row) >= 0
    shard, roots, nodes, qmax, boxes, bmax = row[:6]
    assert shard == i and roots == expected[i]
    assert 15 <= qmax <= 42 and bmax <= 56
    assert 2*sum(row[6:11]) == nodes + roots
    # Complete and abandoned position trees at all orientations reaching checkRec.
    assert sum(row[11:]) <= boxes
    assert row[10] <= sum(row[11:])
    assert nodes - sum(row[6:10]) <= boxes
    assert nodes == roots or (nodes > roots and qmax > 15)
    for k in range(1, 31):
        if k in (3,5):
            sums[k] = max(sums[k], row[k])
        else:
            sums[k] += row[k]
    print(*row)
assert sums[1] == 4*32**3
print("orientation roots", sums[1], "nodes", sums[2], "depth", sums[3],
      "position nodes", sums[4], "depth", sums[5], "open 0")
print("orientation verdict", *sums[6:11])
print("position cuts", *sums[11:])
