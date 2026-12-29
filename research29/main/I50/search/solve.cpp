// Constructive I50 cap search. Compile with -O3 -std=c++17.
// Search failure carries no mathematical meaning. Check every success
// separately.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using row = array<int, 5>;
using stamp = array<array<int, 3>, 5>;
using cell = array<int, 4>; // l,i,j,k in internal order
constexpr int K = 9;
array<stamp, 84> stamps;
int L;
int roof[5];
int key(cell v) {
  auto [l, i, j, k] = v;
  // The inputs from the grid and their neighbors all fit in this box.
  assert(l >= 0 && l < 5 && i >= 0 && i < 64 && j >= -8 && j < 120 &&
         k >= -200 && k <= 100);
  return ((l * 64 + i) * 128 + j + 8) * 512 + k + 200;
}

struct Table {
  vector<cell> pts;
  vector<int> need; // optional and mandatory columns for the open problem
  unordered_map<int, int> get;
  vector<row> opts;
  vector<vector<int>> use;
  vector<int> sol;
  int stats = 0;
  void add(cell v, bool required) {
    get.emplace(key(v), int(pts.size()));
    pts.push_back(v);
    need.push_back(required);
  }
  void rows(int width) {
    use.resize(pts.size());
    for (int id = 0; id < (int)pts.size(); id++) {
      auto [l, i, j, k] = pts[id];
      for (int t = 0; t < 84; t++) {
        int basis = t / 42;
        auto &st = stamps[t];
        if (!basis && i + st[4][0] > K + width)
          continue;
        if (basis && i < K - width)
          continue;
        if (!st[4][0] && basis != (i > K))
          continue;
        row r;
        int count = 0, mandatory = 0;
        for (auto [a, b, c] : st) {
          int h = l + max(0, i + a - K) - max(0, i - K) - basis * a;
          if (h < 0 || h >= L)
            break;
          auto it = get.find(key({h, i + a, j + b, k + c}));
          if (it == get.end())
            break;
          r[count++] = it->second;
          mandatory += need[it->second];
        }
        if (count != 5 || !mandatory)
          continue;
        for (int v : r)
          use[v].push_back(opts.size());
        opts.push_back(r);
      }
    }
  }
  void check() {
    vector<int> occ(pts.size());
    for (int t : sol)
      for (int v : opts[t]) {
        assert(!occ[v]);
        occ[v]++;
      }
    for (int v = 0; v < (int)pts.size(); v++)
      assert(occ[v] || !need[v]);
  }
};
// Minimum live degree, weighted by how often a column has caused a conflict.
// The returned partial solution is also a seed for the repair step.

struct DL {
  Table &b;
  using v64 = unsigned long long;
  vector<row> &R;
  int nt, nv;
  vector<int> blocked, n, used, score, sel;
  vector<vector<int>> &occ;
  mt19937 rng;
  long long budget = 0, ns = 0;
  vector<v64> un;
  int guard = 0;
  int left = 0;
  int weight, best = 1000000000;
  vector<int> maxp;
  DL(Table &t, int seed = 0, int weight = 3, int guard0 = 0)
      : b(t), R(t.opts), nt(t.opts.size()), nv(t.pts.size()), blocked(nt),
        n(nv), used(nv), score(nv), occ(t.use), rng(seed), weight(weight) {
    un.assign((nv + 63) / 64, 0);
    guard = guard0;
    for (int i = 0; i < nv; i++) {
      if (b.need[i])
        un[i / 64] |= 1ULL << (i % 64);
      n[i] = occ[i].size();
      left += b.need[i];
      score[i] = 1;
    }
  }

