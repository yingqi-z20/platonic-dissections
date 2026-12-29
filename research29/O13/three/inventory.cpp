#include "catalog.hpp"
using namespace catalog;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]);
  setup(mode);
  Tests t(mode);
  Dictionary f;
  int first = atoi(argv[2]), last = min(int(f.A.X.size()), atoi(argv[3]));
  long long n = 0, u = 0, z = 0, count = 0, words = 0, tr = 0, nu = 0;
  for (int i = first; i < last; i++) {
    auto &a = f.A.X[i];
    f.each(i, [&](Patterns &p) {
      n++;
      words += p.words.size();
      count += pop(p.a[1].all) * pop(p.a[2].all);
      auto v = t.check(p);
      if (v.empty())
        return;
      u++;
      z += v.size();
      tr += a.trans * v.size();
      nu += a.trans;
      cout << a.base << " " << p.a[1].base << " " << p.a[2].base << " "
           << v.size();
      for (auto [g, h] : v)
        cout << " " << g * 24 + h;
      cout << "\n";
    });
    if (i % 10 == 9 || i == last - 1)
      cerr << i + 1 << " raw " << n << " tests " << count << " words " << words
           << " using " << u << " kept " << z << " trans " << nu << " " << tr
           << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
}
