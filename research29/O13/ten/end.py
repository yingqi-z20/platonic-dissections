"""Two integral directions. Each SAT proof uses at most depth six."""

from run import D, sys

sys.path.insert(0, str(D.parent / "three"))
from last import encode, parse, H, Solver
from collections import Counter


def test(tmp):
    table = (tmp / "d1ba.in").read_text().splitlines()
    record = Counter()
    rows = list(parse((tmp / "d1bap3.out").read_text()))
    assert [(i, len(ix)) for i, v, ix in rows] == [(0, 24), (22, 433)]
    for i, v, ids in rows:
        bit = int(i == 22)
        assert v == [(1, 0, bit, 0, 1, bit, 0, 0, 0)]
        t = [(1, 0, bit), (0, 1, bit), (0, 0, 0)]
        for k in ids:
            word = table[k]
            parts = [[g for g in H if m >> g & 1] for m in map(int, word.split())]
            assert list(map(len, parts)) == [10, 2, 1]
            for d in range(2, 7):
                n, m, clauses = encode(parts, t, d, 0)
                results = []
                for name in ["cadical195", "glucose4"]:
                    with Solver(name=name, bootstrap_with=clauses) as sat:
                        sat.conf_budget(120000)
                        results.append(sat.solve_limited())
                if results == [False, False]:
                    record[i, d, n, m, len(clauses)] += 1
                    break
            else:
                print("not excluded", i, k, word, results, flush=True)
            if sum(record.values()) % 100 == 0:
                print(record, flush=True)
    print("complete", sum(record.values()), record, flush=True)
    assert sum(record.values()) == 457


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    test(D / "q1")
