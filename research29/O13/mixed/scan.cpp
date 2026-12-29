#include "consistency.hpp"
#include <ctime>
#include <fstream>
#include <sstream>
int main(int argc, char **argv) {
  init();
  assert(pop(ALL) == 24);
  ifstream in(argv[1]);
  assert(in);
  vector<Patterns> L;
  unsigned long long a, b, c;
  while (in >> a >> b >> c) {
    Seq s{a, b, c};
    for (auto x : s)
      assert(!(x & ~ALL));
    L.emplace_back(Table(s));
    assert(L.back().N <= 72 && !L.back().states.empty());
  }
  assert(in.eof());
  int ac = atoi(argv[2]), d = atoi(argv[3]), l = atoi(argv[4]),
      cap = atoi(argv[5]);
  int n = 0, left = 0, reg = 0, kept = 0;
  int id, k;
  while (cin >> id >> k) {
    T t{};
    assert(k > 0 && k <= dim);
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int &x : v[j])
          cin >> x;
    int count;
    cin >> count;
    assert(cin);
    if (count < 0)
      count = L.size();
    vector<int> use(count);
    for (int j = 0; j < count; j++) {
      if (argc == 7)
        cin >> use[j];
      else
        use[j] = j;
      assert(cin && use[j] >= 0 && use[j] < (int)L.size());
    }
    n += count;
    reg++;
    Problem b(t, ac);
    if (ac)
      assert(pop(b.apex[2]) == 4 && pop(b.apex[0]) == 4);
    Matrix m(b, d, l);
    vector<int> save;
    if (!ac || m.preselected.size() == 4)
      for (int i : use) {
        Network w(m, L[i]);
        if (!w.dfs(cap, 100000000))
          continue;
        left++;
        save.push_back(i);
      }
    if (save.empty())
      continue;
    kept++;
    cout << id << " " << k;
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int x : v[j])
          cout << " " << x;
    cout << " " << save.size();
    for (int i : save)
      cout << " " << i;
    cout << "\n";
  }
  assert(cin.eof());
  cerr << argv[1] << " " << d << " " << l << " " << cap << " " << reg << " "
       << n << " to " << kept << " " << left << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
