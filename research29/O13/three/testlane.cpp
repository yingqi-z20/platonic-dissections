#ifndef ALG
#define ALG "gate.hpp"
#endif
#include ALG
#include "intstream.hpp"
#include <fstream>
#include <memory>
using namespace std;
struct Geometry {
  T t{};
  int k = 0;
};
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  init();
  const int n = 7504;
  vector<Geometry> Z(n);
  vector<Seq> G;
  int i, k;
  ifstream f(argv[1]);
  assert(f);
  int count = 0;
  while (f >> i >> k) {
    assert(i == count++ && i < n && k > 0 && k <= dim);
    auto &e = Z[i];
    e.k = k;
    for (int j = 0; j < k; j++)
      for (auto &v : e.t)
        for (int &x : v[j])
          f >> x;
    assert(f);
  }
  assert(count == n && f.eof());
  ifstream file(argv[2]);
  assert(file);
  uint64_t a, b, c;
  while (file >> a >> b >> c) {
    assert(!((a | b | c) & ~ALL));
    G.push_back({a, b, c});
  }
  assert(file.eof());
  int h = atoi(argv[3]), cut = atoi(argv[4]), limit = atoi(argv[5]),
      steps = atoi(argv[6]), budget = atoi(argv[7]);
  int low = atoi(argv[8]), high = atoi(argv[9]);
  vector<vector<int>> pairs(n);
  vector<unique_ptr<Grammar>> table(G.size());
  long long tests = 0, used = 0, total = 0;
  auto pairup = [&](int j, int id) {
    assert(j >= 0 && j < n && id >= 0 && id < int(G.size()));
    if (id < low || id >= high)
      return;
    if (!table[id]) {
      table[id] = make_unique<Grammar>(G[id]);
      used++;
      total += table[id]->states.size();
      assert(!table[id]->states.empty());
    }
    pairs[j].push_back(id);
    tests++;
  };
  int prev = -1;
  Digits data;
  while ((i = int(data.number(true))) >= 0) {
    k = int(data.number());
    if (steps < 0) {
      assert(i > prev && i < int(G.size()) && k >= 0 && k <= 6);
      prev = i;

      for (int j = 0; j < 6 * k; j++)
        data.number();
      int num = int(data.number());
      assert(num > 0 && num <= n);
      int last = -1;
      for (int j = 0; j < num; j++) {
        int x = int(data.number());
        assert(last < x);
        last = x;
        pairup(x, i);
      }
    } else {
      assert(i >= 0 && i < n && k > 0);
      for (int j = 0; j < k; j++) {
        int x = int(data.number());
        pairup(i, x);
      }
    }
  }
  assert(feof(stdin));
  cerr << ALG << " " << h << " " << cut << " " << limit << " " << steps << " "
       << budget << " read " << tests << " pairs " << used << " tables "
       << total << " states " << double(clock()) / CLOCKS_PER_SEC << endl;
  long long left = 0, done = 0;
  int regions = 0;
  for (int j = 0; j < n; j++) {
    if (pairs[j].empty())
      continue;
    Problem p(Z[j].t, 4);
    Bucket b(p, h, cut, limit, Z[j].k);
    vector<int> save;
    for (int x : pairs[j]) {
#ifdef BRANCH
      if (b.test(*table[x], steps, budget))
        save.push_back(x);
#else
      if (b.test(*table[x]))
        save.push_back(x);
#endif
    }
    done += pairs[j].size();
    left += save.size();
    if (!save.empty()) {
      cout << j << " " << save.size();
      for (int x : save)
        cout << " " << x;
      cout << "\n";
      regions++;
    }
    if (j % 500 == 0 || pairs[j].size() > 200000)
      cerr << j << " " << done << "/" << tests << " -> " << regions << " "
           << left << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
  }
  assert(done == tests);
  cerr << "complete " << done << "/" << tests << " -> " << regions << " "
       << left << " cpu " << double(clock()) / CLOCKS_PER_SEC << endl;
}
