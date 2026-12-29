#include "lift.hpp"
using namespace post;
using LL = long long;
struct Coverage {
  U a, b;
};
// Adjacent points p and p+D[r]. The two complementary sets must
// coincide in each directed fibre.
bool fits(const Coverage &p, const Coverage &q, int r) {
  return ((p.b ^ q.a) & parts[r]) == parts[r] &&
         ((q.b ^ p.a) & parts[opp[r]]) == parts[opp[r]];
}
bool square(const Along &line, U A, U B, Coverage apex) {
  vector<Coverage> opts[4];
  U conflict = diffs(A) | diffs(B);
  for (auto &state : line.states) {
    if (state.D & conflict)
      continue;
    U a = 0, b = 0;
    for (U t = state.X; t; t &= t - 1) {
      a |= right(A, top(t));
      b |= right(B, top(t));
    }
    assert(pop(a) == pop(A) * pop(state.X) && pop(b) == pop(B) * pop(state.X));
    for (int i = 0; i < 4; i++) {
      int h = inv[send[i]];
      Coverage q{right(a, h), right(b, h)};
      if (fits(apex, q, i))
        opts[i].push_back(q);
    }
  }
  int delta[2][4];
  for (int i = 0; i < 2; i++)
    for (int j = 2; j < 4; j++)
      delta[i][j] = edge(plusV(D[j], minusV(D[i])));
  for (auto x : opts[0])
    for (auto y : opts[1]) {
      auto supported = [&](int j) {
        for (auto z : opts[j])
          if (fits(x, z, delta[0][j]) && fits(y, z, delta[1][j]))
            return true;
        return false;
      };
      if (supported(2) && supported(3))
        return true;
    }
  return false;
}
int main(int argc, char **argv) {
  launch();

  int b = atoi(argv[1]), a = 13 - b;

  auto hist = build(13, b);
  U v = impossible(V{}), e = impossible(D[0]);
  LL total = 0, passed = 0, kept = 0;
  int num = 0;
  int i, nt, nl;
  while (cin >> i >> nt >> nl) {
    auto &t = hist.at(i);
    Listing l(t, 48 / a);
    auto tips = l.list(4, K, v, 4, true);
    auto line = l.list((20 + a - 1) / a, ALL, e, -1);
    assert(int(line.size()) == nl);
    Walk walk(line);
    assert(walk.works(0, 1));
    Along exact(line);
    int seen = 0;
    for (auto &x : tips) {
      bool ok = true;
      for (int j = 0; j < 4; j++)
        if (!walk.works(x.after(j), 1))
          ok = false;
      if (!ok)
        continue;
      seen++;
      if (!minimum(x.mask))
        continue;
      auto A = choices(t.first, 0, x.mask, true);
      auto B = choices(t.second, 0, x.mask, false);
      auto C = choices(t.first, 4, x.mask, false);
      auto D = choices(t.first, 8, x.mask, false);
      for (auto m : A)
        for (auto n : C)
          for (auto p : D) {
            U aSet = m.base | n.base | p.base;
            U a0 = m.out | n.out | p.out;
            assert(pop(aSet) == a && pop(a0) == 4 * a);
            for (auto &y : B) {
              total++;
              U bSet = y.base;
              if (!exact.accepts(aSet, bSet, a0, y.out))
                continue;
              passed++;
              if (!square(exact, aSet, bSet, {a0, y.out}))
                continue;
              kept++;
              cout << i << " " << x.mask << " " << aSet << " " << bSet << "\n";
            }
          }
    }
    assert(seen == nt);
    if (++num % 50 == 0)
      cerr << num << " " << total << " " << passed << " " << kept << " cpu "
           << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(cin.eof() && cout);
  cerr << "complete " << b << " " << num << " " << total << " " << passed << " "
       << kept << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
}
