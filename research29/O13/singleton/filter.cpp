#include "tile.hpp"
using namespace singles;
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  init();
  int d = atoi(argv[2]), cut = atoi(argv[3]), cap = atoi(argv[4]),
      depth = atoi(argv[5]), limit = atoi(argv[6]);
  vector<Duplex> tests;
  ifstream a(argv[1]);
  uint64_t x, y, z;
  while (a >> x >> y >> z)
    tests.emplace_back(Seq{x, y, z});
  assert(a.eof());
  long long total = 0, count = 0;
  int i, k, q, ng = 0;
  while (cin >> i >> k) {
    assert(k > 0 && k <= dim);
    T v{};
    for (int j = 0; j < k; j++)
      for (auto &t : v)
        for (int &w : t[j])
          cin >> w;
    cin >> q;
    assert(cin && q >= -1);
    Problem b(v, 0);
    Matrix graph(b, d, cut);
    Sites work(graph);
    vector<int> keep;
    for (int t = 0; t < (q < 0 ? int(tests.size()) : q); t++) {
      int j = t;
      if (q >= 0)
        cin >> j;
      assert(cin && j >= 0 && j < int(tests.size()));
      if (j >= limit)
        continue;
      total++;
      if (work.check(tests[j], cap, depth))
        keep.push_back(j);
    }
    if (!keep.empty()) {
      cout << i << " " << k;
      for (int j = 0; j < k; j++)
        for (auto &t : v)
          for (int w : t[j])
            cout << " " << w;
      cout << " " << keep.size();
      for (int w : keep)
        cout << " " << w;
      cout << "\n";
      ng++;
      count += keep.size();
    }
    if (i % 500 == 0)
      cerr << i << " " << total << " " << ng << " " << count << " "
           << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(cin.eof() && cout);
  cerr << argv[1] << " " << d << " " << cut << " " << cap << " " << depth << " "
       << total << " to " << ng << " " << count << " "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
