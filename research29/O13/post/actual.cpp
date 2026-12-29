#include "analytic.hpp"
using namespace post;
using LL = long long;
struct Weight {
  BlockSet y;
  Sum u;
  Weight(BlockSet v) : y(v), u(v.base) {}
};
int main(int argc, char **argv) {
  launch();
  Views matrix;
  int b = atoi(argv[1]), a = 13 - b;
  bool skip = argc > 2;
  auto hist = build(13, b);
  U v = impossible(V{}), e = impossible(D[0]);
  LL total = 0, passed = 0, views = 0, kept = 0;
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
      vector<Weight> bets;
      for (auto y : B)
        bets.emplace_back(y);
      for (auto m : A)
        for (auto n : C)
          for (auto p : D) {
            U aSet = m.base | n.base | p.base;
            U a0 = m.out | n.out | p.out;
            assert(pop(aSet) == a && pop(a0) == 4 * a);
            Sum s(aSet);
            for (auto &y : bets) {
              total++;
              if (!need(s, y.u))
                continue;
              passed++;
              U bSet = y.y.base;
              if (!skip && !matrix.check(aSet, bSet))
                continue;
              views++;
              if (!exact.accepts(aSet, bSet, a0, y.y.out))
                continue;
              kept++;
              cout << i << " " << x.mask << " " << aSet << " " << bSet << "\n";
            }
          }
    }
    assert(seen == nt);
    if (++num % 50 == 0)
      cerr << num << " " << total << " " << passed << " " << views << " "
           << kept << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(cin.eof() && cout);
  cerr << "complete " << b << " " << num << " " << total << " " << passed << " "
       << views << " " << kept << " cpu " << double(clock()) / CLOCKS_PER_SEC
       << endl;
}
