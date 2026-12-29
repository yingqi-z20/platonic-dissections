"""Reconstruct half.log only from validated records for the same sources."""
from hashlib import sha256
from pathlib import Path
from audit import extra, parse
records = Path("records")
raw = records / "pass.log"
manifest = (records / "remote.sha").read_text().splitlines()
assert len(manifest) == 5
files = ["half.cpp", "feasible.hpp", "range.hpp", "batch.sh", "pass.log"]
for data, name in zip(manifest, files):
    path = raw if name == 'pass.log' else Path(name)
    assert data == sha256(path.read_bytes()).hexdigest() + "  " + name
lines = raw.read_text().splitlines()
assert len(lines) == 144
assert {s for s in lines if not s.startswith('half ')} == {
    f'unfinished {i}' for i in extra}
p = Path("work/completed.log")
p.parent.mkdir(exist_ok=True)
p.write_text("".join(s + '\n' for s in lines if s.startswith('half ')))
ans = parse(p)
remaining = parse(records / "extra.log")
local = parse(records / "local.log")
assert set(ans) == set(range(144))-extra and set(remaining) == extra
assert set(local) == {0, 108, 112, 114, 116}
assert all(ans[i] == local[i] for i in local)
ans.update(remaining)
Path('half.log').write_text(''.join(ans[i]+'\n' for i in range(144)))
print("SHA-256 OK, 136 remote, 8 additional, 5 local matches")
