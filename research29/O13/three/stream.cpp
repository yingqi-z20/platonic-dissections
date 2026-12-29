#include "consistency.hpp"
#include <ctime>
#include <fstream>
#include <memory>
struct Cone {
  T t{};
  int k;
  Problem b;
  Matrix m;
  Cone(const T &v, int k, int d, int c) : t(v), k(k), b(t, 0), m(b, d, c) {}
  vector<int> kept;
};
int main(int argc, char **argv) {
  init();
  vector<unique_ptr<Cone>> pts;
  int id, k, none, d = atoi(argv[3]), l = atoi(argv[4]), cap = atoi(argv[5]);
  while (cin >> id >> k) {
    assert(id == int(pts.size()) && k <= dim && k > 0);
    T t{};
    for (int i = 0; i < k; i++)
      for (auto &v : t)
        for (auto &x : v[i])
          cin >> x;
    cin >> none;
    assert(cin && none == -1);
    pts.emplace_back(make_unique<Cone>(t, k, d, l));
  }
  assert(cin.eof());
  ifstream in(argv[1]);
  ofstream out(argv[2]);
  assert(in && out);
  long long count = 0, done = 0, kept = 0;
  unsigned long long a, b, c;
  while (in >> a >> b >> c) {
    count++;
    Seq s{a, b, c};
    for (U x : s)
      assert(!(x & ~ALL));
    Patterns p{Table(s)};
    assert(!p.states.empty());
    bool active = false;
    for (auto &v : pts) {
      Network g(v->m, p);
      if (!g.dfs(cap, 10000000))
        continue;
      active = true;
      kept++;
      v->kept.push_back(done);
    }
    if (active) {
      out << a << " " << b << " " << c << "\n";
      done++;
    }
  }
  assert(in.eof() && out);
  for (size_t j = 0; j < pts.size(); j++) {
    auto &v = *pts[j];
    if (v.kept.empty())
      continue;
    cout << j << " " << v.k;
    for (int i = 0; i < v.k; i++)
      for (auto &r : v.t)
        for (int x : r[i])
          cout << " " << x;
    cout << " " << v.kept.size();
    for (int x : v.kept)
      cout << " " << x;
    cout << "\n";
  }
  cerr << argv[1] << " " << d << " " << l << " " << cap << " " << pts.size()
       << " " << count * pts.size() << " to " << done << " " << kept << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
