#include "lift.hpp"
using namespace post;
using LL = long long;
struct Tally {
  LL cases = 0, roots = 0, models = 0, biggest = 0;
  void add(LL m) {
    cases++;
    models += m;
    biggest = max(biggest, m);
  }
};
int main(int argc, char **argv) {
  launch();
  int b = atoi(argv[1]), a = 13 - b;
  auto h = build(13, b);
  U vertex = impossible(V{}), edgeP = impossible(D[0]);
  Tally n;
  int i, c, w;
  while (cin >> i >> c >> w) {
    auto &t = h.at(i);
    Listing l(t, 48 / a);
    auto tips = l.list(4, K, vertex, 4, true);
    auto line = l.list((20 + a - 1) / a, ALL, edgeP, -1);
    assert(w == int(line.size()));
    Walk walk(line);
    assert(walk.works(0, 1));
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
      LL models = (LL)A.size() * B.size() * C.size() * D.size();
      n.add(models);
      cout << i << " " << x.mask << " " << A.size() << " " << B.size() << " "
           << C.size() << " " << D.size() << " " << models << " " << w << "\n";
    }
    assert(seen == c);
  }
  assert(cin.eof());
  cerr << b << " " << n.cases << " " << n.models << " " << n.biggest << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
