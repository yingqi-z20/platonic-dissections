#include "equations.hpp"
using namespace jets;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]);
  setup(mode);
  TestsAtZero tests(mode);
  int lim = argc > 2 ? atoi(argv[2]) : 5000000;
  map<Order, int> names;
  map<array<int, 2>, int> hist;
  Seq s;
  int i = 0, left = 0;
  while (i < lim && cin >> s[0] >> s[1] >> s[2]) {
    auto p = create(s);
    Space rows(6);
    int a = tests.determine(p, rows);
    if (a >= 0 && !forcedSame(rows)) {
      auto v = normalized(rows);
      auto [it, fresh] = names.try_emplace(v, names.size());
      hist[{a, rows.rank}]++;
      if (fresh) {
        cout << "R " << it->second << " " << v.size();
        for (auto &x : v)
          for (Int r : x)
            cout << " " << r;
        cout << "\n";
      }
      cout << "T " << i << " " << it->second << "\n";
      left++;
    }
    if (++i % 100000 == 0)
      cerr << i << " " << left << " " << names.size() << " cpu "
           << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  cerr << "complete " << i << " " << left << " " << names.size() << " cpu "
       << double(clock()) / CLOCKS_PER_SEC << endl;
  for (auto [k, n] : hist)
    cerr << k[0] << " " << k[1] << " " << n << endl;
}
