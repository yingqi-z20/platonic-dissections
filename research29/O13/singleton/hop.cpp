#include "tile.hpp"
using namespace singles;
using Info = array<U, 6>;
struct Class {
  Seq tips;
  vector<int> ids;
  map<Info, vector<uint64_t>> cache;
  vector<uint64_t> tested;
  const vector<uint64_t> &check(Info x, const vector<Duplex> &db) {
    auto [p, fresh] = cache.try_emplace(x);
    auto &ans = p->second;
    if (fresh) {
      tested.push_back(ids.size());
      ans.resize((ids.size() + 63) / 64);
      for (int i = 0; i < 3; i++)
        if (x[i + 3] & ~x[i])
          return ans;
      for (int i = 0; i < int(ids.size()); i++) {
        const auto &t = db[ids[i]];
        auto actC = [&](U p) {
          U z = 0;
          for (; p; p &= p - 1)
            z |= bit(pr[t.c][top(p)]);
          return z;
        };
        Seq a{x[0], x[1], actC(x[2])}, b{x[3], x[4], actC(x[5])};
        if (t.support(a, b, true))
          ans[i / 64] |= uint64_t(1) << (i % 64);
      }
    }
    return ans;
  }
  void one(const Problem &b, map<F, Seq> &pools, const vector<Duplex> &db,
           vector<int> &keep) {
    map<F, Seq> must;
    for (int i = 0; i < 2; i++)
      for (U x = tips[i]; x; x &= x - 1)
        for (int j = 0; j < 3; j++)
          if (i != j)
            must[b.d[i][j][top(x)]][j] |= bit(top(x));
    vector<uint64_t> left((ids.size() + 63) / 64, ~uint64_t(0));
    for (auto &[q, r] : must) {
      assert(!zero(q));
      auto [it, fresh] = pools.try_emplace(q);
      if (fresh)
        it->second = b.pool(q);
      Seq good = it->second;
      for (int i = 0; i < 3; i++)
        for (U x = good[i]; x; x &= x - 1) {
          int h = top(x);
          for (int j = 0; j < 3; j++)
            if (i != j && !(tips[j] & bit(h)) && zero(add(q, b.d[i][j][h])))
              good[i] &= ~bit(h);
        }
      Info w{good[0], good[1], good[2], r[0], r[1], r[2]};
      const auto &allow = check(w, db);
      uint64_t nonzero = 0;
      for (int j = 0; j < int(left.size()); j++)
        nonzero |= (left[j] &= allow[j]);
      if (!nonzero)
        return;
    }
    for (int j = 0; j < int(left.size()); j++)
      for (uint64_t x = left[j]; x; x &= x - 1)
        keep.push_back(ids[64 * j + top(x)]);
  }
};
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  init();
  int dir = atoi(argv[2]);
  U K = 0, B = 0;
  for (U m = ALL; m; m &= m - 1) {
    int h = top(m);
    if (G[h][0] == 1)
      K |= bit(h);
    if (G[h][0] == dir)
      B |= bit(h);
  }
  assert(pop(K) == 4 && pop(B) == 4);
  ifstream a(argv[1]);
  uint64_t x, y, z;
  vector<Duplex> db;
  map<Seq, Class> parts;
  while (a >> x >> y >> z) {
    int id = db.size();
    const Duplex &t = db.emplace_back(Seq{x, y, z});
    bool ok = false;
    for (U m = K & ~U(1); m; m &= m - 1) {
      int h = top(m);
      U rem = ALL ^ (t.slots[0] | t.slots[h]);
      if (pop(rem) != 2 || (rem & ~B))
        continue;
      Seq w{1 | bit(h), rem, 0};
      auto &c = parts[w];
      c.tips = w;
      c.ids.push_back(id);
      ok = true;
    }
    assert(ok);
  }
  assert(a.eof());
  long long total = 0, kept = 0, ng = 0;
  int i, k, n;
  while (cin >> i >> k) {
    T t{};
    assert(k > 0 && k <= dim);
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int &w : v[j])
          cin >> w;
    cin >> n;
    assert(cin && n == -1);
    Problem b(t, 0);
    assert(!(K & ~b.apex[0]) && !(B & ~b.apex[1]));
    vector<int> left;
    map<F, Seq> pools;
    for (auto &[u, s] : parts)
      s.one(b, pools, db, left);
    sort(left.begin(), left.end());
    left.erase(unique(left.begin(), left.end()), left.end());
    total += db.size();
    if (left.empty())
      continue;
    ng++;
    kept += left.size();
    cout << i << " " << k;
    for (int j = 0; j < k; j++)
      for (auto &v : t)
        for (int w : v[j])
          cout << " " << w;
    cout << " " << left.size();
    for (int id : left)
      cout << " " << id;
    cout << "\n";
  }
  assert(cin.eof() && cout);
  long long keys = 0, calls = 0;
  for (auto &[u, x] : parts) {
    keys += x.cache.size();
    for (auto t : x.tested)
      calls += t;
  }
  cerr << argv[1] << " hop " << parts.size() << " keys " << keys << " tests "
       << calls << " " << total << " to " << ng << " " << kept << " cpu "
       << double(clock()) / CLOCKS_PER_SEC << endl;
}
