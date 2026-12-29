#include "axis.hpp"
#include <cstdlib>
struct Graph {
  int N, M, C, nv;
  struct Edge {
    int p, q, g;
  };
  vector<Edge> edges;
  vector<int> cap;
  void read(istream &f, int d, int z) {
    f >> N >> M >> C;
    cap.resize(M);
    for (int &x : cap)
      f >> x;
    assert(f && cap[0] == C - 1);
    for (int p = 0; p < N; p++) {
      int w[30];
      for (int i = 0; i < z; i++)
        f >> w[i];
      for (int g = 0; g < 120; g++) {
        int h = perm[inv[g]][d] - d;
        assert(0 <= h && h < z);
        if (w[h] >= 0)
          edges.push_back({p, w[h], g});
        if (w[z - 1 - h] >= N)
          edges.push_back({w[z - 1 - h], p, g});
      }
    }
    nv = C + edges.size();
  }
};
struct Row {
  int k = 0, ids[8];
};
struct Solver {
  Graph *g;
  vector<Row> rows;
  vector<vector<int>> occ;
  vector<signed char> x;
  vector<int> trail;
  int ptr, lim, steps, C;
  long long tot = 0;
  void init0(Graph &G) {
    g = &G;
    C = G.C;
    x.resize(G.nv);
    rows.resize(G.M * 120);
    occ.resize(G.nv);
    for (int i = 0; i < G.M * 120; i++) {
      int c = G.cap[i / 120];
      occ[c].push_back(i);
      rows[i].ids[0] = c;
    }
    for (int j = C; j < G.nv; j++)
      occ[j].resize(7);
  }
  void prep(const Set7 &A, const Set7 &B) {
    for (auto &r : rows)
      r.k = 1;
    int v = C;
    for (auto [p, q, h] : g->edges) {
      int n = 0;

      for (int k : A) {
        int y = 120 * p + mul[k][h];
        auto &r = rows[y];
        r.ids[r.k++] = v;
        occ[v][n++] = y;
      }
      for (int k : B) {
        int y = 120 * q + mul[k][h];
        auto &r = rows[y];
        r.ids[r.k++] = v;
        occ[v][n++] = y;
      }
      assert(n == 7);
      v++;
    }
  }
  inline bool put(int v, int b) {
    if (x[v])
      return x[v] == b;
    x[v] = b;
    trail.push_back(v);
    return true;
  }
  // Each row is at most one. Interior rows also require at least one.
  // Variables [0,C) mean absence of a capacity class.
  bool propagate() {
    while (ptr < int(trail.size())) {
      int v = trail[ptr++];
      int val = x[v];
      if (v < C) {
        if (val > 0 && v > 0 && !put(v - 1, 1))
          return false;
        if (val < 0 && v + 1 < C && !put(v + 1, -1))
          return false;
      }
      if (val > 0) {
        for (int j : occ[v]) {
          auto &r = rows[j];
          for (int i = 0; i < r.k; i++)
            if (r.ids[i] != v && !put(r.ids[i], -1))
              return false;
        }
      } else {
        for (int j : occ[v])
          if (j < 120 * g->N) {
            auto &r = rows[j];
            int a = -1;
            for (int i = 0; i < r.k; i++) {
              int h = r.ids[i];
              if (x[h] < 0)
                continue;
              if (x[h] > 0 || a >= 0) {
                a = -2;
                break;
              }
              a = h;
            }
            if (a == -1)
              return false;
            if (a >= 0 && !put(a, 1))
              return false;
          }
      }
    }
    return true;
  }
  int dfs() {
    if (!propagate())
      return 0;
    if (++steps > lim)
      return -1; // Unknown: preserve the list.
    int best = 9, r = -1;
    for (int i = 0; i < 120 * g->N; i++) {
      auto &a = rows[i];
      int n = 0;
      for (int j = 0; j < a.k && n < best; j++) {
        int v = x[a.ids[j]];
        if (v > 0) {
          n = 9;
          break;
        }
        if (!v)
          n++;
      }
      if (!n)
        return 0;
      if (n < best) {
        best = n;
        r = i;
        if (n == 1)
          break;
      }
    }
    if (r < 0)
      return 1;
    Row &t = rows[r];
    int q = ptr;
    for (int i = t.k - 1; i >= 0; i--) {
      int v = t.ids[i];
      if (x[v])
        continue;
      if (!put(v, 1))
        continue;
      int h = dfs();
      if (h)
        return h;
      while ((int)trail.size() > q) {
        x[trail.back()] = 0;
        trail.pop_back();
      }
      ptr = q;
    }
    return 0;
  }
  int run(const Set7 &A, const Set7 &B, int l) {
    prep(A, B);
    fill(x.begin(), x.end(), 0);
    ptr = 0;
    trail.clear();
    lim = l;
    steps = 0;
    put(C - 1, -1);
    int r = dfs();
    tot += steps;
    return r;
  }
};
int main(int argc, char **argv) {
  init();
  assert(argc == 3);
  int lim = atoi(argv[2]);
  ifstream f(argv[1]);
  int d, z;
  f >> d >> z;
  Graph a;
  a.read(f, d, z);
  assert(f);
  Solver S;
  S.init0(a);
  string ln;

  while (getline(cin, ln)) {
    stringstream in(ln);
    string s, v;
    in >> s >> v;
    assert(in);
    hit(0);
    int val = S.run(parse(s), parse(v), lim);
    hit(2 + val);
    if (val)
      cout << ln << "\n";
  }
  for (int j = 0; j < 4; j++)
    cerr << cnt[j] << " ";
  cerr << S.tot << "\n";
}
