#include "panel.hpp"
using namespace panel;
map<array<int, 5>, int> ct;
int main(int argc, char **argv) {
  int mode = atoi(argv[1]), k = atoi(argv[2]);
  start(mode);
  assert(k == 7 || k == 5);
  int r = k == 7 ? 3 : 4;
  auto T = shapes((13 - k) / 2);
  long long n = 0, h = 0, u = 0, both = 0, near = 0, raw = 0, edges = 0,
            three = 0, sizeAll = 0;
  for (W a : shapes(k))
    if (standard(a)) {
      Filler f(a);
      f.fixed(r);
      if (f.gaps.empty())
        continue;
      for (auto &[b, D] : f.gaps)
        for (W c : T) {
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
                Tern t{x, 0, 0};
                t[i] = h;
                p.add(t);
              }
          }
          for (int i = 1; i <= 2; i++) {
            Tern t{};
            t[i] = 1;
            p.build(H ^ p.a[i].base, t, i);
          }
          if (!p.hull())
            continue;
          p.stat();
          n++;
          if (pop(p.stab[0]) > 1)
            h++;
          else
            u++;
          if (f.gaps.count(c))
            both++;
          if (pop(p.stab[1]) > 1 || pop(p.stab[2]) > 1)
            near++;
          int d = 0;
          for (auto t : p.words)
            if (!t[0] && t[1] && t[2])
              d = 1;
          if (d)
            edges++;
          if (pop(p.stab[0]) > 1 && pop(p.stab[1]) > 1 && pop(p.stab[2]) > 1)
            three++;
          ct[{pop(p.stab[0]), pop(p.stab[1]), pop(p.stab[2]),
              int(f.gaps.count(c)), d}]++;
          sizeAll += p.words.size();
          cout << a << " " << b << " " << c << " " << p.stab[0] << " "
               << p.stab[1] << " " << p.stab[2] << " " << p.words.size() << " "
               << d << " " << f.gaps.count(c) << "\n";
        }
    }
  cerr << mode << " " << k << " raw " << raw << " n " << n << " h " << h
       << " u " << u << " comp " << both << " lower " << near << " mix "
       << edges << " triple " << three << " words " << sizeAll << " cpu "
       << double(clock()) / CLOCKS_PER_SEC << endl;
  for (auto [a, c] : ct) {
    cerr << "  ";
    for (int x : a)
      cerr << x;
    cerr << " " << c << endl;
  }
}
