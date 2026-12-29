#include "analytic.hpp"
using namespace panel;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]), k = atoi(argv[2]);
  start(mode);
  Tests t(mode);
  assert(k == 7 || k == 5);
  int r = k == 7 ? 3 : 4;
  auto Z = shapes((13 - k) / 2);
  long long n = 0, h = 0, u = 0, both = 0, raw = 0;
  for (W a : shapes(k))
    if (standard(a)) {
      Filler f(a);
      f.fixed(r);
      if (f.gaps.empty())
        continue;
      for (auto &[b, D] : f.gaps)
        for (W c : Z) {
          if (f.gaps.count(c) && c < b)
            continue;
          raw++;
          Patterns p(a, b, c);
          for (int i = 1; i <= 2; i++) {
            auto it = f.gaps.find(p.a[i].base);
            if (it != f.gaps.end())
              for (auto [x, rest] : it->second) {
                W h = p.a[i].exact(rest);
                assert(h);
                Tern s{x, 0, 0};
                s[i] = h;
                p.add(s);
              }
          }
          for (int i = 1; i <= 2; i++) {
            Tern s{};
            s[i] = 1;
            p.build(H ^ p.a[i].base, s, i);
          }
          if (!p.hull())
            continue;
          p.stat();
          n++;
          h += pop(p.a[1].all) * pop(p.a[2].all);
          auto q = t.check(p);
          if (q.empty())
            continue;
          u++;
          both += q.size();
          cout << a << " " << b << " " << c << " " << q.size();
          for (auto [x, y] : q)
            cout << " " << x * 24 + y;
          cout << "\n";
        }
    }
  cerr << mode << " " << k << " raw " << raw << " n " << n << " joined " << h
       << " shape " << u << " left " << both << " cpu "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
