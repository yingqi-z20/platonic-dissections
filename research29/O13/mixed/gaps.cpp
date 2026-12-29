#include "../subsets/table.hpp"
using namespace work;
map<W, vector<W>> gaps;
void fillAt(const Piece &a, W rest, int k, W after, W x) {
  if (!k) {
    gaps[normalize(rest)].push_back(x);
    return;
  }
  for (; after; after &= after - 1) {
    W m = mark(top(after)), u = a.mask[top(m)];
    if (!(u & ~rest))
      fillAt(a, rest ^ u, k - 1, after ^ m, x | m);
  }
}
bool standard(W m) {
  for (int l = 1; l < 24; l++)
    if (normalize(L(m, l)) < m)
      return false;
  return true;
}
int main(int argc, char **argv) {
  start(atoi(argv[1]));
  for (int n : {3, 4, 5, 6, 7, 8, 9, 10, 11}) {
    int k = 23 / n;
    int good = 0, trans = 0, raw = 0, rest = 0, low = 0, base = 0;
    int large = 0, total = 0, small = 0;
    map<int, int> Dist;
    for (W m : shapes(n)) {
      total++;
      if (!standard(m))
        continue;
      raw++;
      Piece a(m);
      if (a.trans)
        trans++;
      gaps.clear();
      fillAt(a, H ^ m, k - 1, a.all & ~1u, 1);
      if (!gaps.empty()) {
        good++;
        int q = gaps.size();
        rest += q;
        large = max(large, q);
        Dist[q]++;
        if (pop(a.stab) > 1)
          low++;
        if (a.tile(H ^ m))
          base++;
      }
    }
    cerr << n << " t " << total << " l " << raw << " tr " << trans << " ok "
         << good << " pure " << base << " stab " << low << " rest " << rest
         << " high " << large << endl;
    if (n == 7 || n == 5) {
      for (auto [d, c] : Dist)
        cerr << " " << d << "/" << c;
      cerr << endl;
    }
  }
}
