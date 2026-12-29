#include "../certificate/probe.hpp"
int main(int argc, char **argv) {
  init();
  string name;
  int ac, n, m;
  while (cin >> name >> ac >> n >> m) {
    assert(m == 1);
    for (int i = 0; i < 3 * n; i++) {
      U x;
      cin >> x;
    }
    int k;
    cin >> k;
    assert(k <= dim);
    T t{};
    for (int j = 0; j < k; j++)
      for (auto &f : t)
        for (int &v : f[j])
          cin >> v;
    Problem p(t, ac);
    Matrix M(p, atoi(argv[1]), atoi(argv[2]));
    vector<array<int, 145>> A(M.pts.size());
    for (int r = 0; r < int(M.rows.size()); r++) {
      auto &e = M.rows[r];
      for (int i = 0; i < 3; i++)
        if (e.point[i] >= 0) {
          int &v = A[e.point[i]][e.h == 48 ? 144 : 48 * i + e.h];
          assert(!v);
          v = r + 1;
        }
    }
    cout << A.size() << " " << M.rows.size();
    for (int r : M.preselected)
      cout << " " << r + 1;
    cout << "\n";
    for (int i = 0; i < int(A.size()); i++) {
      for (int x : A[i])
        cout << x << " ";
      for (int j = 0; j < k; j++)
        for (int s : M.pts[i][j])
          cout << s << " ";
      cout << "\n";
    }
  }
}
