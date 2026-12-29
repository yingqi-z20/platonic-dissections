#include "consistency.hpp"
#include <ctime>
#include <fstream>
int main(int argc, char **argv) {
  init();
  ifstream f(argv[1]);
  int n;
  f >> n;
  assert(f);
  vector<Grammar> L;
  for (int i = 0; i < n; i++) {
    Seq s;
    for (auto &x : s)
      f >> x;
    assert(f);
    L.emplace_back(s);
  }
  ifstream in(argv[2]);
  vector<T> Z;
  int k;
  while (in >> k) {
    T t{};
    assert(0 < k && k <= dim);
    for (int i = 0; i < k; i++)
      for (auto &v : t)
        for (auto &x : v[i])
          in >> x;
    assert(in);
    Z.push_back(t);
  }
  vector<vector<int>> test(Z.size());
  if (argc > 6) {
    ifstream w(argv[6]);
    assert(w);
    int j, h;
    while (w >> j >> h) {
      assert(j >= 0 && j < int(Z.size()) && h >= 0 && h < n);
      test[j].push_back(h);
    }
    assert(w.eof());
  } else
    for (auto &v : test)
      for (int i = 0; i < n; i++)
        v.push_back(i);
  int d = atoi(argv[3]), c = atoi(argv[4]), cap = atoi(argv[5]);
  int cnt = 0, total = 0;
  for (int j = 0; j < int(Z.size()); j++) {
    if (test[j].empty())
      continue;
    Problem b(Z[j], 0);
    Matrix m(b, d, c);
    for (int i : test[j]) {
      total++;
      Network p(m, L[i]);
      if (!p.dfs(cap, 1000000))
        continue;
      cout << j << " " << i << "\n";
      cnt++;
    }
    cerr << "border " << j << " " << d << " " << cnt << "/" << total << " "
         << double(clock()) / CLOCKS_PER_SEC << endl;
  }
}