  int chosen() {
    long long mv = 1ll << 50, mw = 1;
    int t = -1;
    for (int j = 0; j < (int)un.size(); j++)
      for (auto mask = un[j]; mask; mask &= mask - 1) {
        int i = j * 64 + __builtin_ctzll(mask);
        if (n[i] <= 1)
          return i;
        long long v = (n[i] + weight) * (n[i] + weight), w = score[i] + 10;
        if (v * mw < mv * w) {
          t = i;
          mv = v;
          mw = w;
        }
      }
    return t;
  }
  int push(int t) {
    int bad = -1;
    for (int v : R[t]) {
      used[v] = 1;
      left -= b.need[v];
      un[v / 64] &= ~(1ULL << (v % 64));
    }
    for (int v : R[t])
      for (int u : occ[v])
        if (!blocked[u]++) {
          for (int x : R[u])
            if (!--n[x] && !used[x] && (b.need[x] || guard))
              bad = x;
        }
    return bad;
  }
  void pop(int t) {
    for (int v : R[t]) {
      used[v] = 0;
      left += b.need[v];
      if (b.need[v])
        un[v / 64] |= 1ULL << (v % 64);
      for (int u : occ[v])
        if (!--blocked[u])
          for (int x : R[u])
            n[x]++;
    }
  }
  int rankrow(int t) {
    int sc = rng() % 512;
    for (int v : R[t])
      sc += b.need[v] ? 8192 / max(n[v], 1) : 128;
    return sc;
  }
  bool dfs() {
    ns++;
    if (left < best) {
      best = left;
      maxp = sel;
    }
    if (!left)
      return true;
    if (!budget--)
      return false;
    int i = chosen();
    if (n[i] == 0) {
      score[i] += 1;
      return false;
    }
    vector<pair<int, int>> L(n[i]);

    int k = 0;
    for (int t : occ[i])
      if (!blocked[t])
        L[k++] = {rankrow(t), t};
    sort(L.begin(), L.begin() + k, greater<>());
    for (int j = 0; j < k; j++) {
      int t = L[j].second;
      int bad = push(t);
      if (bad == -1) {
        sel.push_back(t);
        if (dfs())
          return true;
        sel.pop_back();
      } else
        score[bad]++;
      pop(t);
      if (budget <= 0)
        return false;
    }
    score[i]++;
    return false;
  }
  int solve(int tries = 10, int back = 900) {
    for (int z = 0; z < tries; z++) {
      budget = back;
      if (dfs()) {
        b.sol = sel;
        b.check();
        b.stats = ns;
        return 1;
      }
      if (budget > 0) {
        b.stats = ns;
        return 0;
      }
      for (auto &x : score)
        x = x / 2 + 1;
    }
    b.stats = ns;
    b.sol = maxp;
    return 2;
  }
};
// Destroy a small neighborhood around uncovered sites and solve it again.
struct Repair {
  Table &t;
  mt19937 rng;
  vector<int> occ, sel, loc, step, mask, sub, q;
  vector<int> best;
  int todo = 0;
  int run = 0, attempt = 0, hops = 0;
  Repair(Table &t, int seed)
      : t(t), rng(seed), occ(t.pts.size(), -1), loc(t.pts.size()),
        step(t.pts.size()), mask(t.pts.size()) {}
  void start() {
    fill(occ.begin(), occ.end(), -1);
    sel = t.sol;
    for (int h : sel)
      for (int u : t.opts[h]) {
        assert(occ[u] < 0);
        occ[u] = h;
      }
    todo = t.pts.size() - sel.size() * 5;
  }
  vector<int> unsolved() {
    vector<int> v;
    for (int i = 0; i < (int)t.pts.size(); i++)
      if (occ[i] < 0)
        v.push_back(i);
    return v;
  }
  void add(int x, int depth) {
    if (mask[x])
      return;
    if (occ[x] < 0) {
      mask[x] = 1;
      step[x] = depth;
      q.push_back(x);
    } else
      for (int v : t.opts[occ[x]]) {
        mask[v] = 1;
        step[v] = depth;
        q.push_back(v);
      }
  }
  void pick(int lim) {
    fill(mask.begin(), mask.end(), 0);
    q.clear();
    vector<int> w = unsolved();
    shuffle(w.begin(), w.end(), rng);
    for (int v : w)
      add(v, 0);
    for (int i = 0; i < (int)q.size() && (int)q.size() < lim; i++) {
      int v = q[i];
      vector<pair<int, int>> ss;
      for (int j : t.use[v]) {
        int h = 0;
        for (int u : t.opts[j])
          h += mask[u];
        if (h < 5)
          ss.emplace_back(950 * h + (rng() % 3000), j);
      }
      sort(ss.begin(), ss.end(), greater<>());
      for (auto [h, r] : ss) {
        for (int x : t.opts[r])
          add(x, step[v] + 1);
        if ((int)q.size() >= lim)
          break;
      }
    }
  }
  int shot(int lim, int iter, bool update = true) {
    pick(lim);
    Table bb;
    vector<int> ref;
    shuffle(q.begin(), q.end(), rng);
    for (int v : q) {
      loc[v] = bb.pts.size();
      bb.pts.push_back(t.pts[v]);
      bb.need.push_back(1);
    }
    bb.use.resize(q.size());
    for (int v : q)
      for (int j : t.use[v])
        if (t.opts[j][0] == v) {
          bool ok = true;
          for (int x : t.opts[j])
            if (!mask[x]) {
              ok = false;
              break;
            }
          if (ok) {
            row r;
            int id = bb.opts.size();
            for (int k = 0; k < 5; k++) {
              int i = loc[t.opts[j][k]];
              r[k] = i;
              bb.use[i].push_back(id);
            }
            bb.opts.push_back(r);
            ref.push_back(j);
          }
        }
    DL d(bb, rng(), 0);
    int s = d.solve(1, iter);
    run += bb.stats;
    int gain = todo - (int(q.size()) - int(bb.sol.size()) * 5);
    if (s == 0 || gain < 0 || (gain == 0 && (!update || rng() % 3 == 0)))
      return 0;
    if (!s)
      return 0;
    if (gain > 0)
      hops++;
    vector<int> now;
    for (int j : sel)
      if (!mask[t.opts[j][0]])
        now.push_back(j);
    for (int j : bb.sol)
      now.push_back(ref[j]);
    t.sol = now;
    start();
    return s;
  }
  bool repair(int times, int lim) {
    start();
    if (todo > 120)
      return false;
    for (int i = 0; i < times; i++) {
      attempt++;
      int w = 65 + rng() % lim;
      int res = shot(todo + w, 50 + rng() % 1900);
      if (res == 1) {
        t.check();
        return true;
      }
    }
    return false;
  }
};

