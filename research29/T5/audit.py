"""Validate complete, deterministic half-turn logs and compare independent runs."""
from pathlib import Path
import sys
def parse(path):
    rows = {}
    for text in Path(path).read_text().splitlines():
        v = text.split()
        if not v:
            continue
        if v[0] != "half":
            raise ValueError(f"{path} unexpected record {text!r}")
        assert len(v) == 18 and v[2] == 'boxes' and v[6] == 'depth' and v[8] == 'open'
        assert v[10] == 'rules' and v[16] == 'LP'
        i = int(v[1])
        assert i in range(144) and i not in rows
        boxes = list(map(int, v[3:6]))
        assert all(n >= 73 and (n - 73) % 16 == 0 for n in boxes)
        assert sum(boxes) <= 8_000_000
        assert 2 <= int(v[7]) <= (12 if i in extra else 10)
        assert int(v[9]) == 0 and int(v[17]) >= 0
        rules = list(map(int, v[11:16]))
        assert min(rules) >= 0 and sum(rules) == 192 + 15*((sum(boxes)-219)//16)
        rows[i] = text
    return rows
if not __debug__:
    raise SystemExit("Requires assertions")
extra = {115, 117, 120, 122, 133, 135, 138, 140}
if __name__ == "__main__":
    sync = {}
    for name in sys.argv[1:] or ['half.log']:
        records = parse(name)
        same = sorted(sync.keys() & records.keys())
        assert all(sync[i] == records[i] for i in same)
        print(name, 'records', len(records), 'matched', same)
        sync.update(records)
    assert set(sync) == set(range(144))
    total = sum(sum(map(int, row.split()[3:6])) for row in sync.values())
    print('half: configurations', len(sync), 'boxes', total,
          'LP', sum(int(x.split()[17]) for x in sync.values()),
          'depth', max(int(x.split()[7]) for x in sync.values()), 'open 0')
