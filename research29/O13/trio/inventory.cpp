#include "../certificate/probe.hpp"
#include <ctime>
#include <fstream>
using Mat = array<V, 3>;
struct Code {
  U set;
  int flip[6]{};
  int parity = 0;
  Mat M[3]{};
  Code(U a) : set(a) {
    for (; a; a &= a - 1) {
      int h = top(a);
      parity ^= 1 << (h / 8);
      int s = G[h][0] * G[h][1] * G[h][2] > 0 ? 1 : -1;
      for (int j = 0; j < 3; j++) {
        int v = G[h][j], u = abs(v) - 1;
        M[0][j][u] += v > 0 ? 1 : -1;
        M[1][j][u]++;
        M[2][j][u] += v > 0 ? s : -s;
      }
    }
    for (int i = 0; i < 6; i++) {
      int s = i % 3 + 1;
      if (i >= 3)
        s = -s;
      for (U x = set; x; x &= x - 1)
        flip[i] |= 1 << (act(top(x), s) + 3);
    }
  }
  int image(int s) const { return flip[s > 0 ? s - 1 : 2 - s]; }
};
U leftset(int h, U s) {
  U v = 0;
  for (; s; s &= s - 1)
    v |= bit(pr[h][top(s)]);
  return v;
}
bool minimal(U s, U X) {
  for (; X; X &= X - 1)
    if (leftset(top(X), s) < s)
      return false;
  return true;
}
U invariant(U s, U X) {
  U b = 0;
  for (; X; X &= X - 1)
    if (leftset(top(X), s) == s)
      b |= bit(top(X));
  return b;
}
Mat sum3(const Mat &a, const Mat &b, const Mat &c) {
  Mat v{};
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++)
      v[i][j] = a[i][j] + b[i][j] + c[i][j];
  return v;
}
V cross(V x, V y) {
  return {x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2],
          x[0] * y[1] - x[1] * y[0]};
}
int det(Mat x) { return dot(x[2], cross(x[0], x[1])); }
U conjset(U a, int h) { return right(leftset(h, a), inv[h]); }
bool minimum_edge(const Code &a, const Code &b, const Code &c) {
  for (int h : {4, 16, 20}) {
    assert(act(h, V{1, 1, 0}) == (V{1, 1, 0}));
    U x = conjset(a.set, h);
    if (x < a.set)
      return false;
    if (x > a.set)
      continue;
    U y = conjset(b.set, h);
    for (U r = x; r; r &= r - 1) {
      int l = top(r);
      U m = leftset(l, y);
      if (m < b.set)
        return false;
      if (m == b.set && leftset(l, conjset(c.set, h)) < c.set)
        return false;
    }
  }
  return true;
}
struct Choice {
  const Code &a, &b, &c;
  bool rank() {
    if (!det(sum3(a.M[0], b.M[0], c.M[0])))
      return true;
    return !det(sum3(a.M[1], b.M[1], c.M[1])) &&
           !det(sum3(a.M[2], b.M[2], c.M[2]));
  }
  bool ordinary(int l) const {
    return pop(a.image(1)) == 4 && pop(c.image(l)) == 2 &&
           !(a.image(1) & c.image(l));
  }
  bool three(int i, int j, int k) const {
    int x = a.image(i), y = b.image(j), z = c.image(k);
    if (x & y || x & z)
      return false;
    int u = pop(x), v = pop(y), w = pop(z);
    if (u == 1 && v == 3 && w == 2 && !(z & y))
      return true;
    if (u == 2 && v == 3 && w == 1 && !(z & y))
      return true;
    if (u == 4 && v == 2 && w == 1 && (z & y)) {
      int r = 0;
      for (U e = b.set; e; e &= e - 1)
        r += !!(z & (1 << (act(top(e), j) + 3)));
      return r == 1;
    }
    return false;
  }
};
#include "geometry.inc"
int main(int argc, char **argv) {
  init();
  vector<Code> A, B, C;
  for (int z = 0; z < 19; z++) {
    U q;
    cin >> q;
    assert(cin);
    A.emplace_back(q);
  }
  vector<Region> P;
  string n;
  int ac, d, r;
  while (cin >> n >> ac >> d >> r) {
    T t{};
    assert(r > 0 && r <= dim);
    for (int u = 0; u < r; u++)
      for (auto &v : t)
        for (int &x : v[u])
          cin >> x;
    assert(cin);
    P.emplace_back(n, ac, d, r, t);
  }
  bool line = !P.empty() && P[0].kind == 0;
  if (line)
    for (auto &p : P)
      assert(p.kind == 0);
  int start = 0, end = 19;
  if (argc > 1) {
    start = atoi(argv[1]);
    end = atoi(argv[2]);
  }
  assert(A.size() == 19);
  for (int i = 0; i < 48; i++)
    for (int j = 0; j < i; j++) {
      C.emplace_back(bit(i) | bit(j));
      for (int k = 0; k < j; k++) {
        U x = bit(i) | bit(j) | bit(k);
        if (invariant(x, ALL) == 1)
          B.emplace_back(x);
      }
    }
  assert(B.size() == 17232 && C.size() == 1128);
  cerr << A.size() << " " << B.size() << " " << C.size() << endl;
  long long cnt[12]{};
  for (int ia = start; ia < end; ia++)
    for (auto &b : B) {
      auto &a = A[ia];
      if (!minimal(b.set, a.set))
        continue;
      for (auto &c : C) {
        cnt[0]++;
        if (pop(a.parity ^ b.parity ^ c.parity) != 3)
          continue;
        cnt[1]++;
        Choice test{a, b, c};
        if (!test.rank())
          continue;
        cnt[2]++;
        if (!line || minimum_edge(a, b, c)) {
          cnt[9]++;
          for (auto &p : P)
            p.add(test);
        }
        cnt[3] += test.ordinary(-1);
        cnt[4] += test.ordinary(2);
        cnt[5] += test.three(1, 2, 3);
        for (int i = 0; i < 3; i++) {
          int s[3];
          s[i] = -2;
          s[(i + 1) % 3] = 1;
          s[(i + 2) % 3] = -1;
          cnt[6 + i] += test.three(s[0], s[1], s[2]);
        }
      }
    }
  for (auto &p : P)
    p.write();
  for (long long x : cnt)
    cerr << x << " ";
  cerr << double(clock()) / CLOCKS_PER_SEC << endl;
}
