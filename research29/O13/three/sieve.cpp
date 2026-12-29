#include "sieving.hpp"
using namespace jets;
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int mode = atoi(argv[1]);
  setup(mode);
  TestsAtZero tests(mode);
  int lim = argc > 3 ? atoi(argv[3]) : 2000000;
  bool write = argc > 4;
  Region sieve(argv[2]);
  Seq s;
  int i = 0, used = 0, could = 0;
  long long count = 0, kept = 0;
  map<int, long long> hist;
  auto show = [&]() {
    cerr << i << " first " << could << " " << count << " left " << used << " "
         << kept << " rows " << sieve.cache.size() << " cpu "
         << double(clock()) / CLOCKS_PER_SEC << endl;
  };
  while (i < lim && cin >> s[0] >> s[1] >> s[2]) {
    auto p = create(s);
    auto ok = sieve.check(p);
    if (ok.any()) {
      could++;
      count += ok.count();
      Space c(6);
      int a = tests.determine(p, c);
      if (a != -1 && !forcedSame(c)) {
        auto v = normalized(c);
        for (auto &r : v)
          ok &= sieve.allowed(r);
        if (ok.any()) {
          used++;
          kept += ok.count();
          hist[c.rank] += ok.count();
          if (write) {
            cout << i << " " << v.size();
            for (auto &r : v)
              for (Int x : r)
                cout << " " << x;
            cout << " " << ok.count();
            for (int k = 0; k < N; k++)
              if (ok[k])
                cout << " " << k;
            cout << "\n";
          }
        }
      }
    }
    if (++i % 50000 == 0)
      show();
  }
  show();
  for (auto [k, n] : hist)
    cerr << k << " " << n << endl;
}
