#include "consistency.hpp"
int main(int argc, char **argv) {
  init();
  string name;
  int ac, n, m;
  int d = atoi(argv[1]), l = atoi(argv[2]), cap = atoi(argv[3]);
  while (cin >> name >> ac >> n >> m) {
    vector<Table> V;
    for (int i = 0; i < n; i++) {
      Seq s;
      for (auto &x : s)
        cin >> x;
      V.emplace_back(s);
    }
    for (int q = 0; q < m; q++) {
      int k;
      cin >> k;
      assert(k > 0 && k <= dim);
      T t{};
      for (int i = 0; i < k; i++)
        for (auto &f : t)
          for (int &x : f[i])
            cin >> x;
      assert(cin);
      Problem p(t, ac);
      p.build();
      Matrix M(p, d, l);
      vector<Seq> Q;
      for (auto &w : V) {
        if (!p.quick(w))
          continue;
        if (ac && M.preselected.size() != 8)
          continue;
        if (d) {
          Patterns a(w);
          Network nt(M, a);
          if (!nt.dfs(cap, 1000000))
            continue;
        }
        Q.push_back(w.S);
      }
      if (Q.empty())
        continue;
      cout << name << " " << ac << " " << Q.size() << " 1\n";
      for (auto &w : Q)
        cout << w[0] << " " << w[1] << " " << w[2] << "\n";
      cout << k;
      for (int i = 0; i < k; i++)
        for (auto &f : t)
          for (int x : f[i])
            cout << " " << x;
      cout << "\n";
    }
  }
}
