#include "../certificate/consistency.hpp"
// For fixed displacements only the functions h -> slot class and legal joint
// states matter.
vector<U> key(const Table &w, int k) {
  Table v({right(w.S[0], k), right(w.S[1], k), right(w.S[2], k)});
  Patterns p(v);
  vector<U> V;
  for (int i = 0; i < 3; i++)
    for (int h = 0; h < 48; h++)
      V.push_back(p.c[i][h]);
  sort(p.states.begin(), p.states.end());
  V.insert(V.end(), p.states.begin(), p.states.end());
  return V;
}
int main() {
  init();
  string name;
  int ac, n, m;
  while (cin >> name >> ac >> n >> m) {
    vector<Seq> V(n);
    for (Seq &s : V)
      for (auto &x : s)
        cin >> x;
    for (int j = 0; j < m; j++) {
      int k;
      cin >> k;
      assert(k <= dim);
      T t{};
      for (int i = 0; i < k; i++)
        for (auto &f : t)
          for (int &x : f[i])
            cin >> x;
      vector<int> H;
      for (int h = 0; h < 48; h++) {
        bool ok = true;
        for (auto &f : t)
          if (mapF(h, f) != f)
            ok = false;
        if (ac && (act(h, 1) != 1 || (ac != 4 && act(h, ac) != ac)))
          ok = false;
        if (ok)
          H.push_back(h);
      }
      set<vector<U>> S;
      vector<Seq> Q;
      for (Seq w : V) {
        vector<U> K;
        for (int h : H) {
          auto a = key(Table(w), h);
          if (!h || a < K)
            K = std::move(a);
        }
        if (S.insert(K).second)
          Q.push_back(w);
      }
      cout << name << " " << ac << " " << Q.size() << " 1\n";
      for (auto &w : Q)
        cout << w[0] << " " << w[1] << " " << w[2] << "\n";
      cout << k;
      for (int i = 0; i < k; i++)
        for (auto &f : t)
          for (int x : f[i])
            cout << " " << x;
      cout << "\n" << flush;
    }
  }
}
