#include "probe.hpp"
constexpr int M=13;
using Placements=vector<V>;
using Angular=vector<const Block*>;
#include <ctime>
struct Id {
  int point[M], h;
};
struct Nxt {
  int r, axis;
};
constexpr int MAX_ROW = 50;
struct List {
  int n = 0;
  int a[MAX_ROW];
  void add(int j) {
    assert(n < MAX_ROW);
    a[n++] = j;
  }
};
struct Board {
  vector<vector<Nxt>> darts;
  vector<Id> vars;
  vector<int> fixed;
  vector<List> col, row;
  vector<int> trail;
  vector<signed char> status;
  int cap = 0;
  int k = 0;
  Board(const Placements &t, int depth, int corner, U H) {
    int m=t.size();assert(m<=M); auto valid = [&](V v) {
      int x = v[0], y = v[1], z = v[2];
      if (x + abs(y) + abs(z) > 0)
        return false;
      if ((corner&1 && x + y + z > -2)||(corner&2 && x+y-z>-2)||(corner&4&&x-y+z>-2)||(corner&8&&x-y-z>-2))
        return false;
      return true;
    };
    vector<V> pts;
    map<V, int> ids;
    for (int d = 0; d <= depth; d++)
      for (int y = -d; y <= d; y++)
        for (int z = -d; z <= d; z++) {
          V v = {-d, y, z};
          if ((d + y + z) % 2 == 0 && valid(v)) {
            ids[v] = pts.size();
            pts.push_back(v);
          }
        }
    auto plus = [](V a, V b, int s) {
      for (int i = 0; i < 3; i++)
        a[i] += s * b[i];
      return a;
    };
    k = pts.size();
    darts.resize(k);
    for (int p = 0; p < k; p++) {
      for (int i = 0; i < m; i++)
        for(U a=H;a;a&=a-1){int h=top(a);
          V q = plus(pts[p], act(inv[h], t[i]), -1);
          Id R{}; R.h=h; fill(R.point,R.point+M,-1);
          bool ok = true;
          for (int j = 0; j < m; j++) {
            V d = plus(q, act(inv[h], t[j]), 1);
            if (!valid(d)) {
              ok = false;
              break;
            }
            auto z = ids.find(d);
            if (z == ids.end())
              continue;
            int u = z->second;
            if (u < p) {
              ok = false;
              break;
            }
            R.point[j] = u;
          }
          if (!ok)
            continue;
          if (false)
            fixed.push_back(vars.size());
          for (int j = 0; j < m; j++)
            if (R.point[j] >= 0)
              darts[R.point[j]].push_back({int(vars.size()), j});
          vars.push_back(R);
        }
    }
    col.resize(k * 48);
    row.resize(vars.size());
    status.resize(vars.size(), -1);
    trail.reserve(vars.size());
  }
  bool put(int x, int v) {
    if (status[x] != -1)
      return status[x] == v;
    status[x] = v;
    trail.push_back(x);
    return true;
  }
  bool force(List &l) {
    bool assigned = false;
    int n = 0, last = -1;
    for (int j = 0; j < l.n; j++) {
      int i = l.a[j];
      if (status[i] == 1) {
        if (assigned)
          return false;
        assigned = true;
      } else if (status[i] < 0) {
        n++;
        last = i;
      }
    }
    if (assigned) {
      if (n)
        for (int j = 0; j < l.n; j++)
          if (status[l.a[j]] < 0)
            put(l.a[j], 0);
      return true;
    }
    if (!n)
      return false;
    return n > 1 || put(last, 1);
  }
  bool go(int first) {
    if (--cap < 0)
      return true;
    for (int j = first; j < int(trail.size()); j++) {
      auto &l = row[trail[j]];
      for (int t = 0; t < l.n; t++)
        if (!force(col[l.a[t]]))
          return false;
    }
    int count = MAX_ROW, best = -1;
    for (int j = 0; j < int(col.size()); j++) {
      auto &l = col[j];
      int n = 0;
      for (int t = 0; t < l.n; t++) {
        int s = status[l.a[t]];
        if (s == 1) {
          n = 0;
          break;
        }
        n += s < 0;
      }
      if (n && n < count) {
        count = n;
        best = j;
        if (n == 2)
          break;
      }
    }
    if (best < 0)
      return true;
    List &l = col[best];
    int start = trail.size();
    for (int j = 0; j < l.n; j++)
      if (status[l.a[j]] < 0) {
        put(l.a[j], 1);
        if (go(start))
          return true;
        while (int(trail.size()) > start) {
          status[trail.back()] = -1;
          trail.pop_back();
        }
      }
    return false;
  }
  bool check(const Angular &w, int budget,U H) {
    cap = budget;
    for (int i : trail)
      status[i] = -1;
    trail.clear();
    for (auto &l : row)
      l.n = 0;
    for (int i : fixed)
      put(i, 1);
    for (int p = 0; p < k; p++) {
      int nx = 48 * p;
      for (int j = 0; j < 48; j++)
        col[nx + j].n = 0;
      for (Nxt a : darts[p]) {
        for (U s = w[a.axis]->slot[vars[a.r].h]; s; s &= s - 1) {
          int j = nx + top(s);
          row[a.r].add(j);
          col[j].add(a.r);
        }
      }
      for(U a=H;a;a&=a-1)
        if (!force(col[nx+top(a)]))
          return false;
    }
    return go(0);
  }
};
