#include "board.hpp"
#include "cnf.hpp"
struct Plan {
  int slot[3][48], n = 0;
  vector<array<int, 3>> rows;
  Plan(const Table &w) {
    array<array<int, 3>, 48> arr{};
    for (int i = 0; i < 3; i++) {
      map<U, int> M;
      for (int h = 0; h < 48; h++) {
        U s = w.b[i]->slot[h];
        if (!M.count(s)) {
          for (U m = s; m; m &= m - 1)
            arr[top(m)][i] = n;
          M[s] = n++;
        }
        slot[i][h] = M.at(s);
      }
      assert(int(M.size()) * w.b[i]->a == 48);
    }
    set<array<int, 3>> distinct(arr.begin(), arr.end());
    rows.assign(distinct.begin(), distinct.end());
  }
};
int check(const Board &B, const Table &w, int limit, int &count) {
  Plan plan(w);
  int m = B.vars.size();
  CNF c(m + B.k * plan.n);
  for (int r : B.fixed)
    c.unit(r + 1);
  for (int p = 0; p < B.k; p++) {
    int num[48]{}, L[48][9], v[48];
    for (Nxt a : B.darts[p]) {
      int s = plan.slot[a.axis][B.vars[a.r].h];
      assert(num[s] < 8);
      L[s][num[s]++] = a.r + 1;
    }
    for (int s = 0; s < plan.n; s++) {
      v[s] = 0;
      if (num[s] == 1)
        v[s] = L[s][0];
      if (num[s] > 1) {
        v[s] = ++m;
        L[s][num[s]++] = -m;
        c.exactly(L[s], num[s]);
      }
    }
    for (auto &row : plan.rows) {
      int a[3], n = 0;
      for (int s : row)
        if (v[s])
          a[n++] = v[s];
      c.exactly(a, n);
    }
    if (!c.ok)
      return 0;
  }
  int res = c.solve(limit);
  count += c.conflicts;
  if (res == 1) {
    for (auto &D : B.darts) {
      U s = 0;
      for (auto a : D)
        if (c.value[a.r + 1] > 0) {
          U d = w.b[a.axis]->slot[B.vars[a.r].h];
          assert(!(s & d));
          s |= d;
        }
      assert(s == ALL);
    }
    for (int r : B.fixed)
      assert(c.value[r + 1] > 0);
  }
  return res;
}
int main(int argc, char **argv) {
  init();
  string name;
  int ac, n, m;
  int D = atoi(argv[1]), cap = atoi(argv[2]), corner = atoi(argv[3]);
  int idx = 0;
  int total = 0, left = 0;
  while (cin >> name >> ac >> n >> m) {
    vector<Table> W;
    for (int i = 0; i < n; i++) {
      Seq a;
      for (U &x : a)
        cin >> x;
      W.emplace_back(a);
    }
    assert(m == 1 && ac == 4);
    int k;
    cin >> k;
    assert(k == 1);
    Trip t{};
    int H = 0;
    for (auto &v : t) {
      for (int &x : v)
        cin >> x;
      H = max(H, -v[0]);
      assert((v[0]+v[1]+v[2])%2==0);
    }
    int d = D > 0 ? D : min(12, H - D);
    Board b(t, d, corner, !corner);
    vector<Seq> Q;
    int unknown = 0, count = 0;
    for (auto &w : W) {
      int z = check(b, w, cap, count);
      if (z)
        Q.push_back(w.S);
      unknown += z < 0;
    }
    total += n;
    left += Q.size();
    cerr << name << " " << d << " " << n << " " << Q.size() << " " << unknown
         << " " << count << " " << left << "/" << total << " "
         << double(clock()) / CLOCKS_PER_SEC << endl;
    if (!Q.empty()) {
      cout << name << " " << ac << " " << Q.size() << " 1\n";
      for (auto &s : Q)
        cout << s[0] << " " << s[1] << " " << s[2] << "\n";
      cout << "1";
      for (auto v : t)
        for (int x : v)
          cout << " " << x;
      cout << "\n" << flush;
    }
  }
}
