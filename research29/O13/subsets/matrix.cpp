#include "../certificate/probe.hpp"
#include <ctime>
#include <fstream>
#include <numeric>
V cross(const V &a, const V &b) {
  V c;
  for (int i = 0; i < 3; i++)
    c[i] = a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3];
  return c;
}
bool nonzero(const V &a) { return a[0] || a[1] || a[2]; }
long long det(const V &a, const V &b, const V &c) {
  V v = cross(a, b);
  return 1LL * v[0] * c[0] + 1LL * v[1] * c[1] + 1LL * v[2] * c[2];
}
struct Sub {
  int rank = 0;
  V x[3]{};
  void push(V a) {
    if (rank == 3 || !nonzero(a))
      return;
    if (rank == 1 && !nonzero(cross(x[0], a)))
      return;
    if (rank == 2 && !det(x[0], x[1], a))
      return;
    x[rank++] = a;
  }
  Sub perp() const {
    Sub y;
    if (rank == 2)
      y.push(cross(x[0], x[1]));
    if (rank <= 1)
      for (int j = 0; j < 3; j++) {
        V e{};
        e[j] = 1;
        y.push(rank ? cross(x[0], e) : e);
      }
    assert(rank + y.rank == 3);
    return y;
  }
  Sub join(const Sub &b) const {
    Sub z = *this;
    for (int j = 0; j < b.rank; j++)
      z.push(b.x[j]);
    return z;
  }
};
struct Frame : Block {
  U select = 0, roots = 0;
  U others[48] = {};
  Sub part[3], ann[3];
  Frame(U m) : Block(m) {
    map<U, int> records;
    for (int h = 0; h < 48; h++) {
      auto [r, add] = records.insert({slot[h], h});
      if (add)
        select |= bit(h);
      else
        others[r->second] |= bit(h);
    }
    gen(ALL, 0);
    for (int i = 0; i < 3; i++)
      ann[i] = part[i].perp();
    assert(roots == select);
  }
  void row(U x, U y = 0) {
    for (int r = 0; r < 3; r++) {
      if (part[r].rank == 3)
        continue;
      V cols[3]{};
      for (int k = 0; k <= 1; k++)
        for (U z = k ? y : x; z; z &= z - 1) {
          auto g = G[top(z)];
          int s = g[0] * g[1] * g[2] < 0 ? -1 : 1;
          for (int i = 0; i < 3; i++) {
            int w = r == 2 ? 1 : (g[i] > 0 ? 1 : -1) * (r ? s : 1);
            cols[i][abs(g[i]) - 1] += k ? -w : w;
          }
        }
      if (r == 2)
        for (int i = 0; i < 2; i++)
          for (int j = 0; j < 3; j++)
            cols[i][j] -= cols[2][j];
      for (int i = 0; i < (r == 2 ? 2 : 3); i++)
        part[r].push(cols[i]);
    }
  }
  void gen(U rest, U x) {
    if (!rest) {
      row(x);
      for (U z = x & ~roots; z; z &= z - 1) {
        int h = top(z);
        roots |= bit(h);
        for (U a = others[h]; a; a &= a - 1)
          row(bit(top(a)), bit(h));
      }
      return;
    }
    for (U m = by[top(rest)] & select; m; m &= m - 1) {
      int h = top(m);
      U s = slot[h];
      if (!(s & ~rest))
        gen(rest ^ s, x | bit(h));
    }
  }
};
int code(const Frame &A, const Frame &B, const Frame &C) {
  int n = 0;
  for (int r = 0; r < 3; r++)
    if (A.ann[r].join(B.ann[r]).join(C.ann[r]).rank < 3)
      n |= 1 << r;
  return n;
}
int main(int argc, char **argv) {
  init();
  vector<Frame> X[3];
  for (int i = 0; i < 3; i++) {
    U m, d;
    int s, c;
    ifstream f(argv[i + 1]);
    map<array<int, 3>, int> C;
    while (f >> m >> d >> s >> c) {
      auto &x = X[i].emplace_back(m);
      ++C[{x.part[0].rank, x.part[1].rank, x.part[2].rank}];
    }
    cerr << argv[i + 1] << " " << X[i].size() << endl;
    for (auto [q, v] : C)
      cerr << q[0] << q[1] << q[2] << " " << v << endl;
  }
  int counts[8]{};
  for (auto &a : X[0])
    for (auto &b : X[1])
      for (auto &c : X[2]) {
        int r = code(a, b, c);
        counts[r]++;
        if ((r & 1) || (r == 6))
          cout << a.m << " " << b.m << " " << c.m << " " << r << "\n";
      }
  for (int j = 0; j < 8; j++)
    cerr << j << ":" << counts[j] << ' ';
  cerr << endl;
}
