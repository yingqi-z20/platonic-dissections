"""Generate the standalone T8 and T16 section viewers from the actual coordinates."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent


def build(k, d, n, label, coord, proof, title, signs):
    table = json.loads((HERE.parent/coord).read_text())
    assert (table['k'], table['poly'], table['N'], table['denominator']) == (k, 'T', 8, d)
    assert len(table['cells']) == n and len(table["maps"]) == k
    span = max(max(axis)-min(axis) for c in table["cells"] for axis in zip(*c))
    assert 2*8*d*(2*span)**2 < 2**53
    if k == 16:
        assert 6*(8*d)**2*(2*span)**3 < 2**53
    for m,t in table["maps"]:
        for row in m:
            assert sorted(map(abs, row)) == [0,0,1]
        for cell in table["cells"]:
            for v in cell:
                w = [sum(x*y for x,y in zip(v,row)) + d*z for row,z in zip(m,t)]
                assert max(map(abs,w)) <= 4*d
    payload = json.dumps(table, separators=(',', ':'))
    assert '<' not in payload
    html = (HERE/'t16.template.html').read_text()
    for key, value in dict(K=k, NUM=label, CELLS=f'{n:,}', PROOF=proof, COORD=coord,
                           TITLE=title, SIGNS=signs, JSON=payload).items():
        marker = '__'+key+'__'
        assert marker in html
        html = html.replace(marker, str(value))
    assert '__' not in html
    out = HERE.parent/f'docs/t{k}.html'
    if '--check' in sys.argv:
        if out.read_text() != html:
            raise SystemExit(f"Rebuild docs/t{k}.html")
        print(f"PASS T{k} viewer matches coordinate table and template")
    else:
        out.write_text(html)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    build(8, 14400, 6192, '八', 'research29/main/T8/coordinates.json', 'research29/main/T8/README.md',
          '保向八等分', '八个放置都只需旋转和平移，每份的内部路径连通。')
    build(16, 144, 3096, '十六', 'connected/examples/T16.json', 'connected/T16.md',
          '十六等分（含镜像）', '本例有 8 个保向、8 个反向放置。'
          '<a href="https://github.com/yingqi-z20/platonic-dissections/blob/v0.3.0/research29/main/T16/connected.md">'
          '全保向构造</a>另有证明。')
