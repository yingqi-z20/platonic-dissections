#include "layout.hpp"
U closure(U m) {
  U q = 1;
  for (U t = m; t; t &= t - 1) {
    U r = 0;
    while (r != q) {
      r = q;
      for (U x = m; x; x &= x - 1)
        q |= right(r, top(x));
      if (pop(q) > 8)
        return 0;
    }
    break;
  }
  return q;
}
vector<U> groups() {
  set<U> S;
  vector<U> z = {1}, v;
  for (int j = 0; j < int(z.size()); j++) {
    U m = z[j];
    if (pop(m) == 8) {
      v.push_back(m);
      continue;
    }
    for (U r = ALL ^ m; r; r &= r - 1) {
      U p = closure(m | bit(top(r)));
      if (p && S.insert(p).second)
        z.push_back(p);
    }
  }
  return v;
}
bool possible(U x, const vector<U> &v) {
  for (U r : v)
    if (!(r & x))
      return true;
  return false;
}
int main() {
  init();
  auto subs = groups();
  assert(subs.size() == 19);
  long long seen = 0, tiles = 0, bad = 0, total = 0;
  map<U, U> fam;
  for (U b = bit(7) - 1; b <= ALL / 2;) {
    U m = 1 | (b << 1);
    U x = b & -b, y = b + x;
    b = y + (((b ^ y) / x) >> 2);
    bool minimal = true;
    for (U w = m ^ 1; w; w &= w - 1)
      if (right(m, inv[top(w)]) < m) {
        minimal = false;
        break;
      }
    if (!minimal)
      continue;
    Layout a(m);
    total += pop(a.all);
    seen++;
    if (seen % 1000000 == 0)
      cerr << seen << " " << tiles << " " << bad << " "
           << double(clock()) / CLOCKS_PER_SEC << endl;
    U d = a.compute();
    if (!d)
      continue;
    tiles++;
    if (possible(d, subs))
      continue;
    bad++;
    for (int j = 0; j < 48; j++) {
      U e = conjugate(d, inv[j]), p = right(m, j);
      bool add = true;
      for (auto it = fam.begin(); it != fam.end();) {
        if (!(e & ~it->first)) {
          add = false;
          break;
        }
        if (!(it->first & ~e))
          it = fam.erase(it);
        else
          ++it;
      }
      if (add)
        fam[e] = p;
    }
  }
  assert(total == 377348994);
  for (auto [e, p] : fam) {
    Layout a(p);
    assert(a.compute() == e && !possible(e, subs));
    cout << p << " " << e << " " << pop(a.group) << " 0\n";
  }
  cerr << "complete " << total << " " << seen << " " << tiles << " " << bad
       << " " << fam.size() << " " << double(clock()) / CLOCKS_PER_SEC << endl;
}
