#pragma once
#include "../certificate/probe.hpp"
#include <ctime>
#include <fstream>
#include <numeric>
#include <set>
namespace post {
using Face = array<int, 12>;
using Hist = pair<Face, Face>;
using Counts = array<int, 4>;
const array<V, 12> D = {{{-1, 1, 0},
                         {-1, -1, 0},
                         {-1, 0, 1},
                         {-1, 0, -1},
                         {1, 1, 0},
                         {1, -1, 0},
                         {1, 0, 1},
                         {1, 0, -1},
                         {0, 1, 1},
                         {0, 1, -1},
                         {0, -1, 1},
                         {0, -1, -1}}};
int perm[48][12], opp[12], unit[4];
U K = 0;
int edge(V x) {
  int i = find(D.begin(), D.end(), x) - D.begin();
  assert(i < 12);
  return i;
}
V minusV(V x) { return {-x[0], -x[1], -x[2]}; }
V plusV(V x, V y) { return {x[0] + y[0], x[1] + y[1], x[2] + y[2]}; }
void setup() {
  init();
  for (int i = 0; i < 12; i++) {
    for (int j = 0; j < 48; j++)
      perm[j][i] = edge(act(j, D[i]));
    opp[i] = edge(minusV(D[i]));
    if (i < 4)
      unit[i] = edge(V{1, D[i][1], D[i][2]});
  }
  for (int h = 0; h < 48; h++)
    if (G[h][0] == 1)
      K |= bit(h);
  assert(pop(K) == 8);
}
Face move(const Face &x, int h) {
  Face y{};
  for (int i = 0; i < 12; i++)
    y[i] = x[perm[h][i]];
  return y;
}
bool canonical(const Hist &x) {
  for (U u = K; u; u &= u - 1) {
    int h = top(u);
    if (Hist{move(x.first, h), move(x.second, h)} < x)
      return false;
  }
  return true;
}
vector<Counts> dist(int n, bool multi = false) {
  vector<Counts> v;
  for (int a = 0; a <= 4; a++)
    for (int b = 0; b <= 4; b++)
      for (int c = 0; c <= 4; c++) {
        int d = n - a - b - c;
        if (d >= 0 && d <= 4 && (!multi || max({a, b, c, d}) < n))
          v.push_back({a, b, c, d});
      }
  return v;
}
vector<Hist> build(int k, int b) {
  int d = k == 13 ? 2 : 4, a = k - b;
  vector<Hist> answer;
  auto r = dist(2 * d), s = dist(a - 4 * d), v = dist(b, true);
  for (auto i : r)
    for (auto j : s)
      for (auto l : r)
        for (auto c : v) {
          Hist t{};
          for (int m = 0; m < 4; m++) {
            t.first[m] = i[m];
            t.first[4 + m] = j[m];
            t.first[8 + m] = l[m];
            t.second[m] = c[m];
          }
          if (canonical(t))
            answer.push_back(t);
        }
  return answer;
}
struct State {
  Face a{}, b{};
  U mask = 0;
  int before(int r) const { return 5 * (4 - a[r]) + b[opp[r]]; }
  int after(int r) const { return 5 * b[r] + 4 - a[opp[r]]; }
};
struct Listing {
  State item[48];
  int cap;
  Listing(Hist t, int cap) : cap(cap) {
    for (int i = 0; i < 48; i++)
      item[i] = {move(t.first, i), move(t.second, i), bit(i)};
  }
  vector<State> list(int minsize, U pool, U forced, int required,
                     bool anchor = false) {
    vector<State> result;
    U candidates = pool;
    for (U m = pool; m; m &= m - 1) {
      int i = top(m);
      for (int j = 0; j < 12; j++)
        if ((forced & bit(opp[j])) && item[i].b[j]) {
          candidates &= ~bit(i);
          break;
        }
    }
    auto rec = [&](auto &&rec, State s, U m, int size) -> void {
      U need = forced;
      for (int j = 0; j < 12; j++)
        if (s.a[j] >= 4)
          need &= ~bit(j);
      if (size >= minsize && !need)
        result.push_back(s);
      if (size == cap || size + pop(m) < minsize)
        return;
      for (; m; m &= m - 1) {
        int i = top(m);
        const auto &w = item[i];
        State r;
        r.mask = s.mask | w.mask;
        bool ok = true;
        for (int j = 0; j < 12; j++) {
          if ((r.a[j] = s.a[j] + w.a[j]) > 4 ||
              (r.b[j] = s.b[j] + w.b[j]) > 4) {
            ok = false;
            break;
          }
        }
        if (ok)
          rec(rec, r, m & (m - 1), size + 1);
        if (anchor && !size)
          break;
      }
    };
    if (!anchor || (candidates & 1))
      rec(rec, State{}, candidates, 0);
    if (required >= 0)
      result.erase(remove_if(result.begin(), result.end(),
                             [&](auto &w) { return pop(w.mask) != required; }),
                   result.end());
    return result;
  }
};
U impossible(const V &q) {
  U u = 0;
  for (int j = 0; j < 12; j++) {
    auto w = plusV(q, minusV(D[j]));
    if (w[0] + abs(w[1]) + abs(w[2]) > 0)
      u |= bit(j);
  }
  return u;
}
} // namespace post
