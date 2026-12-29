#include "policy.hpp"
#include <ctime>
#include <fstream>
#include <sstream>
bool partner(U choices, U force, const Choices &x) {
  if (force & ~choices)
    return false;
  U may = 0, must = 0;
  for (U r = choices; r; r &= r - 1)
    may |= bit(x.id[top(r)]);
  for (U r = force; r; r &= r - 1) {
    U y = bit(x.id[top(r)]);
    if (must & y)
      return false;
    must |= y;
  }
  U yes, all;
  x.query(may, must, yes, all);
  return yes;
}
int main(int argc, char **argv) {
  init();
  int n, m, k;
  string header;
  ifstream f(argv[1]);
  f >> header >> k >> n >> m;
  assert(f && k == 4);
  vector<array<int, 2>> tab;
  map<U, int> index;
  vector<const Choices *> options;
  for (int i = 0; i < n; i++) {
    U a, b, c;
    f >> a >> b >> c;
    assert(f);
    array<int, 2> p{};
    for (int j = 0; j < 2; j++) {
      U y = j ? c : b;
      auto [it, added] = index.emplace(y, int(index.size()));
      if (added)
        options.push_back(Grammar::entry(y));
      p[j] = it->second;
    }
    tab.push_back(p);
  }
  int i;
  long long total = 0;
  while (cin >> i >> k) {
    T t{};
    assert(k > 0 && k <= dim);
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int &x : v[j])
          cin >> x;
    assert(cin);
    Problem p(t, 4);
    assert(pop(p.apex[0]) == 8);
    vector<bool> yes(options.size(), false);
    for (int j = 1; j <= 2; j++) {
      F q = p.d[0][j][0];
      U pool = p.pool(q)[j], must = 0;
      for (U r = p.apex[0]; r; r &= r - 1)
        if (p.d[0][j][top(r)] == q)
          must |= bit(top(r));
      for (size_t h = 0; h < options.size(); h++)
        if (pop(options[h]->m) == 5 - j)
          yes[h] = partner(pool, must, *options[h]);
    }
    vector<int> kept;
    for (int z = 0; z < n; z++)
      if (yes[tab[z][0]] && yes[tab[z][1]])
        kept.push_back(z);
    if (kept.empty())
      continue;
    total += kept.size();
    cout << i << " " << k;
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int x : v[j])
          cout << " " << x;
    cout << " " << kept.size();
    for (int x : kept)
      cout << " " << x;
    cout << "\n";
  }
  cerr << total << " " << double(clock()) / CLOCKS_PER_SEC << endl;
}
