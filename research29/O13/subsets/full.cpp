#include "layout.hpp"
void step(int k, bool vertex, const string &out) {
  map<U, U> maxes;
  vector<U> subs;
  int z = 0, w = 0, s = 0;
  long long total = 0;
  for (U b = bit(k - 1) - 1; b <= ALL / 2;) {
    U m = 1 | (b << 1);
    U x = b & -b, y = b + x;
    b = y + (((b ^ y) / x) >> 2);
    if (m != small(m))
      continue;
    Layout a(m);
    total += pop(a.all);
    z++;
    if (pop(a.group) == k)
      subs.push_back(m);
    if (vertex && !a.trans(0) && !a.trans(1) && !a.trans(2))
      continue;
    w++;
    U d = a.compute();
    if (!d)
      continue;
    s++;
    for (int j = 0; j < 48; j++) {
      int i = abs(G[j][0]) - 1;
      if (vertex && !a.trans(i))
        continue;
      U e = conjugate(d, inv[j]), p = right(m, j);
      bool add = true;
      for (auto it = maxes.begin(); it != maxes.end();) {
        if (!(e & ~it->first)) {
          add = false;
          break;
        }
        if (!(it->first & ~e))
          it = maxes.erase(it);
        else
          ++it;
      }
      if (add)
        maxes[e] = p;
    }
  }
  long long t = 1;
  for (int i = 1; i <= k; i++)
    t = t * (49 - i) / i;
  assert(total == t);
  int replaced = 0;
  ofstream f(out);
  for (auto [d, m] : maxes) {
    U g = 0;
    for (U b : subs)
      if (!(d & b)) {
        g = b;
        break;
      }
    if (g)
      replaced++;
    if (g)
      m = g;
    Layout a(m);
    assert(a.compute() == d);
    if (vertex)
      assert(a.trans(0));
    f << m << " " << d << " " << pop(a.group) << " " << (g != 0) << "\n";
  }
  cout << k << " " << vertex << " " << z << " " << w << " " << s << " "
       << maxes.size() << " " << replaced << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
int main(int argc, char **argv) {
  init();
  if (argc > 1) {
    step(atoi(argv[1]), false, "max" + string(argv[1]) + ".txt");
    return 0;
  }
  for (int i : {3, 4, 6, -6})
    step(abs(i), i == 6, "max" + to_string(i) + ".txt");
}
