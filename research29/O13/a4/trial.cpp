#include "consistency.hpp"
#include <ctime>
#include <fstream>
#include <sstream>
int main(int argc, char **argv) {
  init();
  assert(pop(ALL) == 12);
  ifstream f(argv[1]);
  string line;
  vector<Table> L;
  vector<Patterns> W;
  while (getline(f, line)) {
    istringstream a(line);
    int m, n, k;
    Seq R;
    a >> m >> n >> k >> R[0] >> R[1] >> R[2];
    assert(a);
    for (auto s : R)
      assert(!(s & ~ALL));
    L.emplace_back(R);
    W.emplace_back(L.back());
  }
  int d = atoi(argv[2]), l = atoi(argv[3]), cap = atoi(argv[4]);
  int i, A, C, k;
  int count = 0, left = 0;
  while (cin >> i >> A >> C >> k) {
    T t{};
    assert(k && k <= dim);
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int &x : v[j])
          cin >> x;
    assert(cin && i >= 0 && i < int(L.size()));
    ++count;
    Problem p(t, 0);
    if (A) {
      p.ac = C ? C : 4;
      p.apex[1] = 0;
      for (int h = 0; h < 48; h++) {
        if (G[h][0] != A)
          p.apex[0] &= ~bit(h);
        if (G[h][0] != C)
          p.apex[2] &= ~bit(h);
      }
      if (pop(p.apex[C ? 2 : 0]) != 2)
        continue;
    }
    Matrix m(p, d, l);
    if (A && m.preselected.size() != 2)
      continue;
    Network n(m, W[i]);
    if (!n.dfs(cap, 1000000))
      continue;
    ++left;
    cout << i << " " << A << " " << C << " " << k;
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int x : v[j])
          cout << " " << x;
    cout << "\n";
  }
  cerr << d << " " << l << " " << cap << " " << left << "/" << count << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