// Remove a prescribed outgoing port and solve the rest of one horizontal
// lattice.
struct Puzzle {
  Table all;
  mt19937 rng;
  vector<row> solution;
  vector<int> ports;
  int width = 4;
  int nsite = 0;
  bool close(int l, vector<bool> &occupied) {
    Table t;
    int minsum = 500, maxj = -1;
    vector<int> rest;
    for (int id = 0; id < nsite; ++id) {
      auto [a, i, j, k] = all.pts[id];
      if (a != l)
        continue;
      if (k == roof[l]) {
        minsum = min(minsum, i + j);
        maxj = max(maxj, j);
      }
      if (!occupied[id])
        rest.push_back(id);
    }
    int residue = rest.size() % 5;
    ports.push_back(residue);
    const int count[5][2] = {{0, 0}, {3, 3}, {2, 0}, {3, 0}, {2, 2}};
    for (int side = 0; side < 2; ++side)
      for (int r = 0; r < count[residue][side]; ++r) {
        int y = (side ? 8 : 4) + r, z = (side ? 5 : 9) - r;
        int j = maxj - z, i = minsum + y - j;
        auto pos = all.get.find(key({l, i, j, roof[l]}));
        if (pos == all.get.end() || occupied[pos->second])
          return false;
        occupied[pos->second] = true;
      }
    for (int id : rest)
      if (!occupied[id])
        t.add(all.pts[id], true);
    t.rows(width);
    for (int r = 0; r < 6; ++r) {
      int code = DL(t, rng(), 0).solve(1, 7000);
      if (code == 0)
        break;
      if (code == 2 && !Repair(t, rng()).repair(74, 210))
        continue;
      for (int j : t.sol) {
        row result;
        for (int h = 0; h < 5; h++)
          result[h] = all.get.at(key(t.pts[t.opts[j][h]]));
        solution.push_back(result);
      }
      return true;
    }
    return false;
  }
  bool run(int seed, int attempts, int depth, int threshold, int budget,
           int band) {
    rng.seed(seed);
    nsite = all.pts.size();
    for (int id = 0; id < nsite; id++) {
      auto [l, i, j, k] = all.pts[id];
      all.need[id] = (i < K + depth || k <= roof[l] - threshold);
    }
    all.rows(width);
    for (int trial = 0; trial < attempts; trial++) {
      int z = DL(all, rng(), 0).solve(1, budget);
      if (!z)
        break;
      if (z == 2)
        continue;
      solution.clear();
      ports.clear();
      vector<bool> occupied(nsite);
      for (int n : all.sol) {
        row r = all.opts[n];
        int l = all.pts[r[0]][0];
        bool keep = false;
        for (int v : r)
          if (all.pts[v][1] < K + band || all.pts[v][0] != l)
            keep = true;
        if (!keep)
          continue;
        solution.push_back(r);
        for (int v : r)
          occupied[v] = true;
      }
      bool done = true;
      for (int l = 0; l < L && done; l++)
        done = close(l, occupied);
      if (done)
        return true;
    }
    return false;
  }
  void print(int index) {
    vector<pair<cell, int>> encoded;
    for (row r : solution) {
      auto [l, i, j, k] = all.pts[r[0]];
      int code = -1;
      for (int t = 0; t < 84; ++t) {
        bool ok = true;
        for (int h = 0; h < 5 && ok; h++) {
          auto [a, b, c] = stamps[t][h];
          cell want{l + max(0, i + a - K) - max(0, i - K) - t / 42 * a, i + a,
                    j + b, k + c};
          ok = (want == all.pts[r[h]]);
        }
        if (ok) {
          code = t;
          break;
        }
      }
      assert(code >= 0);
      encoded.push_back({{i, l, j, k}, code});
    }
    sort(encoded.begin(), encoded.end());
    cout << index;
    for (int code : ports)
      cout << ' ' << code;
    for (auto &p : encoded)
      cout << ' ' << p.second;
    cout << endl;
  }
};
int main() {
  ios::sync_with_stdio(false);
  for (auto &t : stamps)
    for (auto &v : t)
      for (int &x : v)
        cin >> x;
  int seed, attempts, depth, threshold, budget, band, width;
  if (!(cin >> L >> seed >> attempts >> depth >> threshold >> budget >> band >>
        width))
    return 2;
  assert(L == 3 || L == 5);
  for (int i = 0; i < L; i++)
    cin >> roof[i];
  int n;
  cin >> n;
  vector<pair<cell, cell>> conditions(n);
  for (auto &[x, t] : conditions) {
    for (int &v : x)
      cin >> v;
    for (int &v : t)
      cin >> v;
  }
  int index;
  while (cin >> index) {
    cell box;
    for (int &x : box)
      cin >> x;
    assert(cin);
    Puzzle p;
    p.width = width;
    for (auto &[site, bounds] : conditions) {
      bool yes = true;
      for (int i = 0; i < 4; ++i)
        if (bounds[i] > box[i])
          yes = false;
      if (yes)
        p.all.add(site, true);
    }
    if (p.run(index + seed * 1000000, attempts, depth, threshold, budget, band))
      p.print(index);
    else
      cout << index << endl;
  }
}
