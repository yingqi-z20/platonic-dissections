from refine import tables


def prepare(f, dst):
    for i, (m, W) in enumerate(tables(f)):
        V = W[-1:] + W[:-1]
        print(i, m, len(V), *sum(V, ()), file=dst)


def jobs(src, sg):
    W = {}
    for l in src:
        i, m, n, *v = map(int, l.split())
        W[i] = (m, tuple(zip(v[::3], v[1::3], v[2::3])))
    for l in sg:
        i, p, *u = map(int, l.split())
        m, T = W[i]
        V = tuple(zip(u[::2], u[1::2]))
        assert p == 3 and len(V) == len(T)
        yield i, m, T, V
